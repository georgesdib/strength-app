# OFFLINE EXECUTION RELIABILITY — DURABLE WATCH HANDOFF, ONE LOCAL-FIRST WRITE PATH, AND A FAULT-INJECTION GATE

**Canonical location:** this file, portfolio repository. This is a follow-up to
[Unified offline workout execution](UNIFIED-OFFLINE-EXECUTION.md) (§22). On owner approval it
amends that plan's §7 acknowledgement rule and the transport wording in
[IOS-WATCH-CONTRACT](../contracts/IOS-WATCH-CONTRACT.md) §3 and §10.3. The server, its API
routes, request/response schemas, authentication, set identity and late-reconciliation rule do
not change: Python stays authoritative, and the phone stays the only server committer (D3/D12).

**Status:** **closed 2026-12-18: WP0–WP6 complete; WP6 physical-device acceptance owner-confirmed
closed.** WP0 (the contract amendments), WP1/WP2 (durable watch handoff sender and phone receiver),
WP3 (phone single local-first write path), WP4 (full watch ledger coverage, D-R8), WP5
(fault-injection harness and automated matrix) and WP6 (physical-device acceptance and close-out)
are complete. WP1/WP2 landed in `StrengthApp` commit `818c9b4`, WP3 in `ccd6548`, WP4 in
`442ea59` and WP5 in `280f3ca` on client `development`. Each passed the MacBook client gate with
both schemes built, zero compiler warnings and 0 failures: `scripts/ci.sh` ran 850 tests (4 known
simulator skips) at WP1/WP2, 918 (4 known skips) at WP3, 914 (4 known skips) at WP4 and 939 (4
known skips) at WP5. The handoff and ledger suites hold 136 tests (protocol 14, sender 15,
receiver 42, round-trip 3, watch ledger coverage 37, relay gateway 10, capture ledger 15), and WP5
adds 21 fault-matrix tests. WP6 was closed by owner decision on 2026-12-18; the closure note is
[record 21](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/21-offline-execution-reliability.md).
On 2026-12-20 the owner physically validated the connected mixed iPhone + Apple Watch scenario in
a real workout; record 21 records that session evidence and leaves the other §7 scenarios
un-itemised under the 2026-12-18 closure. The
[Unified offline workout execution](UNIFIED-OFFLINE-EXECUTION.md) plan's §22 was later closed by
owner decision on 2026-12-18 with its §16 device acceptance waived.

**Owner:** the athlete.

**Evidence base:** read-only inspection of the working tree on 2026-12-16 (`StrengthApp` at
`ef4d502`, `strength-training-app` at `bb66767`). The client gate ran on the MacBook the same day
at `ef4d502` (UNIFIED §22.8: 789 passed, 4 skipped, zero compiler warnings); no simulator or
physical-device test was run for this plan, and the ODROID has no Xcode.

## 1. Why this exists

The offline design is sound: the plan is issued and downloaded once, the watch holds its own
durable execution ledger, and the phone commits both devices' work to the server with its own
credential. Two implementation choices make the resulting behaviour unreliable in the gym:

1. **The watch-to-phone handoff is a live request/reply.** The watch sends a queued operation to
   the phone with `WCSession.sendMessage` only when the phone is reachable, and waits for an
   answer. A finished session therefore sits on the watch until a live reachability window while
   the watch app is active; the UI tells the athlete to open the iPhone app.
2. **Mutations are network-first with per-action fallbacks.** The phone attempts the server and
   queues only after a failure (or after a `knownOffline` guess); the watch queues sets and finish
   but performs corrections and removals as direct server calls and refuses to queue them. The
   durable ledger exists, but it is not the single path every action takes.

The result is data-safe but unpredictable: work is rarely lost, yet sync depends on which app is
open at which moment, and each review or device pass finds another seam where a mutation is not
durable or a delivery is not observable. This plan changes those two mechanisms, not the
authority model.

## 2. Verified baseline

Facts read from the working tree on 2026-12-16:

- **Watch execution uses the live relay.** `StrengthWatch/WatchSessionController.swift`
  (`WatchRelayTransport.send`) calls `WCSession.sendMessage` with a 5-second `RelayCall` watchdog
  and refuses to send when `session.isReachable` is false. `WatchExecutionController` builds the
  engine with `requiresPhoneRelay: true`, so start, add set, form, execution events and finish go
  through that relay rather than the direct server (`IOSAPIClient` branches on the flag).
