#!/usr/bin/env python3
"""Create one restorable archive of the whole Strength App portfolio.

The portfolio checkout is the cross-repository home of the project. It contains both
application repositories as Git submodules: the Python server in
'strength-training-app/' and the iOS/watchOS client in 'StrengthApp/'. This tool
replaces the server-only 'tools/backup_app.py' and backs up all repositories
together.

A full backup contains every repository's source, documentation, configuration,
scripts and tests, its Git history (including '.git/modules' submodule history),
non-secret local configuration overlays, a consistent SQLite snapshot of each live
database directly below a repository's 'data/' directory, raw exports and local
'private/' data. It excludes virtualenvs, caches, build output, logs, stale
database copies and local secrets. The archive contains health data and private
local state; plaintext archives are written mode 600. Passing --encrypt-recipient
with --gpg-home writes a GPG public-key encrypted archive instead of a plaintext
one, and --keep N prunes older archives this tool created after a verified backup.

Use --source-only for a code, documentation and configuration backup that also
excludes databases, raw exports, 'private/' data, local configuration overlays,
local secrets and local SQLite indexes.
"""

from __future__ import annotations

import argparse
import configparser
import contextlib
import hashlib
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SKIP_NAMES = {
    ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
    "node_modules", "backups", "dist", "build", "DerivedData", "xcuserdata",
    ".build", ".swiftpm", ".worktrees", ".tmp-build",
}
SKIP_SUFFIXES = (".pyc", ".pyo", ".log", ".tmp", ".swp", ".xcresult", ".DS_Store")
DATABASE_SUFFIXES = (".db", ".sqlite", ".sqlite3")
SAFE_ENV_TEMPLATES = {".env.example", ".env.sample", ".env.template"}
LIVE_CONFIG = Path("StrengthApp/StrengthAppUITests/LiveConfig.swift")

HELP_TEXT = """Full backup of the portfolio and both application repositories (source, docs, config,
Git history, consistent SQLite snapshots, raw exports, private/ data):
  python3 scripts/backup_app.py

Choose the backup directory:
  python3 scripts/backup_app.py /path/to/backups

Encrypt with GPG public-key encryption (only the public key is needed on this host):
  python3 scripts/backup_app.py --encrypt-recipient <key-id> --gpg-home <gnupg-home>

Keep only the newest N archives after a successful verified backup (0 disables pruning):
  python3 scripts/backup_app.py --keep 4

Source-only backup (no databases, raw exports, private data, local config overlays
or local secrets):
  python3 scripts/backup_app.py --source-only /path/to/backups

Default destination: ../<checkout-name>-backups (outside the repository).
Output: <checkout-name>-YYYYmmdd-HHMMSS.tar.gz (or .tar.gz.gpg) plus .sha256, both
mode 600. Pruning only touches archives this tool creates and their checksums.

Restore outline (plaintext):
  mkdir -p ~/restore
  tar -xzf <checkout-name>-*.tar.gz -C ~/restore
  cd ~/restore/<checkout-name>
  git submodule status
  cd strength-training-app
  python3 -m venv .venv && .venv/bin/pip install -e .

Restore outline (encrypted; run on the machine holding the private key):
  cd <backup-directory>
  sha256sum -c <checkout-name>-*.tar.gz.gpg.sha256
  gpg --decrypt <checkout-name>-*.tar.gz.gpg | tar -xzf - -C ~/restore

Full archives contain health data and private local state. A plaintext archive is
NOT encrypted; the scheduled backup passes a GPG public key whose private key is
kept off this host. Local secrets are excluded; store archives with the same care
and restrict access.
"""


def submodule_paths(root: Path = ROOT) -> tuple[Path, ...]:
    """Return the submodule paths declared in *root*/.gitmodules, if any."""
    modules = Path(root) / ".gitmodules"
    if not modules.is_file():
        return ()
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        parser.read(modules, encoding="utf-8")
    except configparser.Error:
        return ()
    paths: list[Path] = []
    for section in parser.sections():
        if not section.startswith("submodule "):
            continue
        value = parser[section].get("path", "").strip().strip('"')
        if value:
            paths.append(Path(value))
    return tuple(paths)


def repository_roots(root: Path = ROOT) -> tuple[Path, ...]:
    """Return the portfolio root plus each initialized repository below it."""
    root = Path(root)
    roots = {root}
    for relative in submodule_paths(root):
        candidate = root / relative
        if (candidate / ".git").exists():
            roots.add(candidate)
    for child in root.iterdir():
        if child.is_dir() and (child / ".git").exists():
            roots.add(child)
    return tuple(sorted(roots, key=lambda path: len(path.parts)))


