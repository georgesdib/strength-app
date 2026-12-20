# Whole-repository backup

The portfolio owns the tool that archives all three repositories:
[scripts/backup_app.py](../../scripts/backup_app.py). A full run writes one
restorable archive of the portfolio repository, the Python server repository
(`strength-training-app/`) and the iOS/watchOS repository (`StrengthApp/`).
The scheduled weekly backup encrypts the archive with a GnuPG public key and
retains the newest four archives; see [Encryption](#encryption),
[Retention](#retention) and [Scheduled run](#scheduled-run).

The previous server-only tool lived at
`strength-training-app/tools/backup_app.py`. It moved to the portfolio because
the backup now spans repositories; do not duplicate it in a component
repository.

## What is backed up

A **full** backup (the default) contains:

- every repository's working tree: source, documentation, configuration,
  scripts, tests, README/AGENTS and Git metadata, including `.git` and
  `.git/modules` submodule history;
- non-secret local configuration overlays such as the server's
  `config/volume.local.yaml` and `config/exercises/demands.local.yaml`;
- a consistent SQLite snapshot of each live database directly below a
  repository's `data/` directory (currently the server's `data/coach.db` and
  `data/knowledge-index.sqlite`), taken through SQLite's backup API so
  committed WAL contents are included;
- raw exports (`data/raw/`, `data/exports/`) and local `private/` trees in
  every repository.

These are excluded in every mode:

- local secrets and signing credentials: `.env`, `.env.*` (except example
  templates), `config/llm.local.toml`, `*.p8` and `*.p12`;
- virtualenvs, caches and build output: `.venv/`, `__pycache__/`,
  `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `.build/`, `.swiftpm/`,
  `DerivedData/`, `build/`, `dist/`, `node_modules/`, `xcuserdata/`,
  `.worktrees/` and `.tmp-build/`;
- logs, temporary files, `.DS_Store`, `.pyc` and `.xcresult`;
- stale database copies and SQLite sidecars below `data/` (`.bak`,
  `pre-transfer`, `-wal`, `-shm`) and root-level `backups/` directories.

A filled-in iOS acceptance file, `StrengthApp/StrengthAppUITests/LiveConfig.swift`, carries a
server address and pairing code. The tool stops with a clear error instead of archiving it;
revert the file first with
`git -C StrengthApp checkout -- StrengthAppUITests/LiveConfig.swift`. The committed,
empty-default copy is backed up normally.

A **source-only** backup (`--source-only`) additionally excludes every root
`data/` directory, every `private/` tree and all local configuration
overlays.

The tool only reads the working trees. It never modifies, resets or commits the
repositories.

## Encryption

The tool supports GnuPG public-key encryption:

~~~bash
python3 scripts/backup_app.py /path/to/backups \
  --encrypt-recipient <key-id-or-fingerprint> \
  --gpg-home <dir-containing-the-public-key>
~~~

With these options the destination receives `<checkout-name>-YYYYmmdd-HHMMSS.tar.gz.gpg`
plus its `.sha256`; no plaintext archive is written there. The tar archive is read
once to verify its member stream before encryption, the ciphertext is checked as
OpenPGP public-key encrypted data (`gpg --list-packets`), and the recorded SHA-256
covers the encrypted file.

The backup host needs only the public key. Keep the private key off that host (for
example in the owner's password manager or on the MacBook); losing it makes the
archives unrecoverable. Because the host has no private key it cannot run a full
decrypt-and-restore check, so the periodic restore drill must happen on the machine
that holds the private key.

Without an encryption option the tool still writes a plaintext archive for manual
and local use and reports `Crypto: none`. The scheduled backup always passes the
encryption options and fails rather than falling back to plaintext when the key or
GnuPG home is missing.

## Retention

`--keep N` keeps the newest N archives created by this tool in the destination and
deletes the older ones. `--keep 0` disables pruning, and omitting the option leaves
earlier archives untouched. Pruning runs only after the new archive was verified
and its checksum written, never deletes the archive just created, and removes the
matching `.sha256` of each deleted archive. Only names matching
`<checkout-name>-YYYYmmdd-HHMMSS.tar.gz` or `.tar.gz.gpg` are considered; unrelated
files and the older `strength-training-app-*` names are not matched. The scheduled
job passes `--keep 4`, configurable through `BACKUP_KEEP` in the weekly update script.

## Scheduled run

On the ODROID the Friday 02:00 Europe/London `dsh-update.timer` runs
[home-network-utils `update.sh`](https://github.com/georgesdib/home-network-utils/blob/master/update.sh),
which runs this tool with the encryption recipient, a dedicated GnuPG home and
`--keep 4`, then mirrors `/media/external/strength-app-backup` to
`gdrive:StrengthApp` with `rclone sync`. The encrypted files are what reach Google
Drive. The recipient, GnuPG home and retention count are environment-overridable
variables in that script (`BACKUP_RECIPIENT`, `BACKUP_GPG_HOME`, `BACKUP_KEEP`).
The public key is imported into the dedicated GnuPG home; the private key is not
present on the backup host.

## Run

Run from the portfolio checkout root:

~~~bash
# Default destination: ../<checkout-name>-backups, outside the repository
python3 scripts/backup_app.py

# Code, documentation and configuration only
python3 scripts/backup_app.py --source-only

# Choose the backup directory
python3 scripts/backup_app.py /path/to/backups

# Encrypted, retaining the newest four archives
python3 scripts/backup_app.py /path/to/backups \
  --encrypt-recipient <key-id-or-fingerprint> \
  --gpg-home <dir-containing-the-public-key> --keep 4
~~~

Output is `<checkout-name>-YYYYmmdd-HHMMSS.tar.gz` plus a matching `.sha256`
file (or `.tar.gz.gpg` plus `.sha256` when encrypted), both mode 600, in the chosen
directory. The tool refuses a destination
inside the repository. Every submodule must be initialized; it stops with a
clear error instead of writing a partial archive. Initialize them with:

~~~bash
git submodule update --init --recursive
~~~

## Restore

~~~bash
mkdir -p ~/restore

# Plaintext archive
tar -xzf strength-app-*.tar.gz -C ~/restore

# Encrypted archive, on the machine holding the private key
cd /path/to/backups
sha256sum -c strength-app-YYYYmmdd-HHMMSS.tar.gz.gpg.sha256
gpg --decrypt strength-app-YYYYmmdd-HHMMSS.tar.gz.gpg | tar -xzf - -C ~/restore

cd ~/restore/strength-app
git submodule status
cd strength-training-app
python3 -m venv .venv && .venv/bin/pip install -e .
~~~

The archive carries the portfolio's `.git` directory, including
`.git/modules`, so submodule histories restore without fetching. The archive
name follows the checkout directory name; the example assumes a `strength-app`
checkout. An encrypted archive needs the private key; verify the `.sha256` before
decrypting and run a restore drill on the machine that holds the key.

## Privacy

Full archives contain health data, training exports, private notes and
non-secret local configuration. The scheduled ODROID backup and its Google Drive
mirror are GPG-encrypted; a manual backup run without the encryption options is
plaintext and is marked `Crypto: none`. The private key is not stored on the
backup host. Keep archives and the key out of Git and off shared devices. A
source-only archive still contains Git history and configuration, so treat it
with the same care.

## Tests

~~~bash
python3 -m unittest discover -s tests -v
~~~

The tests use temporary fixtures and standard-library `unittest`, and cover
repository discovery, full and source-only scope, database snapshots, checksum
and mode, the CLI guards, GPG encryption and decryption round-trip, unknown-recipient
refusal, failure-before-publish, and archive retention.

## Ownership

The portfolio repository is the canonical home for this cross-repository
tooling. Update this page, the root `README.md`, the docs index and the tests
when the tool's behaviour changes. Keep component-specific documentation in its
owning repository; components may keep a short pointer, not a copy.