- **Drain triggers depend on a live window.** `WatchSessionController.sessionReachabilityDidChange`
  calls `onPhoneReachable`; `StrengthWatchApp` routes that to
  `WatchExecutionController.phoneBecameReachable`, which flushes only while the session is active
  or finishing. The retry ladder continues on later activations, but nothing sends a finished
  session while the watch app stays suspended.
- **The watch's local ledger is already durable.** `OfflineCaptureStore` persists operations
  (start, add set, events, form, finish), their order, timestamps and idempotency keys across
  relaunch; `WatchExecutionEngine.restore` restores an unacknowledged finish as `.finishing`. The
  ledger is bounded at 256 operations per active workout; entries are not aged out (UNIFIED §22.6).
- **The phone has the receiver's building blocks but not the transport.**
  `WatchPairingCoordinator.relay` commits with the phone's credential and preserves the watch's
  idempotency key and device provenance; `holdAddSet`/`holdRateForm`/`holdFinish`/
  `holdExecutionEvents` take durable phone ownership when the server is unreachable. Inbound
  WatchConnectivity handling covers the live `sendMessage` relay and user-info kinds for status,
  health and rests, but not execution operations sent by durable transfer.
- **Phone mutations are still network-first.** `AppModel` consults `knownOffline` and
  `shouldQueueOffline` per action; add set, correction, removal, form, finish and changes have
  separate online attempts and fallback paths. Recent work added offline edit/remove, but the
  network attempt still precedes the durable write.
- **Some watch actions never enter its ledger.** `WatchExecutionController.correctLastSet` and
  `removeLastSet` call the server directly and are not queued; `WatchExecutionEngine.performFlush`
  refuses `.executionChange`, `.updateSet` and `.removeSet`. The watch UI has no substitution or
  add-exercise affordance, and the engine refuses to author one.
- **The server boundary is correct and stays unchanged.** The watch is read-only for execution
  (`WATCH_READ_ONLY_ACTIONS` in `strength-training-app/strength_coach/web/server.py`), only the
  phone may write, and the server already implements idempotent receipts and the 7-day late
  reconciliation window used by the phone-held path.
- **UNIFIED §22 device acceptance was not run; the owner waived it.** The client gate passed on
  the MacBook on 2026-12-16, but the affected §16 scenarios for UNIFIED §22 were not re-run on
  physical devices; the ODROID cannot run the Swift gate. UNIFIED §22 was closed by owner decision
  on 2026-12-18 with that pass waived. This plan's own WP6 was closed by owner decision on
  2026-12-18.

## 3. Goal and non-goals

### 3.1 Goal

Make the owner's scenario work end to end: the phone holds the issued plan and hands it to the
watch; the watch starts, logs, corrects, removes and finishes a workout with no phone and no
network, holding all of it durably on the watch; when the watch and phone next meet over
WatchConnectivity, the watch transfers its held operations without needing the phone app to be
open at that instant, and the phone acks durably; the phone then commits to the server when it
can, exactly as for a phone-only session; when both devices are connected they converge on the
same execution view. No mutation waits on the network to become locally durable on either device.

### 3.2 Non-goals

- No server API, schema, authentication, merge, set-identity, reconciliation-window or training
  policy change. The watch does not become a server writer.
- No substitution or add-exercise authoring on the watch; the phone remains the only author of
  those execution changes.
- No change to plan/catalogue delivery (`transferFile`) or to the plan-revision flow.
- No new reference-data cache; P0's exercise/reference bundle is already delivered.
- No HealthKit policy change.
- No claim that WatchConnectivity delivery is immediate: background delivery timing is controlled
  by the OS and is a device-acceptance item.

## 4. Decisions (approved 2026-12-16)

Approved by the owner on 2026-12-16: D-R1 to D-R5 as proposed; D-R6 as per-operation
`transferUserInfo` with `transferFile` only over the measured limit; D-R7 as handoff and watch
coverage first, with the phone local-first refactor in the following release. The rows below are
the decision record. D-R8 was added by owner decision on 2026-12-17.