def _owning_repository(directory: Path, roots: tuple[Path, ...]) -> Path:
    """Return the deepest repository root that contains *directory*."""
    owning = roots[0]
    for root in roots:
        try:
            directory.relative_to(root)
        except ValueError:
            continue
        if len(root.parts) > len(owning.parts):
            owning = root
    return owning


def _is_local_secret(name: str) -> bool:
    """Return whether *name* is a local secret or signing credential."""
    if name == ".env":
        return True
    if name.startswith(".env.") and name not in SAFE_ENV_TEMPLATES:
        return True
    if name == "llm.local.toml":
        return True
    return name.endswith((".p8", ".p12"))


def _is_local_config(name: str) -> bool:
    """Return whether *name* is a machine-local configuration overlay."""
    return ".local." in name


def _is_database_artifact(name: str) -> bool:
    """Return whether *name* below data/ is a live database, stale copy or sidecar."""
    return ".db" in name or ".sqlite" in name


def _active_live_config(root: Path = ROOT) -> Path | None:
    """Return the iOS live-config file when it holds acceptance-run values."""
    path = Path(root) / LIVE_CONFIG
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    if "static let enabled = true" in text:
        return path
    for key in ("serverURL", "pairingCode"):
        match = re.search(rf'static let {key}\s*=\s*"([^"]*)"', text)
        if match and match.group(1):
            return path
    return None


def _ignore(source_only: bool, roots: tuple[Path, ...]):
    """Build the copytree ignore function for the repositories below ROOT."""

    def ignore(directory: str, names: list[str]) -> set[str]:
        current = Path(directory)
        repository = _owning_repository(current, roots)
        relative = current.relative_to(repository)
        skipped: set[str] = set()
        for name in names:
            if name in SKIP_NAMES or name.endswith(".egg-info") or name.endswith(SKIP_SUFFIXES):
                skipped.add(name)
                continue
            # Secrets and signing credentials are excluded in both modes.
            if _is_local_secret(name):
                skipped.add(name)
                continue
            # Non-secret local overlays are local state: full mode keeps them, source-only does not.
            if source_only and _is_local_config(name):
                skipped.add(name)
                continue
            # private/ trees hold local notes and personal data in every repository.
            if source_only and name == "private":
                skipped.add(name)
                continue
            if relative == Path("."):
                if source_only and name == "data":
                    skipped.add(name)
                elif name == "backups":
                    skipped.add(name)
            elif relative == Path("data"):
                # Live databases are snapshotted separately; stale copies and sidecars are
                # not copied.
                if _is_database_artifact(name):
                    skipped.add(name)
                elif source_only and name in {"raw", "export", "exports"}:
                    skipped.add(name)
        return skipped

    return ignore


