# Offline capture without a live session — folded decision record

> **Canonical location:** this file, portfolio repository. It was folded into the
> credential-wipe fix on 2026-12-19; decisions D1–D5 are settled and the work is implemented
> there. It is retained as the scoped decision record and is not a source of active work.

**Status:** **Folded into the credential-wipe fix 2026-12-19.** The owner added capture without
a live session to [Preserving offline work across credential wipe](CREDENTIAL-WIPE-OFFLINE-WORK.md)
after this plan was recorded. The decisions below were taken and the work is
implemented there; this document is retained as the scoped decision record.
**Amended 2026-12-20 (strength-app#6):** decision D3 below is superseded in part — performed
captured work whose start the server definitively refuses may, on explicit confirmation, be
saved as a manual workout instead of only being discarded. Canonical contract:
[IOS-R7-CONTRACT](../contracts/IOS-R7-CONTRACT.md) 2026-12-20 manual-recovery amendment.

**Owner:** the athlete. **Branch:** `development` in all three repositories.

## 1. Why this was separate

The original scope item is: *allow capture without a live session, so work recorded while
unpaired or revoked is kept and can sync after re-pairing.*

Preserving already-captured work needs only that credential invalidation stop deleting the
offline store. Capturing **new** work with no session is a larger feature: it changes the
workout UI while the app is in `.pairing`, the device identity written into local operations,
and the server's rules for accepting work created under a prior pairing. This plan records
those pieces and the server question that blocked “sync afterwards”.

The in-scope preservation fix and the server preserved-replay rule were planned in
[Preserving offline work across credential wipe](CREDENTIAL-WIPE-OFFLINE-WORK.md). This plan
records the capture-without-session decisions that were folded into that plan and implemented
there.

## 2. Verified constraints (2026-12-19)

### 2.1 The workout comes from a server-issued plan

- The phone does not invent a workout or its prescription. A `CachedIssuedPlan` —
  `issuedPlanId`, `executionId`, the plan, the catalogue and expiry — is persisted in the
  offline capture. On launch `AppModel` restores `.issued` from that cache, and
  `startWorkout` already works local-first: it builds the optimistic workout from the issued
  plan and queues a `.start` operation without waiting for the server. See
  [AppModel.swift](https://github.com/georgesdib/StrengthApp/blob/development/StrengthApp/Core/AppModel.swift)
  and [OfflineCapture.swift](https://github.com/georgesdib/StrengthApp/blob/development/StrengthCore/Sources/StrengthCore/Offline/OfflineCapture.swift).
- Therefore capture without a session can only mean **continue the preserved active workout**
  and/or **start from a still-valid cached server-issued plan**. If the phone has never been
  paired, or the cached plan has expired, there is no server-issued execution identity to
  capture against. The client must not fabricate plan content.
- At the time of this review the session was still needed for local bookkeeping and UI: `startWorkout` and several
  capture paths require `let session`, and `session.deviceID` supplies `ownerDeviceId` /
  `deviceId` on the optimistic workout and queued operation. The unpaired UI is the pairing
  screen.

### 2.2 How replay would work

- The outbox already carries what replay needs: a `.start` has `issuedPlanId`, `executionId`,
  `startedAt` and its idempotency key; later set/form operations carry the workout id. Once a
  session exists, the normal drain calls the server start and appends; operation ids make
  retries idempotent, and an already-committed operation adopts its stored receipt.
- Capture therefore does not need a network session; commit does, exactly as offline capture
  works while paired but unreachable.

### 2.3 The server rejected cross-pairing replay (2026-12-19)

The constraint below was recorded before the fix; decision D2 (option A) now allows
same-server/owner preserved replay.

Preserving the store and replaying under a new session is necessary but **not sufficient**:

- **Start:** the issued plan's `pairing_device_id` must match the current device's pairing,
  otherwise the server returns `plan_not_found`. Re-pairing mints a new phone device and
  therefore a new pairing, so a cached old-plan start is rejected. See
  [server.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/web/server.py).
- **Set/form operations:** `origin_device_id` must be a live, non-revoked device and belong to
  the workout's issued-plan pairing, otherwise `origin_device_unknown` is returned (or
  `origin_not_in_pairing`). Server revocation of the phone revokes its child watch devices and
  supersedes the pairing's plan; minting a new watch revokes the previous one. See
  [ios_devices.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/store/ios_devices.py).
- Consequently held watch operations stamped with the old watch id would be rejected after
  re-pairing, and a queued start against an old plan would be rejected too. The in-scope held
  semantics keep the operation safely in the phone outbox, but do not by themselves make the
  server accept it under the new pairing.
- **Plan lifecycle edge:** if the workout never reached the server and the issued plan has
  since expired or been superseded, replaying the start would mean retroactively creating a
  workout from local data. That needs an explicit product decision; otherwise that work stays
  preserved locally as a conflict rather than syncing. *(Superseded in part 2026-12-20,
  strength-app#6: the decision was taken — explicit "Save as manual workout" recovery under
  the IOS-R7-CONTRACT manual-recovery amendment.)*

### 2.4 Ownership and safety gap

At the time of this review, `OfflineCapture` had no server or account identity field. Once the
store survived credential invalidation, a capture needed to be stamped with its server/owner
identity and replay gated on re-pairing to the same server/owner. Pairing to a different server
or account had to quarantine the work and ask, never upload it automatically. It also needed an
explicit user action to discard preserved work (and a prompt when forgetting a device with
unsynced work), rather than making credential invalidation the deletion event.

## 3. Owner decisions (settled 2026-12-19)

| ID | Decision | Recommendation | Owner decision |
|---|---|---|---|
| D1 | Capture scope while unpaired: continue the preserved active workout only, or also start from a still-valid cached issued plan? | Both; never start without a server-issued plan. | Both (owner, 2026-12-19). |
| D2 | Cross-pairing replay policy: (A) server accepts idempotent replay of preserved operations from a superseded pairing of the same server/owner, with explicit provenance and a plan-lineage rule; (B) client restamps origin to the new device, losing provenance unless the contract adds an original-origin field; (C) preserve the old watch/pairing identity across phone re-pair, changing the revocation model. | A, with a narrowly defined same-server/owner proof and audit trail; not C. | A (owner approved option A earlier, 2026-12-19). |
| D3 | Expired, superseded, or never-committed work: preserve and surface it locally as a conflict, or add a server recovery path that retroactively creates a workout? | Preserve and surface locally; no automatic retroactive creation unless explicitly chosen. | Tell the owner and offer the only valid option, explicit discard; no retroactive server creation (owner, 2026-12-19). **Amended 2026-12-20 (strength-app#6):** where the start was definitively refused (`plan_expired`/`plan_superseded`/`plan_not_found`/`plan_not_executable`/`plan_not_bindable`, or `plan_consumed` with no server workout for that execution), the owner is instead offered explicit "Save as manual workout" recovery (summary shown, confirm-only; decline is a scoped explicit discard; zero sets allowed); never automatic. See [IOS-R7-CONTRACT](../contracts/IOS-R7-CONTRACT.md). |
| D4 | Identity stamping, retention and discard: how long preserved work is kept, and what the user sees when forgetting with unsynced work or pairing a different server/account? | Stamp server/owner; quarantine on mismatch; explicit discard; prompt on forget. | Stamp server/owner; quarantine on mismatch; explicit discard; prompt on forget; indefinite retention until explicit discard (owner, 2026-12-19). |
| D5 | Watch re-pair interaction: may the phone sync held watch operations before the watch is re-paired? | Decide together with D2; the phone outbox owns them after a held ack. | The phone syncs held watch operations after the phone re-pairs; the watch reconciles when it re-pairs/connects (implemented under the main plan). |

## 4. Work packages (folded; implemented under the credential-wipe plan)

These packages were folded into
[Preserving offline work across credential wipe](CREDENTIAL-WIPE-OFFLINE-WORK.md) and
implemented there; they are retained for traceability.

- **P0 — contract and decision:** D1–D5 chosen; the canonical offline/watch contract and the
  server/client compatibility matrix were updated.
- **P1 — ownership, quarantine and discard:** stamp captures with server/owner identity; gate
  replay on match; add explicit discard and unsynced-work prompts.
- **P2 — capture without a session:** separate the local device identity from the live session;
  allow continuing a preserved workout and starting from a valid cached plan while in
  `.pairing`; keep the UI honest about what can sync.
- **P3 — server replay acceptance (D2 = A):** plan-lineage and origin acceptance with
  idempotency, provenance/audit, and tests that reject cross-account/cross-server replay.
- **P4 — held watch integration:** keep held work owned by the phone across wipe and re-pair,
  drive it to the server under the accepted lineage rule, and add fault-matrix rows for held
  ack + wipe + re-pair, expired plan, wrong server/account, and duplicate suppression.
- **P5 — documentation and acceptance:** update the canonical contract and plan, client/server
  docs, and the device-acceptance record.

## 5. Acceptance criteria

- Acceptance evidence is recorded in the completion evidence of
  [Preserving offline work across credential wipe](CREDENTIAL-WIPE-OFFLINE-WORK.md).

- Capture without a session works for a preserved active workout and a valid cached issued
  plan, and is durable across relaunch and device lock.
- After re-pairing to the same server/owner, queued work syncs under the chosen replay policy
  with nothing lost and nothing duplicated, including held watch operations.
- Pairing to a different server/account never auto-uploads preserved work; the owner is asked
  and can keep it quarantined or discard it.
- Explicit discard removes local work after confirmation.
- Captured work whose plan has expired or been superseded (or whose start is
  otherwise definitively refused) is preserved and clearly presented; it is not silently
  deleted, and since 2026-12-20 (strength-app#6) it is saved on the server only through the
  owner's explicit "Save as manual workout" confirmation, as a `manual_recovery` workout —
  never automatically and never as the issued plan. Zero sets are allowed.
- The client does not author prescription content or training policy.

## 6. References

- [Unified offline workout execution](UNIFIED-OFFLINE-EXECUTION.md)
- [Offline execution reliability](OFFLINE-EXECUTION-RELIABILITY.md)
- [iOS/watchOS contract](../contracts/IOS-WATCH-CONTRACT.md)
- [iOS client plan](IOS-CLIENT-PLAN.md)
- [Phone-owned training record](PHONE-TRAINING-RECORD.md)

## 7. Change control

This record does not reopen any closed phase of the offline-execution plans. Its decisions are
settled and its work is implemented under
[Preserving offline work across credential wipe](CREDENTIAL-WIPE-OFFLINE-WORK.md); any further
change requires a new owner decision. Update [the plans index](README.md) and the portfolio docs
index if its status ever changes.