| ID | Decision | Resolution |
|---|---|---|
| D-R1 | One local-first write path on each device: every execution mutation (start, set, correction, removal, form, telemetry, finish, abandon, phone-authored execution change) is appended to the durable local ledger and applied optimistically before any network attempt. The network drain is the only place that talks to the server; `knownOffline` remains for UI only. | Approved |
| D-R2 | The watch-to-phone execution handoff is durable and asynchronous: operations are transferred over WatchConnectivity with a queued transfer, acknowledged by the phone, re-sent until acknowledged, and deduplicated by operation identity. The watch never waits for reachability to record or finish a set. | Approved |
| D-R3 | The phone remains the only server committer and the watch remains read-only for server execution writes (D3/D12 unchanged). | Approved (no change) |
| D-R4 | The phone acknowledges an operation only after it is durably accepted (in the phone's own outbox or already committed). `held` counts as accepted; transient failures are `retry`; definitive rejections are `rejected` and preserved. A lost acknowledgement causes a re-send, which the idempotency key absorbs. | Approved |
| D-R5 | Amend UNIFIED-OFFLINE-EXECUTION §7: local capture is immediately durable; the phone acknowledgement confirms ownership and index mapping, not whether the set happened. The live relay may remain as an optional latency fast path but must never gate the local write or the UI. | Approved |
| D-R6 | WatchConnectivity handoff unit. | Approved: per-operation `transferUserInfo` (FIFO, no reply needed), with `transferFile` batching only if a measured payload exceeds the message limit |
| D-R7 | Whether the phone local-first refactor (WP3) ships in the same client release as the durable handoff (WP1/WP2) and watch ledger coverage (WP4). | Approved: handoff and watch ledger coverage first; phone local-first refactor in the immediately following release |
| D-R8 | WP4 scope and watch correction/removal UI. | Approved 2026-12-17: full watch coverage — corrections, removals, online start and abandon all enter the watch ledger under D-R1. The watch keeps its last-confirmed-set-only correction/removal UI (no fallback to older confirmed sets; pending sets remain undo-only and are not rewritten after handoff). The phone's per-set editing and removal scope is unchanged. |

## 5. Target architecture

### 5.1 One local-first write path

On both the phone and the watch, an execution mutation follows one sequence:

1. Validate the request shape locally (no training-policy decision; the server still validates
   values, attribution and ownership).
2. Append one operation to the device's durable ledger with a stable operation id, the existing
   idempotency key, the device sequence, original timestamps and provenance.
3. Apply the optimistic session view the UI renders.
4. Return success and schedule a drain.

The drain is the only code that talks to the server or the other device. A network failure, a lost
response, a full queue or an unavailable phone never turns into a lost mutation; it becomes a
pending or rejected operation the athlete can see. Server acceptance remains the authority over
what is recorded: a definitive server rejection is preserved as unsent and surfaced, never silently
deleted. Reference-data reads are outside this path.

### 5.2 Durable watch-to-phone handoff

- **Outbound.** The watch encodes its replayable operations as versioned handoff messages. The
  primary transport is `transferUserInfo` (system-queued, FIFO, delivered when the phone is next
  reachable, no reply handler); if a payload exceeds the message limit, the sender uses a
  `transferFile` batch. Sending is triggered by each local append, by finish, and by app launch or
  activation for any unacknowledged operations. The watch re-sends operations that have not been
  acknowledged; WatchConnectivity reachability is an optimisation, never a condition.
- **Inbound phone.** A new `didReceiveUserInfo`/`didReceive(file:)` handler in
  `WatchPairingCoordinator` verifies the watch is a live device of the pairing, rejects
  stale/revoked senders, de-duplicates by operation identity, appends the operations to the phone's
  outbox in per-device sequence with the original idempotency key, timestamps and device
  provenance, and only then acknowledges. It reuses the existing relay commit and held-ownership
  helpers, so there is one server-commit implementation rather than a second path.
- **Acknowledgement.** The phone sends per-operation results back over WatchConnectivity:
  `accepted` (durably owned by the phone, including held), `retry` (transient, keep and retry), or
  `rejected` (terminal, with code and message). The watch removes an operation only on `accepted`.
  The phone must not enqueue a duplicate operation it already holds; a duplicate after a lost
  acknowledgement is absorbed by that rule and by the server's idempotent receipt.
- **Ordering.** Per-device sequence is preserved end to end: start before its sets, a correction
  or removal after the set it addresses, and finish after its sets. WatchConnectivity queues
  user-info transfers in order, and the phone's outbox replays in order; the phone's own operations
  share that outbox under the existing per-device ordering rule (D5).
- **Both connected.** The same durable handoff is the correctness path. A live relay may remain as
  an optional fast path under D-R5, but the watch records and renders the set locally before any
  network attempt and can proceed when the phone is unreachable.
- **Unchanged.** Plan and catalogue transfer (`transferFile`), phone-to-watch plan revisions and
  execution-view pushes, and the server's late-reconciliation rules stay as they are.

### 5.3 Watch action coverage

The watch's correction and removal of the last confirmed set move into the same ledger as sets and
finish, using the shared `updateSet`/`removeSet` operation bodies and the stored server set-id
mapping. The direct-network methods in `WatchExecutionController` are removed or routed through
the ledger. The watch keeps its current scope: no substitution and no add-exercise authoring.

**Owner decision 2026-12-17 (D-R8): full watch coverage.** WP4 covers the whole watch action set,
not only correction and removal. Online start and abandon also enter the same ledger under D-R1,
so every watch execution mutation is locally durable before any network attempt; the live relay
remains the mixed-pair and latency path. The watch UI keeps the current correction/removal scope:
only the newest confirmed set can be edited or removed, there is no fallback to older sets, and a
still-pending set remains undo-only. The phone's per-set editing and removal scope is unchanged.

### 5.4 Failure semantics

| Situation | Required behaviour |
|---|---|
| Watch has no phone and no network | Operations persist and the session proceeds; finish is stored locally and restored as finishing after relaunch. |
| Phone unreachable when the watch hands off | WatchConnectivity queues the transfer; the watch keeps its operations until acknowledged. |
| Phone reachable, server unreachable | The phone takes durable ownership (existing `held` handlers), acknowledges `accepted`, and commits when the server is reachable. |
| Server commit succeeds, response lost | The same idempotency key returns the stored receipt; no duplicate set or finish. |
| Acknowledgement from the phone lost | The watch re-sends; phone and server de-duplicate. |
| Phone finishes before the watch's work arrives | The existing 7-day late-reconciliation window accepts late sets; after the window they are preserved and rejected as today. |
| Definitive server rejection | Preserved as unsent with its code and message; never silently discarded. |
| Watch or phone app killed mid-transfer | The local ledger survives; unacknowledged operations are re-sent on next launch; the phone's outbox survives a phone kill. |
| Queue full | The existing per-workout cap and refusal semantics apply; no time-based aging is introduced. |

## 6. Work packages

**WP0 — Owner gate and contract amendments (docs only).** The owner resolves §4. On approval,
amend UNIFIED-OFFLINE-EXECUTION §7 and [IOS-WATCH-CONTRACT](../contracts/IOS-WATCH-CONTRACT.md)
§3/§10.3 to describe local-first capture and durable handoff, and record the approved decisions in
this plan. No code. Exit: approvals recorded; portfolio docs checks pass.

**WP1 — Watch durable handoff sender.** Implement the versioned handoff message, durable transfer
via `transferUserInfo` (and `transferFile` fallback), triggers on append/finish/launch, re-send of
unacknowledged operations, the acknowledgement receiver, and the minimal pending/synced state in
the watch UI. Keep the live relay only as the D-R5 optional path. Primary files:
`StrengthCore/Sources/StrengthCore/Execution/` (engine, relay models, capture store),
`StrengthWatch/WatchSessionController.swift`, `StrengthWatch/WatchExecutionController.swift`,
`StrengthWatch/StrengthWatchApp.swift`. Exit: a queued operation reaches the phone after it becomes
reachable without depending on a live relay reply; unit tests use a fake WatchConnectivity
transport; no loss on send or relaunch. Rollback: the existing live relay remains available behind
the capability handshake.

**Implemented 2026-12-17 (client `development`, `StrengthApp` `818c9b4`).** The versioned
handoff protocol lives in `StrengthCore/Execution/WatchHandoff.swift`; the engine sends after
local appends and on launch/activation/retry, marks entries attempted before sending, batches an
oversize payload into one `transferFile`, and removes operations only on `accepted` while the
controller keeps honest queued/synced state. The live relay remains while the phone has not
advertised support. Automated evidence: `WatchHandoffSenderTests` (15),
`WatchHandoffProtocolTests` (12), `WatchHandoffRoundTripTests` (2) and the full MacBook client
gate at that commit.

**WP2 — Phone durable receiver and acknowledgement.** Add the durable inbound handler in
`StrengthApp/Core/WatchPairing.swift`, live-device/pairing verification, de-duplication by
operation identity, ordered append to the phone outbox with original keys and provenance, reuse of
the existing relay/held commit helpers, and per-operation acknowledgements back to the watch.
Primary files: `StrengthApp/Core/WatchPairing.swift`, `StrengthApp/Core/AppModel.swift` (relay/outbox
glue), `StrengthCore/Sources/StrengthCore/Execution/WatchRelayModels.swift`. Exit: duplicate
delivery, lost ack, phone kill before/after commit, and server-unavailable cases each produce
exactly one committed operation or preserve it unsent; ordering with the phone's own operations is
tested.

**Implemented 2026-12-17 (client `development`, `StrengthApp` `818c9b4`).**
`WatchPairingCoordinator` drains user-info and file handoffs in one FIFO queue, verifies the live
pairing, deduplicates by operation identity, commits through the existing relay/held path or
appends to the phone outbox with the original key, timestamps and provenance, and acknowledges
accepted/held, retry or rejected with code and message. A boundary-safe inbox covers a cold
background wake before `AppModel` exists; replay renumbers never-attempted add-sets through the
shared merge rule. Automated evidence: `WatchHandoffReceiverTests` (28),
`WatchHandoffRoundTripTests` (2) and the full MacBook client gate at that commit.

**WP3 — Phone single local-first write path.** Introduce one durable mutation entry point in the
phone's capture store for start, set, correction, removal, form, telemetry, finish, abandon and
execution change; convert the current network-first call sites; remove transport-first gates from
mutation decisions (`knownOffline` stays for UI); keep optimistic views and error surfaces. Exit:
with the transport blackholed, each mutation is locally recorded and later committed or preserved;
tests cover every mutation kind.

**Implemented 2026-12-17 (client `development`, `StrengthApp` `ccd6548`).**
`StrengthCore/Offline/OfflineMutation.swift` defines `OfflineMutation` and
`OfflineWorkoutProjection`; `OfflineCaptureStore.recordMutation(_:)` is the single atomic durable
entry for start, add-set, correction, removal, form rating, telemetry, finish, abandon and
phone-authored execution change. It mints local ids, fills provenance, applies the kind's
coalescing rule and writes the optimistic workout or execution-change overlay in one save.
`AppModel` converts every network-first call site, removes mutation `knownOffline` and
`forceNetwork` gates (keeping `knownOffline` for UI and read shortcuts), publishes the optimistic
view and schedules one serialized drain that is the only server caller. A transport/5xx failure
stays pending for retry; a definitive 4xx is preserved as a conflict/failed entry with its message
and never deleted. Finish returns as durably queued and the server confirmation arrives from the
drain. `appendHandoffOperation` moved from the app target into `StrengthCore`, and watch handoff
operations keep their keys, timestamps and provenance. The capture schema stays version 3 and no
server or watch protocol changes. Automated evidence: transport-blackholed tests for start, every
phone mutation kind and abandon, preserved-rejection coverage, updated existing tests and the full
MacBook client gate (918 tests, 4 known simulator skips, 0 failures, both schemes, zero compiler
warnings).

**WP4 — Watch ledger coverage (full watch coverage, D-R8).** Move correction and removal into the
ledger, remove the direct execution-write calls from `WatchExecutionController`, and bring online
start and abandon onto the same durable local-first path (D-R1) without adding substitution or
add-exercise authoring. Corrections and removals keep the watch's last-confirmed-set-only UI (no
fallback; pending sets undo-only) and use the shared `updateSet`/`removeSet` bodies and stored
server set-id mapping; the handoff protocol is extended additively for those bodies and for
abandon. Online start uses the locally held plan snapshot (the phone-pushed cache or the latest
ready plan read), creates the session and start operation optimistically, and drains through
handoff or the live relay; abandon is queued durably before the local session is cleared and
drains the same way. Any capture-schema change follows the plan's migration rules. Exit: start,
corrections, removals and abandon are locally durable and hand off with the phone absent; direct
execution writes are gone from `WatchExecutionController`; relaunch tests pass; mixed-pair
capability handling preserves unsent work rather than losing it.

