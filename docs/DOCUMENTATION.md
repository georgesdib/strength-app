# Documentation architecture and ownership

The portfolio repository (`georgesdib/strength-app`) is the canonical source of truth for documentation whose requirements, plans, decisions or contracts span repositories. The backend (`georgesdib/strength-training-app`) and iOS/watchOS client (`georgesdib/StrengthApp`) remain the canonical homes for implementation-coupled documentation and operational details belonging only to that component.

## Documentation taxonomy

Every document belongs to exactly one of six shelves. The shelf is the reader's question; it is not the subject area and not the status. The same taxonomy applies in all three repositories so a reader who knows where to look in one can find the equivalent in another.

| Shelf | Reader's question | Portfolio | Backend | iOS/watchOS |
|---|---|---|---|---|
| 1. User guides | How do I use the app and its UI? | — (guards 3 and 4 below) | `USER-GUIDE.md`, `docs/AMENDING-THE-PROGRAMME.md`, `docs/VOLUME-BUDGET.md`, `docs/SESSION-TEMPLATES.md`, `docs/INJURY-CONFIG.md` | `USER-GUIDE.md`, `docs/technical/` for feature walkthroughs |
| 2. Technical | How does it work? | `contracts/`, `decisions/` | `docs/technical/` | `docs/technical/` |
| 3. Operations | How do I install, deploy, back up, release, monitor or troubleshoot it? | `operations/` | `docs/operations/` | `docs/operations/` |
| 4. Plans and follow-ups | What are we building next, what is open, what is gated? | `plans/` | `ROADMAP.md`, `docs/plans/` | `docs/plans/`, `ROADMAP`-equivalent status in the client plan |
| 5. Historical work | What was built, tried, completed or abandoned, and with what evidence? | `history/` | `docs/archive/` (including the archived roadmap history) | `docs/acceptance/` |
| 6. Agent instructions | How should an agent classify, prepare, run and report work here? | `AGENTS.md`, `docs/agent/` | `AGENTS.md`, `docs/agent/` | `AGENTS.md`, `docs/agent/` |

Classification rules:

