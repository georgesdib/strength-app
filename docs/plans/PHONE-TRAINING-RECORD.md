# Phone-owned training record — plan

> **Canonical location:** this file, portfolio repository. The cross-repository data contract is
> [PHONE-TRAINING-RECORD-CONTRACT](../contracts/PHONE-TRAINING-RECORD-CONTRACT.md). The
> prescription-engine decision stays in the backend
> [Rust resolver port plan](https://github.com/georgesdib/strength-training-app/blob/development/docs/plans/RUST-RESOLVER-PORT.md)
> §12; this plan records the data track that does not depend on it.

**Status:** **Deferred 2026-12-18.** The owner deferred the on-device prescription engine; this
data track and its contract are not active and no work package should start. The owner decisions
below are retained as the target design if the engine is resumed. Current behaviour is
server-canonical: the server is the training record and the phone remains an offline execution
client under the existing offline-execution plans and contracts. This plan supersedes none of
them.

**Owner:** the athlete. **Branch:** `development` in all three repositories.

## 1. Purpose

Make the phone the sole writer and system of record for the athlete's training record. The
server receives a one-way export and uses it for analytics and display; it remains able to
prescribe and analyze its own copy. There is no sync, merge or two-writer conflict handling.

This data track is required whichever prescription engine the phone eventually uses. It does not
move any training decision to the phone, so the authority rule (Python decides training policy)
is unchanged until the separate engine decision amends it.

## 2. Owner decisions (2026-12-18)

| ID | Decision |
|---|---|
| D1 | The phone is the system of record and sole writer of the training record. |
| D2 | No sync between phone and server; no merge and no two-writer conflict resolution. |
| D3 | The phone exports a snapshot one way to the server; the server uses it for analytics and display and recomputes derived data. |
| D4 | No analytics are computed or stored on the phone. |
| D5 | The server authors the config/rules/catalogue. The phone receives a versioned bundle by one-way, read-only fetch, with a bundled copy as fallback; nothing is written back. |
| D6 | The existing server history is seeded to the phone once before cutover; there is no further server-to-phone training-record transfer. |
| D7 | Apart from that one-time seed, no server-created training record or prescription reaches the phone. The server retains its own prescription and analysis capability; its records stay server-only. |

**Engine dependency and deferral.** The full cutover (P3) requires a phone-side prescription
engine: with D7 the phone cannot obtain fresh prescriptions from the server after it becomes the
sole writer. The owner deferred the on-device engine on 2026-12-18, so this plan and its contract
are deferred in full and no work package should start. The engine direction is recorded in the backend Rust
resolver port plan §12 and is deferred there. If the engine direction resumes, P0, P1, P2 and P4 could proceed before
that decision; P3 could not.

## 3. Relationship to existing plans

- [Unified offline workout execution](UNIFIED-OFFLINE-EXECUTION.md) is the current execution and
  replay design, with the server as the canonical store. This plan changes nothing until P3
  amends the affected sections, including how the device ledger and replay path migrate onto the
  local record.
- [Offline execution reliability](OFFLINE-EXECUTION-RELIABILITY.md) and the
  [iOS/watchOS contract](../contracts/IOS-WATCH-CONTRACT.md) keep their current authority until
  that amendment.
- The backend [Rust resolver port plan](https://github.com/georgesdib/strength-training-app/blob/development/docs/plans/RUST-RESOLVER-PORT.md)
  §12 records the deferred phone-engine direction. The config-delivery, seed and
  no-server-data rules above are owned by this plan and its contract.
- The [iOS client plan](IOS-CLIENT-PLAN.md) remains the current client phase record; its
  statement that fresh offline prescriptions are unavailable stays true until the engine
  decision changes it.

## 4. Data flow

```
                       one-time seed before cutover
        server ─────────────────────────────────────────────► phone
        server ── versioned config/rules/catalogue bundle ──► phone
                  (read-only; bundled fallback)
        phone  ── one-way export snapshot ─────────────────► server
                                                               ├─ validate and stage
                                                               ├─ recompute derived values
                                                               └─ analytics and display
```

- The one-time seed is the only server-to-phone transfer of training records.
- After cutover the only training-data movement is phone to server by export.
- After cutover, the server's analysis store is a derived view of exported records; server-local
  records stay separate and are never sent to the phone.
- The config bundle is not a training record and does not flow back.

## 5. Contract

[PHONE-TRAINING-RECORD-CONTRACT](../contracts/PHONE-TRAINING-RECORD-CONTRACT.md) is authoritative
for ownership, transfer directions, snapshot semantics, the seed, the config bundle, validation
and privacy. This plan owns the work packages and acceptance.

## 6. Work packages

The on-device engine is deferred (2026-12-18); none of these work packages is active. They are
retained for sequencing if the engine direction resumes.

| WP | Deliverable | Exit gate |
|---|---|---|
| P0 — Schema and contract | Freeze the versioned record, export, seed and config-bundle schemas; stable identity rules; validation and provenance rules; settle §7 | Owner approves the contract; schema round-trip and validation tests |
| P1 — Server import | Validate a snapshot, recompute derived/analytics, import idempotently into a staging store and swap atomically; reject unknown versions and bad snapshots without partial state | Synthetic snapshots import and recompute; repeated import is a no-op; failures leave the previous view intact |
| P2 — Phone local record | Local store for the raw record the prescription reads and the app displays; no analytics/derived tables; durable and protected; adopt or retire the existing offline capture/journal path | Local-store tests; restart/relaunch recovery; no training-decision logic on the phone |
| P3 — Seed and cutover | One-time seed of the current server history and config bundle; explicit cutover where the phone becomes the writer; verify no two-writer state | Seeded phone record; current server history preserved; cutover and rollback steps recorded |
| P4 — Export and config bundle | Phone export action; server config-bundle publication; phone read-only fetch/cache with bundled fallback; provenance versions on every record | Export/import round trip; offline fallback; config version recorded |
| P5 — Acceptance and docs | End-to-end acceptance, tests, rollback notes and documentation updates across both repositories | §8 acceptance evidence |

If resumed, P1 can be built against synthetic snapshots before the phone work. P2 and P4 could
proceed after P0. P3 remains gated by the engine decision and by the cutover design.

## 7. Open questions

- Export shape: full snapshot versus incremental; replacement semantics for the server's analysis
  view; whether server rows from previous exports are replaced wholesale.
- Config bundle shape: pre-resolved configuration versus raw YAML merged on the phone.
- Transport and trigger: authenticated LAN endpoint versus a file the owner transfers; how a
  snapshot is acknowledged and retried.
- Identity: how existing server-created records receive stable identities for the seed, and how
  the phone mints identities afterwards.
- Cutover: how open server-side sessions and the existing phone/watch ledger migrate; how
  server-local records are kept distinct from phone-imported records.
- Phone storage: retention, encryption and backup policy; what HealthKit data is in scope.
- Existing offline execution: which sections of UNIFIED-OFFLINE-EXECUTION and which contracts
  this plan amends at cutover.
- Config provenance: how the server resolves and retains the engine/config versions referenced
  by an imported record.

## 8. Acceptance

- A phone export imports into a fresh server analysis view, and the derived analytics equal a
  server build from the same facts. Re-importing the same snapshot is idempotent.
- An invalid or unknown-version snapshot is rejected with no partial state.
- After cutover the server receives no training records except the phone export, and the phone
  receives no server-created training records or prescriptions beyond the one-time seed.
- The phone works without the server after the seed; the config bundle has a bundled fallback.
- The existing execution/replay path is migrated or retired; there is never a second writer to
  the phone record.
- Tests use only synthetic data; no real health data is committed.

## 9. Non-goals

Sync or merge; two-writer conflict resolution; analytics on the phone; the phone's prescription
engine (backend port plan §12); server analytics algorithms; changing the current
server-canonical behaviour before cutover.