**Implemented 2026-12-17 (client `development`, `StrengthApp` `442ea59`).** Corrections and
removals are watch ledger operations (`.updateSet`/`.removeSet`) with optimistic rows and
stale-receipt-safe acknowledgement handling; the watch keeps the last-confirmed-set-only UI (no
fallback, pending sets undo-only). Online start persists a full plan snapshot from the phone push
or the watch's ready server read and always starts locally first when a matching snapshot exists;
a refused start clears the optimistic session. Abandon queues a durable `.abandon` operation
(capture schema version 3 with in-place migration) before clearing the local session, preserves
earlier unsent work and drains on relaunch. The handoff capability advertises the full operation
set while an older phone keeps the baseline v1 set; update/remove stay unsent (not lost) on a mixed
pair and abandon falls back to the live relay. Automated evidence: `WatchLedgerCoverageTests`
(37), `WatchHandoffRoundTripTests` (3), `WatchHandoffReceiverTests` (42),
`WatchRelayGatewayTests` (10), updated protocol/engine/today tests and the full MacBook client gate
at that commit.

**WP5 — Fault-injection harness and automated matrix.** Add injectable transports (WatchConnectivity
and HTTP), clock and store to the client tests; automate the §7 matrix; run the client gate
(`StrengthApp/scripts/ci.sh`) on the MacBook. The server is unchanged, so existing server tests for
idempotent replay and the late window are the reference; add a server test only if a gap is found.
Exit: the matrix is automated, the MacBook gate is green at a recorded commit, and no test needs
Apple devices for the automated portion.

