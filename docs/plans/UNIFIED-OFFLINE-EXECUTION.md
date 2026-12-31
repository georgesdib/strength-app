# Unified offline workout execution

**Status:** **§1–§22 closed:** §1–§21 closed 2026-11-23; §22 closed by owner decision on
2026-12-18 with its §16 physical-device pass waived. The offline-continuity work is deployed and
owner-confirmed: server `development` at `34e7f29` on the ODROID (2469 passed, 1 skipped), client
`development` at `4032561` through `scripts/ci.sh` (569 tests, 1 skipped), C1, C2, S5 and the
audit implemented on both sides, follow-up findings 1, 2, 3 and 5 fixed, and physical-device user
testing owner-confirmed on 2026-11-25
(`StrengthApp/docs/acceptance/device/14-offline-execution.md`); the server was deployed first on
2026-11-23. The 2026-12-13 gap audit reopened the §1 objective: three during-workout behaviours
still reach for the server. §22 followed with P6, P0–P4, P3b and P0c implemented and the post-P5
fixes in place; the owner closed §22 on 2026-12-18 and waived its remaining physical-device pass,
so this document is closed. The offline execution reliability plan's full WP6 physical-device
acceptance, including the connected mixed-device scenario, was owner-confirmed on 2026-12-20
([record 21](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/21-offline-execution-reliability.md));
the §22 physical-device checklist remains unrun and waived.

