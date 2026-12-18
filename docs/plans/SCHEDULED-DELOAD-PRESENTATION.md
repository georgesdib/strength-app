# SCHEDULED DELOAD — PRESENTING AND APPLYING IT UNDER AN ACTIVE REACTIVE DELOAD

**Canonical location:** this file, portfolio repository. It is the cross-repository plan for the
server behaviour that presents and applies a scheduled deload while an automatic reactive (local)
deload is in force. Server implementation detail stays in
[`strength-training-app`](https://github.com/georgesdib/strength-training-app/blob/development/ROADMAP.md);
no iOS client code change was expected when it was written — the standing indicator and the four
choices later required one (§13).

**Status:** **implemented 2026-12-09, running on the ODROID `strength-coach-web` service, and
physically accepted on 2026-12-12.** The owner approved option **B** ("ask anyway, and make Accept
do something") and the §9 recommendations on 2026-12-09; the server change and the contract
amendments landed that day in one pass. The standing indicator and the decision/postpone controls
followed in §12–§13. The [implementation record](#11-implementation-record-2026-12-09) lists the
files and the verification; [§14](#14-physical-device-acceptance--2026-12-12) records the device
acceptance. This plan amends [IOS-R7-CONTRACT](../contracts/IOS-R7-CONTRACT.md) §4.1 and §4.1a and
the programme-header paragraph of
[RESOLVER-PRESCRIPTION-STRUCTURE.md](RESOLVER-PRESCRIPTION-STRUCTURE.md); both amendments are
applied.

**Owner:** the athlete.

## 1. Why this exists

On 2026-12-09 the server was in this state:

| Fact | Value |
|---|---|
| Block anchor | 2026-11-03 |
| Calendar week | 6 (window 2026-12-08 → 2026-12-14) |
| Scheduled deload | due, `event_id` `scheduled:2026-11-03:2026-12-08`, no decision recorded |
| Reactive deload | **active** — `reactive_local`, Core, scoped to Ab Wheel |
| Owner's observation | no deload prompt in the web UI or the iOS app |

The reactive deload came from two level-1 Core flare readings (2026-11-27 and 2026-12-07), which
qualify under `reactive.consecutive_flares: 2`. Because a reactive decision existed, the server
suppressed the scheduled-deload question entirely and neither client had anything to render.

The suppression is deliberate and commented, but its stated premise — that the athlete "cannot
change" the outcome — is false in the common local-deload case, and acting on it silently skips
the block's scheduled deload. This plan fixes the premise rather than the symptom.

## 2. Findings (measured, not inferred)

### 2.1 The two decisions have identical depth and different breadth

Both run through one reducer,
[`prescribe/deload.py`](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/prescribe/deload.py)
`apply_items`, seeded from the same `DeloadConfig` (`config/deload.v1.yaml`): one set removed
(floor 2), load ×0.90, RIR +1.

| | Scheduled | Reactive local (Core / Ab Wheel) |
|---|---|---|
| `scope` | `full` | `local` |
| `applies_to()` | every item | `exercise_id in self.exercise_ids` |
| Items reduced | all | one |

So the reactive deload is **narrower, not stricter**. On the single attributed lift they are
identical; on every other item the scheduled deload reduces work that the reactive one leaves
untouched. "Reactive overrides scheduled" therefore *weakens* the session, which inverts the
safety reading the current precedence implies.

### 2.2 Nothing stacks

Only one `DeloadDecision` reaches `apply_items`. The load reduction is computed against
`prior_load_factors` (readiness, continuity, technique throttle) as
`ratio = config.load_multiplier / prior`, so a full-scope decision substituting for a local one
cannot double-cut the overlapping lift.

### 2.3 Three copies of the same precedence

| Site | Line | Behaviour |
|---|---|---|
| Web UI prescription build | [server.py 5887](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/web/server.py) | `deload_decision = reactive`; scheduled only when `reactive is None` |
| iOS issuance (synchronous) | server.py 6106 | same precedence |
| Async plan worker | [ios_plan_worker.py 138](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/web/ios_plan_worker.py) | `deload_decision = reactive`; accepted scheduled only when reactive is `None` |
| Programme forecast | [programme.py 142](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/features/programme.py) | suggestion only, never applied |

### 2.4 Presentation is gated in three more places

| Site | Line | Gate |
|---|---|---|
| Issuance confirmation | server.py 2444 | `if reactive is None:` before `pending["scheduled_deload"]` |
| Forecast suggestion | programme.py 149 | `suggests_deload = reactive is None and …` |
| Web UI prescription build | server.py 5890 | `if reactive is None and scheduled is not None:` |
| Programme header | programme.py 233 | reactive branch wins; `trigger`/`reason` borrowed from the reactive decision while `event_id` describes the scheduled one |

## 3. The defect this creates

Dropping only the presentation gates (the obvious reading of "B") would let the athlete press
**Accept**, persist `accepted`, and then receive a session in which only Ab Wheel is reduced:
`deload_decision` is already resolved to the reactive decision before the `accepted` branch is
reachable. That is worse than the current silent skip, because it records a decision that
contradicts the prescription.

**B is therefore two changes: presentation *and* composition.** They must ship together.

## 4. Design

### 4.1 Presentation — ask whenever the event is open

Remove the `reactive is None` clause everywhere it gates *presentation*. The surviving rule is the
existing one and is unchanged: ask when the event has no decision, or when a deferral's
`reconsider_after_issuance_id` differs from the issuance being built. A reactive deload no longer
hides the question; it changes the copy (see §4.5).

### 4.2 Composition — the accepted scheduled decision wins

When the owner has `accepted` the event, that decision is the one applied, replacing the reactive
decision for that build, because `full` scope is a superset of `local`. Reactive is still applied
normally when no scheduled decision is accepted (the default), and `deferred`/`dismissed` leave
the reactive decision in place.

The resolver stays single-decision: no new merge type, no combined-scope object, and the reducer's
`prior_load_factors` guard keeps the overlap from compounding.

### 4.3 Header

| State | `status` | `trigger` | `decision` |
|---|---|---|---|
| Reactive active, no scheduled decision | `active` | `reactive_local` | `null` |
| Reactive active, scheduled **deferred** | `active` | `reactive_local` | `deferred` |
| Reactive active, scheduled **accepted** | `active` | `scheduled` | `accepted` |
| Reactive active, scheduled **dismissed** | `active` | `reactive_local` | `dismissed` |
| No reactive, scheduled open | `suggested` | `scheduled` | `null` |

Row 2 is the documented exception to "a deferral reports `status: none`": a reactive deload is
genuinely active, so `none` would be wrong. The contract must say this explicitly, or the next
reader will file it as a bug.

### 4.4 Defer stays exactly as it is

The deferral is recorded against `event_id` and keyed by `reconsider_after_issuance_id`
(`record_scheduled_decision`); `deferral_reconsiderable` compares issuance ids only. It never
consults the reactive decision, so it keeps working with no code change. Under the new rule it is
still meaningful: "not the full deload this time" is a real choice even though the local cut
applies either way.

### 4.5 Copy

The suggestion text must not imply the session is currently un-reduced. Proposed wording:

> Scheduled deload due for this week. A local deload is already reducing <lift(s)>; accepting
> applies the full deload — one set off every item, load ×0.90, RIR +1 — for the rest of the
> window.

Web (`app.js`) and iOS (`TodayView`) both render the server's `reason`; the web button row needs
no change. iOS needs a rebuild/release only to pick up changed copy if it is server-supplied — it
is, so **no client code change is expected for the copy**. The standing indicator was a separate
change that did require client work (§12–§13).

## 5. Compatibility matrix

| Area | Server change | iOS change | Compatibility | Tests |
|---|---|---|---|---|
| Route | none | none | unchanged | existing |
| Request schema | none (`scheduled_deload_decision` already accepted) | none | unchanged | existing |
| Response schema | `details.scheduled_deload` may now appear while a reactive deload is active; `notes.deload_suggestion` may now be non-null in that state | renders whenever present (R7+ builds) | **additive, but behaviour-changing** for a client that assumed the prompt implied "no reactive deload" | new |
| Error contract | `409 confirmation_required` can now occur where it previously did not | handled since R7 | no new failure mode: a client that predates R7 cannot issue a plan at all (the route returns `202` and is polled), so every client able to reach this path already renders the decision | new |
| Authentication | none | none | unchanged | existing |
| Offline replay | none | none | unchanged: the decision is frozen in `build_inputs_json` | existing worker tests |
| Programme header | `trigger`/`decision` combinations in §4.3 | decode only (all fields already optional) | additive | new |

Client-build note (verified 2026-12-09): the pre-R7 concern does not apply. Issuance answers
`202` and is polled, so a build older than R7 cannot request a plan at all and never reaches this
409 path. Within the supported line every surface handles it: `TodayView` renders the
"Programme" section plus the three choices, the Siri scheduled-deload intent exists for exactly
this state, and `AppModel` maps the code to `.confirmationRequired` without touching the
mutation journal. The one behavioural cost is an interruption, described in §8.

## 6. Contract text to change (after approval)

[IOS-R7-CONTRACT](../contracts/IOS-R7-CONTRACT.md) §4.1, current:

> If an event has no decision, or its prior decision was deferred, and no reactive trigger is
> active, the server returns `409 confirmation_required` …
>
> A reactive trigger proceeds automatically without waiting for scheduled confirmation and
> overrides the scheduled decision for that prescription.

Replacement:

> If an event has no decision, or its prior decision was deferred, the server returns
> `409 confirmation_required` with `details.scheduled_deload` … regardless of whether a reactive
> trigger is also active. A reactive trigger still proceeds automatically; it no longer suppresses
> the scheduled question, because a local reactive deload covers fewer items than the scheduled
> one. An accepted scheduled decision replaces the reactive decision for that build (full scope
> subsumes local scope); deferred and dismissed leave the reactive decision in place.

§4.1a gains the §4.3 header table row for "reactive active + deferred", replacing the unqualified
"reports a deferral in force as `status: none`".

[RESOLVER-PRESCRIPTION-STRUCTURE.md](RESOLVER-PRESCRIPTION-STRUCTURE.md) gains the same header
exception and a sentence stating that `suggested` is reachable while `reactive_local` is active.

## 7. Tests

Server (`strength-training-app/tests/`), extending
[`test_deload_local.py`](https://github.com/georgesdib/strength-training-app/blob/development/tests/test_deload_local.py),
[`test_deload_reactive.py`](https://github.com/georgesdib/strength-training-app/blob/development/tests/test_deload_reactive.py)
and the R7 issuance tests:

1. Issuance with a reactive local deload and an open event returns `409 confirmation_required`
   carrying `scheduled_deload`.
2. `accept` → every item reduced; the overlapping lift is reduced **once** (sets floor respected,
   load factor 0.90 not 0.81).
3. `defer` → prescription equals the reactive-only result; decision persisted with
   `reconsider_after_issuance_id`; the next issuance asks again.
4. `dismiss` → reactive-only result; later issuances stay silent for that event.
5. Header states in §4.3, including the deferred exception.
6. Worker parity: the frozen scheduled decision composes identically to the synchronous path.
7. Forecast annotation appears while reactive is active (if §9.2 is approved).
8. Regression: no scheduled event → behaviour identical to today, reactive-only path unchanged.

No iOS unit tests are required; if copy changes, the existing snapshot/decode tests are sufficient.

## 8. Risks and rollback

| Risk | Mitigation |
|---|---|
| Athletes see an extra confirmation they previously did not | Copy states the active local deload explicitly; defer is one tap |
| Hands-free issuance (Siri) stops on a decision it cannot answer in-session | The intent degrades to "Open StrengthApp", which is the existing behaviour for any unanswerable confirmation; the window is one per six-week block and only while a local deload is also active |
| Accepted deload surprises a user who expected a local-only cut | The prompt is the only route to `accepted`; nothing is applied without it |
| Duplicate/incorrect record | Decision writes stay event-scoped, idempotent on `operation_id`, and transactional with plan enqueue |

Rollback is the reverse gate plus the old precedence in three files; persisted decision rows remain
valid history either way, so no migration reversal is needed.

## 9. Open questions — settled 2026-12-09

1. **Nudge parity — stays silent.** `features/coaching.py` continues to suppress the daily cue
   behind `_deload_active`. The prompt belongs on prescription issuance; the forecast carries the
   visibility instead.
2. **Forecast — annotates the due event.** `build_programme` now attaches the suggestion while a
   local deload is active, so the skip is visible before the window closes.
3. **Copy — approved as drafted**, with the numbers taken from `DeloadConfig` rather than
   hardcoded: `features/deload.py:suggestion_copy` emits "A local deload is already reducing
   <label>; accepting extends it to every item." plus the full-deload effect.

## 10. Effort

Roughly one server day: three precedence sites, three presentation gates, header branches, copy,
and about eight tests, plus the contract paragraphs. No migration, no schema change, no iOS code
change. Verification is the targeted deload/issuance tests followed by `./check.sh` on the changed
files.


## 11. Implementation record (2026-12-09)

Server repository, on `development`:

| File | Change |
|---|---|
| `features/deload.py` | New `suggestion_copy`; it names the local deload, takes the effect numbers from `DeloadConfig`, and is the single source of the prompt copy |
| `features/programme.py` | Forecast attaches the suggestion regardless of a reactive decision; header gives an accepted scheduled decision precedence and keeps `active` + the reactive trigger while a deferral is in force |
| `prescribe/deload.py` | `suggest(..., reason=...)` so the caller can carry the composed copy without policy wording leaking into the arithmetic layer |
| `web/server.py` | Issuance gate no longer tests `reactive is None`; an accepted scheduled decision outranks the reactive one on both the web and iOS paths; confirmation and payload reasons use the composed copy |
| `web/ios_plan_worker.py` | Same precedence for the frozen async build |
| `docs/technical/reference/API.md` | Deload presentation paragraph rewritten |
| `docs/technical/decisions/DECISIONS.md` | `DEC-PROGRAMME-17` added |
| `docs/technical/features/STRENGTH-PROGRAM-REVIEW.md` | "reactive triggers still override it" corrected |
| `tests/` | New header, copy, forecast, web and iOS cases; the reactive-suppression test replaced |

Verification: `./check.sh` fast lane — ruff clean, all changed-file tests passing — plus the
targeted deload, header, issuance and web files. No migration, no schema change, no iOS client
change. The web server was restarted on 2026-12-09 and serves the composed copy, checked against
`/api/programme` on the live database:

> scheduled deload (block week 6; every 6 weeks). A local deload is already reducing Ab Wheel;
> accepting applies the full deload -- fewer sets, load x0.90, RIR +1 -- for the rest of the window.

Commits: server `815ce11` (behaviour) and `e13f088` (copy); portfolio `bc0335b` and the follow-up
status edit. Submodule pointers were not updated.

Deliberately not done at the time: a native iOS row for the standing indicator, which §13
superseded with inline Programme controls. Physical-device acceptance was completed on
2026-12-12 (§14). Deployment needed nothing extra — this machine is the ODROID and the change is
served by `strength-coach-web.service`; `ROADMAP.md` carries open work only, so it records no
decisions.

## 12. Standing indicator — second pass, 2026-12-09

The owner rejected the issuance-only placement as bad design: a reactive deload is visible on Today
while a scheduled one existed only inside a confirmation nobody had triggered. Parity is now the
rule (`DEC-PROGRAMME-18`).

- `programme.header.deload.scheduled` carries `{event_id, window_starts_on, window_ends_on, decision, pending}` whenever an event is open — additive, so older clients ignore it.
- While a reactive decision is active, the header `reason` appends the due window. That is what surfaces it in the iOS Programme section and the web header panel without a client change.
- The web dashboard gains a **Scheduled deload** card beside **Local deload**, from the same block.

Deferred at the time: a native iOS "scheduled deload due" row, because it needed a Swift change and
an Xcode build this machine cannot produce. **Superseded by §13:** the Programme section now renders
the structured block and the controls inline, so no separate row was built.

## 13. Deciding before a workout — third pass, 2026-12-09

The owner rejected a read-only indicator: the point was to be able to defer the deload *before*
requesting a workout. Deciding no longer needs an issuance (DEC-PROGRAMME-19).

- POST /api/deload/decision and POST /api/ios/v1/deload/decision record accept, defer or
  dismiss against the open event.
- A deferral taken this way is stored against the sentinel issuer "unissued"; the next issuance
  appends a second deferred row carrying its own id, which is how the append-only table records
  consumption. The prescription after that asks again.
- Web: the dashboard card carries the choices. iOS: the Programme section carries the same buttons.
  The Swift was written without a compiler and built on the MacBook on 2026-12-09. That build found
  one error — the optional `pending` flag tested as a `Bool` — fixed in `fix(today): unwrap the
  optional deload pending flag`; both schemes then built warning-free. The unit suite first
  stalled on a HealthKit authorisation sheet the simulator could not dismiss (a live writer in the
  test helper; recorded in the iOS quirk notebook) and, once faked, `scripts/ci.sh` reported 692
  tests with 4 skipped and 0 failures in 24 s.
- Client wiring: `pending` and `decision_id` live inside `deload.scheduled`, not at the top of
  `deload`. The first client build read the top level and rendered no buttons at all; it now reads
  the nested block, with the flat fields kept as a fallback (`ProgrammeHeaderScheduledDeload`).
- Fourth choice, restored 2026-12-09 (`DEC-PROGRAMME-20`): **Postpone to a date**
  (`POST /api/deload/postpone`, `POST /api/ios/v1/deload/postpone`). It re-anchors the cycle rather
  than spending one prescription, reusing the existing migration-0085 table. Web and iOS both carry
  a date picker next to the three decision buttons.

## 14. Physical-device acceptance — 2026-12-12

**The owner confirmed the physical-device acceptance on 2026-12-12.** The pass was run on the
iPhone against the running server. Device model, iOS version and build number were not recorded;
the owner reports the pass complete. The controls accepted are the §12–§13 surface: the
2026-12-09 client tree that first read `deload.scheduled` from the nested header block.

The accepted surface is the one built in §12–§13:

- the Programme section shows the scheduled event, its persisted decision and the composed reason
  while a reactive local deload is active, without requesting a workout;
- **Accept**, **Defer one prescription** and **Dismiss for this block** post the decision against
  the open event;
- **Postpone to this date** re-anchors the cycle through the restored route;
- the state is server-persisted, so it survives a relaunch and is shared with the web UI.

Automated evidence for the same tree is in §13: both schemes built warning-free and `scripts/ci.sh`
reported 692 tests with 4 skipped and 0 failures. The client record is
[19-scheduled-deload.md](https://github.com/georgesdib/StrengthApp/blob/development/docs/acceptance/device/19-scheduled-deload.md).

This closes the acceptance item §11 left open. No open question, work item or acceptance step
remains for this plan.