**Implemented 2026-12-17 (client `development`, `StrengthApp` `280f3ca`).**
`StrengthAppTests/FaultInjectionSupport.swift` adds the shared `TestClock`, `FaultWatchConnectivity`,
`FaultHTTPTransport`, the promoted `FaultServerTransport`/`FaultTestData` with an injected clock
and seven-day late window, and `CaptureStoreHarness`; `FaultMatrixHarness.swift` supplies the
phone/watch stacks. `OfflineFaultMatrixTransportTests`, `OfflineFaultMatrixLifecycleTests` and
`OfflineFaultMatrixServerStateTests` add 21 deterministic tests covering every §7 row with
event-driven waits and no Apple devices. The matrix uncovered a replay bug: a watch add-set held
after a failed commit attempt was renumbered against the server's already-committed set under the
same idempotency key. `WatchPairingCoordinator.onHandoffOperationAttempted` now marks the held
outbox entry attempted so the replay keeps the body and the server's stored receipt absorbs it.
No server, schema, OfflineCapture v3 or handoff v1 change. Automated evidence: the 21 new tests,
the existing handoff/ledger/recovery suites, and the full MacBook client gate (939 tests, 4 known
simulator skips, 0 failures, both schemes, zero compiler warnings). Physical-device acceptance
was WP6, closed by owner decision on 2026-12-18.