def _snapshot_databases(
    staging: Path, source_only: bool, roots: tuple[Path, ...]
) -> tuple[Path, ...]:
    """Snapshot each live SQLite database below a repository's data/ directory."""
    if source_only:
        return ()
    snapshots: list[Path] = []
    for repository in roots:
        data = repository / "data"
        if not data.is_dir():
            continue
        for source in sorted(data.iterdir()):
            if not source.is_file() or not source.name.endswith(DATABASE_SUFFIXES):
                continue
            relative = source.relative_to(ROOT)
            destination = staging / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                with (
                    contextlib.closing(
                        sqlite3.connect(f"file:{source}?mode=ro", uri=True)
                    ) as reader,
                    contextlib.closing(sqlite3.connect(destination)) as writer,
                ):
                    reader.backup(writer)
            except sqlite3.Error as error:
                raise RuntimeError(f"could not snapshot {relative}: {error}") from error
            snapshots.append(relative)
    return tuple(snapshots)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _non_negative_int(value: str) -> int:
    """Parse a non-negative integer command-line value."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"expected a non-negative integer, got {value!r}") from error
    if number < 0:
        raise argparse.ArgumentTypeError(f"expected a non-negative integer, got {value!r}")
    return number


def _gpg_command(gpg_home: Path | None) -> list[str]:
    """Return the base gpg command, using a dedicated home when supplied."""
    binary = shutil.which("gpg")
    if binary is None:
        raise RuntimeError("gpg was not found on PATH; install GnuPG to encrypt backups")
    command = [binary, "--batch", "--no-tty", "--quiet"]
    if gpg_home is not None:
        command.extend(["--homedir", str(gpg_home)])
    return command


def _gpg_failure(action: str, completed: subprocess.CompletedProcess[str]) -> str:
    """Return a concise error message for a failed gpg invocation."""
    lines = (completed.stderr or "").strip().splitlines()
    detail = lines[-1] if lines else f"exit status {completed.returncode}"
    return f"{action}: {detail}"


def _recipient_exists(recipient: str, gpg_home: Path | None) -> bool:
    """Return whether the recipient key exists in the selected GnuPG home."""
    result = subprocess.run(
        [*_gpg_command(gpg_home), "--list-keys", recipient],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def _encrypt_file(source: Path, destination: Path, recipient: str, gpg_home: Path | None) -> None:
    """Encrypt *source* to *destination* for the public-key *recipient*."""
    command = [
        *_gpg_command(gpg_home),
        "--yes",
        "--trust-model", "always",
        "--compress-algo", "none",
        "--recipient", recipient,
        "--output", str(destination),
        "--encrypt", str(source),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(_gpg_failure("gpg encryption failed", result))


def _verify_ciphertext(archive: Path, gpg_home: Path | None) -> None:
    """Confirm *archive* is a valid OpenPGP public-key encrypted message."""
    result = subprocess.run(
        [*_gpg_command(gpg_home), "--list-packets", str(archive)],
        capture_output=True,
        text=True,
        check=False,
    )
    # With only the public key gpg cannot decrypt the inner packets and exits non-zero
    # after printing the outer public-key packet; the marker is what this check needs.
    if ":pubkey enc packet:" not in result.stdout:
        raise RuntimeError(_gpg_failure("encrypted archive verification failed", result))


def _verify_tar(archive: Path) -> int:
    """Read every member of the gzip tar archive and return the member count."""
    try:
        with tarfile.open(archive, "r:gz") as tar:
            return sum(1 for _ in tar)
    except (OSError, tarfile.TarError) as error:
        raise RuntimeError(f"archive verification failed: {error}") from error


def _archive_pattern(root_name: str) -> re.Pattern[str]:
    """Match archive names this tool produces, plaintext or encrypted."""
    return re.compile(rf"^{re.escape(root_name)}-\d{{8}}-\d{{6}}\.tar\.gz(?:\.gpg)?$")


def _prune_archives(destination: Path, root_name: str, keep: int, protect: str) -> tuple[Path, ...]:
    """Delete archives older than the newest *keep*, never deleting *protect*."""
    pattern = _archive_pattern(root_name)
    candidates = sorted(
        (path for path in destination.iterdir() if path.is_file() and pattern.fullmatch(path.name)),
        key=lambda path: path.name,
        reverse=True,
    )
    retained = {path.name for path in candidates[:keep]} | {protect}
    pruned: list[Path] = []
    for path in candidates:
        if path.name in retained:
            continue
        checksum = path.with_suffix(path.suffix + ".sha256")
        path.unlink()
        if checksum.exists():
            checksum.unlink()
        pruned.append(path)
    return tuple(pruned)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Create a restorable whole-portfolio Strength App archive.",
        epilog=HELP_TEXT,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "destination",
        nargs="?",
        help="Backup directory (default: sibling directory outside the repository)",
    )
    parser.add_argument(
        "--source-only",
        action="store_true",
        help=(
            "Exclude databases, raw exports, private data, local config overlays, local "
            "secrets and local SQLite indexes"
        ),
    )
    parser.add_argument(
        "--encrypt-recipient",
        metavar="KEY",
        help="Encrypt the archive to this GnuPG public-key recipient (key id or fingerprint)",
    )
    parser.add_argument(
        "--gpg-home",
        metavar="DIR",
        help="GnuPG home containing the recipient public key (default: the user keyring)",
    )
    parser.add_argument(
        "--keep",
        type=_non_negative_int,
        metavar="N",
        default=None,
        help=(
            "After a successful verified backup, keep only the newest N archives this tool "
            "created (0 disables pruning; default: no pruning)"
        ),
    )
    args = parser.parse_args(argv)

    if args.gpg_home is not None and not args.encrypt_recipient:
        print("error: --gpg-home requires --encrypt-recipient", file=sys.stderr)
        return 2
    encrypting = bool(args.encrypt_recipient)
    gpg_home = Path(args.gpg_home).expanduser().resolve() if args.gpg_home else None
    if gpg_home is not None and not gpg_home.is_dir():
        print(f"error: GnuPG home does not exist or is not a directory: {gpg_home}", file=sys.stderr)
        return 2

    destination = (
        Path(args.destination).expanduser().resolve()
        if args.destination
        else ROOT.parent / f"{ROOT.name}-backups"
    )
    try:
        destination.relative_to(ROOT.resolve())
    except ValueError:
        pass
    else:
        print(f"Refusing destination inside the repository: {destination}", file=sys.stderr)
        return 2

    active_config = _active_live_config(ROOT)
    if active_config is not None:
        print(
            f"error: {active_config.relative_to(ROOT)} holds live acceptance values (server URL "
            "or pairing code); revert it with 'git -C StrengthApp checkout -- "
            "StrengthAppUITests/LiveConfig.swift' before backing up",
            file=sys.stderr,
        )
        return 2

    for relative in submodule_paths(ROOT):
        if not (ROOT / relative / ".git").exists():
            print(
                f"error: submodule '{relative}' is not initialized; run "
                "'git submodule update --init --recursive' before backing up the portfolio",
                file=sys.stderr,
            )
            return 2

    if encrypting:
        try:
            if not _recipient_exists(args.encrypt_recipient, gpg_home):
                print(
                    f"error: GnuPG recipient key not found: {args.encrypt_recipient}",
                    file=sys.stderr,
                )
                return 2
        except RuntimeError as error:
            print(f"error: {error}", file=sys.stderr)
            return 2

    roots = repository_roots(ROOT)
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    archive_suffix = ".tar.gz.gpg" if encrypting else ".tar.gz"
    archive = destination / f"{ROOT.name}-{stamp}{archive_suffix}"
    checksum = archive.with_suffix(archive.suffix + ".sha256")

    try:
        with tempfile.TemporaryDirectory(prefix="strength-app-backup-") as temporary:
            staging = Path(temporary) / ROOT.name
            shutil.copytree(
                ROOT,
                staging,
                symlinks=True,
                ignore=_ignore(args.source_only, roots),
            )
            snapshots = _snapshot_databases(staging, args.source_only, roots)
            # Write the archive beside the staging copy first so a failed run never leaves a
            # partial archive in the backup directory.
            plaintext = Path(temporary) / f"{ROOT.name}-{stamp}.tar.gz"
            with tarfile.open(plaintext, "w:gz") as tar:
                tar.add(staging, arcname=ROOT.name)
            _verify_tar(plaintext)
            payload = plaintext
            if encrypting:
                ciphertext = Path(temporary) / f"{plaintext.name}.gpg"
                _encrypt_file(plaintext, ciphertext, args.encrypt_recipient, gpg_home)
                _verify_ciphertext(ciphertext, gpg_home)
                payload = ciphertext
            shutil.move(payload, archive)
    except (RuntimeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    os.chmod(archive, 0o600)
    digest = _sha256(archive)
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    os.chmod(checksum, 0o600)

    pruned: tuple[Path, ...] = ()
    if args.keep:
        try:
            pruned = _prune_archives(destination, ROOT.name, args.keep, archive.name)
        except OSError as error:
            print(f"error: backup was written but pruning failed: {error}", file=sys.stderr)
            return 1

    size_mb = archive.stat().st_size / (1024 * 1024)
    print(f"Scope:    {', '.join(repository.name for repository in roots)}")
    print(f"Archive:  {archive}")
    print(f"Size:     {size_mb:.1f} MiB")
    print(f"SHA256:   {digest}")
    print(f"Checksum: {checksum}")
    if snapshots:
        print(f"Snapshots: {', '.join(str(snapshot) for snapshot in snapshots)}")
    if args.source_only:
        print(
            "Mode:     source only (no databases, raw exports, private data, local config "
            "overlays or local secrets)"
        )
    else:
        print(
            "Mode:     full (contains health data and private local state; local secrets excluded)"
        )
        if not snapshots:
            print("Note:     no live SQLite database was found below data/; snapshot skipped")
    if encrypting:
        print(f"Crypto:   GPG public-key encrypted for {args.encrypt_recipient}")
    else:
        print("Crypto:   none (archive is NOT encrypted)")
    if args.keep is not None:
        if args.keep:
            print(f"Retain:   newest {args.keep} archive(s) kept")
        else:
            print("Retain:   pruning disabled")
    if pruned:
        print(f"Pruned:   {', '.join(path.name for path in pruned)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
