# TRAINING INTELLIGENCE — ARCHITECTURE AND IMPLEMENTATION PLAN

**Canonical location:** this file, in the portfolio repository.
**Status:** delivered 2026-11-15, extended 2026-11-16 and 2026-12-05. INT-1 to INT-8 are delivered
(INT-8 closed with no scope); INT-4c was withdrawn on 2026-11-24 because PCC will not be integrated;
**INT-9 (the Siri AI adoption pass) was implemented and device-accepted on 2026-12-05, including the
watchOS 27.3 uplift**; **INT-14 (labelled model estimates) is Phase 0, `ADR-INT-025` accepted
2026-11-29, both halves implemented 2026-11-30 — WP-A server/web, WP-B iOS**. **INT-10 (the local daily reminder nudge) and INT-13 (the Today summary card) were added on 2026-11-16 and are implemented on the iOS client**.
**INT-11 (Explain the System, local knowledge retrieval) was implemented and closed on 2026-11-16;
its two retrieval boundaries — archive context can appear in programme-block answers, and the corpus
holds no outcome evidence for reactive trigger counts — are recorded design consequences (2026-12-01).
INT-12 (web search and RAG) was withdrawn on 2026-11-24 at the owner's
request; the constrained proposer is withdrawn 2026-11-17.** This plan document itself changes no
runtime, API, schema, dependency, prompt or training rule.

Amended 2026-11-15: §7.2 gained the iOS 27.0 framework facts and the measured context size, §7.5
refreshed the Siri AI preview status, and §7.6 added the readiness design and recorded that MCP is not
a Siri transport. Decisions 11, 14 and 15 were accepted that day. INT-7 delivered the read-only
intents plus the shared `StrengthIntents` module and is closed, owner-confirmed. INT-7b delivered the
workout lifecycle surfaces in four closed slices — Shortcuts automation, HomeKit scenes, Action button
and watch Siri, and the Shortcuts start/finish pair (decisions 15 and 16) — with the watch linked into
the shared intents module in 7b-3.

Amended 2026-11-16: §1.2 narrowed the notification exclusion, §11 gained INT-10 (decision 17, `ADR-INT-019`), INT-11 (decision 18, `ADR-INT-020`) and INT-12 (decision 19, withdrawn 2026-11-24), and §12 records the phases. INT-10 is a local client-side surface — it adds no server write, endpoint, MCP tool or prompt contract (amended 2026-11-29: one read-only `coaching` field on `today`), so the backend and the dependency graph are otherwise unchanged. INT-11 is implemented and closed: a local docs/code explainer, not web access or RAG.
INT-12 consolidated the former web-search and RAG candidates and was withdrawn on 2026-11-24. INT-13
(decision 20, `ADR-INT-022`) adds the two-part summary at the top of Today from the configured chat
model, extending INT-4d's chat-only boundary to that one surface; it is client-only like INT-10.

Amended 2026-11-18: INT-10 is closed and shipped in StrengthApp v2.0 on 2026-11-18. A watch-only session the phone never observes cannot suppress that day's nudge; that is a recorded design choice, not a defect (no remote push), reaffirmed 2026-12-01.

Amended 2026-11-24: the owner withdrew INT-12 (web search and RAG). No web search, page fetch or
retrieval-augmented generation is planned; decision 19 and `ADR-INT-021` are retained as records
only, and the provider, privacy, SSRF and evaluation questions listed there are closed.

Amended 2026-11-29: INT-10 and INT-13 use one server-authored `coaching` cue on
`GET /api/ios/v1/today` (decision 21, `ADR-INT-023`). This supersedes the "no server call" clause
in the 2026-11-16 amendment; the precompute/schedule, silence, model choice and consent rules are
unchanged. No write, migration, external model or per-cue log is added.