**WP6 — Physical-device acceptance and close-out. Closed by owner decision 2026-12-18; connected
mixed-device scenario physically validated 2026-12-20.** The owner directed this work package and
plan closed; the client closure note is
[record 21](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/21-offline-execution-reliability.md).
The §7 scenarios remain the definition of the acceptance; no itemised scenario results were
recorded for the 2026-12-18 closure. On 2026-12-20 the owner completed a real mixed iPhone + Apple
Watch workout and validated the **both devices connected and training together** scenario; the
session evidence is in record 21. The other §7 scenarios remain un-itemised under the 2026-12-18
closure. UNIFIED §22 was closed by owner decision on 2026-12-18 with its §16 device acceptance
waived.

Sequence: WP0 → WP1 + WP2 (protocol and both ends together) → WP4 (watch coverage, using WP1) →
WP3 (phone refactor) → WP5 → WP6. WP3 may run in parallel with WP1/WP2 if D-R7 ships them together.
Client-only release, with the watch and phone apps on a compatible build; no server deploy and no
server-first ordering.

## 7. Fault-injection matrix

Automated client tests must cover at least:

| Area | Scenario | Expected |
|---|---|---|
| Transport | Phone unreachable when the watch sends; delivery later | Handoff queued and delivered; operations stay until acknowledged. |
| Transport | Duplicate delivery of the same handoff | Phone applies once; idempotent ack. |
| Transport | Acknowledgement lost after the phone accepted | Watch re-sends; no duplicate operation or commit. |
| Transport | Oversize payload | File fallback or chunking; no truncation. |
| Lifecycle | Watch killed after local write, before send; after send, before ack | Ledger restores; unacknowledged work re-sent. |
| Lifecycle | Phone killed after receive, before ack; after commit, before ack | Phone outbox restores; watch re-send is absorbed. |
| Lifecycle | Week-long phone/server absence | Operations persist; late window rules apply; nothing is silently dropped. |
| Server | Transport, 5xx, 4xx conflict, idempotency replay, late window open/closed | Correct acceptance, retry or preserved rejection. |
| Concurrency | Phone and watch log the same exercise; phone finishes first | Existing merge and late rules hold. |
| Local state | Queue full; storage write failure | Refusal with a visible message; existing operations preserved. |

