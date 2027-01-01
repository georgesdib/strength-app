# Strength App portfolio documentation

The portfolio repository is the canonical home for shared project documentation across the backend and iOS/watchOS repositories. Start here, then open the authoritative shared plan or contract; implementation-specific instructions remain in their component repository.

## The six shelves

Every document belongs to exactly one shelf. The shelf answers the question the reader arrives with; the document's **status** (active, complete, superseded, abandoned, unknown) is separate and is never a shelf of its own.

| Shelf | Question it answers | Where it lives |
|---|---|---|
| **User guides** | How do I use the app and its UI? | Component repositories: [backend `USER-GUIDE.md`](https://github.com/georgesdib/strength-training-app/blob/development/USER-GUIDE.md), [iPhone `USER-GUIDE.md`](https://github.com/georgesdib/StrengthApp/blob/development/USER-GUIDE.md) |
| **Technical** | How does it work? | `contracts/` (shared specifications and contracts) and `decisions/` (cross-repository decisions) here; `docs/technical/` in each component |
| **Operations** | How do I install, deploy, back up, release, monitor or troubleshoot it? | `operations/` here; `docs/operations/` in each component |
| **Plans and follow-ups** | What are we building next, and what is still open? | `plans/` |
| **Historical work** | What was built, tried, completed or abandoned? | `history/` here; `docs/archive/` and `docs/acceptance/` in the components |
| **Agent instructions** | How should an agent classify, prepare and run work here? | `agent/` and [`AGENTS.md`](../AGENTS.md) |

Placement rules:

1. Pick the shelf by the reader's question, not by the subject area. Methodology, readiness and API detail are all **Technical** if they explain how something works, and **User guides** if they walk the owner through doing it.
2. Status is not a shelf. A plan stays in `plans/` while it is the canonical forward statement; when it closes and stops being the source of truth, it moves to `history/` with its status and completion evidence intact and a pointer from wherever it was linked.
3. A document lives in one place. Compatibility pointers are the only permitted duplicates, they must stay short, and they must say they are not authoritative.
4. Repository ownership is orthogonal to the shelf. Cross-repository content belongs here; Python implementation content belongs in `strength-training-app`; Swift/Xcode content belongs in `StrengthApp`. See [documentation architecture and ownership](DOCUMENTATION.md).

Placement is enforced: [`tests/test_docs_taxonomy.py`](../tests/test_docs_taxonomy.py) fails when a document is added outside a shelf directory, and each component repository runs its own equivalent check. The portfolio CI workflow runs that test and the Markdown link check on pushes and pull requests to `main` and `development`.

## User guides

The portfolio keeps no end-user guide of its own. Guides live next to the surface they describe:

- [Backend user guide](https://github.com/georgesdib/strength-training-app/blob/development/USER-GUIDE.md) — install, run, read the output, and the web UI walkthrough.
- [iPhone user guide](https://github.com/georgesdib/StrengthApp/blob/development/USER-GUIDE.md) — pairing, workouts, HealthKit and troubleshooting.
- Backend in-app guides: [owner behaviour FAQ](https://github.com/georgesdib/strength-training-app/blob/development/docs/guides/FAQ.md), [amending the programme](https://github.com/georgesdib/strength-training-app/blob/development/docs/guides/AMENDING-THE-PROGRAMME.md), [volume budget guide](https://github.com/georgesdib/strength-training-app/blob/development/docs/guides/VOLUME-BUDGET.md), [session templates field guide](https://github.com/georgesdib/strength-training-app/blob/development/docs/guides/SESSION-TEMPLATES.md), [injury configuration](https://github.com/georgesdib/strength-training-app/blob/development/docs/guides/INJURY-CONFIG.md).

## Technical

### Contracts and specifications

- [Server/client contract index](contracts/README.md) — canonical iOS phase/R7/R8/watchOS contracts and the Training Intelligence MCP/envelope contract. Backend implementation is in `strength-training-app`; client implementation and Apple acceptance are in `StrengthApp`.
- [Training Intelligence contract](contracts/TRAINING-INTELLIGENCE-CONTRACT.md) — response envelope, evidence rules, MCP tool/resource catalogue, error semantics, limits and the iOS native adapter contract.
- [Phone training record and export contract](contracts/PHONE-TRAINING-RECORD-CONTRACT.md) — deferred rules for the phone-owned training record, one-way export, one-time seed and config bundle (on-device engine deferred 2026-12-18; not in force).

### Architecture decisions

- [Training Intelligence architecture decision records](decisions/TRAINING-INTELLIGENCE-ADR.md) — cross-repository decisions ADR-INT-001 to ADR-INT-018 with alternatives and unresolved questions.

### Component technical documentation

- [Backend documentation index](https://github.com/georgesdib/strength-training-app/blob/development/docs/README.md) — Python architecture, methodology, readiness, features, API and data model, grouped into the same shelves. Its `ROADMAP.md` remains the backend implementation status authority.
- [iOS/watchOS documentation index](https://github.com/georgesdib/StrengthApp/blob/development/docs/README.md) — client architecture, build/test, UI and Apple acceptance documentation.

## Operations

- [Whole-repository backup](operations/BACKUP.md) — one archive of the portfolio, backend and iOS repositories, with consistent database snapshots and secret exclusion.
- [Combined documentation PDF](operations/DOCUMENTATION-PDF.md) — build one repository-labelled PDF from the portfolio, backend and iOS documentation.
- [Generated API reference](operations/API-DOCS.md) — one browsable site built from the Python docstrings (Sphinx), Rust rustdoc comments (`cargo doc`) and Swift DocC catalogs (DocC), assembled by [`scripts/build-docs.sh`](../scripts/build-docs.sh).
- Cross-repository tooling: [`scripts/backup_app.py`](../scripts/backup_app.py), [`scripts/docs_pdf.py`](../scripts/docs_pdf.py), [`scripts/build-docs.sh`](../scripts/build-docs.sh), [`scripts/build-all-docs.sh`](../scripts/build-all-docs.sh), [`scripts/check-doc-headings.sh`](../scripts/check-doc-headings.sh), [`scripts/check_markdown_links.py`](../scripts/check_markdown_links.py). The Rust-specific PDF utility lives with its code at [`strength-training-app/tools/rustdocs_pdf.py`](https://github.com/georgesdib/strength-training-app/blob/development/tools/rustdocs_pdf.py).
- Component runbooks: backend [production deployment](https://github.com/georgesdib/strength-training-app/blob/development/docs/operations/PRODUCTION-DEPLOYMENT.md), [MCP deployment](https://github.com/georgesdib/strength-training-app/blob/development/docs/operations/INTELLIGENCE-DEPLOYMENT.md), [releasing and CI](https://github.com/georgesdib/strength-training-app/blob/development/docs/operations/RELEASING.md); iPhone [signing](https://github.com/georgesdib/StrengthApp/blob/development/docs/operations/SIGNING.md).

## Plans and follow-ups

- [Plans and roadmap navigation](plans/README.md) — authoritative entry point; identifies the active shared plan and links to the backend implementation-status roadmap without duplicating it.
- [Paid Apple Developer Program unlocks](plans/PAID-DEVELOPER-ACCOUNT.md) — **deferred 2026-12-24.** What a paid membership would unlock for the project, and the deferred remote-push invalidation use case (APNs signal, not a data channel). PCC is not part of it; it needs the managed entitlement and Apple's eligibility approval.
- [Canonical iOS client phase plan](plans/IOS-CLIENT-PLAN.md) — phases, architecture, dependencies, acceptance, rollback gates and retained completion history.
- [Athlete Feedback & Coaching (AFC) plan](plans/AFC.md) — canonical cross-repository plan for post-workout evaluation and feedback: evidence contract, AFC-2 (completed), AFC-2i native report, AFC-3 observations, AFC-4 nudges and the separate AFC-5 (5a draft pending rolling-gate trigger; 5b/5c gated).
- [Resolver prescription structure and programme context](plans/RESOLVER-PRESCRIPTION-STRUCTURE.md) — incremental plan for ordered planned set groups, a single top-set intent, a frozen plan with execution substitutions instead of plan editing, Today programme context, hierarchical evaluation, order-based actual-sequence analysis without set roles, candidate ordering, and a later phone-gateway/offline watch phase. Status: complete 2026-11-21; WP0–WP9 implemented; WP6 corrective closeout and reviewed stimulus extension accepted 2026-11-21; production ODROID deployed from `development` on 2026-11-21, then backend, iOS and portfolio histories merged into `main` through PRs #27, #8 and #2. No release tag was created by those merges.
- [Resolver decision ownership and on-device adapter contract](plans/RESOLVER-DECISION-OWNERSHIP.md) — **active, updated 2027-01-01: PRs 0–5 and the VBT-target and exact load-catalogue extensions merged; the server adapter tracker strength-training-app#126 is closed, with follow-ups in #156 and #157 (#155 is done), and on-device work is tracked in StrengthApp#71; no on-device adapter exists.** Cross-repository boundary for the Rust resolver after #96: owner decisions, classification of adapter derivations, a future host-adapter contract with data access only and no Swift policy, and the stacked server PR plan.
- [Unified offline workout execution](plans/UNIFIED-OFFLINE-EXECUTION.md) — **§1–§22 closed:** §1–§21 closed 2026-11-23; §22 closed by owner decision 2026-12-18 with its §16 physical-device pass waived. Canonical statement for device-independent offline execution, superseding the phone-gateway slice of the resolver plan. Records the owner decisions, contract amendments now applied, the load-catalogue design with its parity gate, five delivery slices, the device acceptance matrix, and the server-deployed release handoff. Physical-device user testing was done and owner-confirmed 2026-11-25. §22 (2026-12-14; P6, P0–P4 and P3b implemented or verified, P5 close-out done, P0c and its delta phase implemented; closed by owner decision 2026-12-18 with the device pass waived) records the remaining gaps, the replay-path findings that constrain the fix, and work packages P0–P6.
- [Offline capture without a live session](plans/OFFLINE-CAPTURE-WITHOUT-SESSION.md) — **folded into the credential-wipe fix 2026-12-19.** Owner decisions D1–D5 are implemented under the credential-wipe plan; retained as the scoped decision record.
- [Preserving offline work across credential wipe](plans/CREDENTIAL-WIPE-OFFLINE-WORK.md) — **approved and implemented 2026-12-19 (verification below); physical-device pass owner-confirmed 2026-12-19.** Preserve the offline store and journal across 401/403 and forget/re-pair, 403 as a permission failure, held versus server-committed watch finishes, capture without a live session, and preserved replay from a superseded pairing on the same server.
- [Phone-owned training record](plans/PHONE-TRAINING-RECORD.md) — deferred cross-repository data track: phone as sole writer and system of record, one-way export for server analytics, no sync, one-time seed, server-authored config bundle, and no server-created training data returning to the phone. The on-device engine is deferred in the backend Rust resolver port plan.
- [Training Intelligence plan](plans/TRAINING-INTELLIGENCE.md) — canonical cross-repository plan for the read-only intelligence capability layer, the standalone MCP server, the iOS Foundation Models adapters and phases INT-1 to INT-14; INT-11 (local Explain) is implemented and closed, with its two retrieval boundaries recorded as design consequences, and its device-acceptance and release-tag items owner-closed on 2026-11-17; INT-12 (web search/RAG) was withdrawn on 2026-11-24; INT-13 (Today summary card) is implemented and owner-closed on 2026-11-17; INT-4c (PCC model choice) was withdrawn on 2026-11-24. It **supersedes the forward-planning content** of the backend LLM integration plan and the Apple Intelligence/PCC items in the iOS client plan; the retained constraints are listed in its §16. Its [implementation audit](plans/TRAINING-INTELLIGENCE-AUDIT.md) records the verified starting state.

## Historical work

- [Documentation consolidation record](history/CONSOLIDATION-RECORD.md) — the 2026-11 record of moving the shared iOS contracts and the client plan into the portfolio.
- [Watch motion metrics plan](history/WATCH-MOTION-METRICS.md) — **closed and abandoned 2026-11-22 — failed project.** Retained as the historical record: wrist capture works, rep segmentation and wrist velocity did not, and nothing was deployed, merged or promoted. No open questions and no pending work packages; the branches are kept unmerged as `watch-motion-capture-defunct`.
- Component history lives with the component: backend [`docs/archive/`](https://github.com/georgesdib/strength-training-app/blob/development/docs/archive/README.md) (including the archived roadmap history); iPhone [`docs/acceptance/`](https://github.com/georgesdib/StrengthApp/blob/development/DEVICE-ACCEPTANCE.md) and [`docs/acceptance/watch/`](https://github.com/georgesdib/StrengthApp/blob/development/WATCH-ACCEPTANCE.md).

## Agent instructions

- [Portfolio `AGENTS.md`](../AGENTS.md) — entry point for project-wide and cross-repository work.
- [Documentation architecture and ownership](DOCUMENTATION.md) — canonical ownership, change rules, and link conventions.
- [Agent documentation index](agent/README.md) — task routing, execution prompts and machine-specific workflows.
- [Task routing](agent/TASK-ROUTING.md) — classify server-only, iOS-only, cross-repository and documentation-only tasks.

## Status labels and history

Shared plans identify active, completed, superseded, historical and unknown material. Completed phases remain linked as historical evidence. Component implementation status must be read from its authoritative component roadmap/acceptance record; this index deliberately does not reproduce changing status tables.