Amended 2026-11-29: INT-9's implementation plan was drafted in §INT-9 and
[`StrengthApp/docs/SIRI-AI-27.3-PLAN.md`](https://github.com/georgesdib/StrengthApp/blob/development/docs/plans/SIRI-AI-27.3-PLAN.md),
with `ADR-INT-024` proposed (accepted 2026-12-04; adopted 2026-12-05). Preview symbols,
SDK/deployment-target changes and adoption were gated on iOS 27.3 and the ADR gate.

Amended 2026-12-01: SDK-independent preparation may proceed branch-only on `siri-intelligence`,
including static Skills content and validation, fixtures and tests that use no 27.3 symbols. This is
not adoption evidence. **Amended 2026-12-02:** that prework may merge to `development` once its own CI
is green (owner decision). Preview API integration, deployment-target or CI SDK changes, device
acceptance and adoption remain gated on Xcode 27.3, iOS 27.3 and the adoption gate.

Amended 2026-11-29 (second): **INT-14 (labelled model estimates) is Phase 0** and can start now.
`ADR-INT-025` (accepted 2026-11-29) allows the model to compute numbers only inside a structured, labelled
`estimates[]` channel that no rule reads; INT-9 consumes that contract.

Amended 2026-11-30: the owner chose the dedicated Siri estimate intent (**INT-9c**, `ADR-INT-026`):
fresh generation, no reuse or cache, authoritative-only fallback, and OS Siri consent as sufficient.
INT-14 now records the chat JSON envelope, the fixed `field` allowlist, the Today estimate block and
the no-cross-surface-reuse rule. The 9c v1 fields were settled later on 2026-11-30: `e1rm_kg`,
`readiness.score` and `load_kg`; every other estimate request opens the app.

Amended 2026-11-30 (WP-A decisions): ungrounded prose numbers warn rather than reject; the server
adds the resolved authoritative value for allowlisted fields; one web toggle covers narration and
chat; WP-A is backend + web only, with Today and on-device work in WP-B.

**Supersedes:** the forward-planning content of the earlier LLM and Apple Intelligence plans —
`strength-training-app/docs/LLM-INTEGRATION-PLAN.md` (except the items retained in §16.3) and the
Apple Intelligence/PCC items in `docs/plans/IOS-CLIENT-PLAN.md` §5. This plan is the single forward
plan for training intelligence. See §16.
**Owner:** the athlete. Decisions 1–18 are accepted; decision 19 (INT-12) was withdrawn on 2026-11-24.
The plan is delivered and further work needs a new decision (INT-14's estimate ADR `ADR-INT-025`,
accepted 2026-11-29, and INT-9's adoption ADR `ADR-INT-024`, accepted 2026-12-04, or a new
proposal under §16.5).
**Roadmap:** phases INT-1 to INT-13, section 12. Backend implementation status stays in
[`ROADMAP.md`](https://github.com/georgesdib/strength-training-app/blob/development/ROADMAP.md);
this plan does not restate it.
**Companions:** [implementation audit](TRAINING-INTELLIGENCE-AUDIT.md),
[MCP and capability contract](../contracts/TRAINING-INTELLIGENCE-CONTRACT.md),
[architecture decision records](../decisions/TRAINING-INTELLIGENCE-ADR.md).

## 1. Purpose and boundary

Training Intelligence is a **read-only interpretation layer over the training data the server
already computes**. It has one job: turn authoritative numbers into an evidence-linked overview,
progression, review or explanation that a person or a model can read, without ever becoming a second
source of training truth.

It exists in three forms that share one core:

1. a **capability layer** in Python that composes the existing services into versioned,
   evidence-linked fact packages;
2. a **standalone MCP server** that exposes those packages as tools and resources to any MCP host;
3. a set of **native adapters** so the iPhone can use the same packages with Apple Foundation Models
   or no model at all.

The core never calls a model, the MCP server never calculates, the app never calculates, and no part
of the system can change a prescription, a readiness score, a load or a training plan. INT-14's
labelled estimates do not bend this: they are model output shown beside the authoritative value, read
by no rule and never applied.

### 1.1 In scope

- Deterministic composition of existing metrics into a versioned response envelope.
- A separately deployable, read-only, authenticated MCP server with typed tools and resources.
- A compact baseline context and on-demand retrieval instead of whole-database payloads.
- Native iOS adapters, including Apple Foundation Models tool calling.
- Weekly Training Review as the first user-facing feature.
- Provider-agnostic model orchestration for the server and for the app.
- Evaluation, regression and cross-repository contract tests.

### 1.2 Out of scope (permanent for this workstream unless a new decision replaces it)

- Write-capable intelligence tools of any kind: no prescription, workout, readiness, symptom,
  measurement, settings or state mutation.
- Any model computing a load, e1RM, volume, readiness score, gate, adherence ratio or training
  decision.
- Re-opening or changing prescription, readiness, fatigue, volume or selection algorithms.
- A generic SQL, table, document or "query the database" tool.
- Multi-tenancy, user accounts, OAuth provider hosting, or public exposure of the server.
  *Amended 2027-01-02 by owner decision:* an external authenticated gateway, outside these
  repositories, publishes the read-only MCP capabilities to the owner's Claude account. The
  server still hosts no OAuth and is not itself exposed.
- Cardio tracking and watch-app intelligence.
- Live-Activity intelligence. (Daily reminder notifications are **in scope** as INT-10: local,
  precomputed and read-only from one server coaching cue, with no write, no external model and no
  remote push. The exclusion applies only to the Lock Screen / Dynamic Island surface.)
- Depending on beta-only Apple APIs, including the iOS 27.3 Siri AI Developer Preview.
- Storing model output as a training artifact or as a prescription.

Lifecycle entry points (INT-7b) are therefore in scope: an intent may start or finish a session and run
a user-configured HomeKit scene, but it calls the existing operations and does not redefine them
(`ADR-INT-018`).

## 2. Architectural invariants

These are testable requirements, not aspirations. Each has a named test in section 11.

1. **One owner per metric.** A capability that returns a metric calls the module that owns it. No
   capability re-implements a threshold, window, gate or formula.
2. **One evidence schema.** `features/evidence.py` (`EVIDENCE_VERSION "2.0.0"`) is the only
   evidence envelope. The intelligence layer wraps it; it does not define a rival shape.
3. **Facts, not inference.** Every returned value is either `observed` (read from stored rows) or
   `derived` (computed by a named owner with a version). Interpretation is labelled and never
   presented as a fact.
4. **Unknown is not zero.** Missing, partial, voided or low-`n` data produces `status: "no_data"` or
   `status: "insufficient"` with explicit `missing` and `limitations` entries.
5. **No confidence score.** Gate, `n`, comparability, coverage and quality flags are the whole
   uncertainty vocabulary. Nothing invents a percentage.
6. **Read-only.** The tool registry contains no mutating verb, and a test asserts it.
7. **Transport-neutral core.** The capability layer imports no HTTP, MCP, model-provider or UI code.
8. **Model-neutral core.** The same fact package feeds MCP, REST and every model path.
9. **Data is data.** Retrieved training text is never instruction. No tool returns raw free-text
   notes by default, and the prompt treats every returned string as untrusted.
10. **Small by default.** The baseline context is a few hundred tokens; detail is fetched on demand.
11. **Deterministic byte-for-byte.** The same database state, arguments and builder version produce
    the same envelope and the same `context_hash`.
12. **No beta dependency.** Every shipped path works on a released OS and a released SDK.

## 3. Architecture

### 3.1 The seven layers

| # | Layer | Owns | Must never |
|---|---|---|---|
| 1 | **Authoritative training data** | SQLite schema, append-only writes, `queries`/`features`/`prescribe` metric owners | be duplicated outside layer 1 |
| 2 | **Deterministic analytical capabilities** | `intelligence/capabilities/*`: compose layer 1 into a versioned envelope | compute a metric, call a model, do I/O beyond a read transaction |
| 3 | **Context assembly and retrieval** | `intelligence/context.py`: baseline package, relevance rules, hashing, provenance | decide training policy or hide missingness |
| 4 | **MCP transport and tool exposure** | `intelligence/mcp/*`: auth, tool/resource registry, schema, serialisation, limits, audit | contain business logic, import the web server, write |
| 5 | **iOS-native intelligence adapters** | `StrengthCore/Intelligence` (models, REST client) and `StrengthApp/Intelligence` (FoundationModels tools) | calculate a metric, bypass the server |
| 6 | **Model providers and orchestration** | `intelligence/model/*` (server), iOS model adapters; prompt, validation, retry, cost | see the whole database, invent numbers, persist output as an artifact |
| 7 | **UI and conversational interfaces** | SwiftUI review/chat surfaces, web panel, CLI, Siri dialogs | be required for the deterministic path to work |

```
                 ┌──────────────────────────── layer 7 ────────────────────────────┐
                 │  iOS review / chat / Siri     web panel / CLI                    │
                 └───────────▲──────────────────────────────▲─────────────────────┘
                             │                              │
        ┌────────────────────┴─────┐          ┌─────────────┴──────────────┐
        │ layer 5  iOS adapters    │          │ layer 6  model orchestration│
        │ REST client + AFM tools  │          │ prompt · validate · trace   │
        └────────────▲─────────────┘          └─────────────▲──────────────┘
                     │ REST (envelope)                     │ in-process capability call
        ┌────────────┴──────────────────────────────────────┴────────────┐
        │ layer 4  MCP server        ◀── MCP hosts ──▶   REST adapter     │
        │ auth · tools · resources · limits · audit · schemas            │
        └────────────▲───────────────────────────────────────────────────┘
                     │ calls only
        ┌────────────┴───────────────────────────────────────────────────┐
        │ layer 3  context assembly (baseline package, hash, provenance) │
        │ layer 2  deterministic capabilities (envelope + evidence)      │
        └────────────▲───────────────────────────────────────────────────┘
                     │ calls only
        ┌────────────┴───────────────────────────────────────────────────┐
        │ layer 1  queries · features · prescribe · workout · history    │
        │          SQLite (append-only, single athlete)                  │
        └────────────────────────────────────────────────────────────────┘
```

The arrow that matters: **layers 4, 5 and 6 all sit beside each other and all import layer 2, never
each other.** The MCP server cannot contain logic the REST adapter lacks, and the model layer cannot
bypass the capabilities.

### 3.2 Component responsibilities

| Component | Path (proposed) | Responsibility |
|---|---|---|
| Envelope and errors | `strength_coach/intelligence/envelope.py`, `errors.py` | one response shape, one error taxonomy, canonical JSON and hashing |
| Capabilities | `strength_coach/intelligence/capabilities/*.py` | one module per capability, each returning an envelope |
| Context builder | `strength_coach/intelligence/context.py` | compact baseline package, relevance rules, truncation policy, hash |
| Model orchestration | `strength_coach/intelligence/model/*.py` | prompt ids, provider choice, structured validation, trace, cost |
| MCP server | `strength_coach/intelligence/mcp/*.py` | transport, auth, registry, schemas, limits, logging |
| REST adapter | `strength_coach/web/server.py` + `intelligence/api.py` | the iOS routes, same envelopes |
| iOS models | `StrengthCore/Sources/StrengthCore/Intelligence/` | `Decodable` envelope, client, capability protocol |
| iOS Foundation Models | `StrengthApp/Intelligence/` | `Tool` implementations, `@Generable` output, availability, token budget |
| Evaluation | `tests/intelligence/`, `tools/intelligence_eval.py` | golden facts, grounding, protocol and regression |

### 3.3 Data flow

**MCP host path.** Host → `POST /mcp` → bearer auth → tool lookup → argument validation → capability
→ layer 1 services inside one read transaction → envelope → `structuredContent` + a serialised JSON
text block. Every call writes one audit record (tool, argument hash, row counts, duration, outcome);
never the payload.

**iOS path.** App → `GET /api/ios/v1/intelligence/...` (existing device bearer token) → the same
capability → the same envelope → `StrengthCore` decodes it → the view renders the deterministic
sections. If a model is enabled, its `Tool` implementations call the same REST routes and return
compacted `PromptRepresentable` strings, so the model sees a small projection of the envelope.

```
sequence — on-device narrative
  User      View            Model            Tool            REST            Capability
   │         │               │                │               │                 │
   │ tap ───▶│ availability? │                │               │                 │
   │         │──────────────▶│ session(tools:5)                │                 │
   │         │               │── call tool ──▶│── GET ───────▶│── envelope ────▶│
   │         │               │◀── compact ────│◀── JSON ──────│◀── facts ───────│
   │         │◀── @Generable │                │               │                 │
   │         │  narrative    │                │               │                 │
   │◀── text │  + fact refs  │                │               │                 │
```

## 4. The capability layer

### 4.1 One capability, one function

```python
# strength_coach/intelligence/capabilities/progression.py  (proposed)
def exercise_progression(conn, *, exercise_id: str, window_days: int = 84,
                         include_sessions: bool = False,
                         limit_sessions: int = 5) -> Envelope:
    ...  # calls features.strength_trend / features.exercise_history only
```

Rules:

- The signature takes already-validated primitives. Schema validation lives in the transport
  (MCP/Pydantic, REST) and is repeated in the capability for defence in depth.
- No capability raises a bare exception to the transport; it raises `IntelligenceError` with a
  stable `code` (`invalid_argument`, `not_found`, `unavailable`, `insufficient_data`,
  `internal`) and a message safe to show a model.
- No capability opens its own connection when the transport already supplied one; the server passes
  a read transaction so a multi-query capability is consistent.
- No capability formats prose. Prose is the model layer's job, or a static limitation string.

### 4.2 The response envelope

Full schema in the [contract](../contracts/TRAINING-INTELLIGENCE-CONTRACT.md) §3. The shape is:

```json
{
  "intelligence_version": "1.0.0",
  "capability": "training_overview",
  "schema_version": "intelligence.envelope.v1",
  "status": "ok",
  "as_of": "2026-11-14",
  "period": {"start": "2026-10-18", "end": "2026-11-14", "weeks": 4, "timezone": "Europe/London"},
  "units": {"load": "kg", "velocity": "m/s", "duration": "min"},
  "facts": {
    "attendance": {
      "value": {"completed_sessions": 8, "target_sessions": 12, "ratio": 0.67},
      "basis": "derived",
      "method": "strength_coach.features.attendance.summary",
      "evidence_ids": ["ev:..."]
    }
  },
  "evidence": [{"evidence_id": "ev:...", "evidence_version": "2.0.0", "...": "..."}],
  "observations": [],
  "coverage": {"sessions_considered": 8},
  "missing": ["no readiness entries in the window"],
  "limitations": ["attendance is target-based; no planned-session calendar exists (DEC-W7-01)"],
  "provenance": {"database": "coach.db", "database_revision": 1234, "config_revision": "..."},
  "generated_at": "2026-11-14T09:12:03Z"
}
```

`facts` is an object of **fact blocks**, never bare scalars, so `basis` and `method` cannot be
lost. A fact block with `basis: "observed"` names a table/repository; `basis: "derived"` names the
owning function and version. Anything interpretive goes in `observations` (AFC-3 only) or
`limitations`.

### 4.3 Baseline context versus on-demand detail

The baseline package (`context.py`) is deliberately small and is **not** appended to every tool
result. It is the package a model receives when it needs orientation before choosing tools:

| Section | Content | Budget |
|---|---|---|
| athlete | goal, priority order, days/week, constraints as structured flags, units, training age band | ≤ 120 tokens |
| programme | sessions/week, current session-type rotation, deload state, volume policy summary | ≤ 150 tokens |
| recent | last 3 completed sessions (date, type, working sets, sRPE presence) | ≤ 200 tokens |
| lifts | per-tracked-lift 28-day and 84-day e1RM median + n + quality flag | ≤ 250 tokens |
| readiness | last 7 days as coverage + trend direction, not raw rows | ≤ 80 tokens |
| signals | at most 2 open AFC-3 observations, with gate and `n` | ≤ 120 tokens |

Rules:

- **Injuries, symptoms, health measurements and free-text notes are excluded by default.** A capability
  that needs them (readiness/symptom context) must opt in explicitly and record it in the envelope's
  `privacy` block. This follows `LLM-INTEGRATION-PLAN.md` §8.1.
- Relevance, not sampling: most recent completed sessions, then the per-lift windows, then anything
  the specific question requires. No random rows.
- Truncation is ordered and recorded: current safety flags and the asked-about lift are never
  truncated; older session detail is.
- `context_hash` is SHA-256 over canonical JSON (reuse `features/evidence.canonical_json`) of the
  package plus `builder_version`, `schema_version` and the database stamp.
- The builder records `token_estimate` (character-based, ~4 chars/token) so the 4,096-token on-device
  budget can be respected before generation.

### 4.4 Caching and versioning

- **No cache in INT-1 or INT-2.** Measure first. The heaviest calls (VBT, 365-day e1RM) are on demand
  and bounded; an incorrect cache is worse than a slow read.
- **Shared derived analytics is a separate, broader design**, not an in-process cache:
  [`DERIVED-ANALYTICS-ARCHITECTURE.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/design/DERIVED-ANALYTICS-ARCHITECTURE.md)
  (2026-11-14). It proposes versioned, rebuildable per-set, session/exercise and weekly tables owned
  by the existing analytical modules, with on-demand fallback. Phase 0 is approved; **Milestone A**
  (revision ledger, build state, coordinator and safe publication) is implemented and audited, and
  **Milestone B** (core `derived_set`/`derived_session_exercise` materialisation, progress and
  strength-trend migration behind a readiness check) is implemented 2026-11-14 with parity and
  ODROID measurements recorded. **Milestone C** (weekly spinal exposures plus deload, outcomes and
  monitoring migration, with full-dataset parity and measured improvements) is also implemented.
  Snapshots are closed as not needed (2026-12-05); reopen only with a measured report above its
  target whose remaining cost is assembly rather than aggregate reads. **C-1** is
  complete: a systemd one-shot maintenance service and timer reconcile the derived build after a
  web-service restart, on boot, and every 15 minutes, replacing manual `analytics build` use.

  The ODROID HTTP benchmark (2026-11-14) measured p95 6,201 ms for session details, 4,058 ms for
  overview, 3,800 ms for the programme summary and 1,663 ms for readiness. The owner accepted a
  latency-aware budget (T-1): fast ≤ 500 ms p95, slow/very-slow ≤ 7 s p95, no hard rejection, 20 s
  tool timeout; the transport is enabled with the full ten-tool catalogue. The rollout tracks four
  items: **C-1** automatic maintenance
  worker (systemd oneshot + timer sharing the backend checkout/venv, plus a post-restart run;
  installed and active on the ODROID 2026-11-15); **T-1** accepted
  2026-11-14 with ADR-INT-010 amended; **T-2** implemented - full catalogue with measured latency
  metadata in every tool description and no hiding of slow tools; **T-3** closed 2026-11-14 as a
  first pass, remeasured (deload flare lookup bounded, readiness config cached, one summary rule
  context): overview HTTP p95 672 ms, programme 278 ms, readiness 377 ms, session details 5,684 ms
  (still very_slow). **T-3a** (the optional session-details follow-up) was **closed as not needed
  on 2026-11-29**; the 5,684 ms p95 is accepted inside the 7 s budget. T-3 improved performance
  rather than unlocking basic LLM functionality.

  Operational 2026-11-15: the MCP server runs as a systemd unit on 10.0.0.44:8765 with the full
  ten-tool catalogue and an explicit Host allowlist (address and `odroid.local`). It reads the
  production database read-only; the unit grants `ReadWritePaths` on the data directory because
  SQLite WAL needs `-shm`/`-wal` even for a read-only connection. The migration collision is
  resolved: production 0060 is development's plank-variants migration (applied at 22:17); analytics
  migrations are renumbered 0061-0063 on `development`, and a fresh production copy migrated
  0060-0063 and built ready
  without deleting the recorded row. T-3 profiling and its first remediation pass are recorded; the
  remaining session-details cost is accepted as-is after T-3a was closed on 2026-11-29.
- If a cache is added later it keys on `(capability, validated_args, database_stamp, config_revision,
  builder_version)`, where the stamp is the existing `PRAGMA data_version` + `conn.total_changes`
  pair already used by the intelligence context, and it lives in process memory.
- Versions are independent and all appear in the envelope: `intelligence_version`,
  `schema_version`, `context.builder_version`, and each `method` string names the owning function.
- A change to a metric definition is a change to the owning module only; the envelope does not
  re-version because a number moved.

## 5. MCP server architecture

### 5.1 Placement — recommendation

**Live in the existing backend repository as a separately deployable module. Do not create a fourth
repository.**

| Criterion | In `strength-training-app` | New repository |
|---|---|---|
| Reuse without duplication | imports `strength_coach` directly | needs the package published or vendored: a second copy or a release coupling |
| Layer-1 changes | same commit, same tests | cross-repo version negotiation for every metric fix |
| Test fixtures and migrations | already available | must be duplicated or fetched |
| Deploy isolation | separate process, separate unit, separate config | same, plus another repo to maintain |
| CI | one workflow, one lint/test gate | a third CI pipeline |
| Repository rule | "do not introduce a fourth repository without a compelling reason" | none found |

The module is a **separate deployable**, not a second application: its own console script, its own
config file, its own bind address, its own token file, its own systemd unit. It does not serve the
web UI, does not import `web`, and does not need the UI to be running.

### 5.2 Runtime and libraries

- **Protocol revision: 2026-07-28** (the current stable revision) with the SDK's built-in
  compatibility for legacy clients (≤ 2025-11-25). The spec revision removed protocol sessions and the
  `initialize` handshake, added `server/discover`, made the modern path stateless, and moved
  server-to-client requests into multi-round-trip results. A modern request is a self-contained POST,
  so horizontal scaling needs no sticky routing; a legacy client does, until it is not used.
- **SDK: the official Python SDK `mcp` 2.x** (`MCPServer`, formerly `FastMCP`). Python 3.13+ is
  already required. Pin `mcp>=2,<3` in a new optional dependency group so the coached runtime and
  existing deployments are unaffected until the extra is installed.
- **Transport: Streamable HTTP**, one `/mcp` endpoint, `json_response=True` for the read-only tool
  path (no progress stream needed, simpler proxying), with SSE available if a future tool needs
  progress. No deprecated HTTP+SSE transport. No stdio in production (stdio is a local debugging
  convenience only, and has no authentication).
- **Tools and resources only. No prompts capability in MVP.** Prompt text belongs to the host that
  owns the conversation; baking prompt engineering into the server would duplicate the model layer
  and make the server model-specific.

### 5.3 Authentication and authorization

Facts: there is no OAuth authorization server, no user store and no multi-tenancy. The MCP spec makes
authorization optional *for the protocol* but requires that any implemented OAuth follows its profile
(RFC 9728 protected-resource metadata, RFC 8707 resource indicators, OAuth 2.1).

Recommendation for MVP, subject to approval (`ADR-INT-004`):

- Bind to loopback and the owner's private tailnet only. Tailscale is reachability, not
  authentication: application auth is still required.
- **One opaque bearer token per MCP client**, stored as a SHA-256 digest in a git-ignored
  `config/intelligence.local.yaml`, never in the repository, never in logs. Tokens are generated by a
  CLI command, shown once, revocable by deleting the entry.
- A thin ASGI auth wrapper (not the SDK's OAuth middleware, because no authorization server exists)
  validates the token in constant time and returns `401` with
  `WWW-Authenticate: Bearer realm="strength-intelligence"`. No OAuth discovery document is published,
  because publishing one without an authorization server would be a lie.
- **Interoperability cost, accepted:** a hosted MCP client that insists on OAuth discovery cannot
  connect. Moving to OAuth 2.1 + a real authorization server is a separate, later decision and the
  only path to a non-owner user.
- **Single-athlete by construction.** No tool accepts an athlete, user or database parameter. A
  tenant model is not planned (`DEC-WEB-04`); if one ever existed it would have to thread an
  authenticated subject through the capability layer. The envelope already reserves `subject` for
  that, and the current value is a fixed `{"athlete": "self"}`.

### 5.4 Configuration (proposed `config/intelligence.v1.yaml`)

```yaml
# Domain reason: the MCP endpoint is a separate deployable with its own exposure and limits.
enabled: false                 # off until INT-1 acceptance passes
bind_host: 127.0.0.1           # tailnet address added by the operator, never 0.0.0.0
bind_port: 8765
endpoint_path: /mcp
allowed_hosts: ["127.0.0.1:8765"]   # DNS-rebinding protection must stay on
max_request_body_bytes: 262144
max_window_days: 400
max_concurrent_calls: 4
rate_limit_per_minute: 60
tool_timeout_seconds: 20
read_only: true                # asserted by the registry test; cannot be flipped to false
```

Token hashes live in the git-ignored `config/intelligence.local.yaml`, following the
`config/llm.local.toml` precedent. Every key gets a domain-reason comment (repository rule).

### 5.5 Errors, validation and limits

| Situation | Result |
|---|---|
| Schema-invalid argument | SDK rejects before the handler; model sees an `isError` tool result with the field |
| Unknown exercise/session/workout id | `IntelligenceError("not_found")` → `isError` result with a short message |
| Window out of range, `from > to`, unknown enum | `IntelligenceError("invalid_argument")` → `isError` result |
| No data in the window | **not** an error: `status: "no_data"` with `missing` |
| Thin data (below the owning gate) | `status: "insufficient"`, gate and `n` preserved |
| Provider/DB failure | `internal`, message sanitised, traceback only in the server log |
| Unknown tool | JSON-RPC `-32601` (SDK) |
| Wrong token / revoked | HTTP 401/403 before parsing |
| Unsupported protocol version | JSON-RPC `-32022` (SDK) with supported versions |

Limits: `max_window_days`, `max_sessions` per page, 1 MiB maximum tool result, 20 s timeout, 4
concurrent calls, and a 256 KiB request-body cap (lowered from the SDK's 4 MiB default). A
capability that would exceed a limit truncates deterministically and says so in `coverage`; it never
silently drops rows.

### 5.6 Observability

- One structured log line per call: request id, tool, argument **hash** (not values), duration,
  row counts, response bytes, outcome code, client id.
- Never log payloads, tokens, health values or free text.
- Optional OpenTelemetry trace propagation via `_meta` (`traceparent`) later; the spec documents
  the convention but it is not required for a single-owner deployment.
- `GET /api/intelligence/health`-style liveness is not part of MCP; use the process supervisor's
  health check. MCP has no health RPC.

### 5.7 Deployment

Same host as the backend initially (separate unit), because the SQLite database is local and the
server is a single file. `systemd` unit, dedicated user, read-only bind of the database file,
`sqlite3` opened in read-only mode (`mode=ro`) — a defence-in-depth guarantee that the
intelligence process cannot write even if a bug tried. If the database later moves to a server
engine, the same module deploys elsewhere unchanged.

## 6. iOS-native adapter

Apple Foundation Models has **no MCP client**, and there is no first-party Apple SDK for MCP. The
official Swift SDK is Tier 3 and adopts protocol revisions on its own schedule. Putting MCP in the app
would therefore add an unmaintained client, a second auth surface and a network hop for data the app
already has an authenticated route to.

**Recommendation:** the app consumes the **same capability envelopes over the existing authenticated
REST facade**, and exposes them to Foundation Models as native `Tool` implementations.

```
StrengthCore/Sources/StrengthCore/Intelligence/
  IntelligenceEnvelope.swift      # Decodable mirror of the shared contract, versioned
  IntelligenceCapability.swift    # protocol: the 5 allow-listed capabilities
  RESTIntelligenceAdapter.swift   # IOSAPIClient + envelope decoding, no calculation
StrengthApp/Intelligence/
  IntelligenceAvailability.swift  # model availability, user consent, feature flag
  WeeklyReviewNarrator.swift      # AFM session, instructions, @Generable output
  WeeklyReviewTools.swift         # <=5 Tool implementations -> RESTIntelligenceAdapter
  NarrativeValidator.swift        # numeric grounding + evidence-ref checks
  WeeklyReviewView.swift          # deterministic sections + optional narrative
```

Constraints:

- `StrengthCore` gains **models and transport only**: no FoundationModels, no SwiftUI. This keeps the
  package buildable and testable without a model and usable by watchOS later.
- The app's tool surface is **capped at five** (Apple's guidance is 3–5 tools per request):
  `trainingOverview`, `exerciseProgression`, `weeklyReview`, `sessionDetails`,
  `readinessStatus`. The server's fuller catalogue is not exposed to a 4,096-token model.
- The model receives a **compact projection** written in Swift (a few fields per section), never the
  raw envelope. That projection is presentation, not calculation, and is covered by tests.
- No Swift computes a metric, a gate, an evidence id or a trend. If a number is not in the payload,
  the UI must not show it.
- Deterministic sections render first and never wait for the model. A missing/unavailable model
  degrades to the deterministic review, never to an error.

## 7. Model architecture

### 7.1 Provider-agnostic seam

The seam is the **capability envelope**, not a shared prompt. Each provider gets:

- the same fact packages (via a capability client);
- its own prompt id and version, its own output schema, its own validator;
- its own availability and cost policy;
- its own trace record.

```python
# server side (proposed)
class NarrativeProvider(Protocol):
    id: str
    async def generate(self, request: NarrativeRequest) -> NarrativeResult: ...
# implementations: NullProvider (default), OpenAICompatibleProvider (existing agents.client)
```

```swift
// app side (proposed)
protocol NarrativeGenerating { func narrative(for review: WeeklyReviewEnvelope) async throws -> WeeklyReviewNarrative }
// implementations: FoundationModelsNarrator, PrivateCloudComputeNarrator, None
```

Provider selection is explicit, never automatic on failure: a failed on-device generation shows the
deterministic review and an "unavailable" note. There is **no automatic fallback from on-device to
cloud**, because that would silently change the privacy boundary (`IOS-CLIENT-PLAN.md` §5 stands).

### 7.2 Apple Foundation Models — on device

| Fact | Verified position |
|---|---|
| Availability | `SystemLanguageModel.default.availability`; `.unavailable(.deviceNotEligible)`, `.unavailable(.modelNotReady)` and related causes must each have UI |
| Context | **4,096 tokens per session**, shared by instructions, prompts, tool definitions, tool output, `@Generable` schemas and the response (Apple TN3193) |
| Tools | `Tool` protocol (iOS 26+), `@Generable` arguments, `PromptRepresentable` output; Apple recommends **at most 3–5 tools** |
| Structured output | `@Generable` + `@Guide`; the schema text itself costs tokens |
| Token accounting | `SystemLanguageModel.tokenCount(for:)` and `.contextSize` (iOS 26.4+) |
| Overflow | `LanguageModelSession.GenerationError.exceededContextWindowSize`; recover with a new session from a condensed transcript |
| Offline | Works offline; no network permission needed; **no MCP** |
| Privacy | On-device; no data leaves the phone; no entitlement |
| Model abstraction | `LanguageModel` protocol (iOS 27.0) lets one `LanguageModelSession` host the on-device model, `PrivateCloudComputeLanguageModel` or a custom model behind the same API |
| Multimodal input | `DynamicProfile` (iOS 27.0) plus the Vision tools `OCRTool` and `BarcodeReaderTool` allow one image in a prompt; not used by INT-4, which is text-only |
| Model version | The on-device model changed in iOS 26.4 and again in iOS 27.0; Apple asks apps to re-test prompts per model version |

Design consequences:

- The weekly review narrative is generated in **one session**, with at most three tools, a short
  instruction (1–3 paragraphs), and a compact fact block. If the estimator says the request exceeds
  ~3,200 tokens, the app drops to a smaller projection or skips the narrative.
- Tools are used only where the model must decide what it needs. The review screen already has the
  facts, so the default path is **no tool calling**: facts go into the prompt, and `ToolCallingMode`
  is `.allowed` only for the "ask a follow-up" case.
- The output type is small: a headline, 2–4 observations each with fact references, and one
  limitation line. `GenerationOptions.maximumResponseTokens` is a guard, not the primary budget.

None of the three framework rows above changes INT-4's shape: the weekly review is text-only, runs on
`SystemLanguageModel`, and needs no image, no protocol abstraction and no per-model prompt matrix
beyond re-running the evaluation on each OS release.

The **4,096** in the table is the documented base context. The INT-4b device probe measured **8,192**
tokens with tool calling and guided generation on the current OS (`ADR-INT-017`), so the estimator
reads `contextSize` at runtime rather than hard-coding either number.

### 7.3 Apple Private Cloud Compute

`PrivateCloudComputeLanguageModel` (iOS 27.0+) provides a **32K** context and reasoning levels, uses
the same `LanguageModelSession` API, needs a network, has a **per-day quota** and requires Apple's
managed entitlement. It is a stable API in a released OS but **gated access**.

**Withdrawn (2026-11-24).** The owner will not integrate PCC: no entitlement is sought, no picker is
added and no Private Cloud path exists. This section is retained only as the framework record; the
earlier design (a Settings choice, a one-line disclosure and no context preview) is not planned work.

### 7.4 Backend LLM

- Server-side inference, existing OpenAI-compatible client and settings (`agents/config.py`,
  `agents/client.py`); provider defaults to null.
- Orchestration: the model receives the capability *catalogue* (not the database), calls 1–8 tools,
  and returns a structured narrative validated against the same grounding rules.
- Retrieval path: a single `IntelligenceClient` protocol with two implementations.
  - `InProcessClient` — default for server-side use: calls the capability functions directly. No
    network, no token, no duplicated logic.
  - `MCPClient` — the official Python client against the deployed `/mcp` endpoint: used by the
    cross-transport conformance test, the evaluation harness, and any external host.
- The conformance test asserts that both clients produce **identical envelopes** for the same
  database snapshot and arguments. That is the mechanism that keeps MCP from drifting away from the
  capability layer.
- Cost/usage: every call records provider, model, token counts and latency in `run`/`run_event`;
  a per-day soft budget stops further calls. No background calls, no automatic retries that change
  the answer.
- Retention: prompts and outputs are **not** stored by default; the trace stores hashes, versions,
  token counts and the validation verdict (`DEC-LLM-01`).

### 7.5 Siri, App Intents and Apple Intelligence

| Capability | Availability | Decision |
|---|---|---|
| App Intents, App Entities, App Shortcuts | stable since iOS 16/17; `AppSchema` since iOS 18 | **adopt** (INT-7) |
| Shortcuts actions, Spotlight/`IntentValueQuery` | stable | **adopt** for read-only review/progression |
| App Intents in Apple Intelligence (schemas, donations) | shipped APIs (AppSchema iOS 18+) | **adopt selectively**; no onscreen entity donation in MVP |
| Siri AI Developer Preview (custom tool intents, app skills, onscreen awareness, cross-app actions, Spotlight semantic index) | **iOS 27.3 beta, open to any developer since 2026-11-03**; "API may change"; no App Store or external-TestFlight distribution; App Store submission opens in spring 2027; unavailable in the EU; daily usage limits, expanded access "for a fee" | **do not adopt**; make adoption additive (§7.6) |

Nothing in this plan depends on the Siri AI preview. The stable intents are useful without it: they
run from Shortcuts and from Siri's existing App Intents support.

The preview did not change the model surface: **iOS 27.3 ships no Foundation Models API change**, so
§7.2 and §7.3 stand as written. What 27.3 changes is access and vocabulary — custom tool intents,
app skills and the Spotlight semantic index are now documented for any developer. §7.6 records those
facts and the readiness INT-7 must carry so that a post-launch adoption adds capability instead of
forcing a rewrite.

### 7.6 Siri AI readiness — stable intents now, preview later

Facts recorded 2026-11-15 from Apple's news post, release notes, framework updates and Siri AI
documentation (links under Related). They update §7.5; they do not reopen §7.2–§7.4.

| Fact (2026-11-15) | Position |
|---|---|
| Access | Any developer may integrate through the iOS/iPadOS/macOS/visionOS **27.3** betas (developer beta 2026-11-03); needs an Apple Intelligence device and a supported language; unavailable in the EU on iOS/iPadOS/watchOS |
| Distribution | Xcode development build or internal TestFlight only — not external testers, not App Store builds; Apple opens App Store submission in spring 2027. The owner does not ship on the App Store, so the binding constraint here is the 27.3 install, not the submission date |
| Stability | Apple: "the App Intents API and Siri functionality may change" during the preview |
| Integration | `@AppIntent(.tool)` turns a custom intent into a `ToolIntent` (`@AppIntent(.tool, schema:)` when a schema is Shortcuts-only); Siri reads the `title` and `description` of the intent, its parameters and its entity properties; entities must be available to Spotlight |
| App skills | One `Skills.skillsbundle` per app target; each skill is `Skills/<skill-name>/SKILL.md` — YAML frontmatter with only `name` and `description`, then a Markdown body of at most 10,000 characters; a subset of the SKILL.md format with no scripts or reference files |
| Skills are advisory | Apple: "you can't use app skills to enforce deterministic behavior… Siri AI doesn't sequentially perform the tool intents that your skill lists" |
| Cost | Server-side Apple Intelligence features are subject to daily usage limits; expanded access will be "for a fee"; Apple has not published the terms |
| Schemas | There is **no health or fitness app-schema domain**, so a strength app cannot adopt a primary domain; its actions are custom tool intents |

**Why MCP is not a Siri transport.** Siri has no MCP client, cannot be pointed at a URL or a
JSON-RPC endpoint, and calls only your app's App Intents or schema actions; a `SKILL.md` is prose
guidance about those intents, not a transport descriptor. The MCP server therefore reaches Siri only
through the app: an intent calls the same envelope that a tool wraps. This is the plan's standing rule
— one capability layer, several projections (MCP tools, REST routes, App Intents) — and it is why no
MCP endpoint, token or tool catalogue is ever exposed to Siri. Consequences for the surfaces: "how
long was my previous workout" is a read-only intent over `history.list_sessions()`, not an MCP call;
it works on stable APIs today, without the preview and without the app knowing that MCP exists.

Design consequences:

- **Determinism stays in Python.** A `SKILL.md` is guidance to a model, not a specification. No
  skill file may state a load, percentage, e1RM, RIR, set count, readiness verdict, gate or
  prescription: those remain server-computed facts, and model text may only quote the envelope.
- **One capability source, one more surface.** Siri AI intents would call the same read-only REST
  envelopes as the app (`ADR-INT-007`). Siri AI is a fourth *surface* over the capability layer, never
  a second capability layer and never a place where training decisions are made.
- **No preview dependency.** Nothing in this plan imports a 27.3-only symbol. Readiness is metadata,
  indexing and view reuse — all stable APIs. The only preview symbols are added at adoption time.
- **Adoption is a decision, not a migration.** It needs a released OS, open App Store submission,
  Apple's published terms, a fee/quota position and a new ADR. It is not an extension of INT-7.

Readiness INT-7 ships now, so the later upgrade is additive:

1. every intent carries a `title`, a `description` and a `description` on each parameter;
2. every entity carries a `title` and a `description` on each `@Property`, and conforms to
   `IndexedEntity` (`IndexedEntityQuery` where lookup by identifier is needed) so Spotlight can find
   it without the app;
3. snippet views are ordinary SwiftUI views that a `CardSnippet` can host later;
4. `perform()` stays side-effect-free for the read-only intents, so turning one into a tool changes
   no behaviour; the only intents allowed a side effect are the INT-7b lifecycle ones, and their
   effect is a user-configured HomeKit scene, never a training mutation;
5. no build contains `@AppIntent(.tool)`, a `Skills.skillsbundle` or any other preview symbol until the adoption pass — App Store distribution is not a constraint for this owner, so this is a timing rule, not a shipping rule.

Delivered at adoption (2026-12-05): the tool annotation, the skills bundle and its `SKILL.md`
files, `CardSnippet` presentation, `authenticationPolicy` on sensitive entities, and a
`SiriEvaluations` suite beside the intent unit tests. Plan drafted 2026-11-29; see §INT-9.

## 8. First user-facing feature — Weekly Training Review

### 8.1 Why this one

It is the smallest feature that exercises the whole architecture (composition, evidence, envelope,
MCP, REST, native rendering, optional model) and it is genuinely useful weekly without becoming a
coaching prescription.

### 8.2 Deterministic content (never model-computed)

| Section | Source | Notes |
|---|---|---|
| Activity and adherence | `adherence_analytics.analytics()`, `attendance.summary()` | target-based attendance; no planned-session calendar |
| Completed sessions | `history.list_sessions()` | count, types, working sets, sRPE presence |
| Progression | `strength_trend.observations/summarize`, `exercise_history.history()` | 28/84-day medians, direction, `n`, breaks |
| Volume | `features/volume.py`, `prescribe/volume_budget.py` | per-pattern vs budget, exemptions, coverage |
| Readiness | `queries.readiness_series()`, `features/readiness_score.py` | coverage and trend (sign of the canonical composite change); observed only, no fill |
| Block/programme observations | `features/deload.py`, `features/breaks.py` | events, not a stored block |
| Deviations | `features/observations.py` | at most two, with gate, `n`, evidence id |
| Quality and limitations | `workout.summary()["quality"]`, coverage, live `LIMITATIONS-REGISTER` ids | explicit |

### 8.3 Interpreted by the model (optional, additive)

- A two-to-four sentence headline about the week.
- Two to four "what changed / what to watch" statements, each **citing fact block keys or evidence
  ids**.
- One sentence on what the data cannot say.
- Nothing else. No load, percentage, e1RM, RIR or set count that is not present verbatim in the facts.

### 8.4 Grounding and validation

The narrative validator rejects: unknown fact/evidence references, a numeric token absent from the
fact set (after normalising units and rounding), a claim with `strength: "supported"` and no
reference, a prescription suggestion phrased as an instruction, and any content outside the schema.
Rejection is not silent: the deterministic review is shown and the model section is marked
unavailable with a reason.

### 8.5 Explicitly not in the review

No "you should deload", no load recommendation, no plan change, no injury diagnosis, no comparison to
other athletes, no prediction of results. Those are outside read-only intelligence and, for plan
changes, outside this workstream entirely.

## 9. Security, privacy and safety

| Risk | Control |
|---|---|
| Unauthorised access | tailnet + loopback bind, per-client bearer token (hashed at rest), 401 before parsing, revocable |
| Cross-athlete leakage | single database per deployment; no subject parameter; every query scoped to the configured DB; envelope carries a fixed subject |
| Write through a bug | SQLite opened `mode=ro` in the intelligence process; registry test forbids mutating tool names; no write service is imported |
| Prompt injection via data | free-text notes excluded by default; all strings treated as data; instruction text says so; adversarial fixtures in CI; no tool returns arbitrary user-authored text unless a capability explicitly requires it and labels it `untrusted_text` |
| Model-supplied arguments | schema validation + server-side range/bounds + identifier existence checks; the model cannot widen a window or name a user |
| Health-data minimisation | field-level outbound inventory (reuse `LLM-INTEGRATION-PLAN.md` §8.1) before any model path is enabled; injuries/symptoms/measurements excluded unless the capability needs them, and then listed in `privacy` |
| Local vs server inference | the UI states which model runs where; on-device never silently becomes cloud; PCC was withdrawn (INT-4c), so no Apple cloud model exists |
| Logging and retention | metadata only, no payloads, no tokens, 30-day operational log retention; model transcripts not persisted |
| Rate limiting and resource limits | per-token bucket, concurrency cap, timeout, body cap, window caps, result-size cap |
| Model output validation | schema + grounding + numeric checks + refusal to persist as an artifact |
| Unauthorised training mutation | no write tool exists; the existing prescription/approval path is untouched and remains the only way to change a plan |

The last row is the important one architecturally: the intelligence system has **no path** to a
prescription, not merely a rule against one.

## 10. Testing and operational architecture

| Layer | Requirement | Where |
|---|---|---|
| Deterministic capabilities | golden facts from synthetic fixtures; determinism (same input → same JSON and hash); boundary windows; empty DB; voided sessions; `n=1` and zero-variance series | `tests/intelligence/test_capabilities_*.py` |
| No-duplication guard | monkeypatch the owning feature function and assert the capability delegates; a static test asserts no metric/formula constants in `intelligence/` | `tests/intelligence/test_ownership.py` |
| Envelope contract | JSON Schema validation of every capability output; `basis` on every fact; evidence ids resolvable | `tests/intelligence/test_envelope.py` |
| Tool schemas | snapshot of `tools/list`; deterministic order; names/descriptions; `outputSchema` present; no `$ref` escaping the schema | `tests/intelligence/test_tool_schemas.py` |
| Invocation | official SDK in-memory client for fast tests, HTTP for transport tests; legacy (2025-11-25) and modern (2026-07-28) eras both exercised | `tests/intelligence/test_mcp_protocol.py` |
| Auth and isolation | missing/invalid/revoked token; token not in logs; no tool accepts a subject; 401 before parse | `tests/intelligence/test_auth.py` |
| Invalid arguments | every range and enum boundary; unknown ids; `from > to`; oversized window | `tests/intelligence/test_validation.py` |
| Missing data | unknown ≠ zero; abstention reasons surface; partial readiness never fills | `tests/intelligence/test_missing_data.py` |
| Error mapping | each `IntelligenceError` code → the documented tool result; stack traces never leak | `tests/intelligence/test_errors.py` |
| Transport parity | in-process and MCP clients return identical envelopes for the same snapshot | `tests/intelligence/test_parity.py` |
| iOS adapter | decode the shared fixtures; no metric arithmetic in Swift; the five-tool cap | `StrengthAppTests/Intelligence*` |
| Model grounding | golden fact pack; numeric-invention and evidence-ref tests; injection fixtures; timeout and unavailability | `tests/intelligence/test_narrative_*.py`, iOS unit tests |
| Regression | full existing suite unchanged; golden `prospective` and prescription fixtures untouched (`AFC plan` §5) | existing tests |
| Cross-repo | the contract's synthetic fixtures are checked into both repositories and byte-compared in CI | portfolio contract + both CI jobs |
| Deployment | start/stop the unit, health check, read-only database proof, log format, limit behaviour | INT-1 acceptance record |

**Evaluation of intelligence quality** (not just correctness): a fixed synthetic athlete dataset with
known answers; for each capability, the expected fact values are committed; for each model path, a
scored rubric of (factual grounding, coverage honesty, usefulness, brevity) on a small prompt set,
run manually at each phase gate. No claim of "better coaching" is made from an acceptance rate.

## 11. Implementation roadmap

Dependency-ordered, not date-ordered. Each phase is separately shippable and separately reviewable.
No phase may silently deliver the next phase's capability.

### INT-1 — Intelligence foundation and MCP server skeleton

**Implementation status (2026-11-14): the foundation is delivered; the MCP skeleton moved to
INT-1b.** The owner-directed INT-1 implementation prompt narrowed this phase to the read-only
foundation, so the transport, the second tool and the resources are now INT-1b. Implemented and
tested: the envelope, error taxonomy, capability registry, request validation, execution service,
bearer authentication, configuration bounds, request-context identity and one reference capability
(`get_training_overview`). INT-1b has since delivered the transport, the second tool and the resource
(see below). The baseline context package (INT-2) and the model paths (INT-4/INT-5) followed.
Implementation detail is in the backend
[INTELLIGENCE-IMPLEMENTATION.md](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/INTELLIGENCE-IMPLEMENTATION.md).

**Scope (as originally written).** The envelope, error taxonomy, capability registry, context builder skeleton, MCP server
with two tools (`get_training_overview`, `get_session_details`) and one resource
(`strength://athlete/profile`), bearer auth, limits, logging, config, systemd unit, and the test
harness (in-memory + HTTP + legacy/modern eras). No model. No new REST route.

**Dependencies.** Owner approval of section 12 decisions; `mcp>=2,<3` allowed as an optional dependency.

**Files/repos.** Backend: `pyproject.toml` (optional extra + console script),
`strength_coach/intelligence/{__init__,envelope,errors,registry,context}.py`,
`strength_coach/intelligence/capabilities/{__init__,overview,session}.py`,
`strength_coach/intelligence/mcp/{__init__,app,auth,tools,resources,run}.py`,
`config/intelligence.v1.yaml`, `deploy/` unit, `tests/intelligence/`. Portfolio: contract status
line only.

**Acceptance.** Server starts as a separate process with the UI stopped; `tools/list` is
deterministic and lists exactly two read-only tools and one resource; both eras connect; every result
validates against the envelope and the tool `outputSchema`; 401 without a token; token absent from
logs; the process opens SQLite read-only and a write attempt fails; `pytest` and `ruff` clean; no
`web` import.

**Tests.** As rows 1–9 of section 10 for the two capabilities plus protocol/auth/deployment.

**Security.** Tailnet/loopback only; hashed tokens; no payload logging; read-only DB; limits live.

**Exclusions.** No progression/VBT/adherence/review tools; no model; no REST route; no schema change;
no change to any existing endpoint.

### INT-1b — MCP transport and the second tool

**Implementation status (2026-11-14): implemented and tested.** Delivered: the `intelligence`
optional extra and `strength-intelligence-mcp`/`strength-coach intelligence serve` entry points;
the Streamable HTTP server on revision 2026-07-28 with legacy clients served by the same app;
dedicated per-client tokens (hash-only, CLI create/list/rotate/revoke) with a bearer guard, Host
allowlist, body cap, rate and concurrency limits; strict tool-argument checking (unknown keys and
type coercion rejected before the SDK); `get_session_details`; the `strength://athlete/profile`
resource; read-only SQLite (`mode=ro`); and a synthetic performance baseline (development machine,
plus the deployment host on 2026-11-14: p50 3.10 s / p95 3.17 s at 377 sessions). Those host
figures exceed the one-second threshold, so ADR-INT-010 adopted a latency-aware budget and option B,
and the transport is enabled there with the full ten-tool catalogue; the measured p95 values are
guidance, not a guarantee, and T-3 remains the optimisation track. No REST route, model provider or
write tool was added.

**Audit remediation (2026-11-14):** token revoke/rotate now take effect without a restart (the
store is re-read per request, atomic writes, fail closed on a malformed file); every tool and
resource emits one structured metadata-only audit record; the MCP adapter enforces a configurable
20-second response deadline and 1 MiB serialized-result cap with typed errors rather than a
truncated envelope; a dedicated systemd unit and deployment guide exist (installed on the ODROID
2026-11-15); and a live HTTP integration test drives both tools and the resource through the
official client. Implementation detail, operation instructions, schemas and the
baseline are in the backend
[INTELLIGENCE-IMPLEMENTATION.md](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/INTELLIGENCE-IMPLEMENTATION.md).
The contract's profile-resource payload was corrected to the fields that actually exist: goal and
priority columns are retired (DEC-STATE-02), and injury constraints are withheld and only counted.

**Scope (as written).** The `mcp>=2,<3` optional dependency and console script; `strength_coach/intelligence/mcp/`
(Streamable HTTP endpoint, bearer guard, deterministic tool registry, tool/resource schemas,
`json_response`, limits, deployment unit); `get_session_details` (worker `workout_id` path, reusing
`workout.summary()` and its real evidence array); the `strength://athlete/profile` resource; legacy
(2025-11-25) and modern (2026-07-28) protocol tests; the in-process versus MCP parity test.

**Dependencies.** INT-1 (done). No model, no new REST route.

**Acceptance.** The server starts as a separate process with the UI stopped; `tools/list` is
deterministic and lists exactly two read-only tools and one resource; both protocol eras connect;
every result validates against the envelope and the tool `outputSchema`; 401 without a token; token
absent from logs; the process opens SQLite read-only and a write attempt fails; `pytest` and `ruff`
clean; no `web` import.

**Tests.** Protocol compatibility, tool schemas, invocation, auth and isolation, invalid arguments,
missing data, error mapping, parity, and the deployment/read-only checks.

**Security.** Tailnet/loopback only; hashed client tokens (ADR-INT-004) or the existing device token
for the first acceptance; no payload logging; read-only DB; limits live.

**Exclusions.** No model, no REST route, no schema change, no mutation tool, no INT-2 capability.

### INT-2 — Deterministic capabilities and the full read-only catalogue

**Implementation status (2026-11-14): delivered.** Nine read-only capabilities and three resources
are registered and exposed over MCP: the INT-1 tools plus `get_exercise_progression`,
`get_readiness_history`, `get_adherence_analysis`, `get_prescription`, `get_vbt_analysis`,
`get_programme_block_summary` and `compare_training_periods`. Every value comes from its owning
service; the only arithmetic added is the difference between two owner outputs in
`compare_training_periods`. Every aggregate capability emits owner-sourced evidence items as of
2026-12-05; policy-only facts (deload, programme header) carry no item.
`get_weekly_review_data` is not a separate capability: the weekly review package is INT-3, which
composes these (closed 2026-11-15). MCP tool schemas spell date bounds `start`/`end` (`from` is a Python keyword); the
capability API keeps `from`/`to`. Implementation detail, limits and the development-machine timings
are in the backend
[INTELLIGENCE-IMPLEMENTATION.md](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/INTELLIGENCE-IMPLEMENTATION.md).

**Scope (as written).** `get_exercise_progression`, `get_readiness_history`, `get_adherence_analysis`,
`get_vbt_analysis`, `get_prescription`, `compare_training_periods`,
`get_programme_block_summary`, `get_weekly_review_data`; two more resources
(`strength://programme/current`, `strength://overview/current`); the parity test between in-process
and MCP clients.

**Dependencies.** INT-1. No model.

**Files/repos.** `intelligence/capabilities/*`, `intelligence/context.py` (baseline package used by
overview and review), `tests/intelligence/`. Backend docs: `docs/API.md` gets the MCP surface under
a new section (it is a backend implementation doc); `ROADMAP-RETIRED.md` §4.24 pointer.

**Acceptance.** Every catalogue tool returns an envelope whose fact blocks name their owning module;
each has at least one golden test; ranges and limits enforced; no metric constant in
`intelligence/`; in-process and MCP envelopes are byte-identical; p95 latency recorded for the three
heaviest tools (informational, not a gate).

**Tests.** Ownership guard, golden facts, validation, missing data, parity, protocol.

**Security.** Same as INT-1 plus a per-tool result-size cap and a query-time limit.

**Exclusions.** No narration, no weekly review UI, no REST route, no writes.

### INT-3 — Weekly Training Review (deterministic) and the iOS read surface

**Implementation status: closed 2026-11-15.** `intelligence/reports/weekly_review.py`, the
`get_weekly_review` tool, `GET /api/ios/v1/intelligence/weekly-review`, the `StrengthCore`
envelope model and REST client, the SwiftUI review screen and the Week navigation are implemented
and tested. Acceptance evidence: the completed week matches the golden fixture; an empty week is
`no_data` with the expected inputs; an imported-only week keeps its quality flags; the screen works
with no model and no route beyond the existing REST call; `DEC-AFC-03` holds. The screen shows
status, coverage and limitations, renders no values client-side, and works with no model. No narrative, model or write path was added. The REST entrypoint opens SQLite
read-only; raw readiness values are local-only over MCP (score only unless a deployment opts in),
and the weekly review flags a partial current week explicitly. ADR-INT-014 proposes per-token
scopes as the long-term model. The branch was merged into `development` on 2026-11-15.

**Scope.** `intelligence/reports/weekly_review.py` composing the sections in §8.2;
`get_weekly_review` tool; a new read-only iOS route
`GET /api/ios/v1/intelligence/weekly-review?week_end=YYYY-MM-DD`; `StrengthCore` envelope models and
REST adapter; a SwiftUI review screen with deterministic sections, coverage and limitations; the
Week navigation from Progress.

**Dependencies.** INT-2. **This is the first phase that adds a REST route** (the minimum necessary API
change; it is additive and authenticated).

**Files/repos.** Backend: `intelligence/reports/weekly_review.py`, `intelligence/api.py`,
`web/server.py` route + tests, `docs/API.md`. iOS: `StrengthCore/.../Intelligence/*`,
`StrengthApp/Features/Intelligence/WeeklyReviewView.swift`, `StrengthApp/Core/AppModel.swift`
(load + state), tests. Portfolio: contract fixture, plan status.

**Acceptance.** A completed week renders with sections that match the golden fixture; an empty week
renders "no data" rather than zeros; a week with only imported sessions renders with explicit
quality flags; the screen is useful with no model and no network beyond the existing REST call;
`DEC-AFC-03` (client calculates nothing) holds.

**Tests.** Golden review fixture; Monday/week-boundary; empty/partial; iOS decode and snapshot; no
Swift arithmetic.

**Security.** Existing device bearer auth; no new data classes leave the server.

**Exclusions.** No narrative, no chat, no Siri, no write, no change to Progress/History calculations.

### INT-4 — Apple Foundation Models narrative (on device)

**Implementation status (2026-11-15): delivered.** The on-device
narrative works on the weekly review and the Progress overview: default-off consent, availability
and detail settings, a compact facts projection, a `@Generable` output, a grounding validator that
uses a structured number allow-list, deterministic fallback and no persistence or network. The five
Foundation Models `Tool` adapters from contract §10 are implemented and tested as an adapter
surface, but not registered in the session: their schemas consumed most of the 8,192-token window
and overflowed on the device at the Detailed preset. The budget trims at 1,200 tokens and retries at
600 on overflow before falling back. The owner confirmed the narrative on 2026-11-15 and found two
issues (that overflow, and an over-strict grounding check that rejected percentages, thousands
separators and the digit in `e1RM`); both are fixed. The device run passed and no UI test is
required by owner decision. Conditional tool registration remains a tuning item.
**Scope.** Feature flag (default off), availability UI, consent copy, five `Tool` implementations,
`@Generable` narrative, token budgeting, overflow recovery, grounding validator, cache-free
regeneration, and the deterministic fallback.

**Dependencies.** INT-3; a physical Apple Intelligence device; no backend change.

**Files/repos.** iOS only: `StrengthApp/Intelligence/*`, `StrengthApp/Features/Intelligence/*`,
`StrengthAppTests/Intelligence*`.

**Acceptance.** On an eligible device, enabling the flag produces a narrative whose every number
exists in the facts; disabling it or running on an ineligible device shows the deterministic review
with an accurate reason; a forced context overflow degrades gracefully; no network call from the
model path; no transcript persists; the app's existing flows are unchanged.

**Tests.** Unit tests with a stub generator (the model itself is not unit-tested); validator
adversarial cases; availability matrix; token-budget estimator; UI test on a simulator with a stub.

**Security.** On-device only; explicit opt-in; no health fields in the projection by default;
injection fixtures.

**Exclusions.** No PCC, no cloud fallback, no chat, no Siri, no write.

### INT-4b — On-device training chat (delivered 2026-11-15)

**Status.** **Complete (2026-11-15).** The app has a dedicated Chat screen reached from Progress, a
separate default-off consent toggle, suggested prompts, non-streaming answers, a sources line per
reply and a session-only transcript (leaving the screen clears it). The five tools are registered
for chat with a 5-to-3 fallback on a context overflow; the answer is checked against the envelopes
the tools actually returned: an ungrounded digit gets one corrective retry and, if it survives, a
visible "Unverified numbers" warning. Session details resolve the most recently completed session
when the model has no id. The manual device
matrix passed: weekly review, overview, progression, session details without an id, readiness,
refusal of plan/medical prompts, and transcript clearing. No UI test by owner decision.

**Scope.** A multi-turn chat in the app over the on-device Foundation Models, using the read-only
capability tools and the REST envelopes. The athlete can ask follow-ups about the current week,
the overview, a lift, a session or readiness. The model chooses which facts to fetch; the client
never computes a training metric (INT-14's labelled estimate block is model output shown beside the
authoritative value, and no rule reads it). Suggested questions, a compact context budget and
per-answer grounding are part of the work. The transcript is session-only by default: leaving the screen or force-quitting
the app loses it.

**Dependencies.** INT-4; a physical Apple Intelligence device; no backend change.

**Acceptance.**
- Every digit in an answer is checked against the fetched facts. An ungrounded digit triggers one
  corrective retry; if it survives, the answer is shown with an "Unverified numbers" warning, never
  silently accepted. Number words are prose and are not treated as claims.
- Questions outside the facts (medical advice, plan changes, other athletes) are refused plainly.
- Multi-turn context stays within the model window: tool results are trimmed, old turns are
  trimmed to the most recent ones, and a context overflow is a clear message, never a raw token
  count.
- The five tools are registered only when the context budget allows; the single-shot explanation
  path is unchanged and still does not register them.
- No writes, no prescription, no medical advice, no network from the model path, and no persisted
  transcript by default. Raw readiness may be used on-device only if the app already has it.
- Injection fixtures: instruction-like text inside facts cannot change the answer or widen the
  grounded-number set.

**Tests.** Stub tool provider and generator; grounded and ungrounded answers; tool selection and
result trimming; context-budget trimming; refusal cases; injection fixture. No UI test is required
by the owner.

**Exclusions.** No Siri AI Developer Preview, no PCC/cloud fallback, no server narration, no write,
no new analytical capability, and no INT-5 work.

### INT-4c — User-selectable model: on-device or Private Cloud (withdrawn 2026-11-24)

**Status.** Parked 2026-11-15 (PCC needs the managed
`com.apple.developer.private-cloud-compute` entitlement and Apple's eligibility approval).
**Withdrawn on 2026-11-24 at the owner's request:** PCC will not be integrated, no entitlement will
be sought, no model picker is added and no Private Cloud path exists in the app.

**Record.** The model surface stays on-device (Apple Foundation Models) or the existing DeepSeek chat
path; there is no third choice and nothing to switch. The earlier scope — one app-wide model setting,
the disclosure line, the availability/capability spike, the error mapping and the two-model device
matrix — is not planned work and must not be picked up without a new owner request.

### INT-4d — Chat with an external model via API key (DeepSeek; delivered 2026-11-15)

**Status.** **Complete (2026-11-15); manual device acceptance passed.** Direct from the iPhone; no
backend change. Chat only.

**Scope.** **Chat only.** The weekly and overview explanations remain on-device and never use the
external model. A Settings **Chat model** choice offers On-device (default) or DeepSeek. When
DeepSeek is selected, the app calls `https://api.deepseek.com` with model
`deepseek-chat` using an API key stored in the Keychain. The conversation, facts and tool
results are sent directly from the iPhone to DeepSeek. The adapter uses the OpenAI-compatible
`/chat/completions` API with a tool loop over the same five read-only capabilities: at most four
tool rounds, non-streaming, session-only transcript, sources line, and the existing soft number
verification.

**Privacy and key handling.** One-line disclosure: “DeepSeek receives your question and training
facts; the key is stored in this iPhone's Keychain.” No server proxy, no key in UserDefaults, logs,
the repository or iCloud Keychain; device-only accessibility. **No silent fallback** to on-device —
that would change the data boundary. An external failure stops with a message and the user can
switch back. On-device remains the default.

**Settings.** Secure key field with Save/Test/Remove. A minimal validation request proves the key;
401 shows “invalid key”, and the key is never echoed. Model defaults to `deepseek-chat`; a
different model id is allowed only if it supports tool calls, otherwise chat refuses with a clear
message.

**Errors.** 401 invalid key, 429 rate limit, 5xx/transport unavailable, malformed response, tool
execution failure. Short messages, no retry loop, no fallback.

**Acceptance.**
- On-device stays the default; the external model applies to Chat only; explanations are unchanged.
- The key is stored in the Keychain, never logged or persisted elsewhere; Remove works.
- Chat uses the five tools and returns grounded answers with sources; an ungrounded digit gets the
  existing retry and “Unverified numbers” warning.
- No request is made without a key; invalid keys fail clearly.
- The transcript is session-only; prompts, answers and keys are not persisted.
- Device test with the owner's key; simulator tests use a mocked HTTP transport.

**Tests.** Mocked HTTP: request shape, bearer header, tool-call round trip, final answer, 401/429/500,
malformed JSON, four-round cap and history budget. Keychain wrapper test with a test service. No UI
tests (owner).

**Out of scope.** Explanations and the weekly review, backend proxy, PCC, streaming, generic
providers, cost dashboard, cloud fallback, any write.

**Estimate.** Medium: HTTP client, tool loop and key UX; no server work.

**Implementation note.** The client and tool loop are in `DeepSeekAPI.swift` and
`DeepSeekChatGenerator.swift`; the Keychain store and Chat model picker are iOS app code. The
simulator tests cover the HTTP shape, bearer header, tool round-trip, 401/429, malformed JSON, the
retry/warning path and the missing-key state (6 DeepSeek tests; 38 chat-related tests in total).

### INT-4e — Plan-aware chat and suggestions (delivered 2026-11-15)

**Status.** **Complete (2026-11-15).** Backend routes are deployed; the owner confirmed both
providers on the iPhone. A deterministic prescription card, built from the fetched envelope, shows the exact date,
session type and every item, so model prose abbreviation or a confused date no longer hides the
prescription.

**Scope.** A default-off **“Include plan and prescription data”** toggle in Chat adds three
read-only tools: `prescription`, `programme_summary` and `adherence`, alongside the five existing
ones. This applies to on-device and DeepSeek chat. The backend exposes the same capabilities over
three additive iOS routes (`/intelligence/prescription`, `/programme-summary`, `/adherence`).

- Prescription accepts a date (`YYYY-MM-DD`) or a prescription id; empty asks for the current
  prescription.
- Programme summary accepts a date; block weeks default to 4.
- Adherence accepts weeks or a date; default 12 weeks.

**Suggestions.** The model may suggest changes, including medical considerations, with no refusal
guard. Suggestions are a separate structured field, rendered in a labelled block: “Suggestion — not
applied. Not medical advice.” Numeric suggestions are proposals and are exempt from the data-claim
grounding. The factual answer keeps the existing soft verification (digits, one retry, then the
unverified warning). No suggestion is applied; the deterministic engine remains authoritative.

**On-device capacity.** The physical-device probe reported `contextSize=8,192`, tool calling and
guided generation true. The base five, plus prescription, plus all three plan tools passed; eight
tools with four history messages and 60 fact lines also passed. Plan tools use compact projections
so a multi-item prescription or a 12-week adherence payload is not truncated.

**Acceptance.**
- Flag off: chat behaves exactly as before.
- Flag on: chat explains the current or dated prescription, programme state and adherence.
- Suggestions render separately, are clearly proposals, and are never applied.
- Factual digits remain grounded; suggestion digits do not trigger the unverified warning.
- Both providers inject plan facts only on success or partial success; total failure stops with a deterministic message.
- Projections preserve no_data, missing reasons, limitations and truncation, and render absent numbers as n/a.
- A context overflow retries with empty history.
- Prescription answers use a larger output budget so every item can be listed.
- Each answer offers a “Show raw data” disclosure with the exact facts used.
- Tests: plan-tool registration, tool execution, structured suggestion parsing and message carrying,
  grounding separation.

**Tests.** 54 chat-related tests pass, including typed plan failures, no-data projections, natural-
language plan intent, plan-fact injection, today/yesterday resolution, the plan card and raw-output
inspection. The backend route tests pass (12).

**Open.** None blocking. Optional follow-up: shorten the model prose when a prescription card is
shown.

### INT-5 — Backend LLM narrative and multi-tool integration

**Implementation status (2026-11-15): delivered.** The narrate CLI and web view explain any
registered capability through the existing Null/OpenAI-compatible provider, validate the JSON
against the envelope facts with advisory number warnings, and record a run trace. Daily token
budget, a ten-capability evaluation harness, MCP parity and Phase 1b selector retirement are done.
Multi-tool orchestration was retired on 2026-12-05 at the owner's request; **INT-6b** delivered the
adopted bounded version (up to two on-demand fetches through structured JSON). INT-5 itself remains
one capability per call.

**Scope.** `intelligence/model/` orchestration, `NarrativeProvider` with `NullProvider` and the
existing OpenAI-compatible adapter, `IntelligenceClient` (`InProcessClient` / `MCPClient`), JSON
output contract and validator, `run`/`run_event` trace, cost budget, CLI command
(`strength-coach intelligence narrate --capability NAME --payload JSON [--json]`), and the
evaluation harness. No new public endpoint.

**Dependencies.** INT-3; INT-2 parity test; Phase 1b selector retirement recommended first
(`DEC-LLM-14`) so there is exactly one model surface.

**Files/repos.** Backend: `intelligence/model/*`, `cli.py` command, `tests/intelligence/`,
`tools/intelligence_eval.py`; `docs/LLM-INTEGRATION-PLAN.md` pointer; `ROADMAP.md` status.

**Acceptance.** With provider null, the command reports unavailable and exits non-zero; with a
configured provider, the narrative is grounded in the fact pack; the validator rejects invented
numbers and unknown evidence ids; the trace records versions and tokens; a per-day budget stops
calls; no output is stored as a training artifact.

**Tests.** Grounding, injection, provider failure, timeout, malformed JSON, budget, trace fields,
in-process/MCP parity.

**Security.** Field-level outbound inventory completed before enablement; provider disclosure in the
CLI/settings; keys never logged.

**Exclusions.** No autonomous multi-step agent loop, no write, no new endpoint, no prompt stored in
the repository with personal data.

### INT-6 — Conversational Training Intelligence (closed 2026-11-15)

**Implementation status (2026-11-15): closed.** The Programme Intelligence Chat view posts up to 20
session-only turns to `POST /api/intelligence/chat`; the server supplies a fresh seven-capability
fact dossier, with advisory number warnings, source capabilities, daily budget and no write. The
recent-ten-message window, 18k dossier cap, separate suggestions block and four-case multi-turn
matrix are delivered. **Model tool calling is deferred/closed**: the provider stalled on it.
**INT-6b (2026-12-05)** added up to two on-demand fetches through structured JSON — not the
tool-call protocol — so answers can reach one session's detail, a prescription's items, a readiness
window or the full weekly review. Streaming is closed by decision (see INT-6b). Chat tokens are
persisted in `run.llm_tokens` and count against the daily budget.

**Status.** The iOS multi-turn surface is delivered as INT-4b (2026-11-15); the model choice INT-4c
was withdrawn on 2026-11-24 (PCC will not be integrated). This phase covered the server/web
conversation only.

**Scope (historical).** A web chat panel over the read-only capabilities, with an explicit context
budget, turn cap, and a hard rule that answers use only facts in the supplied snapshot.

**Dependencies.** INT-5. The iOS surface is INT-4b; INT-4c was withdrawn. Transcript retention is session-only; no
server transcript is stored.

**Files/repos.** Optional web panel; server conversation orchestration. The iOS `ChatView` is no
longer part of this phase.

**Acceptance.** Answers cite fact keys; asking for a prescription change produces a refusal and a
pointer to the existing prescription flow; context stays under budget across 10 turns; no transcript
is uploaded; the surface can be disabled.

**Security.** Prompt injection through prior turns; no tool-result text is treated as instruction;
retention decision recorded.

**Exclusions.** No memory across sessions, no proactive messages, no write.

### INT-6b — One fetch per chat turn (server; delivered 2026-12-05)

**Implementation status (2026-12-05): delivered.** The chat answer call may now return
`{"fetch": {"capability": NAME, "payload": {...}}}` instead of an answer, and the server executes
exactly one such request before asking again. This is structured JSON output, **not** model tool
calling: the provider stalled on the tool-call protocol (INT-6), and a JSON object is a path the
project already validates.

**Why.** The dossier blocks are capped at 2,400 characters, so drill-down has no facts to answer
from: one session's sets, a day's prescription items, a readiness window. Compaction proved the cap
cannot be raised by prefetching — the seven envelopes total ~90k characters.

**Scope.** `intelligence/model/chat.py`: a five-capability menu (`get_weekly_review`,
`get_session_details`, `get_prescription`, `get_readiness_history`, `get_adherence_analysis`), a
12-row session index so a
session request can name a real id, request validation through the existing capability parsers, and
the fetched block replacing its compacted twin so one capability never appears twice. No new
endpoint, no client change: `tools` already lists the capabilities that produced facts.

**Acceptance evidence.** A refused, invalid or failed request falls back to the dossier answer in
the same turn; up to two fetches run, a repeat of the same capability and payload is not
re-executed, and the menu is withdrawn at the cap; every call is charged to `run.llm_tokens` (the
worst case is three calls); the session index carries ids but never enters the answer facts. Measured on the ODROID against the live
database: an ordinary turn is one call; a drill-down is two calls, 20 tokens, and the fetched block
present in the second prompt. Tests: `tests/test_intelligence_chat_fetch.py` (six cases) and a
drill-down case in the chat eval matrix.

**Live evidence (2026-12-05).** Against `deepseek-chat`: the model fetched 3 of 3 drill-down
questions and none of 5 ordinary ones, but only after two prompt defects were found and fixed — the
fetch was offered only in the user prompt while the system prompt said to abstain, and the compacted
marker was narrated rather than acted on. A fetched block also needed its own budget: at the dossier
2,400 characters the prescription fetch returned a count and no items.

**Cost.** The menu and index add ~2.7k characters to every turn (~700 tokens) whether or not a
fetch happens. An ordinary turn is ~6.7k tokens; a fetched turn 12–14k.

**Chaining (2026-12-05).** The bound is two fetches, not one: a chain the model cannot avoid —
find the session, then read the prescription it was measured against — needs both, and the worst
case is three model calls (~21k tokens measured). A request for the same capability and payload is
answered rather than re-executed; two fetches of the *same* capability with different payloads (two
readiness windows) are kept side by side, each carrying the request that produced it. Verified
against `deepseek-chat`: "was my session as hard as prescribed" fetched the session and the
prescription (3 calls, 21k tokens, ~24 s); "compare readiness around my last deload" fetched the
weekly review and readiness (3 calls, 21k tokens) and correctly abstained when no deload date was
recorded.

**Exclusions.** No chaining beyond two fetches, no write, no streaming, menu fixed at five
capabilities.

**Closed: streaming (2026-12-05).** Decided against, not deferred. The answer is a JSON envelope
validated *after* it arrives: every digit is checked against the facts and malformed output is
rejected. Streaming would display prose that has not been validated and cannot be retracted, which
conflicts with the rule that the model never shows an unverified number. Revisiting it means
changing the answer format and the validation boundary first, and nothing here asks for that.

**Accepted limitations by design (2026-12-05).** These are not gaps awaiting work; they are the
shape the phase chose, recorded so they are not reopened as if they were oversights.

1. **No iteration beyond two fetches.** Each additional step is another full prompt (~6.7k tokens)
   and a round trip, and two covers the chain that actually occurs: identify the session, then read
   what it was measured against. A longer chain is a different design, not a missing feature.
2. **No memory of fetched facts across turns.** The transcript is session-only and nothing is
   stored, so every turn is rebuilt from the current snapshot. A follow-up fetches again rather
   than reusing what the previous turn already read — re-fetching is the price of the no-store rule,
   and it also keeps a stale block from outliving a data change.
3. **No deterministic router.** The model decides whether a fetch is needed. A rule-based router
   would have to anticipate the phrasing of every question, and the dossier answers the common ones
   without it; the model's judgement is the routing policy.
4. **Sequential round trips only.** Fetches are never issued in parallel: the second request usually
   depends on what the first returned (the weekly review names the session, which is then read), and
   the daily budget is charged per call.

**Delivered 2026-12-05: the two cheap weekly-review query wins.** The analytics readiness state is
memoised for one review scope and `metric_definition` is loaded once per series instead of once
per day. The weekly review fell from 1,023 → 541 ms direct and 896 → 623 ms MCP HTTP p95.

**Delivered 2026-12-05: the readiness per-day prefetch.** `compute_series` now reads the merged
day rows, contexts, overrides and effective registry rows once for the whole series. A weekly
review issues 79 queries instead of 119 (readiness rows 8 → 3 per build, context/override 6 → 1,
registry 12 → 2). Wall time was unchanged (~548 ms direct, within noise of 547 ms), so this is a
database-load reduction, not a latency win; no further readiness query work is planned.

**Closed 2026-12-05: menu widening.** The fixed five-capability menu is the adopted scope, not a
gap. No evidence of a failing question was recorded (chat turns are not traced), and widening
speculatively was explicitly excluded. Reopening it needs a real question that the menu could not
answer and a new decision; there is no backlog entry for it.

**Closed 2026-12-16: portfolio submodule pointer.** On the owner's consolidation instruction,
the portfolio records the published `development` tips of the backend and iPhone repositories in
one commit. No follow-up remains open in this phase.

### INT-7 — Siri, App Intents and Shortcuts (stable APIs only)

**Scope.** Three read-only intents (`TrainingOverviewIntent`, `ExerciseProgressionIntent`,
`WeeklyReviewIntent`) with `AppShortcutsProvider` phrases, entity/parameter types for the exercise
and week, and dialog + snippet presentation. Optionally a fourth intent that opens the existing
review screen.

**Intent set and defaults (2026-11-15).** `TrainingOverviewIntent` also answers the last-workout
question ("how long was my previous workout"); a dedicated `LastWorkoutIntent` is added only if the
overview facts turn out not to carry a per-session duration. Entities indexed for Spotlight are
exercises only; completed sessions are not indexed, so history stays out of system search. Both are
defaults pending an owner override.

**Dependencies.** INT-3 (data), INT-4 optional. Independent of INT-5/6.

**Files/repos.** A new shared package product **`StrengthIntents`** (intent types, entities and the
envelope→entity adapter; no SwiftUI), linked by the **phone target** in INT-7. `AppShortcuts.swift`
and the snippet views stay in the app; tests sit with the module.

**Acceptance.** Each intent works from Shortcuts and from Siri's existing App Intents support; no
read-only intent can write; unauthenticated/offline states produce a clear dialog; a read-only intent
does not start a workout (start and finish live in INT-7b); the §7.6 readiness items 1–2 hold and are
unit-tested (intent, parameter and entity-property metadata, plus Spotlight indexing).

**Tests.** Intent unit tests with a stub adapter; shortcut phrase validation; a manual device check
recorded in `DEVICE-ACCEPTANCE.md`.

**Security.** Dialogs may speak and show any number the envelope carries — the owner removed the
"no health data in dialogs" rule on 2026-11-15 — but a dialog adds no interpretation beyond those
facts, and the snippet shows the same values. No onscreen entity donation in MVP; no preview API symbol
before the adoption pass.

**Forward compatibility (2026-11-15).** INT-7 is the phase that decides how cheap a future Siri AI
adoption is. Build it to §7.6: complete intent, parameter and entity-property metadata, `IndexedEntity`
Spotlight indexing, snippet views that a `CardSnippet` can host, and `perform()` with no side effects.
The preview requirements — `@AppIntent(.tool)`, a `Skills.skillsbundle` of `SKILL.md` files,
`CardSnippet`, `SiriEvaluations` — were added in one pass once iOS 27.3 was installed on the
owner's device: raise the deployment target to 27.3, or keep 27.0 and wrap the additions in
`@available(iOS 27.3, *)`. No compile gate, feature flag or dual code path is built now. Adoption
still re-runs the `ADR-INT-011` gate (terms, fee/quota, device spike).

**Watch rollout (2026-11-15, option B).** The intent code is shared from day one, but the watch target
is **not** linked in INT-7: `StrengthIntents` reaches `StrengthWatch` in 7b-3, together with the
Action-button intents, so both get a single watch acceptance run. The server needs no change — the
intelligence routes authenticate any device principal and carry no watch gate — and the watch surface
is dialog-only (no screens; history and progress stay on the phone).

**Exclusions.** Siri AI Developer Preview, app skills, onscreen awareness, cross-app actions,
conversational Siri, and any fee-bearing Apple-hosted path. The readiness in §7.6 is in scope; the
preview itself is not. Revisit only after it ships to customers, Apple publishes its terms, and a new
ADR approves it.

**Implementation status (2026-11-15): delivered except the device checks** on iOS branch
`feat/int-7-intents`. Shipped in two commits: the shared `StrengthIntents` package product (provider
protocol and registry, `ExerciseEntity` with `IndexedEntity`, four digests, formatters) and the four
intents (`TrainingOverviewIntent`, `LastWorkoutIntent`, `ExerciseProgressionIntent`,
`WeeklyReviewIntent`) declared in the app target as thin shells. Each intent returns a snippet card
and a dialog; the cards are pure value-in SwiftUI views, so a `CardSnippet` can host them after the
27.3 adoption pass. `scripts/check-shortcut-phrases.sh` runs from `scripts/ci.sh` and fails a phrase
that lacks the app-name token. Eleven unit tests pass (digests, entity query, snippet rendering,
metadata presence). Verified: App Intents declared in a package product still emit metadata
(`StrengthIntents.appintents` merges into `StrengthApp.app`), phone and watch builds are clean, and
the package stays SwiftUI-free for the watch in 7b-3. The average-duration intent agreed on
2026-11-15 is delivered too: `AverageSessionDurationIntent` takes `weeks` (1–52, default 4), passes it
to `overview(windowWeeks:)`, and speaks the `attendance.duration` aggregate with its sample size and
the measured subset. Days are not supported: the capability's only window parameter is weeks.
Two literal phrases cover the fixed windows a phrase can match ("... over the last 12 weeks"), because
an App Shortcut phrase cannot carry a free-form number.

**Closed 2026-11-15**, owner-confirmed on the physical iPhone (Release build at `0697889`): every
read-only phrase routes to the app and answers, and the snippets render. Two items were not passed
in `StrengthApp/DEVICE-ACCEPTANCE.md`: **Spotlight** did not surface the donated exercises on the
owner's device — **closed 2026-12-05 as not pursued**; the index remains best-effort and no
Spotlight tap support is planned (`URLRepresentableEntity` is not implemented). The offline/unpaired
dialog was not exercised. An arbitrary "last N weeks" phrase still needs an enum plus
`AppShortcutParameterPresentation`.

### INT-7b — Workout lifecycle surfaces: Action button, HomeKit scenes and Shortcuts (owner-requested 2026-11-15)

**Scope.** A *local* surface layer around the existing session lifecycle — Action button, HomeKit
scenes and user Shortcuts — on iPhone and watch. It is not an intelligence capability and adds no
training policy. Delivered as three slices, cheapest first.

**Boundary.** These intents are entry points: they **call** the existing start and finish operations and
never redefine them. Session semantics — what counts as started, when a session is finished, sRPE
validation, offline journaling and replay, device ownership and abandonment — stay in the session
engine and the server (`ADR-INT-018`).

**Channels.**

1. `StartWorkoutIntent` in the watch app, so an Apple Watch Ultra Action button
   (**Settings > Action button > Workout > StrengthApp**) starts the workout.
2. An end-workout `AppIntent` **donated as the Action button's next action** while a session is
   active, so a second press ends it. Apple defines no `EndWorkoutIntent` protocol; donating an intent
   sets the next action, only one exists at a time, and re-donating replaces it.
3. Two user-selected **HomeKit scenes** — one on start, one on end — executed by whichever device owns
   the session (phone or watch) through `HMHomeManager` and
   `HMHome.executeActionSet(_:completionHandler:)`.
4. Two user-selected **Shortcuts**, one on start and one on end, run by the phone through the
   documented `shortcuts://run-shortcut` URL. **Phone-only:** `UIApplication` does not exist on
   watchOS and Apple documents no watch-side equivalent, so a watch-owned session has no shortcut
   channel.

**Dependencies.** The Phase 6 watch session engine (start, finish, HealthKit authorization, exactly one
HealthKit save) and the phone's session path. Independent of INT-3, INT-4 and INT-7's read-only intents.

**Files/repos.** iOS/watchOS: `StrengthApp/Intents/`, `StrengthWatch/`, `StrengthApp/Home/`
(scene picker and executor), tests. The Action-button intents are compiled **into the watch app**:
Apple forbids implementing them in an `AppIntentsExtension`.

**Facts (2026-11-15).**

- `StartWorkoutIntent` is a protocol (watchOS 9+, iOS 16+): `title`, `suggestedWorkouts`,
  `workoutStyle` as a `@Parameter` over an `AppEnum`/`AppEntity`, `displayRepresentation` and
  `perform()`; `invalidateSuggestedWorkouts()` refreshes the list. The system allows **30 seconds** to
  start an `HKWorkoutSession` and return success.
- `PauseWorkoutIntent`/`ResumeWorkoutIntent` are the Action + Side button pair; they need a pausable
  session engine, which strength training does not have — **excluded** (decided 2026-11-15).
- `HMHome.executeActionSet` is iOS 8+/watchOS 2+. HomeKit needs the `com.apple.developer.homekit`
  entitlement plus `NSHomeKitUsageDescription` and the user's authorisation. Scenes are `HMActionSet`
  values read from the user's homes; the app never invents one.
- HomeKit's own automations trigger on accessory, time and people events, not on a third-party app
  event, which is why the app executes the scene itself.
- `shortcuts://run-shortcut?name=<name>&input=text&text=<text>` is the only public way to run a
  shortcut from another app; `UIApplication.open` hands it to the system and **foregrounds Shortcuts**.
  No API executes a shortcut programmatically, and `RunSystemShortcutIntent` (iOS 27) is widget-only —
  Apple: it "doesn't provide functionality in other contexts". Success from `open` means the URL was
  accepted, **not** that the shortcut ran: there is no completion signal and no error to report.

**Slices.** Three reviewable slices, in this order. The shared facts above apply to all of them.

**Slice 7b-1 — Automation executor and user Shortcuts (phone).** One `WorkoutAutomation` service that
observes the phone's session start and end transitions, holds the per-event choice (at most one
Shortcut), fires the URL after the transition is committed, dedupes by session id plus event, and
isolates failure. No HomeKit or watch work.

*Owner decisions 2026-11-15.* Both events are wanted (start **and** end). There is **no separate
on/off switch**: a filled-in shortcut name means the channel is on, an empty field means it is off.
**Nothing is passed to the shortcut** — no session data, no duration, no text; the shortcut runs with
no input at all.

*Acceptance.* A configured shortcut fires at most once per event; an empty field does nothing; a
missing or renamed shortcut, and a refused URL, are invisible to the session; no training data is
passed; the service is unit-tested against a URL-open stub.

**Closed 2026-11-15**, owner-confirmed on the physical iPhone. `WorkoutAutomation` holds the
per-event name in `UserDefaults`, dedupes by `sessionID + event` with a bounded fired log, builds
`shortcuts://run-shortcut?name=…` with no input, and swallows every failure. It is called after the
phone commits a start, a finish (online or queued offline) and an abandonment; a refused URL clears the
dedupe entry so a later transition can retry. Settings gained a "Workout automation" section with one
field per event and two test buttons. Six unit tests cover fire-once, separate channels, empty = off,
per-session firing, refusal retry and the URL shape. The physical checks are listed in
`StrengthApp/DEVICE-ACCEPTANCE.md`; the owner confirmed all six physical checks on 2026-11-15, so
the slice is closed.

*Why first.* It is the cheapest real channel and it proves the trigger, ordering, dedupe and failure
isolation that 7b-2 and 7b-3 reuse.

**Slice 7b-2 — HomeKit scenes (phone and watch).** The `com.apple.developer.homekit` entitlement and
`NSHomeKitUsageDescription`, `HMHomeManager` authorisation, a picker limited to the user's homes, and
execution through `executeActionSet` by whichever device owns the session.

*Owner decisions 2026-11-15.* The HomeKit capability is confirmed enableable on **both** App IDs — the iOS app and
the watch app. The watch
does **not** get its own scene picker: it takes the selection **from the phone over WatchConnectivity**
(option b), keeping one place to choose scenes.

*Implementation notes.* Both App IDs need the capability — the iOS app and the watch app — with the
usage string in both Info.plists. The phone pushes `{homeID, startSceneID, endSceneID}` on change and
on watch activation; the watch uses the last-known mapping, and if it has none it runs no scene rather
than guessing. Scene identifiers are `HMHome.uniqueIdentifier` + `HMActionSet.uniqueIdentifier`, kept on
the device and never sent to the server. Ordering is scene first, then the Shortcut (which foregrounds
Shortcuts). A missing home, a deleted scene or denied authorisation skips silently and is logged; the
workout is never blocked.

*Acceptance.* The start scene runs once on the owning device and the end scene once on finish or
abandonment; a HomeKit failure (denied, home removed, scene missing) never blocks the record; scenes
are off by default; only `HMActionSet` values from the user's homes are used; no scene, home or
accessory identifier leaves the device.

*Depends on.* 7b-1's executor interface.

**Implementation status (2026-11-15): phone half delivered.** The HomeKit entitlement and
`NSHomeKitUsageDescription` are in the app and the watch targets; `HomeKitSceneRunner` in
`StrengthCore` lists scenes from the user's homes and executes one through `executeActionSet`, waiting
for the first homes update and failing silently. `WorkoutAutomation` now runs channels in order — scene
first, then the Shortcut — with a separate fired key per channel, so a refused scene does not consume
the Shortcut's turn. Settings gained "Home scenes": one picker per event (`SceneSelection` as JSON in
`UserDefaults`), a test button each, and a reload button. Ten unit tests cover ordering, once-per-event,
retry and the selection codec.
**Watch half delivered 2026-11-15.** The mapping rides in `WatchCredentialContext`
(`startScene`/`endScene` as encoded `SceneSelection`), so the existing credential channel carries it
without a second message type; the phone re-sends the context when a scene changes. The watch stores it
in `WatchSceneAutomation` and runs the scene from `WatchExecutionController` after a successful start,
after a finish that recorded a finish intent, and after a discard — once per session and event, with the
same last-known fallback and silent-skip rules. Phone and watch builds are green and 387 tests pass.
**Closed 2026-11-15**, owner-confirmed on the physical iPhone and Watch; the checks are recorded in
`StrengthApp/DEVICE-ACCEPTANCE.md`.

**Slice 7b-3 — Action button and watch Siri (watch).** `StartWorkoutIntent` compiled into the watch app
with `suggestedWorkouts` and the 30-second start budget, the end intent donated as the button's next
action and re-donated as the session state changes, and `StrengthIntents` linked into the watch target
so watch Siri answers the three read-only questions from INT-7 (dialog-only, no screens).

*Acceptance.* A first press starts the configured workout, a second press during the session ends it,
the donation reflects finish and abandonment, watch Siri answers the three read-only questions, and the
physical-watch checks are recorded in `DEVICE-ACCEPTANCE.md`. The intents are compiled into the watch
app, never an `AppIntentsExtension`.

*Independence.* Does not need 7b-1 or 7b-2; it can run in parallel.

**Tests.** Intent and donation-state unit tests; executor, dedupe and scene-selection tests with stubs;
a device matrix on phone-only, watch-only and both.

**Security.** Scenes can unlock doors, so: explicit opt-in, no execution without a confirmed session
transition, no model- or Siri-supplied scene name, no scene execution from a stale donation, and the
device token stays in the app. The scene mapping lives on the device, not in the repository. A Shortcut
is arbitrary automation and can do anything the user could do by hand, so it is off by default, named
by the user, receives **no training data** unless the owner opts in to a fixed string, and is never
verified or retried.

**Exclusions.** No redefinition of session semantics — the boundary above, not a §1.2 prohibition,
is what bounds this phase. No pause/resume, no accessory-level control beyond a scene, no watch-side
shortcut execution, no arbitrary URL execution, no HomeKit data in the intelligence layer, no server or
MCP involvement.

**Decided (2026-11-15).** `PauseWorkoutIntent`/`ResumeWorkoutIntent` are **excluded**, not mapped: a
rest timer is not a pause, and the session engine has no paused state. The Action + Side pair therefore
does nothing in this app. No open question remains in this phase.

**INT-7c — Shortcuts can start and finish a workout (owner request 2026-11-15).** The Shortcuts app
gets a `StartWorkoutShortcutIntent` and a `FinishWorkoutShortcutIntent` on the phone, and reuses the
watch's two Action-button intents. Start behaves like the Action button: a ready plan starts and the app
lands on the active workout; with nothing requested it says to request one and opens the app. Finish
never finishes anything — it opens the surface where sRPE is recorded (the phone's active workout, the
watch's finish sheet), exactly like the Action button's second press. No new entitlement, no server
change, and the same read-only-to-training-data boundary: these intents only call the existing start
and finish paths. **Closed 2026-11-15**, owner-confirmed on the iPhone and the Watch.

**Closed 2026-11-15**, owner-confirmed on the physical Watch. The watch target links
`StrengthIntents` and registers a watch-side provider over its own device credential.
`ActionButtonStartWorkoutIntent` (one `Strength` style, `suggestedWorkouts`, the 30-second start
budget) starts the plan the phone already requested for the watch and answers "Request a workout on
your iPhone first" when there is none. `ActionButtonOpenFinishIntent` is donated as the button's next
action after a successful start and, per the owner's choice, only brings the session forward — it never
finishes, so sRPE is still entered by hand. Four read-only intents and a watch-local
`AppShortcutsProvider` give watch Siri the same answers as the phone, dialog-only.

### INT-8 — Controlled plan review and recommendations (closed 2026-11-15)

**Owner decision (2026-11-15): closed.** No concrete question justified the phase, and read-only
explanation is already covered by the weekly review, the overview and INT-5. No scope is scheduled,
no code was written, and the phase does not reopen without a new owner request and a named question.

**Historical scope (not pursued).** A read-only "programme review" — what the plan is doing and why,
what the evidence suggests, what to discuss with the deterministic engine — without any proposal or
write. It was gated on the INT-3/INT-5 evaluation and owner approval because it sits close to advice.

**Exclusions retained.** Structured proposals, approval flows and any write remain outside this
workstream. `DEC-LLM-09` was withdrawn on 2026-11-17; any future write path needs a new decision.

### INT-9 — Siri AI adoption pass (implemented and device-accepted 2026-12-05)

**Status (amended 2026-12-05): implemented and device-accepted.** The 27.3 build, the read-only and
write intent surfaces, the skills bundle, the Spotlight entity index and the `SiriEvaluations` suite are
on `development`; the `siri-intelligence` branch was merged there and deleted on 2026-12-05, which the
owner approved. The owner
confirmed the manual and Siri-spoken acceptance matrix on 2026-12-05, and the automated read-only suite
gates one canonical phrase per tool (6/6 on the physical iPhone). `ADR-INT-024` was accepted
2026-12-04. INT-14 (Phase 0) is delivered, and its labelled estimate contract is what 9c consumes. The
watchOS 27.3 target uplift was applied on 2026-12-05, which also lets the watch use the described
`ExerciseEntity`; the watch keeps answering its own App Shortcut phrases (re-verified 2026-12-05). The
client build, tests and device acceptance are detailed in
[`StrengthApp/docs/SIRI-AI-27.3-PLAN.md`](https://github.com/georgesdib/StrengthApp/blob/development/docs/plans/SIRI-AI-27.3-PLAN.md)
and its [acceptance record](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/17-int-9-siri-ai.md).

**Decision.** The owner's iPhone is the only Siri target, so its deployment target moved from 27.0 to
27.3, and the watch target followed to 27.3 on 2026-12-05; the preview symbols
are used directly, with no `@available` guards and no dual code path. The pass annotates the read-only intents in 9a and the write intents in 9b, adds Siri
write intents for the confirmed write contracts (with finish gated as described below), ships a skills bundle,
hosts snippets in `CardSnippet`, uses the 27.3 semantic Spotlight index, and adds a
`SiriEvaluations` suite. Python remains the only authority
for training numbers; Siri may quote the values in the intent result, never compute them — except
9c's dedicated labelled estimate (`ADR-INT-026`), which is never applied.

**9a — read-only adoption.** Tool annotations on the five read-only intents **only**: no training
mutation is discoverable by Siri in this phase, and start, open-finish and every write stay out until
9b accepts them. Metadata completeness; skills; `CardSnippet`; `URLRepresentableEntity` and semantic
Spotlight; evaluations. `perform()` stays side-effect-free for the read-only intents, except the
9c estimate intent, which is allowed one model call. Existing Shortcuts keep working independently of
the Siri tool surface.

**9b — write surface.** New intents for writes whose contracts are implemented and confirmed:
start a workout, log/correct/remove a set, record readiness (only when every registry field is
dictated; otherwise open the form), record a form rating, and accept/defer/dismiss a scheduled
deload. Each calls the same REST route as the app, with the same authentication,
idempotency, ownership and validation; no Siri-only path. Irreversible or ambiguous actions are read
back and confirmed; the watch remains phone-committed for execution writes. Multi-field setup that
cannot be expressed safely in one utterance (bulk import, profile editing) stays app-only; Siri opens
the app instead of guessing. Constraints, suitability, e1RM overrides/withdrawals and declared breaks
are web/CLI-only — no iOS route, no app surface — so they are not Siri candidates.

Two exceptions are gated:

- **Finish.** The existing `FinishWorkoutShortcutIntent` does **not** complete a workout: it opens
  the running workout so sRPE can be entered and Finish pressed. Keep that behaviour (relabel it as
  an open-finish action if the intent identity allows) and add a separate `FinishWorkoutIntent`
  that identifies the active workout, collects `session_rpe` 1–10 or an explicit
  `not_recorded: true`; `productivity` only when the athlete offers it; `duration_min` only when the
  athlete states it and the route supports it; `ended_at` and `pending_devices` are derived by the
  app, not asked; an optional note only when the athlete dictates it, read back before the write. It
  reads the proposed
  completion back, asks for confirmation, calls
  `POST /api/ios/v1/workouts/<id>/complete` and reports the authoritative result rather than
  reconstructing completion state locally. Do not reuse the existing intent's identifier for
  completion.
- **Symptom.** Dropped on 2026-12-01 at the owner's request. The app has no iOS symptom capture, so
  no authenticated iOS symptom route, client service, contract change or Siri symptom intent is
  planned; `POST /api/state/symptom` stays the web/CLI surface, unchanged.

**Write protocol (all intents).** No intent constructs a set identity from the conversation: it fetches
the active workout and resolves the phrase to a server-issued `set_id`, asks when several sets match,
reads the old and proposed values back, confirms a removal, and uses one idempotency key per logical
operation. Readiness is validated against the effective registry (required-one-of groups,
enabled/disabled metrics, scale and range, a stale schema, unknown versus missing fields) and opens the
form when voice cannot safely collect a required value. Prescription settings and in-workout
substitutions read the current effective values, present the result, confirm, submit through the
existing route, and read the effective values back. The full protocol is in the client plan §6.

The scheduled-deload intent uses the plan-request contract: `POST /api/ios/v1/prescriptions` with
`scheduled_deload_decision: {event_id, decision: accept|defer|dismiss, expected_decision_id}`; the
idempotency header is the operation identity. "Accept", "defer" and "dismiss" are attached to the
plan request the intent makes. The server also offers a standalone decision route (`POST
/api/ios/v1/deload/decision`, added 2026-12-09) and a separate postponement route (`POST
/api/ios/v1/deload/postpone`) that moves the deload week; the contract has **no defer date** field.
It must handle `409 confirmation_required`, `decision_changed`, `decision_already_final`,
`idempotency_conflict` and `deload_event_changed` without inventing a state.

**9b-2 — after the first cut (decided 2026-12-01).** Prescription settings and in-workout
substitution, both already on the app's routes: `POST /api/ios/v1/prescriptions` with `settings`
(minimum session and target minutes, session type, top-set intent, technique throttle), read back from
`GET /api/ios/v1/plans/current`; and `POST /api/ios/v1/workouts/<id>/execution` with
`change: substitution|addition`, read back against the frozen plan item. Constraints, suitability,
e1RM overrides/withdrawals and declared breaks stay web/CLI-only and are not Siri candidates; each
would need an iOS route and form first.

**9c — Siri estimate intent (`ADR-INT-026`).** A dedicated `ModelEstimateIntent` answers an explicit
estimate request by calling the app's configured model with the same facts, and returns the
authoritative value plus a **freshly generated** labelled estimate. There is no cache or reuse: a
prior chat/narration estimate is not looked up. It is the one read-only-facing intent allowed a model
call; timeout, no key or offline returns authoritative-only. The spoken label is best-effort; the
snippet and the app UI are the enforceable surfaces. The settled v1 parameter set is `e1rm_kg`
(exercise required, date optional), `readiness.score` (date optional) and `load_kg` (exercise
required, today only); every other estimate request opens the app. An unresolved exercise or field
asks a follow-up; free-form estimate questions stay in the app UI.

**Skills and numbers.** A `SKILL.md` is static guidance; it may not hardcode a load, e1RM, RIR, set
count, readiness verdict, gate or prescription. Spoken answers may state those values when they come
from the intent result. INT-14 (Phase 0, `ADR-INT-025`) is the labelled estimate channel: the model
may compute any number, but only inside `estimates[]`, never applied, always shown beside the Python
value with provenance. Siri consumes it through 9c's dedicated intent: fresh generation, no reuse or
cache; timeout/no-key/offline returns authoritative-only; the spoken label is best-effort because
Apple's model writes the final sentence, while the snippet and app UI are the enforceable surfaces.

**Acceptance.** The same questions answer through free-form Siri as through the shortcut phrases;
every implemented write intent round-trips against a device server with the app's own validation;
the skills
bundle validates at build time; `SiriEvaluations` pass on the device; Spotlight finds the entities and
opens the app; the 9c intent returns the authoritative value plus a fresh labelled estimate; timeout,
no key or offline returns authoritative-only and no cache is consulted; the deterministic path is
unchanged; no paid or expanded path is called.

**Why 27.3 was the gate.** The preview symbols exist only in the 27.3 SDK, Apple states the API may
change, and the owner had to install 27.3 before any of it could run or be accepted. The paid or
expanded path is out of scope and not planned; the free quota is the only path.

**Security and privacy.** No onscreen entity donation and no cross-app actions in this pass; no MCP
endpoint, token or tool catalogue is exposed to Siri; no skill may override determinism. Siri AI is
an Apple-hosted surface, so the privacy note enumerates the envelopes and write parameters an intent
may see. No intent carries a symptom or a clinical detail; a free-text note travels only when the
athlete dictates one for a finish or a form rating, and it is read back. The bearer token and
pairing credential stay in the app's API client and are never intent parameters. No new health data
class is added beyond the existing read-only envelopes. The note is approved (2026-12-01); it lives
in the client plan and ADR-INT-024, and at adoption it is also shown under Settings and in the client
user guide before a write intent is enabled. The 9c estimate intent sends the same facts to the
selected model under the existing model consent; the owner accepted OS Siri consent as sufficient,
with no extra in-app disclosure for Siri.

### INT-10 — Local daily reminder nudge (owner-requested 2026-11-16)

**Scope.** One user-configured time of day at which the app reminds the athlete about the day's training, in a short encouraging message that names one concrete fact from the read-only packages and prompts readiness entry. A tap opens the app — Today, or the readiness form when readiness is missing.
The precompute and scheduling are client-side. The cue is one read-only field on
`GET /api/ios/v1/today` (amended 2026-11-29, `ADR-INT-023`); it adds no write, new endpoint,
dependency or training rule. When a model runs at all it is the on-device Foundation Models model.

**Design.** The unit of work is *when the text is computed*: iOS freezes a local notification's content at scheduling time, so the app precomputes and schedules instead of waking at the configured time.

1. **Fact package.** Assembled in `StrengthCore` from data the app already holds: `TodayResponse` (readiness known or not, score, active workout) plus the issued plan — session label, exercise count, and the lead lift's sets, reps and load, named from the cached exercise catalogue. Nothing is recomputed; the client owns no metric and fetches nothing extra for the reminder.
2. **Message.** On-device generation through a dedicated two-field `@Generable` shape that reuses the narrative path's availability handling, as a short title plus one body line rather than the review shape. Numbers are allowed: a reminder is encouragement, not an explanation, so only the length is enforced here and `NarrativeValidator`'s number-grounding check stays on the narrative surfaces (owner decision 2026-11-16).
3. **Template.** A deterministic, fact-derived message is a first-class outcome rather than a silent
   fallback: it ships when the model is unavailable, Apple Intelligence is off, validation fails or the
   device is ineligible. No cloud model is reachable from this path by construction.
4. **Scheduling.** One-shot `UNCalendarNotificationTrigger`s at the configured local hour and minute,
   over a bounded horizon, all with their text precomputed, re-armed (cancel-all then rebuild) on app
   activation, readiness submission, workout end, configuration change and pairing change. A repeating
   trigger is not used because it would freeze one body forever.
5. **Silence.** The nudge is suppressed for a day whose session is already recorded, and dropped at
   workout end. A session executed only on the watch and never observed by the phone cannot suppress
   the same day; that is a design choice, not a defect — with remote push and a server-side scheduler
   excluded, the phone has no local signal to act on (2026-12-01).
6. **Time base.** `DateComponents` hour/minute, so a time-zone change or DST transition moves with the
   device instead of firing at a stale absolute instant.
7. **Privacy.** The body is written for a Lock Screen: it may name a movement, a load or a readiness
   fact the athlete already sees in the app, and never a symptom, a note, a clinical detail or a
   verdict. The notification payload carries no training data beyond the rendered sentence.

**Exclusions.** Remote push (APNs), a server-side scheduler, `BGAppRefreshTask` or any other
background-refresh mode, a Notification Service Extension, Live Activities, watch-app nudges,
snooze/repeat reminders, more than one reminder per day, and any use of the DeepSeek or PCC paths for
this surface.

**Acceptance.** Unit tests: horizon dates across a DST transition, suppression after a recorded
session, cancel-then-rebuild leaving exactly the intended requests, template determinism, an overlong
message rejected, numbers accepted in the body, and permission-denied handling. The nudge path has no provider
choice wired into it at all, so the external-model clients are unreachable by construction rather
than by test. Physical iPhone: delivery at the configured time, tap routing
to Today and to the readiness form, the action button logging readiness, silence after a completed
session, and no duplicate after re-arming. Simulator success is not device proof.

**Security.** No new credential, endpoint or data egress. The message is generated on device from data
the app already displays, so nothing crosses the network that did not already. The reminder time and
the message are local settings; they never enter the repository, the server, an envelope or a prompt
contract.

**Status.** **Accepted 2026-11-16** (decision 17, `ADR-INT-019`) at the owner's request.
**Implemented 2026-11-16** on the iOS client: the scheduler, the on-device composer and template, the
settings section, the shared authorisation helper and the tap routing are in place, with 18 automated
tests passing and the iOS scheme building. **Closed 2026-11-18** by owner decision: the remaining
physical-device acceptance (delivery timing, tap routing, Focus behaviour) was waived rather than run,
and the nudge shipped in StrengthApp v2.0 on 2026-11-18. The watch-only suppression behaviour above is a
recorded design choice, not a defect. The 2026-11-29 amendment adds one read-only server cue; no
write or migration. **Amended 2026-12-01:** the owner reports the reminder has been delivering
correctly in sustained use and closes the waived physical checks on that statement; the checklist was
not individually re-run; the watch-only behaviour is a design choice (see item 5).

**Amended 2026-11-29 — server-authored cue (`ADR-INT-023`).** The reminder and the Today
"Nudge" passage now use one read-only `coaching` object on `GET /api/ios/v1/today`:
`reason_code`, `title`, `body` and `valid_until`. The object is a projection of readiness,
the issued plan's notes and attendance; it is not a new training rule. The server chooses it
once (safety conditions first, then the session in progress, readiness, top set and
volume/attendance), and the client renders it without re-ranking. It is both the model's source
of truth and the deterministic fallback, so a failed or overlong model message ships the cue
instead of the old generic template. A later reminder reuses a cue only while its exact wording
stays true: `valid_until` is the cue's own day whenever it names today's plan or counts, and the
end of a period only for a genuinely stable weekly statement. The precompute/schedule, silence, on-device model and tap-routing rules
above remain unchanged. The earlier "no server call, endpoint, schema field" wording is
superseded by this amendment; no write, migration, credential or per-cue log is added.

### INT-11 — Explain the System (local knowledge; accepted 2026-11-16)

**Status.** Accepted 2026-11-16 (decision 18, ADR-INT-020); **implemented and closed 2026-11-16** with
the design consequences below. Hardening followed the audit: raw explain questions are no longer stored,
rejected index files are purged, citations use repository namespaces, source blocks are marked
untrusted, and index status reports every source including missing roots. Allowlist, chunker, incremental FTS5 index, knowledge CLI, retrieval, citation
checking, explain/status endpoints, background startup indexing and web/iOS Explain tabs are in place.
A 15-question evaluation is complete. Two retrieval boundaries are design consequences of a local,
docs-only index rather than open work (recorded 2026-12-01): programme-block answers can include
archive/contract material because the index covers the documentation corpus, and no direct outcome
evidence is cited for the reactive trigger counts because the corpus holds rules, not outcomes. The
owner closed the remaining device-acceptance and release-tag items on 2026-11-17 by decision: no
separate physical-device run was made and no dedicated tag was cut. Explain shipped in the backend
2.0.0 release and carried the iOS Explain tab in StrengthApp v2.0, both on 2026-11-18. No follow-up
context, web search or RAG is included.

**Goal.** Answer questions about how the system works — for example how readiness is calculated or
what evidence supports the injury-deload rule — from the project's own documentation, source code and
private personal notes and data. Answers cite the files they used. This is a personal-use surface; there is no
internet search and no web browsing.

**Corpus and allowlist.** A named allowlist with path and regex rules covers:

- canonical portfolio docs, plans, ADRs, contracts and rules YAML;
- backend Python and iOS Swift source, including test source files unless removed by the test
  exclusion list;
- all non-secret private notes and personal data under `private/`, including the private audits,
  baselines, evidence and athlete-state files; `private/eval/` remains test data and is excluded;
- personal details are in scope for this owner-only surface.

Tests are not individually allowlisted. A separate test exclusion list (path and regex) removes test
files that should not be indexed. Public fixtures, snapshots, generated output and test data are
excluded, as are build output, `.git`, `data/`, credentials, tokens, keys, `.env` and LLM
configuration files. Reviewed private evidence files are the exception to the generated-output rule:
they are included because the owner wants the personal analysis available. The secret scan is
best-effort; exact credential/key/token files remain denied. Paths are normalised; symlink escapes and traversal are
rejected. The allowlist and denial patterns are reviewable in configuration, and the index is stored
locally with owner-only permissions, never committed.

**Index.** SQLite FTS5 over chunks split by markdown heading, Python function/class and Swift
type/function. Each chunk stores path, line range and the repository commit. The index is built
incrementally on server start: a manifest of path, size, mtime and SHA-256 plus the commit stamp
means unchanged files are skipped, changed files are replaced and removed files are dropped. The
build runs in the background; the Explain surface reports when the index is not ready yet instead of
blocking startup.

**Retrieval and answer.** A read-only endpoint searches the index for the question, applies bounded
deterministic query expansion for concepts (for example readiness/score/composite), and gives the
model the top chunks in a PROJECT SOURCES block. The model must answer only from that block and cite
path and line or document section. If nothing relevant is found it says so. Test-derived claims are
labelled as test expectations and kept distinct from implementation facts; a test assertion is not
presented as runtime behaviour.

A minimal citation sanity check, not a semantic validator: the cited path must exist and be
allowlisted, the line range must be inside the file, and any quoted snippet must overlap roughly with
the cited lines. A failed check is surfaced as a citation warning and the claim is marked unverified;
it does not silently pass. Retrieval and substantive citation accuracy remain best-effort by owner
decision. Code behaviour and documented intent are labelled separately.

**Surfaces.** A separate Explain tab in the web UI and a separate Explain tab in iOS. The iOS tab
calls the paired server and is unavailable offline. Citations open in the system browser: docs use the
existing docs viewer, code uses the GitHub blob at the indexed commit with a line anchor. Private
docs are git-ignored and have no public viewer or GitHub page, so they are copyable path:line text
only. The web UI opens a new browser tab; iOS uses Link to Safari. If a URL cannot be opened or the
page is unavailable, nothing is opened. No new source viewer is built.

**Privacy.** Retrieved text, including personal private notes and data, is sent to the configured
external model, DeepSeek. The owner accepts this for their own use; secrets must still be filtered.
The feature is opt-in and does not query the training capabilities unless the question explicitly
mixes system explanation with training data.

**Exclusions.** Web search, browsing, arbitrary URL fetch, vector embeddings/RAG, model-run shell
commands, code execution, writes and filesystem tools are out of scope. Session-only follow-up
context was withdrawn with INT-12 on 2026-11-24; INT-11 answers one question at a time. Public
fixtures, snapshots, generated output and test data are excluded; reviewed private evidence is included; test source is included
unless matched by the test exclusion list.

**Acceptance.** Retrieval tests for readiness, injury-deload, personal-state and code-path questions;
citation presence, path/line existence, rough quoted-snippet overlap, docs/GitHub link construction
and the copyable fallback; private-doc inclusion, test-source labelling and no-answer behaviour;
allowlist, traversal, fixture/snapshot and secret-pattern rejection; incremental rebuild skipping
unchanged files; web and iOS Explain tabs; index-readiness state; iOS offline state; web and iOS
builds. Retrieval and substantive citation accuracy are accepted as best-effort, not a release
gate.

**Dependencies.** INT-5/INT-6 provide the server model client and web chat shell; INT-4b/INT-4d
provide the iOS chat shell. No new entitlement, backend schema or training rule is required.

**MCP.** The existing MCP server stays facts-only and is not used by INT-11: it provides transport,
authentication and a tool boundary, but no local knowledge index or search. Exposing Explain through
MCP would be a later contract change with its own ADR rather than this phase.

### INT-12 — Web search and RAG (withdrawn 2026-11-24)

**Status.** Deferred 2026-11-16; **withdrawn on 2026-11-24 at the owner's request.** Not approved,
not implemented, not scheduled and no longer a future step: the owner does not want web search, page
fetching or retrieval-augmented generation. The provider, quota, privacy, SSRF, retention, page-fetch
and evaluation questions listed in the earlier draft are closed with it.

**Record.** Nothing was built: no provider key, search client, embedding store, endpoint, network
policy, MCP tool or contract change exists. The MCP server stays facts-only, INT-11 stays a local
keyword/FTS5 explainer, and no component reads external content. Reintroducing any web access or RAG
would need a new owner request and a new ADR, not a revival of this phase.

### INT-13 — Today summary card (owner-requested 2026-11-16)

**Scope.** Two prose passages at the top of Today: an informative summary of where the athlete stands,
and a short encouragement. The wording comes from the model already configured for chat — Apple
Intelligence on the device, or DeepSeek. The card computes nothing, changes no training decision,
stores no output as a training artifact, and adds no endpoint or schema field.

**Design.**

1. **Facts.** The Today payload (readiness logged or not, score), the issued plan (session label,
   exercise count, lead lift and load) and, when the server is reachable, the compact four-week
   overview projection that the intelligence layer already serves. Offline, the card is written from
   the local facts alone.
2. **One generation, two fields.** `overview` and `encouragement` are produced together, so the card costs one model call. Only length and emptiness are enforced; numbers are allowed, as INT-10 settled for the reminder, because this is encouragement over facts rather than a training explanation.
3. **Model choice is the chat choice.** No separate picker and no silent fallback: DeepSeek selected
   without a key reports that; Apple Intelligence unavailable reports why. The footer under the card
   always names the model that wrote it.
4. **Consent.** The DeepSeek path sends readiness and the overview facts on load. Plan details are
   included only while the existing chat "Include plan and prescription data" toggle is on, which is
   where the athlete already consented to that disclosure.
5. **Cost control.** The card is generated once per (day, readiness answer, issued plan, model) and
   reused; a manual **Refresh** regenerates it, and a Settings toggle removes the block entirely.

**Boundary change.** INT-4d limited DeepSeek to Chat. Decision 20 extends that boundary to this card
and to nothing else: the weekly review and the overview explanations remain on-device.

**Acceptance.** Automated: the fact package and its rendering, length validation, one generation per
state, forced refresh, an unavailable model reporting without a generation attempt, and a DeepSeek
reply rejected unless it carries both passages. Physical iPhone: the two models, the no-key state, the
plan-consent state and the toggle.

**Security.** The card adds no credential or endpoint. With DeepSeek selected it sends the same class of
facts the chat already sends, gated by an explicit model selection and the existing plan toggle, and
the footer states the model so the athlete can see when words came from off the device. The output is
displayed, never stored as a prescription, session or measurement.

**Status.** **Implemented 2026-11-16** (decision 20, `ADR-INT-022`) at the owner's request; iOS-only.
**Closed 2026-11-17** by owner decision: the physical-device acceptance was waived rather than run.
The card shipped in StrengthApp v2.0 on 2026-11-18.

### INT-14 — Labelled model estimates (Phase 0; ADR-INT-025 accepted 2026-11-29)

**Status.** WP-A (server + web) and WP-B (iOS) implemented 2026-11-30 and merged to
`development` the same day. The iOS client applies the same envelope and rules itself because
`/api/intelligence/chat` and `narrate` are web-scoped and never reach the phone; that duplication is
accepted. Owner decision 2026-11-30: the on-device validator is length-only and reports an ungrounded
prose number beside the explanation instead of rejecting it. Device acceptance was owner-closed on
2026-12-01 without a run; the record is
[16-int-14-model-estimates.md](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/16-int-14-model-estimates.md). `ADR-INT-025` accepted 2026-11-29; this is the first implementable phase and the only
one with no iOS 27.3 dependency. INT-9 consumes it through 9c (`ADR-INT-026`), a dedicated Siri
intent that generates a fresh estimate; it does not gate the rest of Siri. **Closed 2026-12-01** at
the owner's request; no further acceptance or work is planned.

**Why.** The rule before INT-14 was that Python owns every number and the model may quote, never
compute.
The owner wants the model to produce its own numbers on the app surfaces, labelled and shown beside
the Python value, never applied. This is a bounded relaxation: the model may compute, but no
rule, load, prescription, readiness score, selection or deload may read the result.

**Decision.** The model may return any number it computes, only inside a structured `estimates`
channel that is labelled, displayed beside the authoritative Python value, and read by no rule. The
authoritative field is never replaced, derived from, or adjusted by an estimate. V1 has no
"use this estimate" action.

**Contract.**

The client implementation is
[`StrengthApp/docs/MODEL-ESTIMATES.md`](https://github.com/georgesdib/StrengthApp/blob/development/docs/plans/MODEL-ESTIMATES.md).

- The model returns `estimates: [{field, label, value, unit, basis, model, generated_at,
  limitations}]` beside the prose. A number in the prose must be present in the facts or in
  `estimates`. On the server, an ungrounded prose number is **not** a hard failure: the answer is
  returned with a prominent "unverified numbers" warning and that number is excluded from the
  estimate block (owner decision 2026-11-30). The block contains only structured estimates. The
  on-device path keeps its strict validator.
- `field` is a **fixed allowlist** of authoritative paths; WP-A v1 uses `e1rm_kg`,
  `readiness.score` and `load_kg`. A free-text label is used only when no authoritative path
  exists. For an allowlisted field, the server resolves the authoritative value from the facts and
  includes `authoritative: {value, unit}` in the entry; the UI renders that first and the estimate
  beside it. If no authoritative match exists, the entry has no `authoritative` value.
- Chat returns `{answer, suggestions, estimates}`. If the provider cannot produce the structured
  form, the prose answer still renders and the estimate block is absent; a trailing-block or regex
  extraction is not used.
- Today summary (INT-13) gains the same labelled block; its existing model footer remains.
- Every estimate is generated for the facts of that response. No estimate is cached, reused or
  carried between surfaces; the Siri intent (9c) generates its own fresh estimate.
- The UI renders an **estimates block**: the value, its label, the model and time, and "model
  estimate — not used for your plan". Where an authoritative value exists, it is shown adjacent and
  first; the estimate never replaces it.
- No API field, rule, prescription, readiness score, selection or deload reads `estimates`.
- No new table. Persist with the narrative/chat record only where that surface already stores text;
  otherwise the estimates are transient.
- A per-surface toggle is enabled by default (**opt-out**); turning it off leaves the authoritative
  prose and values unchanged. On the web, one "Show model estimates" setting covers both narration
  and chat, is stored in `localStorage`, and defaults to on; iOS has its own setting later.
- A failed model call or an invalid estimate leaves the deterministic payload untouched.

**Surfaces.** WP-A and WP-B start together once the contract is frozen; there is no gate between
them, only separate acceptance.

- **WP-A — server:** narration (`/api/intelligence/narrate`), chat
  (`/api/intelligence/chat`), and the web rendering of both. DeepSeek is the first model.
- **WP-B — client:** on-device chat, narrative and Today summary through Foundation Models, plus the
  iOS rendering of server estimates in chat and narration. Today summary (INT-13) already permits
  numbers; it gains the labelled block rather than a new validator rule.
- **Siri (INT-9c, `ADR-INT-026`):** a dedicated intent generates a fresh estimate through the app's
  model, with no reuse. The spoken label remains best-effort because Apple's model writes the final
  sentence; the snippet and app UI are the enforceable surfaces.
- **Reminder nudge:** excluded. It is encouragement, not analysis, and already allows numbers
  without a labelled estimate block.

**Eligible numbers.** Any number the model states, with no field allowlist (owner decision
2026-11-29). Safety comes from the label and from never applying the value, not from hiding it. A
different estimate is shown beside the authoritative value, not instead of it.

**Acceptance.**

- Server: narration and chat return `estimates`; a prose number absent from facts and estimates is
  rejected; the authoritative fields are byte-identical; no rule or API field reads the estimates;
  tests cover the validator, the block and the off switch.
- Client: the generated shapes carry estimates; the validator accepts only facts plus estimates;
  the block renders on chat, narrative and Today; both on-device and DeepSeek paths are covered;
  physical-device acceptance for the on-device path.
- No auto-apply, no new training decision, no migration. INT-9 can then read the same contract.

**Risks.** Anchoring toward a confident estimate; a model estimate that conflicts with the
prescription; Siri cannot guarantee the label; some providers may not return usable structured
output. Mitigations: default-visible label, authoritative-first ordering, validator, evaluation
cases, and the off switch.

**Out of scope.** Auto-applying or accepting an estimate; an estimate-driven load, readiness or
deload; a new training policy; a Siri-only estimate model; the paid/expanded path.

## 12. Dependencies and sequencing

```
INT-1 ──▶ INT-1b ──▶ INT-2 ──▶ INT-3 ──┬──▶ INT-4 ──▶ INT-4b ──▶ INT-6 (iOS)
                                      │
                                      ├──▶ INT-5 ──▶ INT-6 (server/web)
                                      └──▶ INT-7
INT-4d (external chat model): delivered; chat only
INT-4e (plan-aware chat): delivered
INT-4c (PCC model choice): withdrawn 2026-11-24 — the owner will not integrate PCC
INT-8: closed 2026-11-15 — no concrete question; read-only explanation covered

INT-7     closed (read-only intents, phone and watch)
INT-7b-1  closed (automation executor + Shortcuts)
INT-7b-2  closed (HomeKit scenes, phone and watch)
INT-7b-3  closed (Action button + watch Siri)
INT-7c    closed (Shortcuts start/finish, phone and watch)
INT-10    closed 2026-11-18 — local daily reminder nudge (iOS only; shipped in StrengthApp v2.0)
INT-11    closed 2026-11-16 — Explain the System, local docs/code retrieval; device/release items
          owner-closed 2026-11-17; shipped in backend 2.0.0 and StrengthApp v2.0
INT-12    withdrawn 2026-11-24 — web search and RAG; owner declined the feature
INT-13    closed 2026-11-17 — Today summary card (iOS only; owner-closed without a device run;
          shipped in StrengthApp v2.0)
INT-14    implemented 2026-11-30 — Phase 0; WP-A server/web and WP-B iOS
INT-9c    accepted 2026-11-30 — Siri estimate intent; delivered with INT-9 (2026-12-05)
INT-9     closed 2026-12-05 — Siri AI adoption on `development`; owner confirmed the manual and
          Siri-spoken matrix, the read-only suite passes on the iPhone, and the watchOS 27.3 uplift
          is applied, CI-verified and installed
INT-4c    withdrawn 2026-11-24 — PCC will not be integrated
```

- INT-1, INT-1b and INT-2 are delivered; INT-3 is closed (2026-11-15). INT-4 is delivered.
- INT-4b (on-device chat) and INT-4d (DeepSeek chat) are delivered. INT-4e (plan-aware chat and
  suggestions) is delivered. INT-4c (PCC model choice) was withdrawn on 2026-11-24 because the owner
  will not integrate PCC; INT-5 delivered the server narrative track.
  INT-6 is closed (2026-11-15): its iOS surface is INT-4b and its server/web chat uses the
  deterministic dossier. INT-6b (2026-12-05) adds up to two on-demand fetches through structured
  JSON; the tool-call protocol and streaming are not part of the surface.
- INT-1b is a split of the original INT-1 scope, not a new capability; INT-2 does not depend on it,
  so either order is safe after INT-1.
- INT-3 is the first user-visible feature and the first API change.
- INT-4 (on device) and INT-5 (server) are independent; either can ship first.
- INT-6 needs at least one working narrative path.
- **Delivery complete 2026-11-15:** INT-7 → INT-7b-1 → INT-7b-2 → INT-7b-3 → INT-7c all closed and
  owner-confirmed. INT-11 is closed, its two retrieval boundaries recorded as design consequences;
  INT-14 is Phase 0 and can start now;
  INT-9's plan was drafted 2026-11-29 (including 9c, the accepted Siri estimate intent) and its
  adoption was owner-accepted and device-confirmed on 2026-12-05, including the watchOS 27.3 uplift;
  it is on the client's `development` branch; INT-4c is withdrawn.
- **Why this order.** INT-7 first: it is the smallest phase, it is what December's adoption annotates,
  and built to §7.6 it leaves nothing behind. 7b-1 next: the cheapest real channel proves the trigger,
  ordering, dedupe and failure isolation that the heavier channels reuse. 7b-2 then adds the HomeKit
  entitlement and picker on top of that executor. 7b-3 last: it is the only slice that needs repeated
  physical-watch acceptance. INT-9's preview adoption requires iOS 27.3; SDK-independent preparation
  may precede it. INT-14 is Phase 0
  and runs before or beside it; INT-9 consumes its estimate contract.
- **Throwaway at the 27.3 upgrade: none, if the order holds.** The intents gain one annotation, the
  entities already carry the metadata, the snippet views become `CardSnippet` hosts, and HomeKit,
  Shortcuts and the Action button are stable APIs with no preview equivalent. INT-7 puts the intents in
  a shared module, so 7b-3 links it into the watch instead of moving code. The only real waste would
  be writing preview code before 27.3 (impossible today) or over-engineering dialog strings and phrase
  lists that Siri's own matching later replaces.
- 7b-3 is independent of 7b-1/2 and may run in parallel if the watch is the priority; INT-9 may not start
  before INT-7, and not before 27.3 is installed.
- INT-7 is independent of the model work and could run in parallel with INT-4/5.
- INT-7b is technically independent of INT-7 and of every model phase; the order above is a
  recommendation for sequencing and risk, not a hard dependency, and 7b-3 can be deferred without
  blocking 7b-1/7b-2 (`ADR-INT-018`).
- INT-8 is closed; it does not block or extend the remaining phases.
- **INT-10 is independent of every other phase.** It needs nothing to land first, changes no server code or contract, and reuses INT-4's on-device narrative plumbing and the INT-2 capability text the client already fetches. It is the only phase whose output is consumed while the app is not in the foreground, which is why its text is precomputed rather than produced on demand.
- **INT-11 is independent of training decisions.** It reuses the INT-5/INT-6 model client and chat
  shells, adds only a local read-only index and explanation surfaces, and changes no training rule,
  envelope or MCP contract. Web search and RAG were withdrawn with INT-12 on 2026-11-24; MCP stays
  facts-only absent a new ADR.

### Withdrawn — web access and retrieval-augmented generation

Web browsing, web search, URL fetch, web citations and vector RAG were consolidated into **INT-12**
and **withdrawn on 2026-11-24** at the owner's request. They are not deferred, not a backlog item and
not planned. The MCP server stays facts-only.

## 13. Decisions (accepted, one withdrawn)

Decision 19 was withdrawn on 2026-11-24 with INT-12; it is retained only as the record.

| # | Decision | Recommendation | ADR |
|---|---|---|---|
| 1 | MCP server placement: existing backend repository as a separately deployable module | approve; no fourth repository | `ADR-INT-001` |
| 2 | Capability layer location: new provider-neutral `strength_coach/intelligence/` package rather than the planned `agents/context.py` | approve; supersedes the path in `LLM-INTEGRATION-PLAN.md` | `ADR-INT-002` |
| 3 | MCP protocol revision and SDK: `mcp` 2.x, revision 2026-07-28 with legacy-client support | approve; pin `mcp>=2,<3` | `ADR-INT-003` |
| 4 | MCP authentication for MVP: static per-client bearer token over loopback/tailnet, no OAuth server | approve; OAuth 2.1 is a later decision if a hosted client or non-owner user is required | `ADR-INT-004` |
| 5 | MCP exposure: no prompts capability; tools and resources only | approve | `ADR-INT-005` |
| 6 | Model boundary: MCP tools return deterministic facts only; narration is a host/model capability, so `explain_prescription` is not a tool | approve; it prevents a cost-bearing, non-deterministic tool | `ADR-INT-006` |
| 7 | iOS data path: REST envelopes plus native `Tool` adapters, no MCP client in the app | approve | `ADR-INT-007` |
| 8 | Backend LLM retrieval: in-process client by default, with MCP parity tests | approve; saves a hop and still exercises MCP | `ADR-INT-008` |
| 9 | `get_programme_block_summary` as a derived reporting window (no stored block exists) | approve the rename and limitation wording | `ADR-INT-009` |
| 10 | No caching in INT-1/INT-2; revisit only with measured latency | approve | `ADR-INT-010` |
| 11 | Siri AI Developer Preview excluded; stable App Intents only | **accepted 2026-11-15**; adoption on the owner's own device once iOS 27.3 ships | `ADR-INT-011` (accepted) |
| 12 | Phase 1b (retire the minimal LLM selector) before INT-5 | approve; otherwise two model surfaces coexist | `ADR-INT-012` |
| 13 | This plan supersedes the earlier LLM and Apple Intelligence forward plans; the constrained proposer was withdrawn 2026-11-17 | approve; §16 lists exactly what remains in force | `ADR-INT-013` |
| 14 | Siri AI readiness without adoption: INT-7 ships tool-ready metadata, Spotlight-indexable entities and snippet-ready views, with no preview symbol before the adoption pass | **accepted 2026-11-15**; makes the December adoption additive rather than a rewrite (§7.6) | `ADR-INT-011` (accepted, amended) |
| 15 | Workout lifecycle surfaces: `StartWorkoutIntent` + a donated end intent for the watch Action button, user-selected HomeKit scenes on start and end (phone and watch), and user-selected Shortcuts on start and end (phone only) | **accepted 2026-11-15**; Pause/Resume excluded; exactly one device executes the scenes per session; the Shortcuts channel is best-effort and phone-only | `ADR-INT-018` (accepted) |
| 16 | Shortcuts start/finish (INT-7c): the Shortcuts app can start the ready workout and open the finish surface on phone and watch; ending never finishes by itself | **accepted 2026-11-15** at the owner's request; it reuses decision 15's boundary and adds no new training path | `ADR-INT-018` (extended) |
| 17 | Daily reminder nudge (INT-10): one user-set time, one local notification per day whose text is precomputed on device from the read-only packages and one server-authored coaching cue, on-device model or cue/template only, silent once the day is trained | **accepted 2026-11-16, amended 2026-11-29** at the owner's request; the §1.2 "notification intelligence" exclusion is narrowed to Live Activities, and remote push, background refresh and external models stay excluded | `ADR-INT-019` (accepted; amended by decision 21) |
| 18 | Explain the System (INT-11): local incremental FTS5 index over an explicit docs/source/private allowlist, separate web and iOS tabs, best-effort path:line citations, no web or vector search | **accepted 2026-11-16** at the owner's request for personal use; named allowlist with regex, test source covered by the source allowlist with a separate test exclusion list, fixtures/snapshots/test data excluded, all non-secret private personal data permitted while secrets are excluded, index at server start, system-browser docs/GitHub links with copy fallback, minimal citation path/line/snippet sanity check, single-question only; substantive citation/retrieval/staleness risks accepted | `ADR-INT-020` (accepted; implemented and closed with limitations) |
| 19 | Web search and RAG (INT-12): opt-in fixed-provider search with citations, and embeddings only if the INT-11 FTS baseline is insufficient | **withdrawn 2026-11-24** at the owner's request; not approved, not scheduled and no longer planned; MCP stays facts-only | `ADR-INT-021` (withdrawn) |
| 20 | Today summary card (INT-13): two prose passages at the top of Today from the configured chat model, DeepSeek included | **accepted 2026-11-16** at the owner's request; amends INT-4d's "chat only" boundary for this surface, and plan data follows the existing chat consent toggle | `ADR-INT-022` (accepted; amended by decision 21) |
| 21 | Daily coaching cue (INT-10/INT-13 amendment): one read-only server cue on Today for the reminder and the Today Nudge | **accepted 2026-11-29** at the owner's request; supersedes only the "no server call" and "client-only advice" clauses of decisions 17 and 20; no write, migration, external model or per-cue log | `ADR-INT-023` (accepted) |
| 22 | Siri AI adoption (INT-9): raise the iPhone deployment to 27.3 (the watch followed to 27.3 on 2026-12-05 while keeping its own App Shortcut phrases), annotate the read-only intents in 9a and the write intents in 9b, add write intents for the confirmed contracts (the existing finish intent stays an open-finish action; a new finish intent collects sRPE; symptom logging dropped 2026-12-01), skills, `CardSnippet`, semantic Spotlight and `SiriEvaluations`; Python numbers are quoted, and INT-14's estimates are a separate labelled channel that is never applied; the paid path is out of scope | **accepted 2026-12-04 (`ADR-INT-024`)**; implemented and device-accepted 2026-12-05 | `ADR-INT-024` (accepted) |
| 23 | Labelled model estimates (INT-14, Phase 0; WP-A and WP-B implemented 2026-11-30): any model-computed number is allowed only inside a structured `estimates[]` channel, displayed beside the Python value with model/time provenance and never applied; the server warns on an ungrounded prose number instead of rejecting it, and adds the resolved authoritative value for allowlisted fields; chat uses the JSON envelope, `field` is a fixed allowlist, Today gains the block; per-surface toggle is opt-out | **accepted 2026-11-29** at the owner's request; WP-A and WP-B start together | `ADR-INT-025` (accepted) |
| 24 | Siri estimate intent (INT-9c): a dedicated `ModelEstimateIntent` calls the configured model for a **fresh** estimate, never reuses or caches one, returns the authoritative value plus the labelled estimate, and falls back to authoritative-only on timeout/no key/offline; the one read-only-facing model-call exception; OS Siri consent is sufficient; v1 covers e1RM, readiness and prescribed load, other requests open the app | **accepted 2026-11-30** at the owner's request; implemented with INT-9 after 27.3 | `ADR-INT-026` (accepted) |

Both former open questions are answered (2026-11-15):

- **MCP host: the Python client only.** The static per-client bearer token is sufficient for INT-1
  acceptance; no OAuth 2.1 authorization server, no user accounts and no tenancy are built. Revisit
  only if a hosted MCP host is added (`ADR-INT-004`).
- **Weekly review on the web UI: already delivered.** The server exposes
  `/api/ios/v1/intelligence/weekly-review` and the web UI has a Weekly review panel, so the review is
  available on iPhone, the web UI and MCP. No web panel is deferred.

## 14. Documentation change proposal (deliverable F)

| Action | Repository | Path | Purpose |
|---|---|---|---|
| **create** | portfolio | `docs/plans/TRAINING-INTELLIGENCE.md` | this plan |
| **create** | portfolio | `docs/plans/TRAINING-INTELLIGENCE-AUDIT.md` | audit record (A) |
| **create** | portfolio | `docs/contracts/TRAINING-INTELLIGENCE-CONTRACT.md` | MCP, envelope and adapter contract (C) |
| **create** | portfolio | `docs/decisions/TRAINING-INTELLIGENCE-ADR.md` | ADR-INT-001…012 (E) |
| **update** | portfolio | `docs/README.md` | index the plan, audit, contract and decisions |
| **update** | portfolio | `docs/plans/README.md` | list the plan as a canonical shared plan |
| **update** | portfolio | `docs/contracts/README.md` | add the contract row |
| **update** | portfolio | `docs/DOCUMENTATION.md` | add the plan/contract/decisions as canonical sources |
| **update** | backend | `docs/LLM-INTEGRATION-PLAN.md` | §4.1 builder path pointer; §9.2 MCP status pointer; §11 `mcp/` row |
| **update** | backend | `ROADMAP.md` | a short workstream pointer that links here (status stays in this plan and the backend roadmap) |
| **update** | backend | `docs/ARCHITECTURE.md` | §3.1 pointer to the intelligence layer |
| **update** | iOS | `docs/README.md` | pointer to the plan and contract |
| **update** | iOS | `docs/AGENT-CONTRACTS.md` | note that the intelligence envelopes are additive read-only contracts |
| **no change** | backend | `docs/API.md`, `docs/DATA-MODEL.md`, `docs/DECISIONS.md` | no API or schema change in INT-0; INT-3 adds the route section |

Rules respected: one canonical home per document, no duplicate shared text in component repositories,
links (not copies), no moving of historical documents, headings preserved in edited files, and
`scripts/check-doc-headings.sh` runs before any commit.

## 15. Review for unnecessary complexity

Deliberately **not** built:

- No vector database, embedding pipeline or RAG. The facts are structured rows; the corpus is small and
  exact lookup wins. Retrieval in this architecture means "call the right capability", not semantic
  search.
- No agent framework, planner loop or autonomous multi-step execution.
- No new service layer, repository abstraction or dependency-injection container over the existing
  function modules.
- No new database tables for intelligence output. The trace tables already exist; model output is an
  event, not an artifact (`DEC-LLM-01`).
- No OAuth authorization server, no user accounts, no tenancy.
- No MCP prompts, no MCP sampling, no MCP roots, no subscriptions (read-only, no live updates).
- No caching layer, no message queue, or in-process intelligence background worker. C-1's
  separately deployed systemd maintenance service is limited to derived-analytics reconciliation.
- No duplicate metric code in Swift or in the intelligence package.
- No fourth repository.

The only new runtime dependency is the MCP SDK, and only in an optional extra.

## 16. Supersession and authority

### 16.1 One authority

This plan is the single forward plan for training intelligence across the three repositories. Any new
LLM, MCP, Apple Intelligence or Siri proposal amends this plan and records a new ADR; it does not
create a second plan. The stable-API boundary, the capability layer and the read-only constraint are
described here and nowhere else.

### 16.2 What this plan supersedes

| Superseded document or section | Disposition | Replaced by |
|---|---|---|
| `strength-training-app/docs/LLM-INTEGRATION-PLAN.md` §3 analyst/explainer boundaries | superseded | §4–§6 and the contract |
| §4 shared context and evidence layer, including the `agents/context.py` path | superseded | §4, `intelligence/context.py`, `ADR-INT-002` |
| §5 athlete-analyst reports | superseded | §4, `get_weekly_review`, model capabilities |
| §6 programme explainer | superseded | `get_prescription` plus a model capability (§7.4, `ADR-INT-006`) |
| §9.2 MCP server over Tailscale (Iteration 2 candidate) | superseded | §5, `ADR-INT-003`, `ADR-INT-004` |
| §10 phases 1, 2 and 3 | superseded | INT-1 to INT-5 |
| §11 future areas for context, analyst, explainer and `mcp/` | superseded | §3.2 |
| `docs/plans/IOS-CLIENT-PLAN.md` §5 Apple Intelligence and PCC bullets | superseded | §7.2, INT-4/INT-5; the PCC part was withdrawn 2026-11-24 |
| `ROADMAP-RETIRED.md` §4.24 phases 1–3 and the Iteration-2 MCP clause; §4.18 forward idea | superseded | §12, INT-1 to INT-8 |
| Any earlier uncommitted Apple Intelligence or MCP scope | superseded | this plan |

The superseded documents remain in place as **historical and requirements records**. They are not
deleted and their headings are not rewritten, because they record decisions that still bind the
retained items in §16.3.

### 16.3 What remains in force

| Item | Why it is not superseded | Owner |
|---|---|---|
| `DEC-LLM-01` to `DEC-LLM-06` | output is an event; structural edits are rebuilt; menus are Python-computed; essential-lift rules | backend `docs/DECISIONS.md` |
| `LLM-INTEGRATION-PLAN.md` §8.1 field-level outbound-data inventory | the privacy precondition for every model path; adopted by reference in §9 | backend, unchanged |
| `LLM-INTEGRATION-PLAN.md` §9 evaluation and rollout gates | gate vocabulary for any narrated or write path; adopted by reference where an INT phase narrates | backend, unchanged |
| Phase 1b selector retirement (`DEC-LLM-14`) | it made INT-5 the only model surface (`ADR-INT-012`); **retired 2026-11-15** and recorded here so it is not reintroduced | backend, done |
| Constrained proposer (`DEC-LLM-09`, LLM plan §7, phases 4–5) | a **write** capability outside this read-only workstream; **withdrawn 2026-11-17** when the CLI proposal surface was removed for CLI/UI parity. No write-capable LLM path remains; any future proposal capability needs a new decision | backend, closed |
| AFC (`docs/plans/AFC.md`) | not an LLM plan; it is the deterministic producer of the evidence consumed here | portfolio |
| iOS phase contracts (Phase 1/2/3A/4/R7/R8/watch) | they exclude AI surfaces and are unchanged | portfolio contracts |
| `docs/ARCHITECTURE.md` §3 boundaries and `PRIVACY.md` §7 | they constrain every model path and remain true | backend docs |

### 16.4 Status changes this supersession makes

- **MCP moves** from a conditional Iteration-2 candidate to the primary AI-facing interface of INT-1
  (`ADR-INT-003`), still read-only and still reusing the existing core.
- **The context and evidence builder moves** from the planned `agents/context.py` to the
  provider-neutral `strength_coach/intelligence/context.py` (`ADR-INT-002`).
- **Apple Intelligence moves** from an unscheduled Phase 5 bullet to a specified, independently
  disableable INT-4/INT-5 scope with no silent cloud fallback (`ADR-INT-007`). **PCC is withdrawn**
  (2026-11-24) and is not planned.
- **The constrained proposer is withdrawn.** The CLI `run --propose` path was removed on
  2026-11-17 because it broke CLI/UI parity, so `DEC-LLM-09` is closed rather than deferred. Its
  requirements remain as historical record; any future write capability needs a new decision.
- **No completed phase is reopened.** All previously closed work (iOS Phases 0–6, R1–R10,
  AFC-2 to AFC-4) keeps its recorded status.

### 16.5 Change control

- A new LLM or Apple-platform proposal MUST amend this plan and add an ADR; it MUST NOT create a
  parallel plan or extend a superseded document.
- A change that would make any intelligence path write-capable, or that re-introduces a second
  calculation, is a new decision outside this plan.
- If this plan is itself superseded, it MUST name and link its replacement, and the replacement MUST
  carry forward §16.3.

## Related

- [Implementation audit](TRAINING-INTELLIGENCE-AUDIT.md)
- [MCP and capability contract](../contracts/TRAINING-INTELLIGENCE-CONTRACT.md)
- [Architecture decision records](../decisions/TRAINING-INTELLIGENCE-ADR.md)
- [iOS client phase plan](IOS-CLIENT-PLAN.md)
- [AFC plan](AFC.md)
- [Backend LLM integration plan](https://github.com/georgesdib/strength-training-app/blob/development/docs/plans/LLM-INTEGRATION-PLAN.md)
- [Backend roadmap](https://github.com/georgesdib/strength-training-app/blob/development/ROADMAP.md)
- [MCP specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28)
- [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/)
- [Apple Foundation Models](https://developer.apple.com/documentation/foundationmodels)
- [Siri AI Developer Preview](https://developer.apple.com/documentation/appintents/siri-ai-developer-preview)
- [StartWorkoutIntent](https://developer.apple.com/documentation/appintents/startworkoutintent)
- [Responding to the Action button on Apple Watch Ultra](https://developer.apple.com/documentation/appintents/actionbuttonarticle)
- [HMHome.executeActionSet(_:completionHandler:)](<https://developer.apple.com/documentation/homekit/hmhome/executeactionset(_:completionhandler:)>)
- [Orchestrating complex actions with app skills](https://developer.apple.com/documentation/appintents/orchestrating-complex-actions-with-app-skills)
- [iOS & iPadOS 27.3 beta release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27_3-release-notes)
- [Siri AI is now open to all developers (2026-11-03)](https://developer.apple.com/news/?id=gdk2umrf)
- [TN3193 — managing the context window](https://developer.apple.com/documentation/technotes/tn3193-managing-the-on-device-foundation-model-s-context-window)