Physical-device acceptance (WP6) covers: watch-only session with the phone left behind; handoff with
the phone app backgrounded or locked; phone offline when the watch hands off; both devices connected
and training together; watch relaunch before handoff completes; phone finishing before the watch's
work arrives; a rejected operation being visible; and a queue-full refusal.

The connected mixed-device scenario was physically validated by the owner on 2026-12-20 (record
21); the other physical scenarios were not itemised.

## 8. Compatibility, data and risks

- **Server and contracts:** no route, request/response, error code, authentication or replay change.
  The server's existing idempotent receipts and 7-day late window are the compatibility mechanism.
- **Client storage:** prefer no ledger schema change: unacknowledged operations are already
  persisted and can be re-sent. If a handoff state or payload field must be stored, bump the
  `OfflineCapture` version with an in-place migration, following the plan's D14/O5 rules.
- **WatchConnectivity protocol:** new versioned message kinds; paired apps are normally updated
  together, but the first release keeps the live relay as a fallback per D-R5 and advertises
  capability so a mixed pair does not lose work.
- **Delivery timing:** `transferUserInfo` is OS-scheduled and may arrive while either app is in the
  background or suspended. The UI must not promise instant sync, and the acceptance record must
  state what was actually observed.
- **Payload size:** measure real operation payloads, especially per-rep velocity arrays, against
  the WatchConnectivity message limit; use the file fallback when needed.
- **Duplicate traffic and backoff:** re-sends are bounded by acknowledgment; add retry backoff
  without time-based expiry of operations.
- **Scope risk:** WP3 touches many phone call sites. Keep it client-only and land it behind the
  existing tests; do not combine it with policy or API changes.
- **Verification risk:** all Swift verification and device acceptance require the MacBook; the
  ODROID cannot run them. UNIFIED §22's device acceptance was waived when the owner closed §22 on
  2026-12-18 and is not replaced by this plan's tests.

## 9. Status and change control

Status: **closed by the owner on 2026-12-18; WP0–WP6 complete; WP6 owner-confirmed closed.**
Implementation status was updated per work package only with code merged and tests green. WP1/WP2
are merged on client `development` at `StrengthApp` `818c9b4`, WP3 at `ccd6548`, WP4 at `442ea59`
and WP5 at `280f3ca`; the MacBook client gate is green at all four (both schemes, zero compiler
warnings; 850 tests / 4 known skips at WP1/WP2, 918 / 4 at WP3, 914 / 4 at WP4 and 939 / 4 at WP5,
0 failures). The WP6 closure note is client device-acceptance record 21; it records the 2026-12-20
physical validation of the connected mixed-device scenario and no itemised results for the other
§7 scenarios. UNIFIED §22 is closed by owner decision 2026-12-18 with its §16 device acceptance
waived. This closed record remains in `plans/`; move it to `history/` only if it later
stops being the source of truth for this work. No submodule pointer is advanced by this plan.