1. **Shelf before subject.** Methodology, readiness, API detail and data model are all *Technical* when the page explains how something works, and *User guides* when it walks the owner through doing it. Do not open a new subject directory at the top level; put the document in its shelf and let the shelf index group it.
2. **Status is not a shelf.** Active, completed, superseded, historical and unknown are properties of a document inside its shelf. A plan stays in `plans/` while it is the canonical forward statement; once it closes and stops being the source of truth it moves to `history/` (or the component's `archive/`), keeping its status, phase numbers, acceptance evidence and inbound pointers. "Historical" is therefore never a competing copy of a still-canonical document.
3. **One shelf per document, one canonical copy per repository.** Compatibility pointers are the only duplicates; they must be short, must say they are not authoritative, and must name the canonical path.
4. **Ownership is orthogonal to shelf.** The repository rules below decide *where* a document lives; the taxonomy decides *which shelf* inside it.
5. **Navigation beats filesystem symmetry.** A shelf may be a directory, an index, or (in the backend) the categorised docs manifest; the shelf index is the contract, not the folder name. Do not churn a stable path whose inbound links cross repositories just to make a folder tree uniform.
6. **The shelf is enforced.** Each repository fails its own check when a document is added outside a shelf directory:
   - portfolio: [`tests/test_docs_taxonomy.py`](../tests/test_docs_taxonomy.py), run with `python3 -m unittest discover -s tests -v`;
   - backend: `tests/test_docs_manifest.py` (`test_documents_live_in_their_shelf_directory`), run by `./check.sh`;
   - client: [`scripts/check-docs-taxonomy.sh`](https://github.com/georgesdib/StrengthApp/blob/development/scripts/check-docs-taxonomy.sh), called by `scripts/ci.sh`.

   A file at a `docs/` root is allowed only when it is the index, the policy page or a declared compatibility pointer; the check names the shelf directories it accepts when it fails.

## Repository responsibilities

| Content | Canonical owner | Examples |
|---|---|---|
| Overall cross-repository plans, phase roadmaps, shared feature specifications, project architecture, decisions affecting multiple components, server/client contracts, integration requirements, shared acceptance rules, shared operational/data-management policies, agent task routing | Portfolio | `docs/plans/`, `docs/contracts/`, `docs/decisions/`, `docs/operations/`, `docs/history/`, `docs/agent/`, this policy |
| Python implementation architecture, backend API reference, schemas and migration details, config formats, backend-only tests, server operations and code-coupled user guides | Backend | `AGENTS.md`, `ROADMAP.md` for live backend implementation status, `docs/API.md`, `docs/DATA-MODEL.md`, `docs/design/` implementation materials, manifest/viewer docs |
| Swift architecture, Xcode/build/test procedures, UI implementation, live-test setup, Apple platform details and physical-device acceptance evidence | iOS/watchOS | `AGENTS.md`, `README.md`, `docs/AGENT-*.md`, `USER-GUIDE.md`, `DEVICE-ACCEPTANCE.md`, watch-specific implementation docs |

## Canonical shared sources

- [`docs/README.md`](README.md) is the navigation index.
- [`docs/plans/README.md`](plans/README.md) is the portfolio-level plan and roadmap locator. It links the backend implementation roadmap without duplicating it because that file is consumed by backend tests and the docs viewer.
- [`docs/plans/IOS-CLIENT-PLAN.md`](plans/IOS-CLIENT-PLAN.md) is the canonical cross-repository iOS phase plan.
- [`docs/plans/AFC.md`](plans/AFC.md) is the canonical cross-repository Athlete Feedback & Coaching plan; the backend `docs/AFC.md` is a compatibility pointer.
- [`docs/plans/CARDIO-STAGE.md`](plans/CARDIO-STAGE.md) is the canonical cross-repository cardio stage plan: HealthKit ingestion, canonical backend cardio data, overlap-based strength reconciliation and cardiovascular monitoring. It delivered the backend `docs/archive/ROADMAP-DONE.md` §4.13a A0/A1 evidence; A2/A3 were retired (`docs/archive/ROADMAP-RETIRED.md` §4.13a). Backend implementation status remains in the backend roadmap.
- [`docs/plans/TRAINING-INTELLIGENCE.md`](plans/TRAINING-INTELLIGENCE.md) is the canonical cross-repository Training Intelligence plan (capability layer, MCP server, iOS adapters, phases INT-1 to INT-13). It supersedes the forward-planning content of the earlier LLM and Apple Intelligence plans, names what remains in force, and must be amended rather than duplicated by any new intelligence proposal. Its [audit](plans/TRAINING-INTELLIGENCE-AUDIT.md) is a dated record, and [`docs/decisions/TRAINING-INTELLIGENCE-ADR.md`](decisions/TRAINING-INTELLIGENCE-ADR.md) holds its cross-repository decisions.
- [`docs/contracts/README.md`](contracts/README.md) indexes the canonical server/client phase contracts, including the [Training Intelligence MCP/envelope contract](contracts/TRAINING-INTELLIGENCE-CONTRACT.md).
- `docs/agent/` is the source for shared task routing, prompts. Machine-only private instructions remain untracked and local.

## Documentation tooling

Cross-repository documentation rendering lives in the portfolio repository. [`scripts/docs_pdf.py`](../scripts/docs_pdf.py) builds one PDF from the portfolio, backend (Python and Rust) and iOS documentation, grouping and labelling each repository. The Rust-specific utility lives with the Rust code at [`strength-training-app/tools/rustdocs_pdf.py`](https://github.com/georgesdib/strength-training-app/blob/development/tools/rustdocs_pdf.py); it renders the rustdoc pages as a standalone PDF and owns the collector the combined builder uses, so the two stay in sync. Installation, usage and privacy rules are in [`DOCUMENTATION-PDF.md`](operations/DOCUMENTATION-PDF.md). Component repositories must not keep a duplicate copy of the portfolio tools.

The generated API reference follows the same rule: [`scripts/build-docs.sh`](../scripts/build-docs.sh)
orchestrates the repositories' own generators and serves their Sphinx, rustdoc and DocC references
behind one landing page; the recipe, prerequisites and known pitfalls are in
[`API-DOCS.md`](operations/API-DOCS.md).

Cross-repository backup tooling is portfolio-owned for the same reason: [`scripts/backup_app.py`](../scripts/backup_app.py) archives the portfolio, backend and iOS repositories together; scope, exclusions and restore steps are in [`BACKUP.md`](operations/BACKUP.md). Components keep a pointer, not a copy.

A component roadmap may remain local only when it is specifically the component's implementation-status authority and is coupled to that component's code, tests or tools. The backend `ROADMAP.md` is such an exception; it is not a second cross-repository roadmap. Portfolio documents must link to it rather than restating its active phase status.

## Documentation change rules

1. Every shared project plan, shared specification and cross-repository contract has one canonical file in the portfolio repository. Component repositories may retain short compatibility pointers, never a second full copy.
2. Backend-specific implementation documentation, Python architecture, API implementation detail, schema/migration detail, backend-only testing and operational procedures stay in the backend repository.
3. iOS/watchOS implementation documentation, Swift architecture, Xcode instructions, Apple testing and device acceptance remain in the client repository.
4. Do not copy shared documents between repositories or create parallel roadmaps/plans. Link to the canonical document; use a pointer only where a stable old path is needed by a manifest, viewer, script, test or historical external link.
5. If implementation invalidates a shared plan, contract, acceptance criterion or cross-repository requirement, update the canonical portfolio document. Update component-specific docs when only local implementation changes.
6. Cross-repository tasks review relevant portfolio plans/contracts before implementation and update all affected repositories' references. Shared-doc changes are committed in the portfolio repository on `development`; implementation changes are committed in their owning component repository on `development`.
7. Keep active, completed, superseded, historical and unknown status explicit. Preserve phase numbers, dependencies, acceptance criteria, caveats and completion evidence. Never infer completion from source code or branch existence alone.
8. A superseded document must name and link its replacement. A compatibility pointer must say it is not authoritative and must not repeat substantive content.
9. Update links in Markdown, READMEs, agent prompts, manifests, tests, source comments, scripts and workflows when a path changes. Do not change application behavior or CI behavior merely to accommodate documentation.
10. If a document is obsolete, historical or has uncertain ownership, leave it at its existing repository/path and preserve or clarify its status; do not move or delete it just to fit a new taxonomy. If a page mixes clearly current shared requirements with component-specific implementation or historical material, move only the clearly maintained shared portion and preserve the component-specific/history content at its existing location, with links as needed.
11. Keep submodule boundaries and Git safety: inspect status, fetch before pushing, commit directly on `development` (no feature or task branches), never force-push, and do not update portfolio submodule pointers unless the task explicitly requires it.
12. Never publish private machine notes, credentials, health data, training exports, databases, generated artifacts or ignored local files.
13. Never commit a shared plan or contract rewrite without checking what it dropped: run
    `scripts/check-doc-headings.sh` and account for every heading that disappears. Wholesale section
    rewrites are the known way content added on a parallel branch is lost (2026-11-12: R10, R11, the
    iPhone follow-up batch and contract §11.7 disappeared this way and were restored on 2026-11-14).

## Link and status conventions

- Relative Markdown links are for files inside the same repository only.
- Cross-repository documentation links must use absolute GitHub URLs to the canonical path and the intended stable integration branch. The PR sequence must merge the portfolio canonical docs before component pointers that refer to them.
- In the current backend docs viewer, local pointer paths and manifest entries remain where needed for compatibility. They resolve to a concise link to the portfolio canonical source.
- The plan/index page is not a second roadmap: it locates authoritative status sources and must not restate their changing status tables.
