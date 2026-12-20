# Preserving offline work across credential wipe — implementation plan

> **Canonical location:** this file, portfolio repository. It is a cross-repository plan.
> **Status:** **Implemented and automatically verified 2026-12-19; physical-device pass
> owner-confirmed 2026-12-19.** Owner-approved and implemented across the portfolio docs, the
> server and the iOS/watch client; evidence is in §8.

**Owner:** the athlete. **Branch:** `development` in all three repositories.

## 1. Owner decisions (2026-12-19)

| ID | Decision |
|---|---|
| D1 | Preserve the offline store (journal, outbox, held watch operations) across 401, 403, explicit forget and re-pair; wipe only credentials and session identity. |
| D2 | Treat `403 device_revoked` as credential death with the same preserved-work path; every other 403 is a permission failure. 401 also invalidates the credential. (Superseded the earlier ban on 403 invalidation, 2026-12-19 contract audit issue #40.) |
| D3 | Explicit “Forget this device” also preserves offline work. Add an explicit “Discard offline work” action and warn when forgetting with unsynced work. Keep preserved work indefinitely until the owner discards it. |
| D4 | Held is not server-acked. Model watch-held ownership separately from server commitment and never report held work as committed or synced. |
| D5 | Cross-repository preserved replay (option A): the server accepts idempotent replay of preserved operations and plan starts from a superseded pairing of the same server/owner, with explicit provenance and rejection across servers/accounts. |
| D6 | Capture without a live session is **included** (owner added it 2026-12-19): while unpaired or revoked the athlete may continue a preserved active workout and start from a still-valid cached server-issued plan. Expired, superseded or unstarted work is kept, explained to the owner and offered only explicit discard; the client never invents plan content or asks the server to create a workout retroactively. **Amended 2026-12-20 (strength-app#6):** performed captured work whose start is definitively refused may instead be saved, on explicit confirmation only, as a manual workout (`manual_recovery` provenance; the plan stays invalid and unmutated) under the [IOS-R7-CONTRACT](../contracts/IOS-R7-CONTRACT.md) manual-recovery amendment; a bare unstarted plan, an abandon group and a quarantined different-server capture remain discard-only. |

## 2. Scope and non-goals

**In scope:** client preservation across credential invalidation and explicit forget; the 401/403
split across phone, watch and intents; explicit discard and ownership/quarantine; the watch
held-versus-committed finish semantics; the server preserved-replay contract and idempotency
across pairings; capture without a live session; the new fault-matrix row; affected shared
contracts and component docs.

**Out of scope:** retaining old credentials or tokens; a multi-account server model; retroactive
workout creation for expired or superseded plans (D6 explicitly chooses discard, not recovery;
amended 2026-12-20 by strength-app#6 — explicit manual-workout recovery of performed captured
work is now in scope under the IOS-R7-CONTRACT manual-recovery amendment, still never
automatic);
changing the client’s training-policy authority; schema migrations unless implementation proves
one is required (stop and request approval if so).

## 3. Verified starting behaviour

- `APIError.isAuthenticationFailure` currently includes both `.unauthorized` and `.forbidden`;
  401 and 403 both map to it in [IOSAPIClient.swift](https://github.com/georgesdib/StrengthApp/blob/development/StrengthCore/Sources/StrengthCore/Networking/IOSAPIClient.swift).
  `handleMutation` and `handle` call `forgetLocally`, and reference/catalogue/history reads call
  it directly, in [AppModel.swift](https://github.com/georgesdib/StrengthApp/blob/development/StrengthApp/Core/AppModel.swift).
- `forgetLocally` currently calls `clearOfflineState` (which calls `offlineStore.clear()`),
  `revokeCredentials` calls `client.discardAll(for:)` (which deletes the mutation journal), and
  `resetProgressState` drops pending mutations. The Settings and acceptance copy says forget
  deletes the token only.
- The offline outbox never ages out; the `MutationJournal` ages entries out after 30 days and
  treats entries older than its 28-day replay window as not replayable. Journal entries are
  filtered by `deviceId` + server URL, so a re-paired device cannot see or replay them.
- `OfflineCapture` has no server/owner identity field. Pairing records `serverId` separately.
- The watch removes an accepted handoff operation from its ledger whether the phone held it or
  committed it, and `acceptHandoffAck` sets `finish.serverAcked = true` for any accepted
  finish. `restore` derives `.finished` from `serverAcked`, the finish view reports “Saved to
  the home server” from it, and a test asserts the held over-claim. The live relay held path
  (`completeWorkoutHeld` returning nil) also removes the row and marks the finish acknowledged.
- Server constraints verified in [server.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/web/server.py),
  [ios_devices.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/store/ios_devices.py) and
  [ios_workflow.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/store/ios_workflow.py):
  - Start requires the issued plan’s `pairing_device_id` to equal the caller’s current pairing.
  - Execution writes validate `origin_device_id` is a live device in the workout’s issued-plan
    pairing; revocation of a phone revokes its watch children and supersedes its live plan, and
    minting a watch revokes the previous watch.
  - Idempotency receipts are keyed by `(device_id, operation_id)`, so a new device does not find
    an old device’s receipt.
  - The server is single-owner: pairing requires an owner-issued code and there is no account
    boundary; `server_id` is the stable server identity.

## 4. Design

### 4.1 Credential invalidation, 403, forget and discard

**Error classification.** `401` and `403 device_revoked` are credential death and use the
preservation path below. Every other coded 403 is a permission refusal: keep its server message,
code and fields, `isAuthenticationFailure == false`, and a permission predicate. Audit every
consumer: AppModel handlers and direct read callers, `WatchExecutionEngine`, `WatchPairing`,
`WatchTodayController`, `LiveIntentDataProvider`, `IntelligenceTools`, and tests. A permission
403 stops the current action and surfaces the error; it does not clear credentials, change
phase to pairing, discard the journal or touch offline work. Watch 403s (`watch_read_only`,
`not_phone`, `origin_not_in_pairing`) likewise must not report missing credentials or delete the
watch ledger. A credential-death refusal keeps the queued operation pending so the preserved
pass retries it after re-pairing.

**Central credential invalidation.** Replace the scattered `forgetLocally` calls with one
AppModel path for 401 (and the explicit forget path) that:
- deletes the token, device identity, watch link/token and session identity;
- does **not** call `client.discardAll`, does **not** clear the offline store, and does **not**
  delete the mutation journal or cached plan;
- cancels or lets settle in-flight work for the old session, resets authenticated read surfaces
  and in-memory UI state (Today, progress, active card, etc.), and returns to pairing with the
  invalidation message;
- keeps the durable capture and journal authoritative; UI state is rebuilt from them after
  re-pairing.

**Explicit forget/discard.** `forgetDevice()` uses the same preservation path with no error.
Add model state for whether unsynced work exists and an explicit `discardOfflineWork()` that
clears the offline capture and mutation journal (and cached plan) after confirmation. Update the
Settings copy and confirmation dialog: forgetting deletes credentials only, local unsynced work
is kept for the next pairing to the same server, and discarding is a separate destructive action.
Keep preserved work indefinitely: the offline outbox already never ages out; exempt preserved
journal entries from the 30-day retention and 28-day replay-window rules (add additive
`preserved` metadata) while keeping the existing queue cap and surfacing a full journal as
today. Explicit discard is the only deletion path.

**Ownership stamping and quarantine.** Add additive optional server/owner metadata to the
offline capture and journal entries: at least `serverId` and the old pairing device id. Stamp
them on pairing and before credentials are wiped; backfill from the existing paired store for
captures created before this change. On re-pair:
- same `serverId` → preserve and replay (with the preserved-replay contract below);
- different `serverId` (or missing identity that cannot be established) → quarantine: never
  automatically replay or upload; keep the work and tell the owner which server it belongs to,
  with the options to pair that server or explicitly discard.

**Restore after re-pair.** Preserve the capture across `forgetLocally`; stop clearing
`activeWorkout`/offline state in a way that loses the durable copy. After a successful pairing
to the matching server, reload the preserved capture, restore the active workout/cached plan and
resume the existing outbox drain and journal replay. Re-pairing clears the watch link, so a
watch token is not retained; held watch operations remain in the phone outbox and sync through
the phone without requiring the old watch credential.

### 4.2 Held versus server-committed watch finish

Replace the boolean `FinishIntent.serverAcked` with an explicit finish delivery state
(`pending`, `phoneHeld`, `serverCommitted`), stored additively with backward-compatible
decoding of the legacy boolean (legacy `true` decodes as committed; old records cannot
distinguish a previously mislabelled held finish — see §7).

| State | Meaning | Watch ledger | Phase / UI |
|---|---|---|---|
| `pending` | Finish is still the watch’s operation and may be resent. | Entry kept. | `.finishing`; “Syncing…” / not confirmed. |
| `phoneHeld` | The phone durably owns the finish in its outbox; not committed to the server. | Entry removed (phone owns it). | Finished locally; “On iPhone — waiting to sync”, never “Saved to the home server” or “Synced”. |
| `serverCommitted` | The server confirmed the finish / authoritative completed snapshot arrived. | Entry removed. | `.finished`; “Saved to the home server”. |

Both the durable-handoff path (`acceptHandoffAck`) and the live-relay path must distinguish a
held result from a committed result; the relay API should return an explicit outcome rather
than collapsing held to `nil`. A held finish removes the watch ledger row (correct ownership)
but records `phoneHeld`; only a committed acknowledgement or authoritative completion sets
`serverCommitted`. `restore` and phase derivation treat `phoneHeld` as locally finished, and a
held finished session must still be able to reconcile/learn server completion instead of
returning without contacting the server. After the phone commits held work it pushes or lets
the watch reconcile to `serverCommitted`; while the phone has not committed, the watch shows
pending-sync and does not resend or duplicate the finish.

The wire status keeps `finishAcknowledged` meaning server-committed for old-client
compatibility; add an optional additive field if the phone needs to distinguish held from
pending. Update `WatchExecutionController`, the finish view, `WatchWorkoutStatus` consumers and
the watch-session summary to use the new state rather than overloaded booleans. Update tests:
the held-finish test asserts held (not committed) semantics, the committed-finish test asserts
committed, and relaunch/reconcile tests assert the held→committed transition. Other held
operations keep their existing ownership acknowledgement but must not be described as server
committed.

### 4.3 Preserved replay across re-pairing (server option A)

Keep the existing strict rules for ordinary requests. Add an explicit, authenticated
preserved-replay context (recommended: an optional request header naming the old pairing device
id, outside the signed request body so existing receipt hashes remain stable) sent only for
preserved work. The server:

1. Requires a normal active bearer token with the existing mutation capability; the header is
   not a credential and a revoked token still cannot authenticate. Only phone callers may
   commit (watch read-only rules unchanged).
2. Verifies the named old pairing exists in this server’s `ios_device` table (revoked allowed)
   and rejects an unknown pairing with a new additive error code. All devices on this
   single-owner server are the owner’s; the client separately refuses to send preserved work
   when the new pairing’s `server_id` differs, so work cannot cross servers.
3. For plan start: allows the old plan when the header names that plan’s pairing, provided the
   plan is eligible: not expired, not superseded by a newer plan, and either unconsumed or
   already consumed to the same execution/workout (idempotent adoption). A plan superseded only
   by revocation of its old pairing remains eligible; expired/superseded-for-other-reasons
   plans keep their existing error and the client preserves the work as a conflict. Since
   2026-12-20 (strength-app#6) that conflict has an explicit exit when the capture holds
   performed work: "Save as manual workout" recovery via
   `POST /api/ios/v1/workouts/manual-recovery` (preserved-pairing header honoured), or scoped
   explicit discard; see the IOS-R7-CONTRACT manual-recovery amendment.
4. For execution writes: accepts `origin_device_id` from the preserved old pairing (including
   its old watch device, even revoked) or from the current active pairing for a workout whose
   plan belongs to the preserved pairing. New work recorded on the old workout after re-pair
   therefore remains valid. Without the header, the existing live/revoked/pairing checks are
   unchanged.
5. Idempotency: resolve receipts across the preserved pairing and the current device before
   executing, and record the receipt so repeated re-pairings cannot duplicate work. The
   operation id and request body stay unchanged. Reliance on existing domain idempotency
   (start adoption, set-index/content matching, finish handling) covers replays older than
   server receipt retention.
6. Provenance: existing fields keep the original origin/plan pairing; the current device remains
   recorded as the committing/owner device, and server logs/audit record the preserved pairing.
   No schema migration is planned; if a durable audit row proves necessary, stop and request
   approval for it.

The client stamps and sends the preserved pairing context for preserved work (including new
operations recorded on a preserved active workout after re-pairing) until that workout is
settled. Old servers ignore the optional header and keep their strict rejection, so old-server
compatibility degrades to a visible preserved conflict, never data loss; old clients are
unaffected by the new server behaviour.

## 5. Compatibility matrix

| Area | Server change | iOS change | Compatibility | Tests |
|---|---|---|---|---|
| Routes | Preserved-work mutation routes (start, workout mutations, prescriptions, HealthKit, illness, deload) handle optional preserved-replay context. | Send preserved context for preserved work on the same routes; no new route required. | Old clients make no header → old strict behaviour. Old servers ignore header → preserve conflict. | Server route tests; client replay tests. |
| Request schema | Optional header naming old pairing; body unchanged. | Capture/journal store old pairing + server id; add header on preserved replay/continuation. | Body hashes/receipts remain stable; additive. | Server idempotency tests; client capture round-trip tests. |
| Response schema | Unchanged. | Finish state stored locally; watch status keeps `finishAcknowledged` as committed and adds optional fields only if needed. | Old watch/phone decode optional fields as absent; old records decode legacy boolean. | Watch handoff/status round-trip tests. |
| Error contract | New additive preserved-pairing error code and `device_revoked` code; existing expiry/superseded/conflict codes remain. | 403 carries server message/code/fields; `device_revoked` invalidates credentials, every other coded 403 is a permission error; 401 invalidates. | Old client still treats 403 as auth failure until updated (known old-client behaviour); new client works with old server 403 status. | Client API error tests; server error tests. |
| Authentication | Header cannot replace bearer auth or watch read-only restrictions; revoked tokens rejected. | Wipe only token/device/watch link/session; keep capture/journal; discard is explicit. | No retained credential; preserved work inert until authorized re-pair. | 401/403 per read/mutation; forget/discard tests. |
| Offline replay | Accept preserved origin/plan pairing; receipts resolved across preserved lineage; domain idempotency covers old receipts. | Preserve outbox/journal indefinitely; ownership stamping; quarantine on different server id; restore after re-pair. | Old server strict reject stays a conflict; same-server re-pair syncs; different-server work quarantined. | New fault-matrix row; server replay tests; journal retention tests. |

## 6. Work packages (sequence)

- **WP0 — contracts first (portfolio):** amend the canonical shared contracts for forget/re-pair
  preservation, 403 permission policy, held/committed finish semantics and preserved replay
  (expected: [IOS-PHASE-1-CONTRACT](../contracts/IOS-PHASE-1-CONTRACT.md),
  [IOS-WATCH-CONTRACT](../contracts/IOS-WATCH-CONTRACT.md), plus the relevant offline contract
  sections). Update this plan’s status as work proceeds.
- **WP1 — server preserved replay:** implement §4.3, new error code, receipt resolution, plan
  eligibility, origin rule and tests in `strength-training-app` (API/design docs updated).
  Server must be deployable before the client relies on it (old-server fallback preserves the
  conflict).
- **WP2 — client credential invalidation and preservation:** 401/403 split, central invalidation,
  preserve capture/journal, ownership stamping/quarantine, restore after re-pair, explicit
  discard and Settings/acceptance copy; no `discardAll` on invalidation; preserved journal
  retention.
- **WP3 — watch held/committed finish:** finish state model, both handoff and live-relay paths,
  phase/UI/status updates, backward-compatible decoding, held→committed reconciliation.
- **WP4 — fault matrix and acceptance:** add the row “held ack + credential wipe + re-pair ⇒
  work syncs, nothing lost, nothing duplicated” to the matrix documentation and automate it in
  the `OfflineFaultMatrix*` suites (including a 401 read, 403 read, explicit forget, different
  server quarantine, and held finish/set cases). Update component docs and device acceptance
  records; run the narrow tests, both client schemes with zero warnings, and server checks.

## 7. Risks and explicit limits

- **Legacy watch records** that set `serverAcked = true` on a held finish cannot be
  distinguished from true commits by the old boolean alone. They decode as committed for
  compatibility; affected watch sessions can be revalidated against the server when they next
  reconcile. This fix guarantees correct state for new acknowledgements.
- **Receipt retention** is finite. Domain idempotency must cover indefinite preserved replays;
  tests must exercise a replay beyond the receipt window.
- **Watch re-pair:** held watch work syncs through the phone outbox after the phone re-pairs even
  if the watch has not; the watch shows its held/pending state until it re-pairs or receives an
  authoritative completion. It never resends work the phone owns.
- **Single-owner server:** preserved replay is scoped to one server with no accounts. Cross-server
  rejection relies on the client’s stored `server_id` and the server rejecting old pairing ids it
  does not know. If a multi-account server model is introduced later, this rule must be
  revisited.
- **Preserved queue cap and journal cap** remain; full-state errors stay visible instead of
  silently evicting work.

## 8. Completion evidence required

1. Tests for every acceptance item, including the new fault-matrix row and the updated held-finish
   assertion; no test asserts held as server-acked.
2. Server and client narrow tests pass; both client schemes build with zero compiler warnings;
   server `./check.sh` passes.
3. Shared contracts and component docs updated; deferred plan linked; acceptance records honest
   about what was simulated versus device-verified.
4. No migration, no retained credentials, no changes to training-policy authority.

**Verification 2026-12-19.** Server: `bash check.sh full` passed 2,901 tests (including the new
`tests/test_ios_preserved_replay.py`, 8 tests), and the fast lane passed ruff plus its mapped
tests. Client: `scripts/ci.sh` built both `StrengthWatch` and `StrengthApp` schemes with warnings
as errors (zero compiler warnings; only the known AppIntents metadata notice) and ran 962 tests
with 4 known simulator skips and 0 failures, including the new
`OfflineCredentialWipeTests`, the updated held-finish/watch tests and the new fault-matrix rows
`testHeldAckCredentialWipeAndRePairSyncsOnce` and `testHeldAckExplicitForgetAndRePairSyncsOnce`.
Portfolio Markdown link and docs-taxonomy checks passed. The owner confirmed the physical
iPhone/Apple Watch pass on 2026-12-19; no itemised per-scenario device results were recorded,
and the automated simulator evidence above remains the per-scenario verification.

## 9. Change control

This plan is active only after owner approval. Implementation proceeds in the WP order above;
changes to the preserved-replay rule, schema, or acceptance scope require owner approval and a
plan update. Session-less capture remains deferred in
[Offline capture without a live session](OFFLINE-CAPTURE-WITHOUT-SESSION.md).