**2026-12-31 load-catalogue amendment (strength-training-app#137):** the flag-on iOS load
catalogue is amended to the exact precomputed table `load-catalogue/v2`, returned by the Rust
core in the same resolver call. §9.6 is the current shape and lookup contract; it supersedes the
v1 client tail for flag-on plans, while §9.1–§9.5 remain the flag-off legacy path and the
historical 2026-11-23 record. Server
[strength-training-app#146](https://github.com/georgesdib/strength-training-app/pull/146) and
client [StrengthApp#73](https://github.com/georgesdib/StrengthApp/pull/73) were merged on
2026-12-31 (client `88280c2` first, then server `2d979fa`), not deployed at this update; the
updated client build must be installed before the server emits v2. This amendment to D9 and §9 is
merged into development but not deployed; the §1–§22 delivery status above is unchanged.

**Gate:** §1–§21 are the WP0 record required by `AGENTS.md` before the refactor and record what
was built and why. §22 is a WP0-style record for the follow-up and carries its own owner gate.
**Owner decisions are recorded in §4.** The contract amendments in §13 are applied; the watch contract §14.1 is the canonical statement.
**Follow-up gap audit 2026-12-13 (implemented under §22; closed by owner decision 2026-12-18):** §22 records the verified gaps
against the original acceptance — server-confirmed set edit and remove are hard-blocked offline, a
start and a substitution/add-exercise each pay a ~10 s transport timeout before the local fallback,
a pending set cannot be corrected, and nothing caches per-exercise history or detail. It also
records the replay-path findings that constrain the fix (§22.1.1), the sync triggers including a
manual refresh (§22.4.1), the decisions in force (§22.4), and the phase plan (§22.5).

## 1. Purpose

Redesign workout execution so the iPhone and Apple Watch can each start, execute and complete an
issued workout with no internet connection and no connection to the other device, while keeping
one logical history, never losing or duplicating a set, and reconciling deterministically when the
devices next meet. Python remains the downstream authority for prescription, resolver output,
analytics and training intelligence.

"Offline" here means: after the plan has been issued and downloaded, nothing in execution requires
the home server or the other device. It does not mean offline plan generation.

## 2. Relationship to existing documents

- **Supersedes** [RESOLVER-PRESCRIPTION-STRUCTURE.md](RESOLVER-PRESCRIPTION-STRUCTURE.md) §5.8
  ("Phone gateway and offline watch execution"). That section's D10 limitation — the watch is
  offline-capable only while the phone is online — is the thing this plan removes.
- **Amends** [IOS-WATCH-CONTRACT.md](../contracts/IOS-WATCH-CONTRACT.md) §8 (start gate), §9
  (ownership), §10.4 (mismatch policy), §14 (server API), §21 (deferred). Amendment text is in
  §13; all of it is applied.
- **Amends** [IOS-CLIENT-PLAN.md](IOS-CLIENT-PLAN.md) §5 (offline behaviour table): the start row
  now says a start requires a downloaded plan, not a connection.
- **Keeps** the technique-throttle modifier (MOD-TECH-001) and the execution-change model
  (DEC-RESOLVER-23) as the basis for offline plan changes.

## 3. Baseline verified on 2026-11-23

Read from the code, not inferred:

- The server rejects writes from a non-owner device: `409 not_owner` (contract §9). Ownership is
  set at start and transferred by `POST .../takeover`.
- A performed set is identified by `(exercise_id, set_index)`; an omitted index is allocated as
  `MAX(set_index) + 1` per exercise, and a reused index with any different field is rejected as
  `set_index_conflict` (`workout.py` `add_set`). A full field match is treated as a replay.
- A completed workout rejects new sets (`workout.py`, `add_set` status guard).
- Substitution/add prefill is solved by the server at arrival through
  `prescribe_engine.resolve_replacement`; the client cannot send a load and an offline author gets
  `prefill_load_kg: null` with `prefill_reason: authored_offline` (`workout.py` `_change_prefill`).
- `resolve_replacement` builds the item but skips the session-level back-flare effort and dose
  modifiers, so a substitute in a flare session currently receives an unmodified load.
- The iOS prescription settings schema is closed: `session_type`, `minimum_session`,
  `minimum_target_minutes`, `top_set_intent` (`server.py` `_ios_request_settings`). The web
  prescription path already accepts `technique_throttle` and `technique_throttle_pattern`.
- The watch today relays execution writes through the phone, or reaches the server directly when
  it can. It keeps a durable local operation queue, stamps time from a server-derived clock offset,
  and has a stored server execution view with a watermark.
- The phone has a durable pending-mutation journal (capped at 16 entries, 28-day replay window) and
  a separate offline capture store. Both are queue semantics, not ledger semantics.

## 4. Decisions

| ID | Decision | Why |
|---|---|---|
| D1 | Execution identity is minted per start, not per plan: the first starter claims it; the web UI mints on start as today; the phone adopts the ID it holds in the issued plan, and an offline start binds at first sync. A web start warns when an outstanding issued plan exists for today. The single in-progress invariant is relaxed so a synced offline session can be created even when another session exists (WP1 B1). | Removes the offline hole in `409 workout_active` without blocking the web UI or killing plans on a timer. |
| D2 | `(exercise_id, set_index)` stays the server's set identity. The watch's offline sets are provisional and carry only a local ID; the phone assigns indexes at merge. | No schema change, no second identity domain, and one writer keeps the index unambiguous. |
| D3 | The phone is the only committer to Python for execution writes. The watch holds an optimistic local view. | One idempotency domain, one merge implementation, one place to resolve conflicts. |
| D4 | Merge never rejects a set. A collision is renumbered after the current maximum, in capture order, with device provenance retained. | A rejection on the merge path is a lost set. |
| D5 | Clock use is relaxed: `performed_at` orders events when both carry an offset derived from the same server epoch; otherwise `(device_id, device_seq)`. Timestamps within ±2 s are unordered. Timestamps never establish identity or dedupe. | Both devices derive time from the same server, so residual skew is small; the failure mode is a stale offset, not drift. |
| D6 | Rest timer state is device-local and derived from the last set event. It is never merged. | Two devices running independent timers would otherwise need a conflict rule for a UI convenience. |
| D7 | Conflicts auto-resolve; only *edit versus remove of the same set* asks the athlete. A set logged against a slot the phone substituted keeps its performed exercise and plan-slot provenance. | A dialog per set is not usable in a gym; silent reinterpretation is not acceptable either. |
| D8 | Late events are accepted on a completed session for **7 days**, recorded in the event stream, with derived metrics recomputed. After the window, events are preserved as rejected-late, never deleted. | Completion must not discard unreceived work; the bound keeps old sessions from changing under analytics. |
| D9 | Offline substitution load comes from a **server-built load catalogue** shipped with the plan. Flag-on `load-catalogue/v2` is an exact precomputed table: the client looks up load, effective RIR, availability, set cap/delta, dose and VBT by the stated coordinates and does not extrapolate or apply modifier arithmetic. Flag-off or older plans keep `load-catalogue/v1` and its documented tail. The server verifies a client-applied prefill from the snapshot it issued and never re-solves. | Keeps the training decision on the server while allowing modification with no connection. |
| D10 | `owner_device_id` becomes provenance only. Authorization becomes: any non-revoked device of the pairing; revocation is enforced. | Ownership was doing correctness work (set-index uniqueness); that work moves to D2–D4. |
| D11 | HealthKit duplicates are accepted. The watch writes a workout whenever it executed the session; the phone writes when it finishes one. Both may write, and the user deletes the duplicate in Health. No deferral, no pending-write state, no workout identity in the merge. | A missing workout is worse than a duplicate, and the user can delete one in seconds. Every deferral scheme needed cross-device state that the rest of the design does not otherwise require. An import-side overlap guard stays a contingency. |
| D12 | The watch's direct-to-server *execution writes* are retired; it keeps its device credential for read-only surfaces. | D3 has one committer; a second write path would reintroduce dual authority. |
| D13 | A plan binds to an execution when the local start falls inside `created_at…expires_at` and `for_date` is today or yesterday. | A 23:50 start synced at 00:10, or a start after the four-hour window, is the athlete's real session rather than an expired plan (WP1 B2). |
| D14 | `OfflineCapture` version 2 decodes and migrates version 1 in place. | An app update mid-workout must not make the in-progress capture unreadable (WP1 B3). |

**Execution is not prescription.** A substitution, an added set, or a corrected set is an
execution fact recorded with provenance. A client-applied load is a shipped suggestion the athlete
acted on, never a change to the prescription and never a re-solve. When performed work differs from
prescribed work, the record says so plainly: the workout did not do what was prescribed. The frozen
prescription is never rewritten, and no later read may imply that it was.

## 5. Execution identity (D1)

- `ios_issued_plan` gains `execution_id` (UUID), generated at issue. The plan payload carries it.
- `POST /api/ios/v1/workouts` accepts `execution_id` alongside `issued_plan_id` and binds it as the
  workout ID. Repeated calls with the same pair return the same workout (existing retry semantics).
- An offline phone start writes a local session under that ID; the first sync performs the same
  binding. Nothing else is stored while offline.
- A web start mints as today. Before minting, the server checks for an unexpired issued plan for
  today and returns `409 plan_pending_for_phone` unless the caller confirms
  (`start_anyway: true`); the UI shows the warning rather than a hard block.
- A phone opening a web-started workout adopts the server's workout ID (existing recovery path).
- If both exist anyway, they stay two sessions. Nothing is auto-merged, and the phone shows a
  "two sessions today" state. This requires the single in-progress invariant to be relaxed: today
  `workout.start` refuses to create any second in-progress session.
- Binding is judged by the athlete's start, not by the sync: a plan binds when the recorded local
  start falls inside `created_at…expires_at` and `for_date` is today or yesterday (D13).
- **WP5 implemented 2026-11-23:** the two-minute elapsed-time heuristic is gone. A start is decided
  by identity and state — the same execution id returns the running session, a different one may
  start beside an open session — so a delayed offline sync is never distinguished by how old its
  timestamp looks.

## 6. The ledger, and what it does not replace

The append-only ledger is **client-side**. It records intent, is written before the UI acknowledges
the action, and is replayed in order. It does not replace or duplicate server tables.

- Server canonical record stays `workout_set` (performed sets) plus the append-only `workout_event`
  stream (mutations, audit, execution changes and telemetry).
- Device ledger entries map to existing server writes: `start`, `add_set`, `execution_events`,
  `execution_change`, `complete`. Two markers are new: `late_reconciliation` and
  `reconciliation_closed`, both plain `workout_event` rows.
- Ledger entries are never aged out before acknowledgement; the queue is bounded by a capacity
  guard, never by time. The existing 16-entry journal and 28-day replay window are queue semantics
  and must not be inherited. *Recorded deviation: the shipped store has a 256-entry per-workout
  guard, ages nothing out, and flushes one attempt before refusing — see §22.6.*
- The materialised device state is the existing session snapshot extended with the catalogue
  version, the plan's execution ID, and per-device reconciliation status. It is rebuilt from the
  ledger on launch.

## 7. Merge rules (D2–D7)

**Ack-before-commit.** When the phone is reachable, the watch sends the set and waits for the
phone's acknowledgement before it treats the set as indexed. No acknowledgement within 3 s means
the watch proceeds as offline. This is what makes "if both are logging, they are connected" true.

**Amended 2026-12-16 by the [offline execution reliability plan](OFFLINE-EXECUTION-RELIABILITY.md)
(D-R5).** The watch records the set in its durable ledger before any phone attempt; the phone's
acknowledgement confirms ownership and index mapping, not whether the set happened. When the phone
is reachable, the live relay may still be used as a latency fast path, but no acknowledgement
window decides whether the local set exists. The phone remains the only server committer (D3/D12).

**At merge the phone:**

1. Reads its own committed sets for the workout.
2. Orders the watch's provisional sets by device sequence.
3. Performed-exercise first: for each `(exercise_id, plan slot)`, assigns the next free indexes
   after the current maximum, ascending.
4. Writes each set with its original `performed_at`, load, reps, RIR, velocity, source device and
   plan-slot provenance, under the same idempotent request shape used today.
5. Keeps a `local_set_id → set_id` mapping per device, so a later edit or removal from either
   device addresses the right row.
6. Uploads, then persists the merged state.

**Conflict classes and resolution:**

| Case | Resolution |
|---|---|
| Same event ID delivered twice | Deduplicated by identity |
| Two devices log the same exercise independently | Both kept, indexes assigned at merge (D2/D4) |
| Both edit the same set | Later edit by D5 ordering wins on value; both edits retained in the event stream |
| One removes, the other edits | Removed state wins; the edit is retained and surfaced as a note |
| Phone substitutes a slot the watch already performed | Set keeps its performed exercise and slot provenance; the slot shows substituted; no reassignment |
| Both modify the plan | Substitution is phone-only; additions merge in capture order |
| Both complete | Earliest `ended_at` is the completion; both events retained |
| Completion before the watch's events arrive | D8 late reconciliation, not a conflict |

**Ordering.** Causal order first (a set before its edit or removal; a plan revision before sets that
reference it). Then D5. Display order and accounting order are separate concerns: the index is
accounting, `performed_at` is display.

## 8. Late reconciliation (D8)

**Server implemented 2026-11-23** (`strength_coach/reconciliation.py`); the client half is C2.

- A phone that cannot reach the watch after finishing uploads with a `late_reconciliation` event
  carrying `pending_devices` and a deadline `reconciliation_window_days` (default 7) measured
  from **when the server opens the window**, not from `ended_at`: a phone-held finish can replay
  days after the session was recorded and must still open a live window for the watch's pending
  sets. It does not ask the athlete to choose between waiting and losing data; nothing is lost.
- The summary payload carries `reconciliation: {state, pending_devices, closes_at}`, and
  `pending_devices` lists only what is still outstanding. The phone shows "Apple Watch data
  pending" and refreshes when the watch syncs.
- A device that has nothing left to send is recorded through
  `POST /workouts/{id}/reconciliation {device_id}`, which settles the window as soon as nothing
  remains. Without it a synced watch would leave the session "pending" for the full week.
- Late sets are appended through the same add-set path with the original timestamps. Derived
  metrics (volume, e1RM inputs, VBT aggregation, calibration) recompute on read; the server does not
  store a second summary.
- After the window, a late arrival is preserved as a `late_rejected` event with its payload and the
  response says `reconciliation_window_closed`. It is visible in the event stream and excluded from
  aggregates.
- The UI must not show a completed session as final while reconciliation is open.
- **WP2a implemented 2026-11-23:** a late form rating is written to both the draft and the durable
  `session_form_rating` inside the window; execution telemetry stays observational and is bounded
  by the session's own timestamps, so a completed session accepts it without a window; and a
  rejected late set now preserves its per-rep velocities with the rest of its payload, so refusal
  never discards sensor data.
- **WP2b implemented 2026-11-23:** late removals are accepted inside the window and append a
  `clean_set` tombstone (a successor row that supersedes the old one and is itself voided), which
  is the same append-only mechanism a history edit already uses; the session totals are recomputed
  from live rows. A late correction of a removed set is refused with `409 late_event_rejected` and
  preserved — it never resurrects the set. The first completion still stands: a completion carrying
  an earlier `ended_at` appends a `late_finish` event with that instant and the completing device,
  and `ended_at` is never rewritten. A rejected late event also carries the originating device, so
  a refusal stays attributable.
- **WP2c implemented 2026-12-19:** a later or retried finish of an already-completed session is
  accepted idempotently for the same pairing (or a valid preserved header). It does not repeat
  materialisation; a non-empty `pending_devices` opens the window, an earlier `ended_at` appends
  `late_finish`, and `session_rpe`, `notes` and `productivity` fill only fields still blank.
  Recorded completion values are never overwritten, and a different pairing still receives
  `409 workout_not_active`.
  A stale explicit `plan_item_index` is kept as extra work with preserved provenance and the
  add-set response carries `attribution_dropped: {exercise_id, plan_item_index, set_index}` so the
  athlete can be told instead of the attribution being silently rewritten.
- `clean_set` is append-only in both directions (update and delete are blocked by triggers), which
  is why repair is expressed as supersession rather than mutation.

## 9. Load catalogue (D9)

**Current flag-on contract (2026-12-31):** `load-catalogue/v2` (§9.6). The v1 sections §9.1–§9.5
below remain the legacy flag-off path and the historical 2026-11-23 record.

### 9.1 Shape (load-catalogue/v1, flag-off legacy)

One entry per exercise, shipped inside the issued plan:

```json
{
  "catalogue_version": "load-catalogue/v1",
  "as_of": "2026-11-23",
  "exercises": {
    "competition_squat": {
      "load_source": "e1rm",
      "base_load_kg": 163.3,
      "accessory_load_kg": 140.0,
      "increment_kg": 0.5,
      "bodyweight": false,
      "power": false
    }
  }
}
```

`base_load_kg` is already decayed and calibrated by the server. The client multiplies nothing.

### 9.2 Client application (v1 only)

```
power or bodyweight     -> 0, or null with reason
essential slot, base    -> round_down(base_load_kg / (1 + (reps + rir) / 30), increment_kg)
accessory slot, held    -> round_down(accessory_load_kg, increment_kg)
neither                 -> null, reason: no_catalogue_base
```

Rounding uses decimal arithmetic from the decimal string, matching `loads.round_down`. No
`Double` intermediate. Missing `rir` falls back to plain Epley (`reps / 30`), mirroring
`estimate_e1rm`; this case must be tested because `load_for_reps` itself has no fallback.

### 9.3 Generation and parity (v1)

- **Implemented 2026-11-23 in `prescribe/catalogue.py`, with a stronger guarantee than the
  extraction originally proposed:** each entry is produced by calling `engine.build_item` itself,
  so there is no second implementation to drift. The earlier plan to extract a `load_recipe`
  module was dropped for that reason.
- One `RuleContext` and one calibration pass are shared across the taxonomy; exercises with no
  stored history emit a null entry without a build, and the accessory load reuses the resolver's
  own `_last_working_set`. Measured on the test account: 144 entries, **20.5 KB**, **0.64 s**.
- **Parity gate (implemented):** the shipped base plus the client formula must equal
  `build_item`'s load across exercises and (reps, RIR) pairs. This test is the contract; if it
  fails, the catalogue is wrong.
- Swift tests still need the same fixtures replayed, including boundary cases that land exactly on
  an increment.

### 9.4 Recording (v1)

- `ExecutionChangeRequest` gains `prefill_load_kg`, `prefill_catalogue_version` and
  `prefill_as_of`. **Implemented 2026-11-23**; `prefill_requested` is retained as the documented
  legacy path for one release and can be removed once the phone always sends a value.
- The server recomputes from the snapshot it issued and stores `prefill_verified`,
  `prefill_expected_load_kg` and, on disagreement, `prefill_mismatch_reason`. A mismatch records
  both values and never blocks the change: the number the athlete saw is kept.
- A substitution outside the catalogue, or one with no base, records a reason such as
  `no_catalogue_base`. It is never retro-solved and never falls back to the original exercise's
  load.
- **The event carries the replacement's own prescription** (2026-11-23): `sets`,
  `prefill_source`, `set_groups` (the slot's structure re-solved for the substitute, so a top set
  plus back-offs stays one), `top_set {status, reason_code}` and `resolved_by`.
- **Shape is preserved; top-set eligibility is not re-decided.** The slot's group structure belongs
  to what the athlete is training, so the loads move and the shape stays. Eligibility depends on
  the resolver's gates and the substitute's own history, so a substitute records
  `top_set: not_applicable, reason_code: substituted` rather than inheriting the original lift's
  decision. Warm-up ramps are not carried: a mid-session substitute is defined by load, sets, reps,
  RIR, groups and VBT.
- **VBT targets are shipped** in the catalogue for lifts with a trustworthy calibration, and come
  from the resolver on the server path, so a substitute has the same velocity target online and
  offline. Entries without a calibration carry no target, never a reconstructed one.
- **Online and offline may differ in provenance, never in kind.** A server solve is authoritative
  and stores what it produced; a catalogue prefill stores what the phone applied and is verified
  against the issued snapshot. `resolved_by` says which, and an offline record is never
  retro-upgraded later.
- **Back-flare alignment implemented 2026-11-23:** `resolve_replacement` now applies the per-item
  effort hold and erector dose before attaching warm-ups, so a replacement performed during a flare
  gets the same treatment as a planned item.

### 9.5 Back-flare alignment

`resolve_replacement` currently skips the per-item back-flare effort and dose modifiers. The fix is
small — they act only on `item.flare` — but it must reorder the path to
`build_item → flare effort → flare dose → warmup.attach → VBT`, because the effort hold re-solves
the load and ramps must be rebuilt after it. Readiness-level modifiers stay out of scope and the
asymmetry is recorded.

### 9.6 Exact-table v2 (flag-on, 2026-12-31)

Issue [strength-training-app#137](https://github.com/georgesdib/strength-training-app/issues/137)
selected the exact precomputed table after `load-catalogue/v1` failed to reproduce the forced
substitution path. For flag-on iOS issuance, the Rust core derives the table and returns it beside
the resolved plan in the same resolver call; the phone decodes v1 and v2. Flag-off issuance keeps
v1. The server implementation is
[strength-training-app#146](https://github.com/georgesdib/strength-training-app/pull/146) and the
client decoder [StrengthApp#73](https://github.com/georgesdib/StrengthApp/pull/73); both were merged
on 2026-12-31 (client `88280c2` first, then server `2d979fa`), not deployed at this update. The
updated client build must be installed before the server flag-on path emits v2, because an older
build decodes only v1.

**Shape.** One entry per taxonomy exercise, with the grid stated in the document (the example
shows scalar cells, which broadcast):

```json
{
  "catalogue_version": "load-catalogue/v2",
  "as_of": "2026-12-31",
  "grid": {"reps_min": 1, "reps_max": 20, "rir_min": 0, "rir_max": 5},
  "exercises": {
    "competition_squat": {
      "available": true,
      "unavailable_reason": null,
      "unavailable_detail": null,
      "bodyweight": false,
      "power": false,
      "time_based": false,
      "increment_kg": 0.5,
      "load_source": "e1rm",
      "load_unknown_reason": null,
      "sets_cap": null,
      "sets_delta": 0,
      "dose_load_kg": null,
      "dose_sets_cap": null,
      "essential": {"load_kg": 130.0, "effective_rir": 2},
      "accessory": null,
      "vbt_targets": {
        "5": {
          "target_mps": 0.65,
          "low_mps": 0.58,
          "high_mps": 0.72,
          "rep_count": 5,
          "rir_low": 1,
          "rir_high": 3,
          "scope": "lift",
          "n_sets": 3,
          "n_sessions": 5
        }
      }
    }
  }
}
```

`essential` and `accessory` each hold `load_kg` and `effective_rir`, either a scalar broadcast
over the grid or values in row-major order (reps outer, RIR inner), 120 for the current grid.
`accessory` is null when it is identical to `essential` or when the exercise is unavailable. The
phone reads the grid from the document and does not assume its bounds. An unavailable exercise
(`available: false`) carries a typed `unavailable_reason` (for example `injury_excluded`) and no
table. A missing load carries `load_unknown_reason`. `sets_cap` and `sets_delta` state the set
ceiling and delta the forced shape applies; the cells already carry any live dose load ceiling.
VBT targets are sparse by rep count and absent when there is no trustworthy calibration.

**Client application.** The phone is lookup-only for v2:

- Select the essential or accessory shape and read the exact exercise, reps and RIR coordinate.
  Power work reads the RIR floor; any other shape without an RIR and any coordinate outside the
  stated grid gets no prefill (`outside_catalogue_grid`).
- Use the returned `load_kg` and `effective_rir`; apply the stated `sets_delta` (floor one set)
  then `sets_cap`. A live dose is straight sets and its load is already the cell value. An
  unavailable exercise is never offered, a null cell keeps its stated reason, and a missing VBT
  target stays absent.
- The client does not use the v1 Epley/modifier tail or extrapolate for a v2 catalogue.
- The server verifies from the issued snapshot and records `effective_rir` beside the request
  `rir_target`; the execution event keeps `rir_target` as the slot/request RIR and carries the
  catalogue's `effective_rir`, which the client displays after sync. `resolved_by` is
  `"catalogue"` and `prefill_source` is `"catalogue_table"` (or `"flare_dose"`, `"bodyweight"`,
  `"power"`, `"none"` for those cases).

**Generation, parity and coverage.** The table is a dedicated core derivation reusing the forced
path's own history basis/decay, load-fact, safety, eligibility, flare/continuity, `reduce_slot` and
load-solve primitives; it is not synthetic sessions through selection/search and not a second
policy implementation. The acceptance gate is Rust-to-Rust: every covered cell must equal the
load and effective RIR of the forced-substitution path, with the plan unchanged when a catalogue
is requested. There is no Python v1 parity oracle for v2. The covered grid is reps 1–20 and RIR
0–5; outside it there is no prefill and the server solves on demand. The table is per issued plan
(no cross-plan cache), requested only on iOS issuance, and best-effort: a failed or malformed
catalogue omits it with a typed error and the plan still resolves. The v2 table is larger than v1;
see §15 for the transport note and the unmeasured watch-transfer caveat.

## 10. Ownership and authorization (D10)

- `owner_device_id` is retained as provenance and reported, not enforced as a gate.
- Authorization: a write is accepted from any non-revoked device belonging to the session's pairing;
  a revoked device is refused immediately, whatever it holds locally.
- Slice S5 removes `409 not_owner`, the takeover endpoint and phone mirror mode, updates the tests
  that assert them, and removes the user-visible "Logging on Apple Watch" state. This is a
  user-visible removal and needs its own approval point and documentation update.

## 11. HealthKit (D11)

- `sessionUUID` is the key. The watch writes when it executed any part of the session; the phone
  writes only when the watch took no part.
- A phone that must finish before reconciliation cannot yet know: it writes with `sessionUUID` in
  the workout metadata, and the import reconciles on that key instead of creating a second workout.
- Exact behaviour at the boundary is settled in WP4 with a device test, not in this document.

## 12. Technique throttle

- Server already implements MOD-TECH-001 (bounded load cap, RIR floor, compared against modifiers
  already applied rather than stacked).
- Add `technique_throttle` (boolean, main-work scope only) to the closed iOS settings schema and
  pass it into the resolver call, matching the web path. No pattern picker on the phone.
- The issued plan must make the modifier visible (rationale ref `MOD-TECH-001`) so lighter loads are
  explained to the athlete.
- No ledger or offline impact: the throttle is frozen into the plan at issue. Changing it
  mid-workout is out of scope.

## 13. Contract amendments (applied 2026-11-23)

All amendments below are in force; the applied text is in the watch contract (§14.1 and the
sections named), and `IOS-CLIENT-PLAN §5` was updated in the same change.

**IOS-WATCH-CONTRACT §8** — replace the start gate bullets with: a plan carries `execution_id`; the
watch may start offline from its cached plan and binds the ID at first sync; start no longer requires
the home server, the phone, or a relay.

**IOS-WATCH-CONTRACT §9** — replace ownership transfer with provenance plus device-scope
authorization; remove the mirror-mode and takeover paragraphs; state that any non-revoked paired
device may log.

**IOS-WATCH-CONTRACT §10.4** — mark superseded: DEC-RESOLVER-23 already retired
`409 plan_item_mismatch`; a stale `plan_item_index` is extra work with preserved provenance. The
document is currently stale relative to that decision and should be corrected in the same edit.

**IOS-WATCH-CONTRACT §14** — add `technique_throttle` to iOS prescription settings; add
`execution_id` to start; add `prefill_load_kg`/`prefill_catalogue_version`/`prefill_as_of` to the
execution-change request; add `409 plan_pending_for_phone`; add the reconciliation block to the
summary.

**IOS-WATCH-CONTRACT §21** — remove the deferred pending-session shell; offline start is
implemented (2026-11-23) and needs no shell.

**IOS-CLIENT-PLAN §5** — the offline table's "start still requires connectivity" row now reads
"a start uses the downloaded plan with no connection".

## 14. Work packages and slices

**WP0 — this document and the amendments.** Gate: owner approval. No code.

**S0 — technique throttle** (independent, no dependency on the rest). Server field + pass-through,
client toggle, plan display. Shippable on its own.

**S1 — identity, ledger, watch-only reap.** Prerequisites from WP1: the bind rule (D13), the
capture-version migration (D14), and the relaxed in-progress invariant (D1). Then: execution ID at
issue; adopt path; device ledger and rebuild; watch executes a full session offline with sets and
finish; phone merges and uploads.
Proves the pipeline end to end. No substitutions, no concurrent logging.

**S2 — concurrent and never-reject merge.** Ack-before-commit; provisional sets; renumbering;
provenance UI; conflict classes and the single edit-vs-remove prompt.

**S3 — offline plan changes.** Load catalogue (v1 scalar and its client tail; flag-on v2 exact
table in §9.6), parity gate, phone substitution, additions on either device, back-flare alignment.

**S4 — lifecycle.** Offline start, late reconciliation (D8), HealthKit boundary, termination and
reboot recovery, upgrade mid-workout (adopt existing queues), device-restart acceptance.

**S5 — ownership removal and the visible simplification.** **Implemented 2026-11-23 on both sides
(items 1–7).** The authorization change and the UX
change land together, because the second depends on the first:

1. Remove the `409 not_owner` gate; `owner_device_id` stays as provenance (D10).
2. Remove `execution_target`, `target_device_id` and `409 wrong_execution_target` from start; the
   plan is targeted at the **pairing**, and the live-plan uniqueness becomes one row per pairing
   instead of one per target device.
3. **Remove the iPhone/watch execution-target picker from the request screen.** It exists only
   because a plan currently names its executor; once the plan is pairing-scoped, the device that
   presses Start is simply the device that starts. This is a product change, not a side effect,
   and it must be reviewed as one.
4. Remove mirror mode: the "Logging on Apple Watch" banner, the disabled controls and
   `isMirroringWatchSession` guards. The phone is editable whenever a session is open.
5. Retire `POST /workouts/{id}/takeover` and its `MutationKind.takeover` journal entry.
6. Retire the WP8 "Send to iPhone" relay and the watch's direct execution writes (D12); the watch
   keeps its credential for read-only surfaces only.
7. Update every test that asserts these behaviours — the server ownership suite, `WatchMirrorTests`,
   the takeover case in `Phase2ClientTests`, and the `not_owner` case in
   `WatchExecutionEngineTests`.

**Item 6 is done (2026-11-23).** The watch no longer writes execution directly: start, sets,
form, telemetry and finish travel to the phone, which commits them with its own credential and the
watch's operation id. (Corrections and removals were never authored on the wrist; their relay cases
were removed on 2026-12-13 — §22.6.) The old phone→server relay that used the watch token
is gone, and the server now enforces the rule: a watch token gets `403 watch_read_only` for every
execution write. Abandon stays open to any device as the safety valve, and reads are unchanged.

Everything else is in: `execution_target` and its index are gone, `pairing_device_id`
(migration `0078`) is the plan's scope, migration `0079` drops the legacy target columns,
`owner_device_id` is provenance, and takeover and mirror mode no longer exist in either client.
The watch may still start a pairing plan; only its execution writes are read-only.

Each slice: own branch, its own acceptance, and a rollback that returns to the previous behaviour
without data loss.

## 15. WP1 audit checklist (before S1)

**Complete 2026-11-23.** Findings, severity and the three decisions required before S1 are in
[UNIFIED-OFFLINE-EXECUTION-WP1-AUDIT.md](UNIFIED-OFFLINE-EXECUTION-WP1-AUDIT.md).

1. Confirm the start path can bind a supplied `execution_id` without breaking idempotency receipts.
2. Establish what the watch's cached plan actually contains, and whether plan + catalogue fit the
   WatchConnectivity delivery path (the application context is reserved for the credential
   handshake; plan and catalogue may need file transfer).
3. List every test asserting `not_owner`, mirror mode and takeover, so S5's removal is explicit.
4. Confirm `build_item`'s load branch extracts cleanly (it depends on `_resolve_flare_policy`,
   `context.entity`, `thresholds`, `_last_working_set`).
5. Confirm the migration path for the existing pending journal and offline capture queue on update,
   or gate the release on queue-empty.
6. Measure catalogue size on a real account and the resulting plan payload.

**B5 settled 2026-11-23.** A measured plan is 12.9–13.7 KB for 6–7 items; a catalogue entry is
274 B, so the 144-entity library is ≈39.5 KB. Worst case ≈53 KB against a 65,536-byte
WatchConnectivity ceiling. **Decision: plan and catalogue travel by `transferFile`, not by
application context or `transferUserInfo`.** A trimmed entry (~180 B, dropping the provenance ref)
brings the library to ≈26 KB if a message transport is ever preferred, but file transfer removes
both the ceiling and the size coupling.

**2026-12-31 v2 note:** the exact v2 table is larger than the v1 scalar (roughly 100 KB on
current full-history data) and still travels by `transferFile`; the watch-transfer cost of the
larger table has not been separately device-measured.

## 16. Acceptance matrix (physical devices)

**Server-side walking skeleton implemented 2026-11-23:** one HTTP conversation covers adopt → log →
finish with a pending device → late set with its original instant → totals recomputed → device
resolved → window closed (`tests/test_ios_workflow.py::test_the_whole_offline_flow_reconciles_end_to_end`).
It is the reference the Swift work was written against. **Owner-confirmed 2026-11-25:
physical-device user testing was done.** The record is
`StrengthApp/docs/acceptance/device/14-offline-execution.md`; the matrix below is retained as the
reference rather than as an itemised pass/fail log.

The matrix, retained as the reference:

1. Phone-only, airplane mode, full workout start → finish → sync.
2. Watch-only, phone powered off, full workout start → finish → later sync.
3. Both logging concurrently while connected, then reconnect.
4. Both logging concurrently while partitioned, then reconcile.
5. Terminate each app mid-set; relaunch; state restored exactly once.
6. Watch reboot mid-workout.
7. Phone finishes while the watch is unreachable; late sets arrive within the window; summary updates.
8. Late set after the window is rejected-late and preserved.
9. Offline substitution on the phone; watch continues on the old slot; merge keeps both.
10. Technique throttle on: loads lower and explained.
11. Phone lost or wiped with unreconciled watch data: the watch session survives locally.

## 17. Risks and non-goals

**Risks:** WatchConnectivity suspension delays (mitigated by explicit triggers and a visible pending
state); catalogue staleness on a plan issued days earlier (bounded by `as_of` and the 4-hour plan
window); stale clock offsets after a watch reboot (D5 fallback); two sessions on the same day in the
web-start edge (D1 soft check, no merge); HealthKit duplication before reconciliation (D11 key);
device storage growth from an uncapped ledger (bounded by acknowledgement, not age).

**Non-goals:** a Swift resolver; server-side event sourcing or a database migration; a generic sync
framework; resurrecting plan editing; watch-authored substitutions (D9 of the resolver plan stands);
mid-workout technique-throttle changes.

## 18. MacBook handout — Swift work

Everything below is client work for the MacBook, because this checkout has no Xcode and device
acceptance is a MacBook responsibility. Branch `offline-execution` in `StrengthApp`, PR into
`development`, and report test status per item; never commit `LiveConfig.swift`, and never claim a
device result from a simulator run.

**2026-12-31 note:** the catalogue-prefill steps below describe the v1 tail. For flag-on v2 plans
the client is lookup-only under §9.6; keep the v1 tail for legacy/flag-off plans only.

**Constraints that do not change:**

- No resolver, no training policy, and no load calculation beyond the catalogue lookup (the §9.6
  exact-table lookup for v2; the §9 v1 tail for legacy flag-off plans).
- Ownership, mirror mode, `execution_target` and the picker are already removed (S5, 2026-11-23);
  do not reintroduce them. The watch writes through the phone, and the server refuses execution
  writes from a watch token.
- Do not add a second write path to the server for the watch.

**C1 — S0 client (small, unblocked).**

1. Add the `technique_throttle` toggle (main work only) to the prescription request and send it in
   `settings`. The server half is implemented; see the contract §14 row.
2. Show on the issued plan that MOD-TECH-001 is in force, so lighter loads are explained. The item's
   rationale refs carry it.
3. Decode `execution_id` from `POST /prescriptions` and `GET /plans/current`, store it with the
   cached plan, and send it with `POST /workouts`; send `started_at` when the start came from a
   cached plan rather than a live request.
4. Substitution and addition requests send `prefill_load_kg` computed from the shipped
   catalogue — `round_down(base/(1+(reps+rir)/30), increment)` for an essential slot, the
   accessory value otherwise — with `prefill_catalogue_version`. A `prefill_verified: false`
   response is a diagnostic for the logs, not something to correct silently in front of the athlete.
5. Tests: settings encoding, `execution_id` round-trip, start body shape, the catalogue prefill
   formula against the server's fixtures, and the "plan changed" banner path.

**C2 — S1 client (after C1).**

1. `OfflineCapture` version 2: decode and migrate version 1 in place (D14). A mid-workout update
   must not make the capture unreadable. Test with a real version-1 fixture.
2. Ledger entries: `entry_id`, `workout_id`, `device_id`, `device_seq`, `kind`, `payload`,
   `created_at_local`, `clock_offset_s`, `plan_watermark`, `ack_state`; no age-out before ack.
3. Plan-only cache on the watch (B4) delivered by `transferFile` (B5), so a start needs nothing but
   the cached plan and the execution id.
4. Offline start on either device under the plan's `execution_id`.
5. Ack-before-commit: when the phone is reachable, a watch set is provisional until acknowledged;
   after 3 s without an acknowledgement it proceeds as offline.
6. Merge: the phone renumbers colliding `(exercise, set_index)` after the current maximum in capture
   order, preserves warm-up indexes ≥1000, keeps device provenance, and never rejects a set.
7. Edit/remove translation through the per-device `local_set_id → set_id` map.

**Acceptance for C2** (physical devices, from §16): watch-only with the phone powered off; both
logging while partitioned then reconciled; terminate each app mid-set; and a version-1 capture
upgraded mid-workout.

**C1/C2 additions from the audit close-out (2026-11-23):**

1. An execution change now returns `resolved_by`, `set_groups` and `top_set`. Render the groups
   as the substitute's prescription — a top set plus back-offs stays one — and show
   `top_set: not_applicable` rather than the original lift's top-set numbers.
2. A substitute may carry `vbt_target` (catalogue path) or `vbt` (server path); show the velocity
   target when present, never invent one.
3. There is no `prefill_requested` flag. Send `prefill_load_kg` when you applied the catalogue;
   send `prefill_catalogue_version` with no value to record a catalogue miss; send neither and the
   server solves.
4. Correct a set with **one** `update-set` call — never remove-and-re-add. The correction keeps
   the set's `set_id`, which the merge's `local_set_id → set_id` map and the telemetry links depend
   on. A late removal is accepted inside the window; a late correction of a removed set returns
   `409 late_event_rejected` — keep it unsent and show it, don't retry.
5. The server no longer mints an execution id for a plan issued before the column existed; a plan
   without one answers `409 plan_not_bindable`, and the fix is to request a fresh plan.

**C3 — HealthKit writer policy (WP6, this is the audit's one client task).**

D11 is now four lines and needs no cross-device machinery:

- The watch saves one HealthKit workout whenever it ran the session, through the existing
  per-device finaliser keyed by `sessionUUID`. That mechanism is unchanged.
- The phone saves one when it finishes a session.
- If both finish, both save, and the user deletes one in Health. The app must not delete, merge or
  "fix" HealthKit records automatically.
- No deferral, no pending-write state, no HealthKit identity in the merge, no timeout.

Acceptance: a watch-only session produces one workout; a phone-only session produces one; a
session finished on both produces two, and the athlete can delete either without breaking the
server record (the training data comes from `workout_set`, not HealthKit).

**C2 additions for late reconciliation (server ready):**

1. On finish, send `pending_devices` naming the devices whose events have not arrived (the phone
   knows: it is the one that could not reach the watch). An empty list opens no window.
2. Do not present the finished session as final while `reconciliation.state` is `open`; show
   "Apple Watch data pending" and refresh the summary when the watch syncs.
3. When a late set is refused with `409 reconciliation_window_closed`, keep the device's own copy
   and show it as unsent — the server has preserved it, but only for audit.

## 19. Review dispositions (2026-11-23)

The external review raised five work packages. Recorded here so a later reader does not re-raise
what was decided.

**Accepted and implemented (server):** WP1's parity test against `resolve_replacement`; the
erector-dose divergence; carrying the replacement's prescription (narrowed — see below); WP2's gap
for late events; WP2.3's preservation of a rejected event's payload, including per-rep velocities;
WP5's removal of the elapsed-time heuristic.

**Rejected, with reasons:**

- **WP2.2** — device sequence numbers and stable UUIDs for every server event. The per-device
  idempotency receipt already makes retries safe, and per-event device provenance is a migration
  with no consumer today.
- **WP2.4** — the five-state reconciliation machine. You rejected it; the window is time-bounded
  (D8) and a device is settled explicitly or by elapsed time, not by a richer state graph.
- **WP1.2 as written** — carrying warm-up runs and full VBT provenance inside every execution event.
  Narrowed to the fields the athlete acts on plus the shipped VBT target, because the performed set
  is the durable record (DEC-RESOLVER-23) and the event is a view hint.

**Deferred to S5, now implemented:** `execution_target`, ownership, takeover, mirror mode and the
picker are removed on both sides; the watch commits through the phone and the server refuses
execution writes from a watch token.

**Recorded, not code:** WP6's writer policy (D11) is a client decision; the server has no HealthKit
involvement.

## 20. Release sequencing (server deployed first, 2026-11-23)

**Status:** released. The server was deployed on 2026-11-23; the app build was installed and
physically user-tested, owner-confirmed 2026-11-25. The owner chose app-first, but the server was
deployed first during the offline close-out; that decision is now historical.

The server branch and the old app are incompatible in both directions: the old app sends
`prefill_requested` and `execution_target`, which the server no longer accepts; a new app sends
`execution_id` and `prefill_load_kg`. **The live server is new**, so old app builds cannot request
a new plan or substitute; keep old installs short-lived.

**Verified state**

1. Server `development` at `34e7f29`: `check.sh full` **2469 passed, 1 skipped**; deployed on the
   ODROID with migrations `0076`–`0080` applied; service active.
2. Client `development` at `4032561`: `scripts/ci.sh` **569 passed, 1 skipped**.
3. Pre-deploy database backup: `coach-before-offline-execution-20261123T231714Z.db`,
   `quick_check = ok`.

**Release record**

The phone and watch were installed from the same build and user-tested against the deployed
server. Physical-device user testing was owner-confirmed on 2026-11-25; no itemised scenario log
is retained here.

**2026-12-14 — §22 follow-up deployed.** The ODROID checkout was fast-forwarded to server
`development` @ `6ff3213` (P4 plus the 46 commits that had accumulated on the branch) by the
owner; the service restarted active, and the pre-deploy copy is
`backups/coach-before-p4-20261214T070901Z.db` on the host. The client side of the follow-up
(P6, P0–P3, P3b-1) is committed on client `development` and `scripts/ci.sh` is green, but the
installed phone build predates it: a fresh install is needed before the device pass. The
`WindowClosed` 409 fix found by P5 landed after this deployment and needs the next one.

**Rollback**

- The app build can be held back independently.
- Before `0079`/`0080`, rollback is a redeploy of the previous server commit; migrations `0076`–
  `0078` are additive and may stay.
- After `0079`/`0080` dropped `target_device_id`/`execution_target`, rollback to a pre-S5 server
  needs the database backup restored. Rehearse once before the app release if a rollback is
  possible.

**After the release**

1. Record the deployed server and app commits in the release notes.
2. Advance submodule pointers only on an explicit portfolio consolidation request.

## 21. Status and change control

This document is the canonical cross-repository statement for offline execution. Component
implementation detail belongs in `strength-training-app/docs/` and `StrengthApp/docs/`; the
contracts stay canonical here. Status normally changes with evidence: code merged, tests green,
and the §16 device acceptance recorded; an explicit owner decision may close a plan with a missing
device pass waived and recorded in the plan. No submodule pointer is advanced as part of this work
unless explicitly requested.

## 22. Follow-up: offline gaps and the execution-package plan (audit 2026-12-13)

**Status: closed by owner decision 2026-12-18; the §22 physical-device checklist was waived and not
run, while the separate offline execution reliability plan's full WP6 physical-device acceptance
was owner-confirmed 2026-12-20.** P6, P0–P4 and P3b are implemented or verified, P5 close-out and
the post-P5 review and drain fixes are done, and P0c including its delta phase is implemented on
both sides. The
[client acceptance checklist](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/14-offline-execution.md)
§22 follow-up remains an unrun checklist; the owner closed §22 without it. This section began as a
WP0-style record for a read-only audit and now carries the delivered package. It changes nothing in
§1–§21 except the recorded deviation in §22.6; it carries its own owner gate (§22.7), and no
submodule pointer moves with it.

**Follow-up 2026-12-16 (closed 2026-12-18):**
[Offline execution reliability](OFFLINE-EXECUTION-RELIABILITY.md) is the approved plan for a
durable watch-to-phone handoff and a single local-first write path. It is now closed: WP1/WP2,
WP3, WP4 and WP5 are applied and WP6 was owner-confirmed closed on 2026-12-18; the client closure
record carries no itemised device scenario results. The §22 physical-device pass was not run; the
owner closed §22 by decision on 2026-12-18 with that pass waived. On 2026-12-20 the owner completed
the full WP6 physical-device acceptance, including the connected mixed iPhone + Apple Watch workout;
record 21 records the session evidence. The §22 physical-device checklist remains unrun and waived.

**Summary.** The original plan closed the offline **continuity** machinery: device-independent
start, the client ledger with the phone as sole committer, never-reject merge, the load catalogue,
7-day late reconciliation and ownership removal. Audited against the §1 objective — "during a
workout the phone and watch need no server except to generate and later save the workout" — three
behaviours the §14 work packages had not closed. Two replay-path findings (§22.1.1) constrained
how the fix had to be built; the decisions then open were listed in §22.4.

### 22.1 Verified gaps

Read from the code on 2026-12-13: client `development` @646d5ba, backend `rust-port` @81a59f01.
`rust-port` was the branch carrying the Python implementation at the time of the audit, not a Rust
rewrite; the earlier `2b41570a` pin had moved four commits, so every citation below was re-read at
the head. The P4 change itself lands on `development` (O10).

| During-workout action | Offline today | What it costs | Verified location |
|---|---|---|---|
| Start from a cached plan | queues locally, but only after the POST fails; a known-offline state is never consulted | one 10 s POST timeout per attempt | `AppModel.swift:3100` → `:3174` → `:4650`; timeout at `IOSAPIClient.swift:1416` |
| Add set | offline through the ledger | none | `AppModel.swift:3223` → `:4586` |
| Rate form | offline through the ledger | none | `:4704` |
| Complete | offline through the ledger | none | `:3977` |
| Edit a server-confirmed set | **hard-blocked** | the correction cannot be made | `:3267` |
| Remove a server-confirmed set | **hard-blocked** | the set cannot be removed | `:3322` |
| Edit a pending (unsynced) set | **impossible**, although the blocked message says otherwise: `saveEdit` requires `setId > 0`; only removal works | the set cannot be corrected | `ExerciseWorkoutView.swift:524`, `:811` |
| Substitute exercise | ~10 s block, then journaled local | one 10 s POST timeout, with no phone-relay fallback | `IOSAPIClient.swift:973` (contrast `:1017`, `:1074`); picker `AppModel.swift:3428` |
| Add exercise (extra work) | as substitution, and the UI answers its own training question with 8–12 reps at RIR 2 | one 10 s POST timeout plus a client-authored default | `ActiveWorkoutView.swift:714`, `:722` |
| Exercise history on screen | network-only, in-memory | empty screen offline | `AppModel.swift:3491` |
| Exercise detail | in-memory only, cleared on a forced catalogue refresh | empty after relaunch | `:3466`, `:3435` |

P6 (implemented 2026-12-13, §22.5) removes the start cost below, and P0 fills the two history and
detail rows from a captured bundle; the rows stay as the audit baseline.

The ~10 s rows are latency and coherence gaps, not data-loss gaps. Nothing is discarded while the
request times out: a substitution is journaled with an optimistic row and reports "Saved on this
iPhone" (`AppModel.swift:3657`), and a start or set is queued in the ledger once the failure is
detected. Only the rows marked **hard-blocked** or **impossible** refuse the action outright.

Two corrections to the first draft of this audit:

- The picker is not "network-only unless the disk cache was populated". `loadExerciseCatalogue`
  serves the disk cache and then still performs a live GET (`AppModel.swift:3428–3455`); the cache
  only prevents an empty list, so the sheet's task always waits out the request.
- The fallback to the plan item's reps/RIR holds for a substitution only. An addition sends 8–12
  reps and RIR 2 from the view (`ActiveWorkoutView.swift:722`) — a client default, not a plan
  value — so P2 must say what an offline addition sends.

### 22.1.1 Replay-path findings

Found while checking the citations above. They constrain P1 and P2 more than the gap table does.

- **A queued write cannot reach a session completed elsewhere.** `syncOfflineCapture` refuses to
  replay unless the server's active workout still matches the local one
  (`AppModel.swift:4818–4822`). The server would accept the work inside an open window
  (`server.py:3239–3257`, `workout.py:2831`), so D8's late path is unreachable from the outbox:
  "never lose a set" holds only while this device still holds the active session.
- **One conflicted entry stops the whole outbox.** A `.conflict` entry breaks the loop before it is
  attempted (`AppModel.swift:4830`), and `handleReplayFailure` marks any definitive 4xx as
  `.conflict` (`:4962`). One refused late correction therefore blocks every set behind it.
- **The journal still carries the ordering guarantee.** The journal is flushed before the outbox
  because a substitution must land before the sets logged against it (`:4799–4807`). Moving
  execution changes into the ledger (P2) removes that guarantee; it must be replaced by
  `deviceSeq` ordering, not dropped.
- **The ledger's own limits are half-real.** `maxOperations = 128` is enforced
  (`OfflineCapture.swift:223`, throwing `.full`), while `retention` and `replayWindow`
  (`:224–225`) are declared and read only by tests; an entry is replayable whenever it is
  `pending` (`isReplayable`, `:93`). See §22.6.

### 22.2 Where an offline substitution gets its values (answer to owner question)

When a substitute is confirmed offline, `localExecutionChange` builds the replacement from **two
durable sources already on the phone — no server:**

- **Loads** — from the **shipped load catalogue** (`CachedIssuedPlan.loadCatalogue` →
  `activeCatalogue`), via `catalogue.prescription(...)`. A `load-catalogue/v2` table (flag-on
  issuance, §9.6) returns the exact load and effective-RIR cell for the exercise's
  essential/accessory shape and reps/RIR coordinate; the phone uses that cell and does not
  extrapolate outside the grid. A `load-catalogue/v1` table (flag-off or older plans) keeps the
  D9 tail: an essential slot uses
  `round_down(base/(1+(reps+rir)/30), increment)`; an accessory slot uses the held accessory
  load; a live erector dose (`doseLoadKg`) overrides and caps sets; bodyweight/power/miss decline
  with a reason (`no_catalogue_entry`, `no_increment`, `no_catalogue_base`, …).
- **Sets** — for v2, the substituted **plan item's** set count (`item.sets`) adjusted by
  `sets_delta` (floor one set) and capped by `sets_cap`; a live dose is straight sets and its load
  is already the table cell. For v1, the substituted plan item's set count, capped by the live
  dose set cap.
- **Set groups / shape** — the substituted plan item's `setGroups` reshaped by `catalogue`
  (`Self.shape`), so a top-set-plus-back-offs stays one group. Top-set **eligibility** is frozen
  to `not_applicable, reasonCode: substituted` — a substitute never inherits the original lift's
  top-set decision.
- **Reps** — for a substitution, the plan item's `repsLow`/`repsHigh` when the caller does not
  override; the substitution UI passes none, so it falls back to the item. An addition is
  different: the view supplies 8–12 reps and RIR 2, so an offline addition records the athlete's
  added work with the UI's default rather than a plan value.
- **RIR** — for v2, the table's effective RIR at the chosen shape/coordinates (power work reads
  the RIR floor); the request/slot RIR remains `rir_target`, and the execution view displays the
  effective RIR once synced. For v1, the plan item's `rirTarget` (substitution only; see the
  addition note above).
- **VBT target** — for v2, the entry's `vbt_targets` value at the exact rep count; for v1, the
  entry's `vbtTarget`. **Only when the lift has a trustworthy calibration**; an entry without one
  carries no target and the substitute shows none (never reconstructed). This mirrors the server
  rule (DEC-RESOLVER-23, §9.6).

So loads, sets, reps, RIR and (when calibrated) VBT all come from the catalogue plus the frozen
plan item — the phone does not re-solve training. **But** the current UI still hits the server
before reaching this local build (the ~10 s path in §22.1), so offline substitution does **not**
yet behave as D9 intends end to end; the fix is §22.5 P2.

### 22.3 Root cause, restated

Three independent causes, not one:

1. **Transport-first policy.** Every mutating path attempts the network and only then considers a
   local fallback, and `offlineCaptureActive` (`AppModel.swift:615`) is consulted by add-set,
   form and finish but not by start, substitution, history or detail. One shared "known offline"
   predicate would remove the 10 s penalty from all of them at once.
2. **Three write mechanisms.** The ledger (add-set, form, finish), the journal (substitution,
   addition, corrections on an ambiguous failure) and "no offline path at all" (edit, remove)
   coexist. Which one a write lands in is an accident of the call site, and only the ledger is
   ordered.
3. **Reference data is never captured.** The plan-download handshake is the one
   guaranteed-online moment, and it caches the plan and the load catalogue only.

### 22.4 Decisions (owner-decided 2026-12-13; O1, O4, O5, O7, O8 marked as implementer defaults)

| ID | Decision | Resolution |
|---|---|---|
| O1 | What counts as "known offline" for a short-circuit | `offlineCaptureActive` plus a transport failure within 60 s, so the first action after leaving Wi-Fi does not pay the timeout. Applied to start, substitution, history and detail together (P6). *Implementer default.* |
| O2 | Phone-side identity for a pending set | **Correctable offline.** One domain: the ledger's negative `Int` (`OfflineCapture.swift:70`); `LocalSetMap` is keyed by `deviceId` + `String` for the watch relay (`SetMerge.swift:99–115`), so the phone gets its own keying. Correcting a pending set rewrites the queued `addSet` payload rather than enqueuing a dependent update. *Owner-decided.* |
| O3 | A late execution change after completion | **Accepted in-window.** The server takes an `addition` inside an open window through P4; a late `substitution` stays refused, which is what DEC-RESOLVER-42 decided. A genuine conflict stays 400 `validation_failed` (`server.py:3375`) and the client skips and continues. *Owner-decided; needs the P4 contract row.* |
| O4 | Ledger capacity | 256 with a test, or a per-workout bound. Make `retention`/`replayWindow` real or delete them: a declared-but-unread limit is worse than none. *Implementer default.* **Resolved 2026-12-14 (§22.6): the windows are deleted, the bound is 256 per active workout, and a full queue is flushed once before it refuses.** |
| O5 | Capture format when kinds are added | Unknown entries must decode opaquely so an older build keeps the file; if that cannot be done, bump to v3 with a D14-style in-place migration. Test the downgrade, not only the upgrade. *Implementer default.* |
| O6 | P0 scope | **Phone-only bundle for every catalogue exercise, last 5 sessions each, refreshed incrementally** with a 7-day TTL per entry. Widened from plan items only on 2026-12-13: a substitution can land on any exercise, and an incremental cache makes the first library-wide sweep the only expensive one. Staged and written atomically, backup-excluded through `URLResourceValues`. *Owner-decided.* |
| O7 | P3 acknowledgement semantics | Hold-and-ack on transport and 5xx only; a definitive 4xx still returns to the watch as a rejection. Ack-before-commit (D2) remains the point, not extra durability: the watch already persists. *Implementer default.* |
| O8 | Window policy on replay | D8's responses reused verbatim: `reconciliation_window_closed` and `late_event_rejected` keep the local copy, show it unsent and never retry automatically. *Implementer default.* |
| O9 | What the manual refresh is allowed to do | **Flush, reconcile and re-capture.** Send the outbox now, reconcile plan state, and re-capture the reference bundle — no plan request, no start, and no second write path. It bypasses the P6 short-circuit for that one action. *Owner-decided.* |
| O10 | P4 branch | **`development`**, with the contract row moving in the same change. Superseded the earlier `rust-port` choice on 2026-12-13: server changes belong on the branch the server is deployed from. *Owner-decided.* |
| O11 | Release slicing | **P6 + P0 first**, then P1, then P4 and P2 together with the server first (`§20`), then P3, with P5 and the close-out last. *Owner-decided.* |
| O12 | Extra-work reps/RIR offline | **Editable by the athlete.** The view's 8–12 at RIR 2 becomes a starting value the athlete can change, never a default recorded as if the plan supplied it. *Owner-decided.* |
| O13 | How the client obtains reference data | **One server-built bundle with `server_id`, not a per-exercise sweep, and no fallback for older servers** — the owner upgrades both sides together. `server_id` also becomes the cache identity, so Home and Away are one pairing. *Owner-decided 2026-12-14.* |

### 22.4.1 Sync triggers, including a manual refresh

Server sync may happen at four moments, and no others:

1. **Plan download** — the guaranteed-online moment (`applyPlanState` "ready" /
   `cacheIssuedPlan`, `AppModel.swift:2991`, `:3044`). It captures the plan and the load
   catalogue today; P0 adds the exercise reference bundle.
2. **Foreground / app-active** — the existing complementary hook (`appBecameActive` `:1439`,
   `refresh` `:1790`, `reconcilePlanState` `:3083`).
3. **Outbox retry** — the automatic flush after a failed write (`scheduleOfflineRetry`,
   `:5029`; four attempts from 2 s to 30 s). This is what makes an offline session sync without
   the athlete doing anything, and it should stay the primary path.
4. **Manual refresh (new, P0 and P6)** — a labelled, always-visible control that runs the same
   flush rather than a new write path: send the outbox now (cancelling the backoff), re-attempt the
   reference bundle when the plan's items are missing from the cache, reconcile plan state, and
   report what happened — "last synced 14:02", "3 changes waiting", "Apple Watch data pending".
   It is available while offline and answers within a second instead of spinning through a
   timeout, and it never creates, starts or finishes a workout.

Two constraints on that control. It must **bypass** P6's known-offline short-circuit for the one
action: a button that returns immediately because the app already believes it is offline is
useless, and the athlete pressing it is usually right that the network came back. And it must be
idempotent, which the existing operation ids already make true, so repeated taps cannot duplicate a
set. Device-to-device delivery is local and needs no trigger at all — this list concerns only the
home server.

### 22.5 Work packages

Sequence and slicing (O11): release 1 is **P6 then P0** — the stalls and the reference data, neither
of which the server sees; release 2 is **P1**; release 3 is **P4 then P2**, server first as §20
requires; release 4 is **P3**; P5 and the close-out come last. P6 is first because it is the
smallest change and the one the athlete feels in every other path.

**P6 — known-offline short-circuit.** One predicate, consulted before the POST by start,
add-set, form rating, finish, history and detail. The optimistic local write keeps its current
behaviour; the network attempt moves to the existing background retry. The manual refresh
(§22.4.1 trigger 4) is the one caller that bypasses the predicate by design, through an explicit
`forceNetwork` parameter. **Substitution and add-exercise are not in this slice:** the journal
that holds them today is explicitly not an offline queue (16 entries, written only immediately
before a request), so their short-circuit depends on the `.executionChange` ledger entry that P2
adds; until then they keep the ~10 s stall and their optimistic row. Gate: a start with
`isOffline == true` constructs no POST, the queued start still binds at first sync, and a forced
start in the same state does construct it. No server change.

**Implemented 2026-12-13** in client `23e7262`: `OfflineHint` in `StrengthCore`,
`AppModel.knownOffline`, the start fast path with `forceNetwork`, cache-first history and detail,
and the predicate replacing the narrower `offlineCaptureActive` check in add-set, form and finish.
`scripts/ci.sh`: 737 passed, 4 skipped, zero compiler warnings.

**P6b, 2026-12-13 — a reachable server is not an outage.** A 5xx from a read used to set
`isOffline` and therefore queued starts, sets and finishes against a server that was answering.
`knownOffline` now requires queued work, the transport hint, or a read that never reached the
server; the banner and the read behaviour still follow `isOffline`. Test: a 500 from `/today`
lets the next start reach the server, while a transport failure still skips it.

**P0 — reference-data capture at plan download.** Durable, versioned, atomic, backup-excluded
`ExerciseReferenceCache` keyed by `serverURL`, reusing the `CachedExerciseCatalogue` file
pattern (`ExerciseCatalogueCache.swift`). At the plan-download hook (`AppModel.swift:2991`,
`:3044`) seed the catalogue, then fetch and persist exercise detail and the last 5 sessions of
history for every catalogue exercise (O6). Serve both from cache when known-offline. The bundle is
phone-only, so the WatchConnectivity budget matters only if it is ever extended to the watch — plan
≈13–14 KB and catalogue ≈40 KB measured previously. The same capture is reachable from the manual
refresh (§22.4.1 trigger 4), so reference data that was never captured can be repaired without
waiting for a re-issue.

**Implemented 2026-12-13.** `ExerciseReferenceCache` (app target, keyed by `serverURL`, versioned,
atomic and backup-excluded) stores one entry per exercise: detail plus the first history page of
five sessions. The capture runs at the plan-download hook and from the manual refresh, with five
requests in flight, one sweep at a time, each finished entry written through, and a failed exercise
left for the next trigger. Entries inside the seven-day TTL are skipped, so a re-issued plan costs
no requests and a new exercise costs two. Reads serve from the bundle when offline and refresh an
existing entry when online; pagination stops at the cached page offline.

**P1 — offline edit and remove of server-confirmed sets.** Replace the two guards with
`queueUpdateSet`/`queueRemoveSet` mirroring `queueAddSet`/`queueForm`: write the ledger op
atomically, apply optimistically, address the row by server `set_id` (the per-set map matters only
for a watch-originated set). A correction is a full four-field snapshot (`update_set` records the
whole payload, `workout.py:1671–1677`), so replay is last-write-wins by D5 and never partially
applies. Correcting a still-pending set rewrites the
queued `addSet` payload (O2) instead of enqueuing a dependent op. Window refusals follow O8.
Also relax the replay guard: when the server reports the session completed inside an open window,
late writes are attempted rather than refused (§22.1.1). While in `updateSet`, delete the two
dead duplicate error branches at `AppModel.swift:3293–3306`.

**Implemented 2026-12-13.** Corrections and removals of server-confirmed sets queue as full
snapshots, apply optimistically (the row is corrected, or leaves the screen), and replay under the
set's own identity. A repeated correction replaces an unattempted one, so two fixes offline send
one request; a set that has not synced is corrected by rewriting its queued add (O2). A transport
failure on the request itself queues the change rather than losing it. Replay now attempts queued
work when the server has no active session, settling a queued finish instead of sending it, and a
refusal is preserved and shown as unsent. `updateSet` and `removeSet` join the stored operation
kinds; per O5(a) an older build refuses such a capture instead of discarding it. `scripts/ci.sh`:
752 passed, 4 skipped, zero compiler warnings.

**P2 — offline substitution and add-exercise.** Add an `.executionChange` ledger kind and
`queueExecutionChange`, and short-circuit `recordExecutionChange` when known-offline — the half
of P6 that needs this queue. Keep the
optimistic `localExecutionChanges` view. Replay must keep the athlete's order — earlier sets,
then the change, then the sets that reference it — which is the ordering guarantee the journal
provides today (§22.1.1). The catalogue prefill, `set_groups`, `top_set` and VBT handling are
unchanged: P2 changes when the request is sent, not what it says. An offline addition's reps/RIR
are the athlete's input (O12), so the view's 8–12 at RIR 2 becomes an editable starting value rather
than a fixed default recorded as if the plan supplied it.

**Implemented 2026-12-13.** `.executionChange` joined the ledger with `queueExecutionChange`, the
optimistic row and the catalogue prefill preserved; a substitution for the same slot replaces an
unattempted one while additions never coalesce. The journal is retired for this write — the request
is sent with journaling off and a transport or 5xx failure queues it — so the ledger owns the order:
entries replay as authored, which is "earlier sets, then the change, then the sets it introduces".
The add-exercise flow asks for reps and RIR (O12), and discarding a queued change removes its row.
`scripts/ci.sh`: 756 passed, 4 skipped, zero compiler warnings.

**Follow-up fixed 2026-12-16 (review P1).** Replacing a queued substitution replaced the operation
but not its optimistic `ExecutionChange`; the merge applies local changes in array order, so the
superseded entry outlived its replacement and, once the replacement was acknowledged, overrode the
server's substitution for that slot. Every later set in the slot was then attributed to the wrong
exercise, and the add-set route does not check the exercise against the slot, so nothing refused
it. `OfflineCaptureStore.replace` now drops overlay entries whose operation it removed in the same
save, and the public `load()` drops any pending entry whose operation is gone, which also repairs
captures written by an older build. Tests: `testReplacingASubstitutionDropsItsOptimisticChange`
(store) and `testReplacingAnOfflineSubstitutionKeepsTheReplacementEffective` (A to B offline, replay
B, relaunch; the row stays B). Client gate verified on the MacBook 2026-12-16 at `StrengthApp`
`ef4d502`: `scripts/ci.sh` — both schemes built, 789 passed, 4 skipped, zero compiler warnings,
and all six P1 tests above among the run.
One residual is not fixed: a substitution that `queueExecutionChange` refuses before storing (offline
recovery needs attention, or a finish is already queued) still leaves a pending overlay for the rest
of the session; the next launch prunes it, but until then it overrides the server view.

**P3 — watch accept-and-hold.** When the phone's commit POST fails on transport or 5xx, enqueue
the watch op into the phone's capture, acknowledge the watch, and flush independently (O7). Watch
reads (`reconcile`, `today`, `bootstrap`) stay server-backed but must degrade instead of blocking
the execution UI; `bootstrap` is the only one that needs the server, for the clock.

**Implemented 2026-12-13.** A relayed set, form rating or event batch that the server could not
take is written into the phone's ledger under the watch's device id and operation id, and the
reply carries the phone's optimistic workout, so the wrist sees the state a commit would have
produced. Only transport and 5xx are held (O7); a 4xx still reaches the watch as a rejection. A
watch bootstrap with no server answer returns the phone's last-known clock. **Start, finish and
abandon are deliberately not held**: each changes what the session is, and the phone cannot
represent the result without the server, so the watch keeps them and retries. The watch's `today`
and `reconcile` reads still fail when the server is unreachable — that needs watch-side rendering,
not a relay change. Both gaps are planned as P3b below. `scripts/ci.sh`: 758 passed, 4 skipped,
zero compiler warnings.

**P3b — the two gaps P3 left (both implemented or verified 2026-12-13).** Accept-and-hold covers sets, form ratings and
event batches. Two device-level gaps remain, and both are visible in the gym rather than in tests.

**P3b-1 — a held finish (implemented 2026-12-13).** `held: Bool?` joined the relay response; the
phone queues a watch finish through its own finish path on transport or 5xx and answers "owned, no
body"; the watch path tolerates that answer and keeps its local finished state; the phone treats
the watch as the Health owner, so it writes no second record. Tests cover a held finish, a held
set, and the two refusals that must never be held. Device acceptance (finish on the wrist with the
phone offline, then both online) was outstanding; it was waived when §22 closed on 2026-12-18.
Original problem statement follows.

A finish pressed on the watch while the phone cannot commit currently
stays on the wrist. Holding it needs a reply shape the protocol does not have: "the phone owns
this, no body". The phone cannot fabricate the completed workout either — status, `ended_at` and
the session totals are the server's, and the client may not compute training analytics. So:
`held: Bool?` joins `WatchRelayResponse`; the phone's relay queues the finish on transport or 5xx
through its own finish path and answers held; the watch path tolerates a held answer and keeps its
local finished state; the phone treats the watch as the HealthKit owner so neither device writes a
second record. Start stays with the watch's own queue (it binds at first sync, D13), and abandon
stays unheld because it is the safety valve that is only meaningful once the server hears it.
Acceptance: finish on the wrist with the phone offline, then both devices online — one completion,
earliest `ended_at` wins, the queued finish drains, and no duplicate HealthKit write from the phone.

**P3b-2 — watch reads that degrade (verified 2026-12-13; only the wording changed).** The audit
assumed the wrist blocked on a failed read. It does not: `reconcile` treats a transport failure as
a sync status (`HomeNetworkPolicy` marks the watch offline on the first failure, and the screen
says "Offline — changes stay on the watch"), the local session and its sets are untouched, and a
snapshot reporting `completed` ends the session with an explicit reason. Two tests now pin that
behaviour — a failed read keeps the session, reports offline and raises no action error; a
completed snapshot ends the phase — and the completed reason was reworded to "Ended on your
iPhone" to name the device that finished it. **No new machinery was needed**, which is the honest
result of checking before building. Device acceptance was outstanding; it was waived when §22
closed on 2026-12-18. Original assumption follows.

`today` and `reconcile` read the server directly with the
watch credential, so the phone relay cannot help them: when the server is unreachable the wrist
shows a spinner or an error while it is the device running the session. They should fall back to
the stored session record, gated on the status heartbeat so a session the phone has finished shows
"ended on your iPhone" instead of stale open sets — showing two remaining sets for a closed session
invites phantom work. The rest timer and the next-set prefill must never wait on a read at all.
Acceptance: airplane-mode watch opens, shows and logs the session, and finishes it; a
phone-finished session shows the ended state on the wrist; a failed reconcile marks the summary
stale instead of blank.


**P4 — server constraints.** The backend is already idempotent, append-only and window-aware for
update, remove and the set half of addition: no migration. Two gaps remain.

- `record_execution_change` hard-requires `status == "in_progress"` (`workout.py:1997`), so add
  the `addition` late branch inside an open window (O3), reusing `_late_window`.
- A correction of a removed set answers 409 `late_event_rejected` (`workout.py:1665–1670`), so the
  client must serialise per set — P1 does.

Repository note: it lands on `development` (O10), and the shared contract row for the late
addition moves with it.

**Implemented 2026-12-14 on `development`.** `record_execution_change` now routes a completed
session through `_late_window` for an `addition` only: the event is recorded with `late: true`,
a closed window raises `WindowClosed` so the mutation wrapper preserves the arrival as a
`late_rejected` event with `409 reconciliation_window_closed`, and a session with no window keeps
the old `409 workout_not_active`. A `substitution` after completion is unchanged. The execution
route passes `allow_completed` only for an addition, so no other execution write can reach a
completed session. No migration. Tests: `test_execution_changes.py` (accepted in-window,
idempotent replay, preserved after close, refused with no window, substitution still refused) and
an HTTP test in `test_ios_workflow.py`; `check.sh full` 2815 passed, ruff clean.

**P5 — tests.** One per new path, plus the two the replay findings imply: edit and remove a
server-confirmed set offline, then replay; correct a pending set offline (payload rewrite); offline
substitution and add-exercise, including replay after completion (skip-and-continue); history and
detail rendered from cache with the server unreachable; a watch set held and acknowledged while the
phone is offline, then flushed once; no duplicate and no reordering across a reconnect; a queued
set for a session completed on the web UI reaching an open window instead of refusing. Two for the
manual refresh: it sends a queued set ahead of the backoff and reports the outcome, and it returns
a state rather than a timeout while offline.

**P5 — tests and close-out (implemented 2026-12-14).** The acceptance below is proven by named
tests on both sides rather than by a device pass; the device items were waived when §22 closed on
2026-12-18.

| Acceptance | Where it is proven |
|---|---|
| Edit and remove a server-confirmed set offline, then replay | `testOfflineCorrectionQueuesAppliesAndReplays`, `testOfflineRemovalDropsTheRowAndReplays` |
| Correct a set that has not synced yet | `testCorrectingAPendingSetRewritesTheQueuedAdd` |
| Substitution and addition queue offline | `testOfflineSubstitutionQueuesAndReplays`, `testOfflineAdditionsDoNotCoalesce` |
| A queued addition after the session completed | `testAQueuedAdditionIsAttemptedAfterTheCompletion`, plus the HTTP tests below |
| History and detail from the bundle with no server | `testOfflineHistoryComesFromTheCapturedBundle`, `testOfflineDetailComesFromTheCapturedBundle` |
| Watch set held while the phone is offline, flushed once | `testAHeldWatchSetIsFlushedOnceOnReconnect`, `WatchRelayGatewayTests.testAPhoneThatCannotReachTheServerHoldsTheSet` |
| No duplicate and no reordering across a reconnect | `testChangeReplaysInTheOrderTheAthleteAuthoredIt`, `testRepeatedOfflineSubstitutionsCoalesceForTheSameSlot`, `testRepeatedOfflineCorrectionsCoalesceIntoOne` |
| A set for a session completed on the web UI reaches the open window | `testQueuedSetIsAttemptedAfterTheWorkoutCompletedElsewhere`, late-set reconciliation tests |
| A late addition is accepted, refused after the window, idempotent, and never a substitution | five tests in `test_execution_changes.py`, two HTTP tests in `test_ios_workflow.py` |

**A bug found by the close-out.** The closed-window addition answered `400 validation_failed`
instead of the contract's `409 reconciliation_window_closed`: `WindowClosed` subclasses
`ValueError`, and the execution handler's `except ValueError` caught it before the mutation
wrapper could preserve the arrival. The handler now re-raises `WindowClosed` ahead of that branch,
and the HTTP test pins both the 409 and the preserved `late_rejected` event.

**Status after P5: closed by owner decision 2026-12-18.** The §16 device acceptance was never
re-run, and P3b-1's held finish was proven in the simulator only; the owner waived that pass when
closing §22. This closure does not claim physical-device results.

**The device checklist remains unrun:**
`StrengthApp/docs/acceptance/device/14-offline-execution.md` §22 follow-up lists the P6, P0–P4 and
P3b scenarios with their build and server prerequisites — client `0b872a1` or later, server
`48c410fb` or later (the deployed `6ff3213` lacks the 409 fix). Ticking that list was the remaining
step; the owner closed §22 without ticking it on 2026-12-18.


**Post-P5 review (2026-12-14).** Three findings from an external review, all fixed with tests.

1. **Late watch work could not be held after a finish.** The relay hooks required an active
   workout, and a queued finish clears it, so a set the wrist still held for a session the phone
   had just finished was declined forever: the watch cannot commit it directly (403) and the phone
   had no identity to queue it against. The phone now persists `lastCompletedWorkoutId`, the hooks
   take the relayed`workoutId`, hold a set, form rating or telemetry batch against a finished
   session, and answer "held" with no body when there is no snapshot to hand back. Replay no longer
   requires an active workout, and a completed answer never reopens the session on screen. Tests:
   `testAHeldWatchSetAfterTheFinishIsCommittedOnce`, `testAHeldFormAndTelemetryAfterTheFinishAreHeld`,
   plus the held-aware add-set and form calls in the watch engine.
2. **Ledger transitions were several writes.** `queueUpdateSet`, `queueRemoveSet`,
   `queueExecutionChange` and `correctPendingSet` removed the earlier operation and recorded the
   replacement in two steps, and replay acknowledged an operation and published its snapshot in
   two; a failure between them could lose the original. The store gained `replace`,
   `acknowledge` and `acknowledgeCompletion`, each one save, and the callers use them. Test:
   `testAFailedReplacementKeepsTheOriginalOperation` — a validation-failing replacement leaves the
   original operation exactly where it was.
3. **A correction did not count as activity.** `update_set` appended its event without
   `_touch()`, so a session whose last action was a fix could look idle to the warning and
   abandonment sweep. It touches now, like `add_set` and `remove_set`. Test:
   `test_a_correction_counts_as_activity`.

Evidence: client `scripts/ci.sh` 768 passed, 4 skipped, zero warnings; server `check.sh full`
2816 passed, ruff clean.


**P0c — one server-built reference bundle (planned 2026-12-14).** P0 captures the library by
sweeping the per-exercise endpoints: about two requests per catalogue exercise, round-trip bound,
and keyed by URL so Home and Away are two caches for one server. The server already ships a
server-built artefact for loads; reference data should have the same shape.

**Shape.** `GET /api/ios/v1/reference-bundle` returns
`{bundle_version: "reference-bundle/v1", server_id, as_of, entries: {exerciseId: {detail, history}}}`
for the whole catalogue, built server-side and cached by catalogue version plus history watermark
(the existing programme-cache pattern), so a repeated plan issue does not rebuild it.

**Identity.** `server_id` is a UUID generated once with the server's data and returned here, and by
`/pair` and `/bootstrap`. The client keys the reference bundle **and** the exercise catalogue by it,
so one pairing has one cache whichever address it is reached through. An address answering with a
different `server_id` is a different server and must not reuse the cache. This is what removes the
Home/Away re-capture P0 inherited.

**Phase 2 — delta.** `?since=<as_of>` returns only entries whose detail or history changed, with
`If-None-Match` for the no-change case. `as_of` becomes the freshness marker, so the client's
seven-day TTL goes away.

**Failure semantics.** One download, one atomic swap: the client stages the bundle and renames it, so
a failed download leaves the previous bundle exactly as it was. All-or-nothing is acceptable because
a partial reference bundle is not worth showing as if it were current; if the server needs bounded
responses, it pages by a fixed exercise count within the same version.

**No fallback.** The owner upgrades client and server together, so the client assumes the endpoint
exists. The per-exercise endpoints stay for installed builds and for the watch's own reads, but the
capture sweep is removed from the client. P0's sweep remains recorded as delivered history, not as
the end state.

**Acceptance.** A fresh install's plan download issues exactly one bundle request and no
per-exercise requests; switching Home↔Away issues none and reuses the bundle; a second plan download
inside `as_of` issues none (or a 304/delta in phase 2); a failed download leaves the previous bundle
intact; server tests cover the bundle shape, its caching, and the delta. The contract row lands with
the implementation, not before it.


**Implemented 2026-12-14 — server half.** Migration `0094` adds `server_identity`, a UUID minted
once with the database; `/pair` and `/bootstrap` return it. `GET /api/ios/v1/reference-bundle`
serves the whole bundle from a background builder: one thread assembles it with the same
`exercise_reference` builders the single-exercise routes now delegate to (no second
implementation), an entry is rebuilt only when its own sets, the configuration digest or the server
date moved, and a request that arrives before the first build gets `503 bundle_building` with
`Retry-After`. A measured build is ~48 s for 144 exercises, dominated by the per-exercise e1RM
pass, which is exactly why it cannot run inside a request; stale-while-revalidate keeps the phone
off the wait after the first build. Tests: the wait state, per-entry rebuild (one logged set
rebuilds one entry), `server_id` agreement with `/pair` and `/bootstrap`, and auth.

**Client half implemented 2026-12-14.** `downloadReferenceBundle` replaces the sweep: one
request, staged and swapped atomically, with a 503 `bundle_building` retried (up to 20 attempts,
three seconds apart) rather than treated as a failure. The cache is keyed by `server_id`, so
Home and Away are one bundle; a six-hour freshness window stops a plan download re-fetching one
that is still current; the manual refresh forces. The exercise catalogue cache follows the same
identity, which removes its own Home/Away refetch. Tests: one download then detail and history
served offline, no re-download inside the window, a failed download leaves the previous bundle
untouched, the wait state is retried, and a live detail read refreshes its entry. `scripts/ci.sh`:
773 passed, 4 skipped, zero warnings.

**Delta phase implemented 2026-12-14.** `?since=<as_of>` returns only the entries rebuilt after the caller's bundle, plus the ids the catalogue no longer has; an `as_of` the server does not remember falls back to the full bundle. `If-None-Match` matching the served bundle answers 304 with no body, and the client sends its held `as_of` on every plan download — its own six-hour TTL is gone, because a conditional read is cheaper than a clock. A delta merges into the held bundle: changed entries replace, `removed` ids drop, everything unnamed stays. Two defects surfaced while testing: invalidation read database file metadata, which the builder's own WAL connection changed, so the bundle looked stale right after each build; and second-precision `as_of` let two builds in one second share an identity. The signal is now row counts and ids, and entries carry a build sequence with millisecond `as_of`. Tests: 304, a one-entry delta, the fallback and the client merge. Server `check.sh full` 2816 passed; client `scripts/ci.sh` 777 passed, 4 skipped, zero warnings.

**Follow-up fixed 2026-12-16 (review).** `delta()` answered with a fresh `as_of` that it never
registered, so the phone's next `since` was unknown and the following refresh fell back to the
whole bundle; the fresh token also never matched the served bundle's ETag, so that fallback could
not even be a 304. The delta now names the served bundle's own `as_of` — the registered build
identity, and the ETag value — so one delta is a valid baseline for the next.
`test_the_reference_bundle_is_one_download` now asserts the token equality, a 304 after a delta,
and a second delta from the first delta's token after a different exercise changed.
`tests/test_ios_workflow.py -k reference`: 3 passed.

### 22.6 Recorded deviations and corrections to the closed text

Evidence, not preference. Each is a place where the implementation and the text above differ.

- **§6 and the ledger cap (resolved 2026-12-14).** §6 says entries are "never aged out or capped
  before acknowledgement". Neither half held as written: the store capped the queue and declared a
  30-day retention and 28-day replay window that nothing read. The windows are deleted — an entry
  stays replayable until it is acknowledged or discarded — and the cap is now a deliberate runaway
  guard rather than an unstated one: **256 per active workout**, the only scope the queue can hold,
  because the store refuses an entry for another workout (`OfflineCapture.swift:764`) and refuses a
  workout switch while work is queued (`:287–294`). Reaching the guard is no longer a dead end: the
  offline write paths flush the queue once before queueing, and a queue that is still full refuses
  with a message that names the manual refresh (`makeQueueRoom`, `AppModel.swift:5456`). §6's
  sentence is superseded by this entry, as it was for the journal split below.
- **§6 and the journal/ledger split (resolved 2026-12-13).** Substitution and addition lived in
  the `MutationJournal` (16 entries, 28-day window) as a second mechanism. P2 moved them into the
  ledger: the request is sent with journaling off and a failure queues it. The journal kind remains
  because a stored entry from an older build must still decode.
- **§8 and the client's late path.** The server accepts late work; the client refuses to send it
  once the session is no longer the active one (§22.1.1). D8 was implemented server-side only.
- **`isOffline` overload (P6b, 2026-12-13).** The flag is set by any failed read, including a 5xx
  from a reachable server, so a working server that refused one read made the app queue starts and
  sets. `knownOffline` now requires queued work, the transport hint, or a read that never reached
  the server; `isOffline` still drives the banner. Recorded because P6's first text justified the
  transport-only hint and did not say the flag overrode it.
- **Watch correction relay (removed 2026-12-13).** `WatchRelayOperation.updateSet`/`.removeSet`,
  the phone's two relay handlers and the client's relay branch for those methods were unreachable:
  the wrist has no correction or removal affordance, and no test exercised them. Only the shared
  ledger enum keeps the kinds, which is why the watch engine answers them with a refusal instead of
  a silent default.
- **This section's first draft.** The picker/cache and reps-fallback corrections listed in §22.1.
- **Retry payloads, refusals and the scene alert (fixed 2026-12-14).** An offline session could
  start but not drain. A start that failed in transport was retried under the same idempotency key
  with a `started_at` the first attempt had omitted, so the server answered
  `409 idempotency_conflict`; the value is now frozen before the first attempt and the retry
  repeats it. That 409 — and every definitive 4xx — both marked the operation conflicted and
  **stopped the loop**, which is the §22.1.1 finding that one conflicted entry stops the whole
  outbox: a refusal is preserved as unsent and the entries behind it replay. `correctPendingSet`
  refused an add that had merely been *attempted*, so a set that never reached the server could not
  be corrected offline; it is correctable again unless a replay is in flight, where the rewrite
  would race its own acknowledgement. The Home scene confirmation was attached to the workout view
  as well as the root, so it was dismissed with that view when the start transition replaced Today
  and the unanswered request re-appeared after the first exercise; the root owns it now, and the
  report sheet keeps its own because a root alert cannot cover a sheet.

### 22.7 Change control

- P6, P0–P4 and P3b are implemented or verified, and P5's test and close-out work is done. The
  owner gate passed on 2026-12-13 for O2, O3, O6,
  O9–O12 and O10's move to `development`; O1, O4, O5, O7 and O8 are recorded implementer defaults
  and may be revised cheaply. P4 is no longer gated: O3 and O10 decided the late addition and its
  branch, the contract row landed with the implementation on 2026-12-14, and the package's only
  remaining item was its scenario in the §16 device pass (checklist 14, "P4 — a late addition");
  the owner waived that pass when closing §22.
  O4 is resolved (2026-12-14, §22.6): the age windows are deleted, and the cap is a 256-entry
  per-workout guard that flushes once before refusing, with the refusal naming the manual refresh.
  The 2026-12-14 retry, refusal, correction and scene-alert fixes are covered by the client gate
  (`scripts/ci.sh`: 777 passed, 4 skipped, zero warnings, both schemes); the §16 device pass was
  not re-run. The owner closed §22 on 2026-12-18 with that pass waived.
- Order is §22.5; each package lands with its own tests and its own rollback to the previous
  behaviour without data loss.
- Status changes on evidence: code merged, tests green, and the affected §16 scenarios re-run on
  physical devices where the behaviour is user-visible (edit/remove offline, offline substitution,
  offline start latency), or by an explicit owner decision that waives the missing pass and is
  recorded in this section.
- Amend §22 with evidence. §22 is closed by owner decision on 2026-12-18; the physical-device pass
  was waived. No submodule pointer is advanced by this section.

### 22.8 Review follow-ups fixed on 2026-12-16

Two client-side findings from the 2026-12-16 review were fixed the same day. Neither is a
workout-set loss. The fixes were authored on the ODroid, which has no Xcode. **The client gate ran
on the MacBook on 2026-12-16 against `StrengthApp` `ef4d502`:** `scripts/ci.sh` built both schemes
with zero compiler warnings and ran 789 tests with 4 skipped and 0 failures, including every new
regression test in both bullets below. **The affected §16 device scenarios have not been re-run on
physical devices**; a simulator pass is not device evidence. They were waived when the owner
closed §22 on 2026-12-18.

- **Exercise completion telemetry could be lost when its write failed (fixed 2026-12-16).**
  `endExercise()` committed the visit ledger and removed the active exercise whether or not
  `recordExecutionEvents()` stored the completion event; the method returned `Void`, and its
  storage-failure catch only set `offlineSyncError`. The ended visit then suppressed any retry and
  the completion was gone from analytics. The same failure mode applied to every open exercise in
  `endAllExercises()`. The fix makes the write the durable step:
  - `recordExecutionEvents()` returns whether the batch is in the outbox, and both end paths
    commit the ledger and the active list only after a true result.
  - The completion event id is derived from the visit key and its start (`OperationID.derived`),
    so a retry after a failed ledger commit replays the same event instead of recording a second
    end.
  - `endAllExercises()` appends every completion in one batch and clears only when that batch is
    durable; a failed batch leaves every unrecorded exercise open.
  - The phone visit ledger still lives in `UserDefaults`, so this is an ordered write, not a
    transaction. True atomicity would move the ledger into the capture file (a version bump).
  *Tests:* `OfflineRecoveryTests` makes the capture directory unwritable, asserts the exercise and
  visit stay open (for one and for several), then repairs it and asserts exactly one accepted
  completion per exercise.
- **The watch could not learn that the phone removed a set (fixed 2026-12-16).** The payload
  carried the phone's server-confirmed rows and the watch unioned them by identity, which
  preserved unacknowledged watch work but could not express a deletion; the empty-array guard also
  refused a snapshot with no sets left. The fix transmits the deletion explicitly:
  - `RemoteExecutionPayload` gains an additive optional `removed_set_ids` (no schema bump: an
    older phone sends none, an older watch ignores it).
  - The phone accumulates the ids in `OfflineCapture.removedServerSetIds`, records a confirmed
    removal in the same save that acknowledges it (a direct online removal is immediate), repeats
    them in every push, and clears them when the workout switches or finishes. An offline removal
    is therefore told to the watch when the server accepts the replay, not while it is queued: a
    refusal must not hide a set the server kept. A relaunch re-pushes the confirmed ids, so a lost
    nudge or a new launch cannot leave the wrist showing a removed row.
  - The watch drops exactly those ids after merging the snapshot, and its own pending rows keep
    negative local ids, so unacknowledged watch work survives. An empty snapshot with removals is
    now applied instead of refused.
  *Not the fix:* replacing the confirmed portion from the phone snapshot. The phone can lag the
  watch (the watch writes to the server directly while the phone is unreachable; status messages
  carry visits, ratings and pending counts, not sets), so absence cannot distinguish a removal
  from a row the phone has not seen.
  *Residual:* a delayed payload that arrives after a removal can re-add the row until the next
  push; WatchConnectivity queues user info in order and every later push repeats the ids, so the
  window is bounded by one delivery. Server tombstones keyed by an execution revision remain the
  durable alternative if that window matters.
  *Tests:* the watch drops a removed set and the last set with an empty snapshot, and round-trips
  the field; the coordinator carries it; a phone removal pushes it online at once and offline when
  the replay is acknowledged; the store records it and resets it for a new workout.

**Two gaps found reviewing those fixes at the MacBook gate, fixed the same day (2026-12-16).**
Neither lost a set or a workout; both sat outside the tests the ODroid added.

- **A completion the finish cannot record now survives the finish.** `completeWorkoutWithOutcome`
  discarded `endAllExercises()`'s result before the completion POST, so a batch that could not be
  written left the exercises open only until `refresh()` replaced the ledger, and
  `recordExecutionEvents` needed an active workout to queue anything afterwards; the completion
  was gone. The durability claim above was therefore true of the method and not of the finish,
  which is where it matters. The finish now keeps the events it owes
  (`unrecordedCompletionEvents`), the capture clear that follows a server-confirmed finish keeps
  *unsent* execution events for that workout instead of discarding them, and both finish paths
  queue the owed batch against the finished workout id (`queueCompletionsAfterFinish`). The
  outbox delivers it because replay works from the operation's workout id and the server accepts a
  late event for a finished session, and a queued finish now sends the telemetry it owed in the
  same replay pass instead of reporting it as work needing attention. A capture that cannot be
  written at all still cannot preserve the batch — nothing in the phone can write — and the
  failure is surfaced through `offlineTelemetryError` instead of being silent. Tests:
  `testACompletionTheFinishCouldNotRecordIsQueuedAfterTheSessionEnds`,
  `testClearingAfterAFinishKeepsUndeliveredExecutionEvents`,
  `testAQueuedFinishDeliversTheCompletionItOwedInTheSameReplay`.
- **A derived completion id cannot enter one batch twice.** The id is stable across launches
  (SHA256 of the visit key and its start), which is what makes a retry idempotent, but
  `appendExecutionEvents` merged a retried event into the newest batch without checking ids, and
  the server refuses a repeated id *inside* one batch (`409 event_conflict`) while accepting it
  across requests. Merging now skips ids already pending for that workout, so the retry lands
  once. Test: `testARetriedCompletionIsNotQueuedTwiceInOneBatch`.

**Issue #34 error-code correction (2026-12-19).** The iOS sets endpoint now returns the
set-identity collision as `400 set_index_conflict` (the stable code) with the long-standing
message text unchanged. The watch accepts that code and the legacy `400 validation_failed`
envelope whose message starts with `set_index_conflict` while either side upgrades. This changes
only the set-identity error code; the O3 late-execution-change conflict above remains a
`validation_failed` refusal.
