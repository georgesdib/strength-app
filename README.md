# Strength App portfolio

This workspace is the portfolio repository for the Strength App project. It contains
portfolio-wide agent plus two Git submodules; it does not contain
application code of its own, but it does host project-wide tooling such as the combined
documentation PDF builder and the whole-repository backup tool.

| Path | Repository | Role |
|---|---|---|
| `strength-training-app/` | [georgesdib/strength-training-app](https://github.com/georgesdib/strength-training-app) | Python strength-coach server, CLI, local web UI, SQLite data and training rules |
| `StrengthApp/` | [georgesdib/StrengthApp](https://github.com/georgesdib/StrengthApp) | SwiftUI iPhone client and its client-side documentation |

## Documentation map

| Repository | Owns |
|---|---|
| This repository | Portfolio overview, agent routing, machine prompts, documentation-placement policy |
| `strength-training-app/` | Training methodology, readiness, prescriptions, data model, server API, server web UI, migrations and server design contracts (including the iOS API contracts) |
| `StrengthApp/` | iOS client plan, client architecture/UI notes, iPhone user guide, device acceptance and iOS agent guidance |

The authoritative server docs index is
[`strength-training-app/docs/README.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/README.md).
The authoritative iOS docs index is
[`StrengthApp/docs/README.md`](https://github.com/georgesdib/StrengthApp/blob/development/docs/README.md).

Start with [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md) when adding or moving documentation.
Documents live on six shelves — user guides, technical, operations, plans and follow-ups, historical
work and agent instructions — and the rule is simple: one canonical copy, in the repository that owns
the subject. [docs/README.md](docs/README.md) is the shelf map.

## Combined documentation PDF

[`scripts/docs_pdf.py`](scripts/docs_pdf.py) builds one PDF from the portfolio,
server (including the Rust resolver) and iOS documentation, grouped and labelled by repository. See
[docs/DOCUMENTATION-PDF.md](docs/operations/DOCUMENTATION-PDF.md) for installation, usage
and privacy notes.

[`strength-training-app/tools/rustdocs_pdf.py`](https://github.com/georgesdib/strength-training-app/blob/development/tools/rustdocs_pdf.py)
renders the Rust API reference from rustdoc HTML as a standalone PDF.

[`scripts/build-all-docs.sh`](scripts/build-all-docs.sh) builds the generated API reference
(Python, Rust and Swift) and the PDF in one command. Each repository owns its generator: the
server's `tools/build_api_docs.py` and `tools/build_rust_docs.py`, and the client's
`scripts/build-docs.sh`; the portfolio script orchestrates them and assembles the site. Pass
`--python-only` on a machine without Xcode to skip the Swift DocC step (the Python and Rust API
references still build).

## Whole-repository backup

[`scripts/backup_app.py`](scripts/backup_app.py) archives the portfolio and both application
repositories with their Git history, consistent SQLite snapshots, local exports and
`private/` data. Secrets and build output are excluded in every mode. The scheduled backup
writes a GnuPG public-key encrypted archive (`.tar.gz.gpg`) and retains the newest four;
manual runs can encrypt with `--encrypt-recipient` and `--keep`. See
[docs/operations/BACKUP.md](docs/operations/BACKUP.md).

## Start here

- [AGENTS.md](AGENTS.md) — workspace-level instructions for coding agents.
- [docs/agent/README.md](docs/agent/README.md) — routing, execution prompts.
- [docs/agent/TASK-ROUTING.md](docs/agent/TASK-ROUTING.md) — classify a task before choosing a prompt.
- [docs/README.md](docs/README.md) — index of the portfolio-level documentation.
- `AGENTS.machine.md` — optional local, git-ignored machine instructions (not committed).

## Clone and update

```bash
git clone --recurse-submodules git@github.com:georgesdib/strength-app.git strength-app
cd strength-app

# For an existing clone:
git submodule update --init --recursive
```

Do not commit or push portfolio submodule pointer changes as part of ordinary feature or
documentation work. Commit application changes in the repository that owns them; update the
portfolio pointers only when the owner explicitly asks for a portfolio consolidation.
