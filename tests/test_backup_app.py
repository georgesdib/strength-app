#!/usr/bin/env python3
"""Tests for the whole-portfolio backup tool.

Run from the portfolio repository root:

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "backup_app.py"
SPEC = importlib.util.spec_from_file_location("backup_app", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
backup_app = importlib.util.module_from_spec(SPEC)
sys.modules["backup_app"] = backup_app
SPEC.loader.exec_module(backup_app)

GITMODULES = """[submodule "strength-training-app"]
	path = strength-training-app
	url = git@github.com:georgesdib/strength-training-app.git
[submodule "StrengthApp"]
	path = StrengthApp
	url = git@github.com:georgesdib/StrengthApp.git
"""


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _sqlite(path: Path, *values: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(path)) as connection:
        connection.execute("CREATE TABLE probe (value TEXT)")
        connection.executemany(
            "INSERT INTO probe (value) VALUES (?)", [(value,) for value in values]
        )
        connection.commit()


class BackupAppTests(unittest.TestCase):
    """Exercise the whole-portfolio copy rules, snapshots and CLI guards."""

    gpg: str | None = None
    gpg_home: Path | None = None
    public_home: Path | None = None
    recipient = ""

    @classmethod
    def setUpClass(cls) -> None:
        cls.gpg = shutil.which("gpg")
        cls.gpg_home = None
        cls.public_home = None
        cls.recipient = ""
        cls._gpg_temp: tempfile.TemporaryDirectory[str] | None = None
        if cls.gpg is None:
            return
        cls._gpg_temp = tempfile.TemporaryDirectory(prefix="backup-app-gpg-")
        cls.gpg_home = Path(cls._gpg_temp.name)
        cls.gpg_home.chmod(0o700)
        env = {**os.environ, "GNUPGHOME": str(cls.gpg_home)}
        subprocess.run(
            [
                cls.gpg, "--batch", "--quiet", "--passphrase", "",
                "--quick-generate-key",
                "Strength App Test <backup-test@strength-app.invalid>",
                "ed25519", "cert,sign", "never",
            ],
            check=True, capture_output=True, text=True, env=env,
        )
        result = subprocess.run(
            [
                cls.gpg, "--batch", "--quiet", "--with-colons", "--list-keys",
                "backup-test@strength-app.invalid",
            ],
            check=True, capture_output=True, text=True, env=env,
        )
        cls.recipient = next(
            line.split(":")[9] for line in result.stdout.splitlines() if line.startswith("fpr:")
        )
        subprocess.run(
            [
                cls.gpg, "--batch", "--quiet", "--passphrase", "",
                "--quick-add-key", cls.recipient, "cv25519", "encr", "never",
            ],
            check=True, capture_output=True, text=True, env=env,
        )
        cls.public_home = cls.gpg_home / "public-only"
        cls.public_home.mkdir(mode=0o700)
        exported = subprocess.run(
            [
                cls.gpg, "--homedir", str(cls.gpg_home), "--batch", "--quiet",
                "--armor", "--export", cls.recipient,
            ],
            check=True, capture_output=True, text=True, env=env,
        )
        subprocess.run(
            [
                cls.gpg, "--homedir", str(cls.public_home), "--batch", "--quiet",
                "--import",
            ],
            input=exported.stdout, check=True, capture_output=True, text=True, env=env,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        if cls._gpg_temp is not None:
            gpgconf = shutil.which("gpgconf")
            if gpgconf is not None:
                for home in (cls.gpg_home, cls.public_home):
                    if home is not None:
                        subprocess.run(
                            [gpgconf, "--homedir", str(home), "--kill", "all"],
                            check=False, capture_output=True, text=True,
                        )
            cls._gpg_temp.cleanup()

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)
        self.root = self._build_portfolio()

    def _build_portfolio(self) -> Path:
        root = self.workspace / "strength-app"
        _write(root / ".gitmodules", GITMODULES)
        _write(root / "README.md", "# Portfolio\n")
        _write(root / "AGENTS.md", "# Agents\n")
        _write(root / "private" / "notes.md", "portfolio private\n")
        _write(root / "scripts" / "backup_app.py", "#!/usr/bin/env python3\n")

        server = root / "strength-training-app"
        _write(server / ".git", "gitdir: ../.git/modules/strength-training-app\n")
        _write(server / "config" / "volume.v1.yaml", "base: true\n")
        _write(server / "config" / "volume.local.yaml", "local: true\n")
        _write(server / "config" / "exercises" / "demands.local.yaml", "ratings: {}\n")
        _write(server / "config" / "llm.local.toml", "api_key = 'secret'\n")
        _write(server / ".env", "SECRET=1\n")
        _write(server / "private" / "docs" / "EVIDENCE.md", "private\n")
        _write(server / ".venv" / "lib" / "cached.py", "cached\n")
        _write(server / "data" / "README.md", "# data\n")
        _write(server / "data" / "raw" / "training_log.csv", "date,set\n")
        _write(server / "data" / "coach.db.bak-pre-0052", "stale\n")
        _sqlite(server / "data" / "coach.db", "x")
        _sqlite(server / "data" / "knowledge-index.sqlite", "index")

        ios = root / "StrengthApp"
        _write(ios / ".git", "gitdir: ../.git/modules/StrengthApp\n")
        _write(ios / "Sources" / "App.swift", "import SwiftUI\n")
        _write(ios / "private" / "notes.md", "ios private\n")
        _write(ios / ".env", "SECRET=1\n")
        _write(ios / "DerivedData" / "build.db", "junk\n")
        _write(ios / ".build" / "index-build" / "build.db", "junk\n")
        _write(ios / "App.xcodeproj" / "xcuserdata" / "me.xcuserdatad" / "state", "junk\n")
        return root

    def _run(self, destination: Path, *args: str) -> Path:
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(backup_app.main([str(destination), *args]), 0)
        archives = list(destination.glob("*.tar.gz"))
        self.assertEqual(len(archives), 1)
        return archives[0]

    def _require_gpg(self) -> None:
        if self.gpg is None or self.gpg_home is None:
            self.skipTest("gpg is not installed")

    def _run_encrypted(self, destination: Path, *args: str) -> Path:
        self._require_gpg()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    backup_app.main([
                        str(destination),
                        "--encrypt-recipient", self.recipient,
                        "--gpg-home", str(self.gpg_home),
                        *args,
                    ]),
                    0,
                )
        archives = list(destination.glob("*.tar.gz.gpg"))
        self.assertEqual(len(archives), 1)
        return archives[0]

    def _fake_archive(self, destination: Path, stem: str, encrypted: bool = False) -> Path:
        destination.mkdir(parents=True, exist_ok=True)
        suffix = ".tar.gz.gpg" if encrypted else ".tar.gz"
        archive = destination / f"strength-app-{stem}{suffix}"
        archive.write_bytes(b"old archive")
        checksum = archive.with_suffix(archive.suffix + ".sha256")
        checksum.write_text(f"old  {archive.name}\n", encoding="utf-8")
        return archive

    def _members(self, archive: Path) -> set[str]:
        with tarfile.open(archive, "r:gz") as tar:
            return {name for name in tar.getnames() if not name.endswith("/")}

    def test_full_backup_spans_every_repository(self) -> None:
        archive = self._run(self.workspace / "backups")
        members = self._members(archive)

        for expected in (
            "strength-app/README.md",
            "strength-app/strength-training-app/.git",
            "strength-app/strength-training-app/config/volume.v1.yaml",
            "strength-app/strength-training-app/config/volume.local.yaml",
            "strength-app/strength-training-app/config/exercises/demands.local.yaml",
            "strength-app/strength-training-app/data/coach.db",
            "strength-app/strength-training-app/data/knowledge-index.sqlite",
            "strength-app/strength-training-app/data/raw/training_log.csv",
            "strength-app/strength-training-app/private/docs/EVIDENCE.md",
            "strength-app/StrengthApp/.git",
            "strength-app/StrengthApp/Sources/App.swift",
            "strength-app/StrengthApp/private/notes.md",
            "strength-app/private/notes.md",
        ):
            self.assertIn(expected, members)

        for excluded in (
            "strength-app/strength-training-app/.env",
            "strength-app/strength-training-app/config/llm.local.toml",
            "strength-app/strength-training-app/.venv/lib/cached.py",
            "strength-app/strength-training-app/data/coach.db.bak-pre-0052",
            "strength-app/StrengthApp/.env",
            "strength-app/StrengthApp/DerivedData/build.db",
            "strength-app/StrengthApp/.build/index-build/build.db",
            "strength-app/StrengthApp/App.xcodeproj/xcuserdata/me.xcuserdatad/state",
        ):
            self.assertNotIn(excluded, members)

    def test_full_backup_snapshots_the_live_database(self) -> None:
        archive = self._run(self.workspace / "backups")

        with tarfile.open(archive, "r:gz") as tar:
            handle = tar.extractfile("strength-app/strength-training-app/data/coach.db")
            self.assertIsNotNone(handle)
            payload = handle.read()

        with tempfile.TemporaryDirectory() as temporary:
            snapshot = Path(temporary) / "coach.db"
            snapshot.write_bytes(payload)
            with contextlib.closing(sqlite3.connect(snapshot)) as connection:
                rows = connection.execute("SELECT value FROM probe ORDER BY value").fetchall()
        self.assertEqual(rows, [("x",)])

    def test_archive_and_checksum_are_private(self) -> None:
        archive = self._run(self.workspace / "backups")
        checksum = archive.with_suffix(archive.suffix + ".sha256")

        self.assertEqual(stat.S_IMODE(archive.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(checksum.stat().st_mode), 0o600)
        digest, name = checksum.read_text(encoding="utf-8").split()
        self.assertEqual(name, archive.name)
        self.assertEqual(digest, hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_source_only_excludes_data_private_and_local_config(self) -> None:
        archive = self._run(self.workspace / "backups", "--source-only")
        members = self._members(archive)

        for expected in (
            "strength-app/README.md",
            "strength-app/strength-training-app/config/volume.v1.yaml",
            "strength-app/strength-training-app/.git",
            "strength-app/StrengthApp/Sources/App.swift",
        ):
            self.assertIn(expected, members)

        for excluded in (
            "strength-app/strength-training-app/data/coach.db",
            "strength-app/strength-training-app/data/knowledge-index.sqlite",
            "strength-app/strength-training-app/data/raw/training_log.csv",
            "strength-app/strength-training-app/private/docs/EVIDENCE.md",
            "strength-app/StrengthApp/private/notes.md",
            "strength-app/private/notes.md",
            "strength-app/strength-training-app/config/volume.local.yaml",
            "strength-app/strength-training-app/config/exercises/demands.local.yaml",
            "strength-app/strength-training-app/.env",
        ):
            self.assertNotIn(excluded, members)

    def test_default_destination_is_a_sibling_directory(self) -> None:
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(backup_app.main([]), 0)
        archives = list((self.workspace / "strength-app-backups").glob("*.tar.gz"))
        self.assertEqual(len(archives), 1)

    def test_refuses_filled_in_live_acceptance_config(self) -> None:
        _write(
            self.root / "StrengthApp" / "StrengthAppUITests" / "LiveConfig.swift",
            'enum LiveConfig {\n'
            '    static let enabled = true\n'
            '    static let serverURL = "http://192.168.1.5:8000"\n'
            '    static let pairingCode = "123456"\n'
            '}\n',
        )
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(backup_app.main([str(self.workspace / "backups")]), 2)
        self.assertIn("holds live acceptance values", stderr.getvalue())
        self.assertFalse((self.workspace / "backups").exists())

    def test_committed_live_config_defaults_are_backed_up(self) -> None:
        _write(
            self.root / "StrengthApp" / "StrengthAppUITests" / "LiveConfig.swift",
            'enum LiveConfig {\n'
            '    static let enabled = false\n'
            '    static let serverURL = ""\n'
            '    static let pairingCode = ""\n'
            '}\n',
        )
        archive = self._run(self.workspace / "backups")
        self.assertIn(
            "strength-app/StrengthApp/StrengthAppUITests/LiveConfig.swift",
            self._members(archive),
        )

    def test_refuses_destination_inside_the_repository(self) -> None:
        destination = self.root / "backups"
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(backup_app.main([str(destination)]), 2)
        self.assertIn("Refusing destination inside the repository", stderr.getvalue())
        self.assertFalse(destination.exists())

    def test_refuses_uninitialized_submodule(self) -> None:
        (self.root / "StrengthApp" / ".git").unlink()
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(backup_app.main([str(self.workspace / "backups")]), 2)
        self.assertIn("submodule 'StrengthApp' is not initialized", stderr.getvalue())
        self.assertFalse((self.workspace / "backups").exists())

    def test_encrypted_backup_is_restorable_and_leaves_no_plaintext(self) -> None:
        destination = self.workspace / "backups"
        archive = self._run_encrypted(destination)
        self.assertEqual(archive.suffix, ".gpg")
        self.assertEqual(list(destination.glob("*.tar.gz")), [])
        checksum = archive.with_suffix(archive.suffix + ".sha256")
        digest, name = checksum.read_text(encoding="utf-8").split()
        self.assertEqual(name, archive.name)
        self.assertEqual(digest, hashlib.sha256(archive.read_bytes()).hexdigest())
        result = subprocess.run(
            [
                self.gpg, "--homedir", str(self.gpg_home), "--batch", "--quiet",
                "--decrypt", str(archive),
            ],
            check=True, capture_output=True,
        )
        with tarfile.open(fileobj=io.BytesIO(result.stdout), mode="r:gz") as tar:
            names = {name for name in tar.getnames() if not name.endswith("/")}
        self.assertIn("strength-app/README.md", names)
        self.assertNotIn("strength-app/strength-training-app/.env", names)

    def test_encryption_refuses_unknown_recipient_without_writing(self) -> None:
        self._require_gpg()
        destination = self.workspace / "backups"
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(
                    backup_app.main([
                        str(destination),
                        "--encrypt-recipient", "nobody@example.invalid",
                        "--gpg-home", str(self.gpg_home),
                    ]),
                    2,
                )
        self.assertIn("GnuPG recipient key not found", stderr.getvalue())
        self.assertFalse(destination.exists())

    def test_ciphertext_verification_uses_public_key_only(self) -> None:
        self._require_gpg()
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            plain = work / "plain.txt"
            plain.write_text("check\n", encoding="utf-8")
            encrypted = work / "plain.gpg"
            subprocess.run(
                [
                    self.gpg, "--homedir", str(self.gpg_home), "--batch", "--quiet",
                    "--trust-model", "always", "--compress-algo", "none",
                    "--recipient", self.recipient, "--output", str(encrypted),
                    "--encrypt", str(plain),
                ],
                check=True, capture_output=True, text=True,
            )
            backup_app._verify_ciphertext(encrypted, self.public_home)

    def test_gpg_home_requires_encryption_recipient(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(
                    backup_app.main([str(self.workspace / "backups"), "--gpg-home", "/tmp"]),
                    2,
                )
        self.assertIn("--gpg-home requires --encrypt-recipient", stderr.getvalue())

    def test_keep_prunes_only_older_tool_archives(self) -> None:
        destination = self.workspace / "backups"
        oldest = self._fake_archive(destination, "20000101-000000")
        newer = self._fake_archive(destination, "20000102-000000", encrypted=True)
        legacy = destination / "strength-training-app-20000103-000000.tar.gz"
        legacy.write_bytes(b"legacy")
        note = destination / "README.txt"
        note.write_text("keep\n", encoding="utf-8")
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(backup_app.main([str(destination), "--keep", "2"]), 0)
        self.assertFalse(oldest.exists())
        self.assertFalse(oldest.with_suffix(oldest.suffix + ".sha256").exists())
        self.assertTrue(newer.exists())
        self.assertTrue(newer.with_suffix(newer.suffix + ".sha256").exists())
        self.assertTrue(legacy.exists())
        self.assertTrue(note.exists())
        archives = [
            path.name
            for path in destination.glob("strength-app-*.tar.gz*")
            if not path.name.endswith(".sha256")
        ]
        self.assertEqual(len(archives), 2)

    def test_keep_zero_disables_pruning(self) -> None:
        destination = self.workspace / "backups"
        old = self._fake_archive(destination, "20000101-000000")
        with mock.patch.object(backup_app, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(backup_app.main([str(destination), "--keep", "0"]), 0)
        self.assertTrue(old.exists())

    def test_failed_verification_leaves_existing_archives_untouched(self) -> None:
        destination = self.workspace / "backups"
        old = self._fake_archive(destination, "20000101-000000")
        stderr = io.StringIO()
        with mock.patch.object(backup_app, "ROOT", self.root):
            with mock.patch.object(
                backup_app, "_verify_tar", side_effect=RuntimeError("bad tar")
            ):
                with contextlib.redirect_stderr(stderr):
                    self.assertEqual(
                        backup_app.main([str(destination), "--keep", "1"]),
                        1,
                    )
        self.assertIn("bad tar", stderr.getvalue())
        self.assertTrue(old.exists())
        self.assertEqual(
            [
                path.name
                for path in destination.iterdir()
                if path.name.endswith((".tar.gz", ".tar.gz.gpg"))
            ],
            [old.name],
        )


if __name__ == "__main__":
    unittest.main()
