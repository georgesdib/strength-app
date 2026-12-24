> **Canonical shared contract.** Relocated from `georgesdib/strength-training-app/docs/design/IOS-R7-CONTRACT.md`. Contract substance and acceptance requirements are preserved; backend implementation remains in the backend repository.

> **Readiness retirement, 2026-12-06.** `readiness_ack` is removed from the request: sending it
> returns an `unknown_field` error, and migration `0092` dropped its column.
> `readiness_required` is never returned; the plan state no longer carries a readiness block.
> Remaining readiness mentions are historical.

# iOS R7 — Asynchronous prescription request with workout settings

**Status:** **approved and implemented 2026-11-08.** Migration `0056`, the bounded dispatcher
(`web/ios_plan_worker.py`), the asynchronous issue route, `GET /api/ios/v1/plans/current` and the
start-transaction prescription are on `development`. §17 records where the implementation differs
from the plan below; everything else here is current behaviour.

## 2026-12-24 amendment — web amendment of a live issued plan

The local browser UI may amend a live ready issued plan through `POST /api/ios/plans/amend`
(browser route; the iOS client contract and iOS code are unchanged). An amendment edits an item's
sets/reps/load/RIR, or its ordered set groups for a structured item, validates the result and
issues a **replacement issued plan** with a new `issued_plan_id` and `execution_id`, the same
pairing/device scope and `for_date`, a fresh London `plan_expires_at` and validity fingerprint,
and `plan_origin='requested'`. The replacement is inserted and the old plan is superseded in one
transaction; the old plan is never mutated or consumed. The amendment is recorded in
`plan_json.notes.amendment` (source issued plan id, timestamp and changed items) and an additive
plan warning; warm-up loads and the session-time estimate are refreshed, and a stale VBT target
is cleared when the edited item's load/reps/RIR changes. The API refuses consumed, expired,
superseded, not-ready or input-invalidated plans and changes that are absent or invalid.

The amendment operations also include a **substitution** (replace an item's exercise while
preserving its slot shape and re-solving the replacement's load/warm-up/VBT through the shared
replacement resolver, with `substitution_for` provenance) and an **addition** (insert a
non-essential item after an anchor with a new unique stable plan identity, explicit sets/reps/RIR
and solver-resolved load). Plan-item identities are stable `order_index` values; additions never
renumber existing items. Constraint/suitability evaluation runs over the resulting exercise set
before issuance, and a veto leaves the old plan live. Exercise removal is not part of this
amendment.

The same browser surface may request an AI proposal through `POST /api/ios/plans/suggest` using
the configured LLM. The model sees the current plan, minimised applicable constraints/suitability
facts, allowed taxonomy exercise vocabulary and the user's chat messages after explicit consent;
it returns schema-checked amendment operations (numeric sets/reps/RIR edits, substitutions,
additions) and never authoritative loads. The server validates and previews the proposal through
the same amendment path without writing; **Accept** sends those operations to
`/api/ios/plans/amend`, while **Discard** changes nothing. Invalid output or a constraint veto
produces no proposal. No iOS code change is required; delivery still uses `plans/current` and
the existing `plan_superseded` / manual-recovery fallback.

**Merged web/phone plan pathway (2026-12-24).** The web Prescribe build and the iOS issuance
path now share one live issued plan per primary active phone pairing. A web build for today's
date publishes a ready plan row with a new `issued_plan_id`/`execution_id` (and returns those ids
to the browser) unless the plan is ineligible (constraint veto or pending ratings); the phone
sees it through `GET /api/ios/v1/plans/current`, and the web sees it through
`GET /api/plan/current`. Start is the claim: `POST /api/workout/start` with `issued_plan_id`
atomically consumes the plan and creates a web-owned workout, while the phone's own start does
the same via `POST /api/ios/v1/workouts`. The first successful claim wins: a web claim removes
the plan from `plans/current`, and a phone claim removes it from the web's current plan. If the
phone started offline from a plan later claimed by the web, its sync is refused as
`plan_consumed`/`plan_superseded` and uses the existing manual-workout recovery fallback; no
special phone-authority reservation is added. Legacy browser-held previews remain available
when no phone is paired or for a plan without an issued id. No iOS code or schema migration is
required.

Delivery uses the existing plan polling path: the phone picks up the replacement on its next
successful `GET /api/ios/v1/plans/current`. If the phone never fetches it and starts the old plan
offline, the old plan is superseded, so the start is refused with `410 plan_superseded`; the
existing 2026-12-20 manual-workout recovery flow preserves the captured work as a manual workout
or performs a scoped discard. No new client behaviour is required.

The same browser surface may **discard** a live unstarted plan through
`POST /api/ios/plans/discard` without issuing a replacement. A ready plan becomes superseded and
a queued/building plan becomes skipped; the row remains as audit history, the phone's next
`plans/current` read returns `none` and the existing client drops its cached plan/workout, and a
stale offline start is refused as `plan_superseded` through the same recovery flow. A consumed
plan cannot be discarded (410). No iOS code change is required.

## 2026-12-24 amendment — phone uses the AI plan suggestion

The AI plan-suggestion flow is now also available to the paired phone through two additive
device-authenticated routes that wrap the browser operations above:

- `POST /api/ios/v1/plans/suggest` — bearer, phone only, iOS mutations enabled. Body
  `{issued_plan_id, messages, health_consent}` with the same schema, validation, preview and
  errors as the browser route. The plan must belong to the authenticated pairing; another
  pairing's plan is `404 plan_not_found`. There is no idempotency receipt because the route
  writes no plan.
- `POST /api/ios/v1/plans/amend` — bearer, phone only, iOS mutations enabled, `Idempotency-Key`
  required. Body `{issued_plan_id, items}` with the same amendment semantics and response as the
  browser route. The plan must belong to the pairing (a validated `X-Preserved-Pairing` header
  is honoured, but a superseded plan still refuses); another pairing's plan is `404
  plan_not_found`. Repeating the request with the same key replays the same replacement.
- Both routes refuse a watch credential with `403 watch_read_only`. The browser routes remain
  unauthenticated and unchanged.

Phone flow: the pre-start **Review workout** screen offers **Modify with AI…** for a ready,
unstarted plan. The sheet keeps a conversation; each Ask sends the recent messages (the server
keeps the last 10, 4,000 characters each) and `health_consent: true` only after the athlete
ticks the sheet's consent switch. The reply, warnings and server-validated proposal (changes
and plan preview) are shown; Accept sends the proposal's operations to the paired amend route
and then refreshes `plans/current`, so the replacement arrives through the existing path.
Discard changes nothing. The feature is server-required and is not journaled offline. Loads,
sets and constraint checks remain server-side; the model never authors loads.

Compatibility: additive routes. An older server answers `404` to the phone and the sheet
reports the failure; no existing route, schema or browser behaviour changes.

## 2026-12-21 amendment — pre-generation respects declared breaks

This extends the 2026-12-20 daily pre-generation amendment. When an active (not cancelled)
declared break covers the pairing's `for_date`, the ensure operation skips that pairing and
queues no plan, with result reason `declared_break`; it never generates a workout for a planned
time off. A break outside the date or a cancelled break does not suppress generation. A valid
live plan is left untouched, and an explicit athlete request (POST) remains available; this
does not gate the ordinary request flow.

## 2026-12-20 amendment — manual-workout recovery for a refused captured start (strength-app#6)

This amendment supersedes in part decision D3 in
[Offline capture without a live session](../plans/OFFLINE-CAPTURE-WITHOUT-SESSION.md) and D6 in
[Preserving offline work across credential wipe](../plans/CREDENTIAL-WIPE-OFFLINE-WORK.md)
(each cited by file; the labels collide across plans), under which performed work captured
against a plan the server then refused could only be explicitly discarded. It extends §4.3, §6
and §7 as follows. Everything not named here is unchanged.

**Trigger and explicit action.** When replaying a captured start is definitively refused (below),
the phone offers recovery; it never converts automatically and never silently discards. The offer
is titled **"Save as manual workout"** and explains that the plan couldn't be used, so the
session wasn't saved to the plan; saving records the captured work as a manual workout and the
plan stays invalid. Before confirming, the athlete sees a summary of what will be saved. Declining
is a scoped explicit discard of that capture group only. Zero sets are allowed: a refused start
with no sets is still offered, with a summary warning that only timing and ratings will be saved.
An abandon group is not offered recovery. A quarantined different-server capture remains
discard-only and is never sent.

**Eligibility.** Recovery may be offered only after a definitive `plan_expired`,
`plan_superseded`, `plan_not_found`, `plan_not_executable` or `plan_not_bindable` refusal.
`plan_consumed` qualifies only after confirming no server workout exists for that capture
execution; a same-execution consumed plan settles normally and is never offered. It is never
offered after an authentication failure, a permission failure, a network failure, an ambiguous
outcome, a 5xx, 408 or 429 response. Authentication failures and 408/429 keep the start pending
for a later replay; permission failures and other definitive non-recovery refusals remain visible
conflicts. This does not
undo the 2026-12-20 (#5) fingerprint exemption: captured offline starts remain exempt from the
start-time fingerprint comparison, so recovery exists for the refusals that still occur — expiry,
supersession, consumed-by-another-execution, not-executable, not-found and not-bindable.

**Route and schema.** `POST /api/ios/v1/workouts/manual-recovery`, phone bearer only, honouring
the preserved-pairing header (`X-Preserved-Pairing`) like the other preserved-work mutation
routes, with a UUID `Idempotency-Key`. Bootstrap advertises it as capability `manual_recovery`;
the phone does not gate the offer on that capability. The body carries the captured
facts: `issued_plan_id`, `execution_id`, `refusal_code`, `started_at`, `ended_at`, optional
`session_type`/`for_date` (captured facts, authoritative only when the plan row is absent),
optional `duration_min`, `session_rpe` or explicit not-recorded, optional `notes` and
`productivity`, optional `pending_devices`, `source_operation_ids[]`, `sets[]` (each
`exercise_id`, `load_kg`, `reps`, `rir`, `velocity_mps`, `set_index`, `performed_at`,
`origin_device_id`, `source_operation_id`, `rep_velocities`; plan indices are audit-only and plan
attribution is stripped), `form_ratings[]`, `execution_events[]` verbatim, and
`execution_changes[]` audit-only. The response is the workout detail plus
`provenance: "manual_recovery"`, `recovered_from: {issued_plan_id, execution_id, refusal_code,
plan_row_found}` and `already_recovered`.

**Server semantics and idempotency.** The server recomputes eligibility itself; the client's
`refusal_code` is a claim, not proof. A plan that is still startable is refused
`409 plan_still_startable` and nothing is created. The original plan is never consumed or mutated
by recovery. A duplicate submission for the same execution returns the existing recovered workout
with `already_recovered: true`; the same execution with a different payload is
`409 manual_recovery_conflict`, and an execution whose normal start has landed is
`409 manual_recovery_already_recorded`. The idempotency key follows the Phase 2 receipt rules.

**Policy.** A recovered workout counts as real completed training for history, volume, fatigue,
progression, e1RM, rotation, dwell and derived analytics. It makes no prescription or adherence
claim: it is excluded from adherence analytics and observations and from role-quality
previous-plan comparisons, history labels it `manual_recovery`, and its provenance stays distinct
everywhere. The original plan and execution are audit-only; a recovered workout cannot be
mistaken for an issued-plan workout in pairing authorization, and `recovered_from` resolves
pairing only for late captured work belonging to that recovery.

**Watch work.** Watch-origin work is preserved through each set's `origin_device_id` and the
source operation ids; the phone commits the recovery, and handoff-held watch work joins the same
capture group. A refusal that exists only in the live relay, with no phone-held capture group,
stays a watch conflict — recovery is not offered for it, and the UI must say so honestly rather
than implying the work was saved.

**Compatibility.** The phone assumes the `manual_recovery` route exists; compatibility with a
server predating it is not required. An older client is unaffected: it never calls the route and
keeps the discard-only conflict.

**Tests.** Server: each eligible refusal recovers; still-startable plan refused; duplicate
execution returns `already_recovered`, different payload and normal-start-landed return their
409s; original plan unmutated; recovered workout counted in history/volume/e1RM but excluded from
adherence and role-quality previous-plan; preserved-pairing header honoured and unknown pairing
rejected. Client: offer only on the eligible definitive refusals above, never on
auth/permission/network/ambiguous/5xx/408/429; explicit confirm with summary; decline discards
only that group; abandon group and different-server quarantine not offered; 408/429 keep the
start pending and permission refusals remain conflicts.

## 2026-12-20 amendment — daily pre-generation, London expiry and plan invalidation

Phase 1 of strength-app#5. This amendment supersedes the fixed ready-plan lifetime (§3 config and
two-lifetimes table, §6 deadline narrative, §11 publish rule, §14 decision 1) and extends §4.2,
§4.3, §4.4 and §7 as follows. Everything not named here is unchanged.

- **Pre-generation.** At 02:00 Europe/London a systemd timer (explicit timezone in `OnCalendar`,
  `Persistent=true` for missed-run catch-up later the same London day) runs the server's internal
  ensure operation for each active phone pairing. It queues through the same server-owned default
  request path the app uses (absent settings: `session_type=auto`, `minimum_session=false`),
  stores a normal issued-plan row (`plan_origin='pregenerated'`, migration `0096`) and builds it
  through the existing queue. The plan is served by the existing `GET /api/ios/v1/plans/current`;
  the next launch/foreground sees it with no POST. No fake HTTP auth is involved, and POST keeps
  its meaning — always a request for a new plan, never a cache hit on the pre-generated one.
- **A valid plan is kept.** Ensure creates a plan only when no valid live plan exists for the
  pairing: a valid queued/building/ready plan (including one requested before 02:00) is never
  duplicated or overwritten, and a plan already consumed today is not replaced. Catch-up only
  ever ensures the current Europe/London date; it never creates a past date's plan and never
  regenerates a plan invalidated later in the day.
- **Declared breaks skip pre-generation.** When an active (not cancelled) declared break covers
  the pairing's `for_date`, pre-generation skips that pairing and queues no plan; see the
  2026-12-21 amendment above.
- **Confirmations are never answered for the athlete.** If illness, a scheduled deload or a drop
  confirmation needs a decision, pre-generation skips that pairing and the ordinary request flow
  presents the question. No plan is queued in that case.
- **Expiry.** Every iOS-issued plan stays startable until the later of `ready_at + 1h` and 22:00
  Europe/London on its `for_date`, stored as UTC in `plan_expires_at`. A plan pre-generated at
  02:00 therefore lasts the day; a plan that becomes ready late in the evening keeps a full hour
  even past midnight, so `for_date` may be yesterday at start (the bind window already allows
  today/yesterday, now judged in Europe/London). Plan dates are Europe/London dates.
  `issued_plan_ttl_seconds` is retired: it had no non-iOS consumer, a stale key in
  `config/ios.v1.yaml` is ignored on load and rejected on save, and the client keeps no local TTL
  beyond consuming `plan_expires_at` (phone cache, watch cache and countdown alike).
- **Validity fingerprint.** Each issued plan stores a fingerprint (migration `0096`) of the
  effective plan-affecting inputs for its `for_date`: the resolved settings registry except
  `cardio.*` (cardio-metrics display only), the volume budget, the athlete-profile plan fields,
  the parsed config/catalogue documents the build reads, and a generator-version constant that is
  bumped when generator/rules code changes output in a way the documents cannot express. A
  settings save effective for a live plan's date supersedes that plan when the fingerprint
  changed; `plans/current` reads and live starts compare it too. Invalidation supersedes, never
  deletes, and never regenerates: GET returns `none` and a live start returns
  `410 plan_superseded` (`details.reason='plan_invalidated'`) until the athlete requests a new
  plan. A future-effective or no-op save leaves today's plan alone. Post-issue history, readiness
  and logging today's workout do not invalidate; the start-time constraint veto
  (`409 plan_not_executable`) is unchanged. Preserved replay and an offline start recorded well
  before sync are exempt from the start comparison so captured training is not orphaned; the
  offline-conflict policy remains Phase 2. Ready rows issued before `0096` carry no fingerprint and are
  superseded on first comparison; a queued legacy row still builds from current inputs and is
  stamped at publish.

## 2026-11-19 amendment — tri-state intent, frozen plan and execution view

The [resolver prescription structure plan](../plans/RESOLVER-PRESCRIPTION-STRUCTURE.md) changes this
contract as follows.

- The request `settings` object accepts an optional `top_set_intent` of `off`, `preferred` or
  `required`; omitted means the settings profile, whose default is `off`. It replaces the boolean
  `top_set`. `preferred` accepts a straight-set fallback with a reason; `required` marks an
  unexpected fallback as unsatisfied.
- The plan payload carries the frozen `top_set` outcome
  `{status, reason_code, reason, top_set_load_kg?, top_set_rir?, backoff_load_kg?}`. Statuses are
  `applied`, `not_applicable`, `fallback` and `unsatisfied`; reason codes are `intent_off`,
  `applied`, `blocked_by_design`, `no_usable_load`, `fewer_than_two_sets`, `not_eligible`,
  `outside_policy` and `safety_override`. `safety_override` is a `fallback`: an active-region
  injury preference kept a lower-load primary lift that is not top-set eligible, so the top set
  is waived rather than reported as a failure (`DEC-RESOLVER-40`). A plan issued before the
  change may omit the block.
- A plan is frozen at start. Plan editing is removed; substitutions and additions are append-only
  execution events on the workout, and `substitutes_plan_item_index` annotates the performed set.
- The plan payload carries ordered `set_groups` with `group_index` (the list position),
  `sets`, `load_kg`, `reps_low`, `reps_high` and `rir_target`. No role and no back-off ratio is
  sent; the client renders the list in order. A straight-set item has an empty list.
- `GET /api/ios/v1/today` gains an additive `programme_header`; the top-level `date` is
  unchanged. The header is `{trained_week, dup?, deload, competition?}`: `trained_week` is
  null without a block anchor; `dup` is present only with undulation enabled and an anchor;
  `deload` carries `{calendar_week, status, trigger, reason, event_id, decision}`; `competition` carries
  `{date, days_until, window}` and omits `days_until` for a past date. The web
  `/api/overview` dashboard carries the same block.
- `plan_revision` is plan identity only and never changes after start; the execution watermark
  orders view updates.
- `POST /api/ios/v1/workouts/<id>/execution` (phone token only) appends one substitution or
  addition; `GET .../execution` returns `execution: {workout_id, watermark, substitutions,
  additions}` additively. The watermark is the latest change event identity and only moves
  forward, so a watch applies a payload only when it is at least as new as its own.
- A set may carry `substitutes_plan_item_index`; a substitution stores the same slot in
  `plan_item_index` and the annotation. A stale `plan_item_index` is preserved as extra work and
  `409 plan_item_mismatch` is retired. A client never sends a prefill load.
- A substitution is accepted before any set is attributed to the plan slot. It is also accepted
  late, after its own sets, when every set already attributed to the slot is an annotated
  substitution to the same exercise; the event is recorded normally with
  `late_confirmation: true`. If any set on the slot is the planned exercise or a different
  substitute, the request is rejected; the athlete continues the original item or logs extra
  work. The replacement never takes over a partly completed slot.
- A set's identity is `(exercise_id, set_index)`, so the next index is allocated per performed
  exercise, not per plan slot. Reusing an index with a different payload is rejected instead of
  being treated as an idempotent retry.
- An execution client-event id is idempotent only for the same canonical request; a concurrent
  insertion with different content is rejected.
- Execution prefill may be null. The client keeps a null load null and never falls back to the
  original exercise's prescribed load; the athlete enters the unknown load as actual data.

## 2026-11-28 amendment — postpone a scheduled deload

> **Superseded by the amendment below and by §4.1a.** The date-picker postponement and its
> `POST /api/ios/v1/deload/postpone` route are retired: a scheduled deload now uses persisted
> accept/defer/dismiss decisions. Migration-0085 `scheduled_deload_postponement` rows remain
> historical schedule re-anchors and are still read when the effective anchor is derived.
>
> **Restored 2026-12-09 as the fourth standing choice** (`DEC-PROGRAMME-20`). The route is back on
> both surfaces — `POST /api/deload/postpone` and `POST /api/ios/v1/deload/postpone`, body
> `{event_id, postponed_until}` — and it keeps its original meaning: it moves the deload week and
> re-anchors the cycle, unlike defer, which spends one prescription. Migration-0085 stays the only
> storage; no new table.

## 2026-11-28 amendment — persistent scheduled-deload decisions

Scheduled deloads have explicit, event-scoped **Accept**, **Defer** and **Dismiss** decisions.
Defer skips the deload for the prescription issued with that decision and asks again at the next
eligible prescription issuance; it is not a time-based snooze. Dismiss closes only that scheduled
block. Accepted decisions apply to the scheduled event. Reactive deloads remain automatic; the
clause that made them override scheduled decisions is superseded by the 2026-12-09 precedence rule
in §4.1 and §4.1a. The backend persists the decision and freezes it into the async
request snapshot; programme status and nudges reflect the decision without sharing their own
suppression state with prescription policy.

**Why R7 exists.** Phase 2 issues a prescription by calling `build_prescription` synchronously
inside the request handler ([server.py](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/web/server.py) `_ios_prescription`).
With Settings → Resolver enabled the build takes **35–46 s** on the ODROID-C4
([`PERFORMANCE-PROFILE.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/PERFORMANCE-PROFILE.md) §2), while the Swift client times out every
request at **10 s**. The phone therefore reports a transport failure for a request the server
completes successfully ~30 s later, leaves a pending journal entry, and blocks further mutations
until it is replayed. R7 removes the blocking call and adds the workout settings the owner asked
for. It supersedes and absorbs the deferred R2 (unstarted issued-plan recovery).

## 2026-12-12 amendment — late substitution confirmation

A substitution whose response was lost can arrive after the sets it already produced. It is
confirmed, not rejected, when every set attributed to the slot is already an annotated
substitution to the same exercise; the recorded event carries `late_confirmation: true`. A set
on the slot that is the planned exercise, or is annotated to a different substitute, still
rejects the event: the replacement never takes over a partly completed slot. The client replays
the R1 journal on launch, foreground and network recovery, always before the offline outbox, so
the phone does not create the race itself.

## 1. Scope

In scope:

- Optional workout settings before issuing a plan: session type, the minimum-session fallback
  and an optional top-set/back-off versus straight-set request.
- A non-blocking `POST /api/ios/v1/prescriptions` that returns immediately and builds in the
  background.
- Durable request state in the database, pollable from the app, surviving app exit, server restart
  and a lost response.
- Polling that continues past 60 s and completes normally for a 90 s build.
- A `GET /api/ios/v1/plans/current` recovery read (this is R2's scope).
- Persisting the normal prescription rows at **start**, not at issue.

Out of scope: offline capture (Phase 4), HealthKit changes, rubric/review screen, editing a plan
during a workout (that is [R8](https://github.com/georgesdib/strength-app/blob/main/docs/contracts/IOS-R8-CONTRACT.md)), LLM selection, and any change to the training
methodology.

## 2. Owner decisions (2026-11-08)

1. **Amend the Phase 2 contract** to admit session-type and minimum-session as client-supplied
   prescription inputs. The Phase 2 clause "only `session_type = auto` exists" no longer holds.
2. **Share the existing CPU slot.** R7 uses the same `_CPU_JOB_SLOTS = Semaphore(1)` the web
   forecast/preview/prescribe jobs use. No second slot, no new concurrency budget.
3. **Generation check on completion.** A build that finishes after its request was superseded must
   not publish its plan.
4. **Persist the prescription at start, not at issue.** An unstarted ready plan is a preview, not a
   prescription. This reverses Phase 2 §8.2.
5. **Job state lives in the database**, not in a module-level dict.
6. **Polling is not capped at 60 s.** 60 s is a UI copy threshold only; a 90 s build completes
   normally.
7. **Foreground resumption is required.** Leaving and returning to the app must find and load a
   ready plan.
8. **Validation coupling is surfaced, not hidden:** combining the accessories-only type with the
   minimum-session toggle returns the server's 400.
9. **One prescribe path.** The background worker calls the same `build_prescription` the web uses
   with `use_resolver=None`, so the resolver, deload/drop and readiness gates behave identically.
10. **Plan editing is R8**, specified separately, because it is a new write surface on a live
    workout rather than a reliability change.

## 3. Server data model — migration `0056_ios_plan_request.sql`

`ios_issued_plan` becomes the request-and-result row. A rebuild is required because the current
table ([`0053_ios_workflow.sql`](https://github.com/georgesdib/strength-training-app/blob/development/strength_coach/store/migrations/0053_ios_workflow.sql))
declares `prescription_id`, `plan_json`, `readiness_json` and `session_type` `NOT NULL`, and
SQLite cannot relax a `NOT NULL` constraint in place. The rebuild follows the established
`*_new` → copy → drop → rename → recreate-index pattern used by migrations 0006, 0026, 0029,
0038 and 0050.

```sql
CREATE TABLE ios_issued_plan_new (
    issued_plan_id          TEXT PRIMARY KEY,       -- uuid4 hex; also the request id
    device_id               TEXT NOT NULL REFERENCES ios_device(device_id),
    status                  TEXT NOT NULL DEFAULT 'queued'
                            CHECK (status IN ('queued', 'building', 'ready', 'error',
                                              'skipped')),
    requested_session_type  TEXT NOT NULL,          -- 'auto' or an explicit type
    session_type            TEXT,                   -- resolved type; NULL until ready
    settings_json           TEXT NOT NULL,          -- accepted settings, canonical JSON
    prescription_id         TEXT REFERENCES prescription(prescription_id),  -- set at start
    for_date                TEXT NOT NULL,          -- server-local YYYY-MM-DD
    plan_json               TEXT,                   -- exact plan; NULL until ready
    readiness_json          TEXT,                   -- legacy; always '{}'
    created_at              TEXT NOT NULL,          -- UTC ISO-8601
    building_started_at     TEXT,                   -- slot acquired, build began
    ready_at                TEXT,                   -- plan published
    finished_at             TEXT,                   -- terminal: ready or error
    error_code              TEXT,                   -- e.g. resolver_build_failed
    error_message           TEXT,                   -- owner-safe copy; no paths or traces
    error_details_json      TEXT,                   -- structured recovery facts; NULL when none (0090)
    request_expires_at      TEXT NOT NULL,          -- created_at + plan_request_ttl_seconds
    plan_expires_at         TEXT,                   -- later of ready_at + 1h and 22:00 Europe/London on for_date (2026-12-20 amendment); NULL until ready
                                                    -- status='skipped' = never built (superseded or
                                                    -- expired while queued); error_code says which
    consumed_at             TEXT,                   -- set atomically with workout creation
    superseded_at           TEXT,                   -- newer request, or stale/interrupted
    workout_id              TEXT REFERENCES workout_session(workout_id)
);
```

Constraints and indexes:

- The existing partial unique index is recreated unchanged in predicate
  (`device_id` where `consumed_at IS NULL AND superseded_at IS NULL`), so a device still has at
  most one live row. A new request supersedes a live row whatever its status, including `queued`
  and `building`.
- Indexes on `(device_id, created_at)` and on `(status, request_expires_at)` for the startup sweep.
- No existing table is altered. `prescription`, `workout_session`, `session` and the readiness
  tables are untouched by this migration.

Config additions in `config/ios.v1.yaml` (committed, no secrets):

```yaml
plan_request_ttl_seconds: 900    # queued/building lifetime; 60-3600
# issued_plan_ttl_seconds retired 2026-12-20: ready-plan lifetime is the Europe/London rule
```

**Two lifetimes, two columns, deliberately separate.** The Phase 2 table had one `expires_at`,
which cannot express "how long a build may take" and "how long a ready preview may sit" at the same
time:

| deadline | column | set when | value | what it bounds |
|---|---|---|---|---|
| build deadline | `request_expires_at` | at insert | `created_at + plan_request_ttl_seconds` (15 min) | how long a request may sit `queued` or `building` before it is a failure |
| startable deadline | `plan_expires_at` | at publish | later of `ready_at + 1h` and 22:00 Europe/London on `for_date` (2026-12-20 amendment; supersedes §14 decision 1) | how long a **ready** preview may be started |

Expiry is checked against whichever deadline applies to the current status. Under the
2026-12-20 amendment a plan ready at 09:00:45 for today expires at 22:00 Europe/London today,
and one ready at 23:30 expires at 00:30 tomorrow — the one-hour floor runs past midnight.

Worked example: the 02:00 pre-generation queues today's plan → ready 02:00:45 →
`plan_expires_at` 22:00 Europe/London. Opening the app at 09:40 or 18:00 shows the plan and
Start works. A settings change effective today supersedes it; `plans/current` then reports
`none` until the athlete requests a new plan.

### 3.1 Legacy data mapping — what the rebuild does to existing rows

Phase 2 wrote real rows into `ios_issued_plan` before R7 existed: there are no `status`,
`request_expires_at`, `plan_expires_at` or `settings_json` values to read. The rebuild does not
discard them; every existing row is copied with the mapping below. **No legacy `ios_issued_plan`
row is deleted by `0056`.**

| legacy condition | migrated `status` | other columns | may it become active again? |
|---|---|---|---|
| `consumed_at IS NOT NULL` (started) | `ready` | `consumed_at`, `workout_id`, `prescription_id`, `superseded_at` all copied unchanged | No — consumed stays consumed; the guarded publish and the start check both refuse it |
| unconsumed, not superseded, `expires_at > now` (live preview) | `ready` | `prescription_id` kept, `plan_expires_at = expires_at` so it expires exactly when it would have | Yes, until its original deadline |
| unconsumed, not superseded, `expires_at <= now` (expired) | `ready` | kept as-is; `plan_expires_at = expires_at` (already past) | No — expiry is checked first; it is inert and the next issue supersedes it as today |
| `superseded_at IS NOT NULL` (replaced) | `ready` | `superseded_at` copied unchanged | No — supersession is checked before anything else |
| any row whose `plan_json`/`readiness_json` are unserialisable or whose `prescription_id` has no `prescription` row | migration **aborts** | nothing is copied | n/a |

Rules applied to every copied row:

- `request_expires_at = expires_at` and `plan_expires_at = expires_at`. A legacy plan was already
  built, so its build deadline is history; reusing `expires_at` for both preserves the original
  behaviour exactly and never extends a plan's life.
- `ready_at = created_at` and `finished_at = created_at`. The true publish time was never recorded;
  inventing "now" would make an old plan look freshly built. `created_at` is the only honest value,
  and nothing reads `ready_at` for a legacy row except the audit display.
- `requested_session_type = session_type`, `session_type = session_type`, `settings_json = '{}'`.
  A legacy plan had no settings; the empty object records "none were chosen" rather than a default.
- `error_code`/`error_message` are null. No legacy row is `skipped`: every one of them produced a
  plan.
- `prescription_id` is copied verbatim for every row. It is only nullable for rows created **after**
  R7, where the prescription is written at start.

Preserved unchanged and **not** touched by the migration:

- `prescription` and `prescription_item` — every row keeps its existing `prescription_id` link.
  The migration neither duplicates nor deletes them. The "persist at start" rule of §8 applies only
  to requests created after R7.
- `ios_operation_receipt` — every receipt and stored response body survives untouched. A Phase 2
  receipt still replays its original `200` body (see the compatibility note in §4.1).
- `workout_session`, `session`, `clean_set`, readiness and review tables — no write at all.

Pre-flight validation, run inside the migration's transaction before any copy:

1. rows whose `prescription_id` has no matching `prescription` row (the FK would reject them) — fail
   with `MigrationError` naming the count and a sample id, rather than silently dropping the row;
2. rows whose `plan_json` or `readiness_json` is not valid JSON — same treatment;
3. rows where `consumed_at IS NULL AND workout_id IS NOT NULL` (a state Phase 2 never produced) —
   same treatment, because guessing the intent would rewrite history.

The policy is **fail loudly, never silently lose a plan**. A corrupt row means the database has a
problem worth seeing; a migration that quietly discards it would hide it.

Rollback of the rebuild is the §13.1 backup: the migration copies every row, so restoring the
pre-`0056` file restores the exact Phase 2 table, including rows R7 never produced.

## 4. Server behaviour

### 4.1 `POST /api/ios/v1/prescriptions` — now asynchronous

Body (closed schema; unknown fields rejected):

```json
{"confirmations": {"drop": true},
 "scheduled_deload_decision": {
   "event_id": "scheduled:2026-01-01:2026-02-05",
   "decision": "defer",
   "expected_decision_id": null
 },
 "settings": {"session_type": "auto", "minimum_session": false}}
```

- `settings` is optional; omitted means `{"session_type": "auto", "minimum_session": false}`,
  i.e. today's behaviour.
- `session_type` accepts `auto`, `squat`, `hinge`, `bench_squat`, `bench_hinge`,
  `accessory`. `auto` resolves through `schedule.next_session_type` exactly as the web does.
- `minimum_session` maps to `minimum_session=True`. `minimum_target_minutes` accepts
  only the configured `MOD-MIN-001` targets — `30`, `45` or `60` today — and any other
  value is a `400 validation_failed` naming the field; it is ignored when
  `minimum_session` is false. The default and allowed set come from configuration
  ([`minimum-session.v1.yaml`](https://github.com/georgesdib/strength-training-app/blob/development/config/minimum-session.v1.yaml)).
- `confirmations` contains only the independent `drop` boolean. Scheduled deload uses the explicit
  decision object, never the legacy boolean.
- If an event has no decision, or its prior decision was deferred, the server returns
  `409 confirmation_required` with `details.scheduled_deload` including the stable event id,
  latest decision id, reason and window **regardless of whether a reactive trigger is also
  active**. A required volume-drop confirmation is independently returned as `details.drop`; the
  client chooses each outcome separately. The reason names the local deload already in force,
  because a local decision reduces fewer items at the same depth, not more.
- `accept` applies the deload from the prescription issued with that decision on, for the rest of
  that scheduled deload week. A new scheduled block has a new event id and asks again.
- A reactive trigger still proceeds automatically and needs no confirmation. It no longer
  suppresses the scheduled question, and it no longer outranks an accepted scheduled decision:
  when the owner has accepted the event, the full-scope scheduled decision is the one applied for
  that issuance, because full scope subsumes local scope. Deferred and dismissed decisions leave
  the reactive decision in place. Only one decision reaches the reducer, so the overlapping lift is
  reduced once.
- The decision object is accepted only for the current event and expected decision id. The
  `Idempotency-Key` is also the decision operation id. Decision persistence and plan-request
  enqueueing share one transaction; failed gates create neither a decision nor a plan.
- Readiness no longer gates a request: the score and `readiness_ack` were removed on 2026-12-06.
  Reactive deloads remain automatic and do not need confirmation.
- Validation coupling is preserved and transported unchanged: an accessories-only minimum session
  without an explicit session type is the existing 400, with `fields` naming the problem.

Response `202 Accepted`:

```json
{"issued_plan_id": "…", "status": "queued", "for_date": "2026-11-08",
 "request_expires_at": "2026-11-08T09:15:00+00:00", "plan_expires_at": null,
 "retry_after_ms": 1000,
 "settings": {"session_type": "auto", "minimum_session": false}}
```

- No plan content, no readiness payload and no score: those arrive with the poll result.
- The mutation records an idempotency receipt for the 202 body, so a retry of the same key and body
  returns the same `issued_plan_id` and starts nothing.
- The route supersedes the device's previous live row (any status) and inserts the new row as
  `queued` in one transaction, then hands it to a worker thread.
- If a build is already running for this device, the new row still supersedes it; the running
  worker discovers this when it tries to publish (§4.4).

> **Compatibility with Phase 2 receipts.** A receipt stored before R7 holds a synchronous `200`
> body containing the plan. Replaying that key after R7 returns the stored body unchanged — the
> facade must not rewrite receipts. The client therefore accepts both shapes during the transition:
> a `200` carrying `plan` is treated exactly like a `ready` poll result (the legacy row is
> `ready`, §3.1), and a `202` starts the poll. Receipts expire within 30 days, so this is a
> transition, not a permanent dual protocol.

### 4.1a Scheduled-deload decision lifecycle

The stable `event_id` identifies the effective schedule anchor and seven-day scheduled window.
`decision` is `accept`, `defer` or `dismiss`; `expected_decision_id` is null for the first choice
and otherwise names the latest persisted choice. The decision is stored in the same request
transaction as the issued plan. Accepted applies the scheduled deload; deferred leaves the
prescription unchanged and records the issuance that consumed the deferral; the next distinct
eligible issuance presents the event again. Dismissed is final for that event, and a later
scheduled block has an independent event id. A retry with the same idempotency key/body replays the
same queued plan and cannot add another choice.

Re-presentation is decided by issuance identity, never by elapsed time: the persisted
`reconsider_after_issuance_id` names the issuance the deferral already answered, so every other
issuance asks again. `programme_header.deload` describes state rather than a request and reports a
deferral in force as `status: none` with `decision: deferred`; it is not an actionable suggestion
until the next issuance. **Exception:** when a reactive local deload is also active the header keeps
`status: active` with `trigger: reactive_local` and `reason` from the reactive decision, while
`decision` still reports `deferred` — an active deload must not be described as `none`. An
accepted scheduled decision takes the header instead, as `trigger: scheduled` with
`decision: accepted`. Header, nudge and issuance share one rule, so they cannot disagree; the
nudge stays silent while any deload is active.

An open event is decided from the standing card as well as at issuance. `POST
/api/ios/v1/deload/decision` takes `{event_id, decision, expected_decision_id}` with a required
`Idempotency-Key` and returns `{ok, decision_id, event_id, decision}`; the web route is
`POST /api/deload/decision` with the operation id in the body. The decision needs no issuance: a
deferral recorded this way is stored against the sentinel issuer `unissued` and is spent by the
next prescription, which appends the consumption row in the append-only ledger. Accepted applies
from the next prescription for the rest of the window; dismissed is final for the block; web and
phone share the same rules and the same persisted rows. The same standing card carries **Postpone
to this date**, which re-anchors the schedule instead of recording a decision, and also needs no
issuance.

A due event is also standing state. `programme_header.deload.scheduled` is present whenever an
event is open, as `{event_id, window_starts_on, window_ends_on, decision, pending}`, with
`pending: true` only while no decision exists. That lets both clients show "scheduled deload due"
without issuing a prescription. While a reactive deload is active the header `reason` appends the
due window, so a client that renders only the reason still surfaces it; the additive block is
ignored by clients that do not decode it.
The additive `evaluation: {status, failures}` object reports the reactive deload evaluation
itself (`active`, `not_activated`, `failed` or `disabled`), so a failed safety check is
distinguishable from a clean "none"; `failures` is non-empty only when `status` is `failed`.

An unresolved deferral is retired once the schedule produces a newer block, including when that
block was skipped without a prescription request; the decision row is preserved as history and is
never presented again.

The async worker uses the frozen event and decision in `build_inputs_json`; it does not re-read a
new scheduled choice while building. It still evaluates reactive triggers and applies a reactive
deload automatically, regardless of the frozen scheduled state. The date-based postponement route
was retired on 2026-11-28 and restored on 2026-12-09 as the fourth standing choice: `POST
/api/deload/postpone` and `POST /api/ios/v1/deload/postpone` with `{event_id, postponed_until}`
move the deload week and re-anchor the cycle, which is not the same as a deferral. Migration-0085
`scheduled_deload_postponement` remains the storage, and existing rows are read when the effective
anchor is derived.

### 4.2 `GET /api/ios/v1/plans/current` — recovery and polling read

Returns the device's live row (not consumed, not superseded), whatever its status. This is the R2
scope: a relaunched app restores the preview without issuing a replacement.

**This route is authoritative.** It, not the Today payload and not anything cached in the app,
decides the current plan-request lifecycle. Whatever this call returns after launch or foreground
is what the UI must show (§6); a previously fetched Today or a locally retained preview can never
override it.

```json
{"issued_plan_id": "…", "status": "building", "elapsed_seconds": 47,
 "for_date": "2026-11-08",
 "request_expires_at": "2026-11-08T09:15:00+00:00", "plan_expires_at": null,
 "retry_after_ms": 2000,
 "settings": {"session_type": "auto", "minimum_session": false},
 "plan": null, "readiness": null, "warnings": [], "error": null}
```

- `status: ready` fills `plan`, `readiness` (status/score/basis/override/context flags) and
  `warnings`; the shape is the Phase 2 issue response, so the client's existing preview decoding is
  reused. A plan is only published when it is executable at build time. If a constraint recorded
  later makes it non-executable, its `issues` carry `CONSTRAINT_VETO:<exercise_id>:<reason>`: the
  client names the blocked lifts and does not offer Start. The optional `executable` flag is not the
  permission signal, and its absence is not permission either.
- `status: error` fills `error: {code, message}`. `constraint_veto` means a stored constraint
  forbids the session the athlete asked for, so no plan is published (§4.4); `resolver_build_failed`
  and `stale_date` are the other build outcomes. `no_session_available` also carries the
  `reasons` and `suggestions` persisted with the row (0090); both fields are optional, and a
  client that predates them still reads the code and message.
- No live row → `{"status": "none"}` with 200. Not a 404: "nothing pending" is a normal state.
  This is also what a plan past `plan_expires_at` returns: expiry removes a plan from the live set
  without deleting the row, so an hour-old workout is gone from the app but still auditable.
- `plan_expires_at` is null until the plan is ready; after that it is the deadline that matters.
  The client stops polling at `request_expires_at` and stops offering Start at `plan_expires_at`.
- A row that was `skipped` (never built) is never the live row from the client's point of view:
  superseded rows fail the liveness filter, and expired rows fail the deadline check, so both
  present as `none`. The `skipped` status exists for the database and the tests, not the UI.
- A pre-generated plan (2026-12-20 amendment) is an ordinary live row here: launch/foreground
  sees it ready with no POST. A plan whose validity fingerprint no longer matches the effective
  settings/config/generator inputs is superseded by this read and reported as `none`, without
  regenerating anything.
- Read-only; no idempotency key; a missed poll is harmless.

### 4.3 `POST /api/ios/v1/workouts` — start persists the prescription

Unchanged request (`{"issued_plan_id": "…"}`) and unchanged client contract, but the server no
longer points at a prescription stored at issue:

- Require `status = 'ready'`; `queued`/`building` → `409 plan_not_ready` with
  `details: {status, retry_after_ms}`. `error` → `410 plan_failed`. Expired/superseded/consumed
  keep their Phase 2 codes.
- A constraint is re-evaluated as of the plan's `for_date` at start. A constraint recorded after
  the plan was issued that now forbids part of it returns `409 plan_not_executable` with
  `details: {issues, exercise_ids}`; the frozen plan keeps its identity and is never rewritten
  (`DEC-STATE-04`). This is drift only — an unexecutable session is never published.
- In **one** transaction: persist the normal `prescription`/`prescription_item` rows from the
  stored `plan_json` via `prescription_persistence.store_plan`, call `workout.start` with that
  `prescription_id` and the stored readiness, then set `consumed_at`, `workout_id` and
  `prescription_id`. A failure leaves no partial consumption, no prescription row and no workout.
- **Legacy rows already have a prescription.** If `prescription_id IS NOT NULL` — which is every
  Phase 2 row (§3.1) — start reuses it and persists nothing. Writing a second prescription for a
  plan that already has one would duplicate append-only history. A null `prescription_id` is the
  signal that this is a post-R7 preview, and only then is the prescription written at start.
- The workout snapshot remains the issued plan; the client still cannot supply plan content.
- A captured start definitively refused here (`plan_expired`, `plan_superseded`,
  `plan_not_found`, `plan_not_executable`, `plan_not_bindable`, or `plan_consumed` with no
  server workout for that execution) may instead be saved by explicit confirmation as a manual
  workout under the 2026-12-20 manual-recovery amendment (strength-app#6) at the top of this
  contract; the refused plan itself is never consumed or mutated by that path.

### 4.4 Worker: one bounded dispatcher, two eligibility checks, guarded publish

**Bounded execution.** There is exactly **one** worker thread for the iOS plan queue: a
module-level dispatcher started lazily under a lock on the first `queued` request and reused for
the life of the process. The request handler never spawns a thread per request. With a 15-minute
request TTL and a slot that can be held for a full build, a thread-per-request design would
accumulate threads parked on `_CPU_JOB_SLOTS` — unbounded threads waiting on a bounded resource,
which is precisely the shape to avoid.

No `ThreadPoolExecutor`, no new queue abstraction, no second CPU budget. The dispatcher is a loop
over the database, and it still acquires the existing shared
`_CPU_JOB_SLOTS = threading.Semaphore(1)` before building, so the iOS queue competes with the web
forecast rather than bypassing it. The dispatcher follows the database it was started for: it is
reused only while it is alive and watching the same database file, and starting one for a
different file retires the previous thread first, with per-dispatcher wake and stop events. A
single-database deployment is therefore unchanged — one thread, reused for the life of the
process — while a process that opens several databases (tests, disposable servers) cannot leave a
retired thread watching a database nobody is using, consuming its successor's wake, or being
revived by a shared stop flag.

Loop (each iteration):

1. **Select** the oldest eligible row:
   `status='queued' AND consumed_at IS NULL AND superseded_at IS NULL AND request_expires_at > now`,
   ordered by `created_at`. FIFO across devices; this deployment has one.
2. **Wait** if none: block on a `threading.Event` that `POST` sets, with a two-second timeout. The
   timeout terminalises rows that expired or were superseded while nobody was looking, without a
   hot spin.
3. **Eligibility check #1 — before touching the CPU slot.** Re-read the row and terminalise without
   building when it is no longer eligible:
   - `superseded_at IS NOT NULL` → `status='skipped'`, `error_code='superseded'`,
     `finished_at=now`;
   - `request_expires_at <= now` → `status='skipped'`, `error_code='expired'`,
     `finished_at=now`;
   - `for_date != server-local today` → `status='error'`, `error_code='stale_date'`
     (the request crossed midnight; building "today's" plan against yesterday's date would be
     wrong).

   In every one of these cases the dispatcher returns to step 1 **without invoking the resolver**.
4. **Acquire** `_CPU_JOB_SLOTS` blocking, bounded by the row's remaining `request_expires_at`. A
   timeout is the expired case above. While waiting, the row stays `queued`; the client is told
   nothing, because the queue is the answer and there is no 409 "server busy" on this route.
5. **Eligibility check #2 — immediately before `build_prescription`.** The slot may have taken
   minutes, so the row is re-read again; any condition from step 3 now terminalises it, releases
   the slot and returns to step 1. The resolver is **never** invoked for a request that stopped
   being eligible while the dispatcher waited.
6. **Build and publish.** Set `status='building'`, `building_started_at=now`, call the shared
   prescription path, then publish with a guarded update:

   ```sql
   UPDATE ios_issued_plan
      SET status='ready', plan_json=?, readiness_json=?, session_type=?, ready_at=?,
          plan_expires_at=?, finished_at=?
    WHERE issued_plan_id = ? AND superseded_at IS NULL AND status = 'building';
   ```

   Zero rows changed means the request was superseded or expired **while building**: the result is
   discarded and never published. A build already in flight when a newer request arrives is allowed
   to finish its CPU work — Python cannot interrupt `build_resolved` — but it cannot publish. This
   is decision 3's generation check expressed as a conditional write, not a version column.
   Release the slot in a `finally`.

Other rules:

- A build exception sets `status='error'` with an owner-safe code and message and
  `finished_at=now`; no stack trace, path or token is stored. `ResolverBuildError` maps to
  `error_code='resolver_build_failed'` with the existing stage/message; a session a stored
  constraint refuses maps to `error_code='constraint_veto'`, raised before publish so no plan
  reaches the device. A `NoSessionAvailable` failure additionally stores the per-session `reasons`
  and `suggestions` in `error_details_json` (0090) so a later poll can offer recovery; the column is
  nullable and ignored when unreadable.
- The loop body is wrapped so an unexpected exception terminalises that row and the dispatcher
  survives. If the thread ever dies anyway, the next `POST` **or** `plans/current` read restarts it
  under the lock (`is_alive()` check), because the queue is the table and no request lives in the
  thread.
- **Startup sweep.** Nothing is published before step 6, and the build has no side effects, so on
  restart a row left `building` is reset to `queued` (`building_started_at=NULL`) and retried; a
  row left `queued` is simply picked up. Rows already past `request_expires_at` become
  `skipped/expired` immediately. This is better than marking orphans `error`: the work genuinely
  can be redone, and a restarted server should not manufacture a failure for a request that can
  still succeed.
- The dispatcher owns its own `db.Store` connection; it never reuses the request handler's.
- Bounded behaviour is testable: at most one dispatcher thread exists, and at most one build runs
  at a time because the slot is held for the whole build.

## 5. Polling contract

The client polls `GET /api/ios/v1/plans/current` until a terminal state. The server's
`retry_after_ms` is guidance, the client's own schedule is the contract:

| Elapsed | Interval | UI |
|---|---|---|
| 0–10 s | 1 s | spinner, "generating" |
| 10–60 s | 2 s | spinner, elapsed counter |
| 60 s–5 min | 5 s | "still generating (elapsed) — you can leave this screen" |
| 5 min–expiry | 10 s | same wording, no new failure state |

- **Nothing changes at 60 s.** It is a copy threshold, not a timeout. A 90 s build keeps polling at
  the 5 s cadence and renders the plan when it arrives.
- Stop conditions: `ready`, `error`, `none`, expiry (`410`/expired row), user leaves the screen,
  app backgrounds, or authentication fails (401/403 → existing unpair flow).
- The build ceiling is the server's `plan_request_ttl_seconds` (15 min default), not a client
  constant. Past `request_expires_at` the client stops polling and shows "the request timed out,
  try again". Reaching it means the build never finished; it is not the plan's lifetime.
- Each poll is a cheap read, so the existing 10 s request timeout is correct here and needs no
  override.

## 6. Leaving and returning: foreground recovery is authoritative

Yes — a ready plan is loaded after the app is closed and reopened, because nothing about the request
lives in memory on either side. The recovery rule is a single sentence: **after launch or
foreground, `GET /api/ios/v1/plans/current` decides what the app shows, and no local state may
override it.**

Reconciliation, on every launch and every foreground activation:

| server says | UI must |
|---|---|
| `ready` | show a **Workout ready** card on Today from this response's `plan`; Start enabled. Do not auto-present a preview sheet. |
| `queued` or `building` | show the generating card with the server's `elapsed_seconds`, and poll |
| `error` | show the error and a Retry action |
| `none` | show Today with "Request workout" |

- **Preserved recovery conflict carve-out (2026-12-20, strength-app#6).** A `none` from
  `plans/current` decides the current plan area only; it must not clear a preserved capture
  group whose start was definitively refused and which is awaiting the athlete's explicit
  "Save as manual workout" confirmation or scoped discard (see the manual-recovery amendment
  at the top of this contract). That group is performed work, not a stale preview.
- **No stale override.** A locally retained preview, a cached Today payload, or a journal replay
  from before termination may never be shown as the current plan. If any of them disagree with
  `plans/current`, the server wins and the local copy is discarded. A cached Today may still be
  displayed as stale for *other* panels under the Phase 1 rule, but the plan area renders only from
  the authoritative response.
- **Lost `POST` response.** If the request was created but its `202` never arrived, the next
  `plans/current` finds the row (`queued`/`building`/`ready`) and the app resumes as if it had the
  id. The R1 journal is a second layer, not the primary one: a replayed `202` that names a plan the
  server has since superseded is **ignored**, because `plans/current` reports the newer request.
  Reconciliation order is therefore plans/current first, journal second.
- **App termination during a build.** The request survives because it is a database row; reopening
  resumes the counter from `elapsed_seconds`, never from a local stopwatch.
- **Superseded or expired.** A superseded plan is not returned at all (liveness filter) and an
  expired one returns `none`, so the ready card and any Start affordance are removed on the next
  foreground. The app must not keep a Start button for a plan the server will refuse.
- **Active workout wins.** If Today reports an active workout, that card takes precedence over the
  ready card: the owner is mid-session, not choosing one. Starting a workout consumes the plan and
  opens the active workout screen directly; the ready card is not retained.
- **Workout timer recovery is unchanged.** The elapsed timer stays anchored to the server's
  `started_at` for the active workout; foregrounding must not reset it, and R5's ended-elsewhere
  detection still applies. R7 adds no second timer and no second recovery path.
- Because `elapsed_seconds` is server-computed, closing the app for two minutes and reopening shows
  the true age of the request; a plan that became ready while the app was closed is simply `ready`.
- The plan deadline keeps working while the app is away. Since the 2026-12-20 amendment
  `plan_expires_at` is the later of `ready_at + 1h` and 22:00 Europe/London on `for_date`, so a
  plan pre-generated at 02:00 is still there in the evening, and a late-evening plan may still
  start past midnight. Past the deadline `plans/current` reports `none`, Today falls back to
  "request workout", and Start is unavailable; the row is not deleted and stays auditable. A
  plan-affecting settings change supersedes the plan the same way, without regenerating it.
  - The client never offers Start on an expired or invalidated plan; it refreshes and asks for a
    new one. The phone cache, watch cache and countdown follow the server stamp; there is no
    client-side TTL.

## 7. Invalidation

- Since the 2026-12-20 amendment the server also invalidates: a plan-affecting
  settings/config/generator change supersedes the live plan (fingerprint comparison on settings
  save, on `plans/current` and on live start) without deleting the row or regenerating a plan.
  GET then returns `none` until the athlete requests one.
- Changing any setting and tapping Request workout always issues a **new** `POST` with a new
  idempotency key. The server supersedes the previous live row unconditionally, including one that
  is `queued` or `building`.
- The superseded build cannot be cancelled (Python cannot interrupt `build_resolved`); it finishes
  and is discarded by the guarded update in §4.4. The cost is one wasted build on a 4-core box —
  accepted, because cancelling would need cooperativity the resolver does not have.
- The client never edits a plan locally and never reuses a superseded `issued_plan_id`.
- Invalidation or expiry of a plan against which performed work was already captured does not
  orphan that work: on the definitive refusal the phone offers explicit manual-workout
  recovery (2026-12-20 amendment, strength-app#6); the plan stays invalid either way.

## 8. Persistence change and its consequences

- The Phase 2 rule "persist the normal prescription at issue so an issued plan is auditable even if
  never started" is **reversed**: prescription rows are written in the start transaction (§4.3).
- Consequences to state plainly:
  - An unstarted ready preview leaves no `prescription` row. It is a preview, not a prescription.
  - Parameter tweaking therefore cannot pollute the append-only prescription history; the earlier
    design would have written one prescription per tweak.
  - A plan's audit trail begins when the owner starts it. The `plan_json` in `ios_issued_plan` is
    retained until pruning, so a discarded preview is still explainable while it exists.
  - The workout's `prescription_id` is the persisted row created at start, so history, comparison
    and the rubric see exactly what was started.
- Rollback implication: dropping R7 loses previews, not prescriptions, because no prescription was
  written for an unstarted plan.

## 9. Settings, provenance and invariants

- The phone still never constructs a prescription. It chooses a **session type**, whether a
  **minimum session** is acceptable and an optional **top-set/back-off versus straight-set**
  request; loads, sets, reps, RIR, exercise selection and validation remain server-side. The
  resolver decides whether the requested structure is eligible.
- `settings_json` records exactly what was accepted, and the built plan carries the existing
  warnings; the preview shows them. A prescription must remain explicable after the fact.
- Readiness, deload, drop and conflict rules are unchanged; only the transport is.
- Session-type choice must not bypass the schedule's safety rules: the server still applies
  reactive deloads, and an explicit type is validated against the existing allowed set.

## 10. Swift client

- **Today:** "Request workout" opens a settings sheet (session type picker defaulting to Auto;
  main-lift structure defaulting to Server decides; minimum-session toggle and optional target
  minutes). The server's confirmation form has independent scheduled-deload and volume-drop
  controls. Scheduled deload offers **Accept**, **Defer one prescription**, **Dismiss for this
  block** and **Postpone to this date**, with the difference explained. The client retries an
  ambiguous request with the exact original decision body and idempotency key.
- **Generating card:** status, elapsed counter from the server, "you can leave this screen", the
  active settings, and a client-side "Stop waiting" that stops polling without claiming the request
  was cancelled.
- **Preview:** unchanged Phase 2 screen, fed by the poll result; **Start** still posts the issued
  plan id.
- **Foreground:** refresh Today, reconcile the current plan, resume polling (§6).
- No new local persistence: the request lives on the server, so a reinstall or a new device still
  sees the truth.

## 11. Tests

Server (`tests/test_ios_plan_requests.py`, temporary SQLite, live-server fixture):

- `POST` returns 202 with no plan content; the row is `queued`; a receipt replays the same id.
- Settings: default when omitted; explicit session type reaches `build_prescription`; minimum
  session maps to `MOD-MIN-001`; accessories-only without a type returns the existing 400; unknown
  fields rejected.
- Gates: readiness 409; scheduled decision and volume-drop confirmation are independent; reactive
  deload remains automatic.
- Scheduled-decision lifecycle: accept applies; defer is consumed by the current issuance and is
  reconsidered on the next distinct issuance; dismiss suppresses the same event; a new block is
  independent; duplicate idempotency replay adds no decision.
- Worker publishes `ready` with the exact plan; `plans/current` returns it; status transitions are
  one-way.
- Supersession during a build discards the stale result (guarded update affects no row); superseding
  a `queued` row works.
- CPU slot: a second request while one builds stays `queued` and later builds; no 409 to the client.
- Start requires `ready`; `queued` → 409 `plan_not_ready`; `error` → 410 `plan_failed`.
- A session a stored constraint forbids is refused at build time (`error.code = constraint_veto`,
  no published plan), and Start re-evaluates constraints as of `for_date`: a constraint recorded
  after issue is `409 plan_not_executable` with `details`, leaving the frozen plan unchanged.
- Start writes prescription rows exactly once and links them; a retried start does not duplicate.
- **Legacy start:** a migrated Phase 2 row with `prescription_id` set starts without persisting a
  second prescription, and the workout links to the original `prescription_id`.

Worker and bounded execution (`tests/test_ios_plan_requests.py`, with `build_prescription` spied):

- **A superseded `queued` request never invokes the resolver.** Supersede the row, run one dispatcher
  tick, assert the spy recorded zero calls and the row became `skipped`/`superseded`.
- **An expired `queued` request never invokes the resolver.** Same shape, `error_code='expired'`.
- **Mid-wait supersession never invokes the resolver.** Hold `_CPU_JOB_SLOTS` with a fake job, queue a
  request, then supersede it and release the slot: eligibility check #2 fires, zero resolver calls.
- **A request outstanding at midnight** (`for_date != today`) becomes `error`/`stale_date` with zero
  resolver calls.
- **Bounded execution:** after queueing N requests, at most one dispatcher thread exists
  (`threading.enumerate` filtered by name) and at most one `build_prescription` is in flight
  (the spy asserts no overlap). Requests beyond the first wait in the database, not in threads.
- **Queue order:** two queued requests build oldest-first.
- **Dispatcher restart:** with the dispatcher stopped, a `POST` (and separately a
  `plans/current` read) restarts it and the queued row still builds.
- **Startup sweep:** a row left `building` by a dead process returns to `queued` and is retried;
  one already past `request_expires_at` becomes `skipped`/`expired`.
- **Guarded publish survives the race:** supersede during a slow build, let the build finish, assert
  the row stays without `plan_json` and no `ready` plan exists.

Migration `0056` (`tests/test_migration_0056.py`, building a database at the `0053` shape):

- A live unconsumed unexpired legacy plan becomes `ready` with `plan_expires_at = expires_at` and
  remains startable.
- A consumed legacy plan keeps `consumed_at`, `workout_id` and `prescription_id`, and cannot start
  again.
- A superseded legacy plan keeps `superseded_at` and never becomes live.
- An expired unconsumed legacy plan becomes `ready` but is inert: `plans/current` reports `none`
  and Start returns the expired code.
- `prescription` and `prescription_item` row counts and contents are identical before and after;
  no prescription is duplicated or deleted.
- `ios_operation_receipt` rows and response bodies are byte-identical before and after.
- The partial unique index still permits exactly one live row per device after the rebuild.
- Pre-flight failure: a legacy row whose `prescription_id` has no prescription aborts the migration
  with `MigrationError` and leaves the `0053` table intact.
- Rollback: restoring the pre-migration file reproduces the `0053` table exactly.
- Expiry is deadline-specific: a `queued`/`building` row past `request_expires_at` fails the
  request; a `ready` row past `plan_expires_at` reports `none` and `409 plan_expired` on Start.
  Publishing sets `plan_expires_at = ready_at + issued_plan_ttl_seconds`, so a 90 s build yields a
  full 4 hours of startable time, measured from publish rather than from the request.
- No token, code, path or stack trace in any stored row, response or log; no plan content in logs.

**Acceptance scope.** Simulator and unit coverage close R7 (§14 decision 4). The build timing is
measured against a copy of the live database, never the live file (§14 decision 5), and the polling
table is re-checked against that measurement before the contract is closed.

Client (unit):

- Poll schedule advances 1 → 2 → 5 → 10 s and does not stop at 60 s; a 90 s scripted build ends
  `ready` and renders.
- Settings round-trip; a settings change issues a new key; superseded id is never reused.
- 409 `plan_not_ready` on Start is handled without losing the ready card.
- A plan whose `issues` carry `CONSTRAINT_VETO:` disables Start and names the blocked lifts; an
  absent `executable` flag does not enable it.
- **Foreground reconciliation is authoritative:**
  - a **lost `POST` response** (request created, response never received) resolves to the
    generating card on the next foreground, then to the **Workout ready** card when the poll
    reports ready;
  - a **locally retained ready plan** that the server no longer reports is cleared, not shown;
  - a **cached Today payload** carrying a stale plan does not render a ready card or enable Start;
  - **supersession** (a newer request replaced the plan while the app was closed) shows the newer
    request, never the old one;
  - **expiry** removes the ready card and the Start affordance and returns Today to
    "Request workout";
  - a **journalled `202`** naming a superseded plan is ignored in favour of `plans/current`;
  - an **active workout** takes precedence over a ready card, and the elapsed timer is unchanged
    by foregrounding (the R5 recovery tests still pass).

## 12. Acceptance

1. With the resolver enabled, tapping Request workout returns immediately, shows a generating card,
   and delivers the plan after ~40–90 s without a transport error or a pending journal entry.
2. Choosing a session type and/or a minimum session reaches the built plan and appears in its
   provenance; an invalid combination returns the server's 400 and no request is created.
3. Changing settings supersedes the pending request; the superseded build is not published.
4. Force-quitting during a build and reopening the app resumes the counter; reopening after the
   build finished shows the plan.
5. Starting a ready plan writes exactly one prescription and one workout, linked, and a retried
   start creates neither a second prescription nor a second workout.
6. The web UI's forecast during an iOS build returns its existing "CPU-heavy job already running"
   behaviour, and the iOS client never sees a 409 for slot contention.
7. **Bounded execution:** queueing several requests creates no more than one dispatcher thread and
   never more than one concurrent build; a superseded or expired `queued` request is terminalised
   with zero calls into the resolver.
8. **Legacy data preserved:** every pre-`0056` `ios_issued_plan` row survives with the §3.1
   mapping, prescription and receipt rows are unchanged, and a corrupt legacy row aborts the
   migration instead of being dropped.
9. **Authoritative recovery:** after a lost `202`, a supersession or an expiry, launch and
   foreground show exactly what `plans/current` reports; no cached Today or retained preview
   overrides it; an active workout still takes precedence and its timer is unaffected.
10. A due scheduled deload offers Accept, Defer, Dismiss and Postpone; deferral applies to one
   issued prescription and is reconsidered on the next eligible issuance; dismissal is scoped to the
   same event; postponement re-anchors the schedule. The volume-drop answer is independent, reactive
   deloads remain automatic, and declared breaks still reset the scheduled cadence.
11. Default suite, docs tests and `ruff` pass; existing Phase 2 behaviour for readiness, sets, form,
    completion and abandon is unchanged.

**Implementation status (2026-11-08).** Server criteria 1–3 and 5–10 are covered by
`tests/test_ios_workflow.py` and `tests/test_migration_0056.py`; the default suite, docs tests and
`ruff` pass. The client is implemented with an **iOS 27.0 deployment target**, and built and
unit-tested on the available iOS 27.2 simulator (iPhone 17): 102 tests, 0 failures, and the built app installs and launches to the pairing screen.
Criteria 4 and 9 are exercised by the client unit tests (foreground reconciliation, lost response,
supersession, expiry) rather than by a scripted live-server run.

The live UI smoke test **passed twice on 2026-11-08**, against throwaway servers on a non-default
port and temporary databases: pair → readiness → request workout → settings sheet → generating →
workout-ready card → start → add a VBT set → finish → Progress. The first run had the resolver **off**
(107.8 s); the second had it **on**, against a copy of the real database (90.9 s), so criterion 1
is demonstrated rather than assumed.

Measurements from the resolver-enabled run: `POST` returned `202` in 0.1 s and the plan was
ready 4 s after the request on the development host. The ODROID-C4 remains the server, where the
benchmark is 35–46 s; the polling table is sized for that, and a faster development machine is not
evidence about the deployed host (§14 decision 5).

The run also found a real bug: consuming the plan makes `plans/current` report `none`, and
refreshing on that cleared the prescription state and dismissed the then-current preview sheet mid-start. Fixed
by leaving the state alone while a workout is active. Migration `0056` was additionally applied to
a copy of the live database, preserving all five legacy plan rows with their prescription links,
consumption and supersession state. The physical-device pass is not required (§14 decision 4).

## 13. Rollback

- Set `ios.mutations_enabled: false` to return every mutation to 503 while reads stay available.
- Remove the route changes and the worker; revert `POST /api/ios/v1/prescriptions` to the
  synchronous Phase 2 behaviour if needed.
- Drop `ios_issued_plan` and delete the `0056` `schema_migration` row together
  ([the iOS client plan](https://github.com/georgesdib/StrengthApp/blob/development/docs/IOS-CLIENT-PLAN.md) §13.2). This drops the R7 previews **and** the legacy Phase 2 issued plans
  that `0056` carried forward, so a rollback loses unstarted plans of both generations. Starting a
  legacy plan before the rollback leaves its workout and prescription untouched, because those were
  written by Phase 2, not by R7.
- No prescription, workout, readiness or session row is touched by a rollback: an unstarted post-R7
  preview never wrote one, and a legacy plan's prescription already existed.
- Take the §13.1 backup first: the rebuild copies the whole table, and restoring that file is the
  only way back if the rebuild itself misbehaved.
- Rolling back after `0056` has been applied and the process has queued rows: stop the server first.
  A dispatcher still running against a dropped table would only log errors, but it would also write
  to the table between the drop and the `schema_migration` delete.

## 14. Decisions taken

Settled by the owner on 2026-11-08:

1. **Approval and order:** R7 is approved and is implemented first; R8 follows only after R7 is
   merged. Neither is implemented at the time of this record.
2. **Minimum-session surface:** ship the toggle plus the optional target minutes first;
   `minimum_include_main` and the accessories-only path stay specified but unexposed until there is
   a reason to add them.
3. **Slot fairness:** shared slot is accepted; revisit only if iOS builds start blocking the web
   forecast in practice.
4. **Acceptance scope:** simulator coverage plus the server and client unit tests close R7. A
   physical-iPhone acceptance pass is **not** required for R7 closure, unlike Phase 2 and Phase 3A.
   The device-shaped claim (tap, leave, return) is exercised on the iPhone 18 Pro simulator.
5. **The ODROID-C4 remains the server; timing is measured against it.** The 35–46 s resolver build
   is the deployment figure ([`PERFORMANCE-PROFILE.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/PERFORMANCE-PROFILE.md)), not a
   historical curiosity: the phone talks to the Odroid, so every design choice here is sized for a
   build that can take most of a minute, and the polling table is built for it. A benchmark run may
   copy `data/coach.db` to a temporary path and enable the resolver on **that copy**; the live
   database is never opened writable for a benchmark. A faster development machine is not evidence
   about the deployed host and must not be used to shorten the timeouts.

Closed on 2026-11-17:

1. **Ready-plan lifetime is configuration, not an open decision.** *(Superseded 2026-12-20:
   `issued_plan_ttl_seconds` is retired; the lifetime is the later of `ready_at + 1h` and 22:00
   Europe/London on `for_date`. See the 2026-12-20 amendment.)* `issued_plan_ttl_seconds`
   defaults to **14400 s (4 hours)** in `config/ios.v1.yaml`, is validated to 60–86400 s and is
   editable from the web Settings panel. The earlier "keep 60 minutes and observe" recommendation
   is obsolete; an expired plan is still harmless because the app simply requests another.
2. **Poll cadence is settled by measured builds.** The resolver takes **35.4–46.2 s on the
   ODROID-C4** ([PERFORMANCE-PROFILE.md](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/PERFORMANCE-PROFILE.md)
   §2–§3), so a normal build completes inside the 1 s/2 s tiers; the 5 s/10 s tiers apply only to
   a build queued behind a web job. The 1 s → 2 s → 5 s → 10 s ladder stays. Revisit only if a
   real build is observed past 60 s; §5 already keeps the 60 s threshold as copy, not a timeout.

## 15. Implementation plan and task breakdown

Server first, then client, in this order. Each task lands with its own tests; a task is not done
until the focused tests for it pass. Nothing here touches the prescription methodology, readiness
scoring, resolver behaviour or load selection (constraint: keep the scope unchanged).

| # | Task | Files | Done when |
|---|---|---|---|
| T1 | **Migration `0056`** — rebuild `ios_issued_plan` with the §3 schema and the §3.1 legacy mapping, pre-flight validation, and the `(status, request_expires_at)` index | `store/migrations/0056_ios_plan_request.sql` | `tests/test_migration_0056.py` passes; a real copy of the live database migrates and `PRAGMA quick_check` is ok |
| T2 | **Store helpers** — enqueue, select-oldest-eligible, terminalise (`skipped`/`error`), set building, guarded publish, reset `building`→`queued` on startup | `store/ios_workflow.py` | helper tests cover each conditional write and the guarded publish's zero-row case |
| T3 | **Bounded dispatcher** — the single module-level thread, the wait event, both eligibility checks, slot acquisition, startup sweep | `web/server.py` (or a small `web/ios_plan_worker.py` if the file grows) | worker tests (§11): zero resolver calls for superseded/expired/midnight requests; one dispatcher; one build at a time |
| T4 | **`POST /api/ios/v1/prescriptions`** — closed schema with `settings`, gate reuse, 202 body, 202 receipts, supersede-then-insert, signal the dispatcher | `web/server.py`, `web/ios_config.py` | route tests; idempotent 202 replay; capability flag still returns 503 when disabled |
| T5 | **`GET /api/ios/v1/plans/current`** — authoritative read, `none` for absent/expired, `retry_after_ms`, `elapsed_seconds` | `web/server.py` | read tests incl. expired → `none` and no cross-device leakage |
| T6 | **Start path** — require `ready`; reuse a legacy `prescription_id`; otherwise persist from `plan_json` in the same transaction | `web/server.py` | start tests: one prescription, one workout, no duplicate on retry, legacy row starts without a second prescription |
| T7 | **Capabilities and Today** — keep `prescription`/`workout_write`; add the plan summary to today so a cold launch can render without an extra call | `web/server.py` | today payload test; capability false hides the client write UI |
| T8 | **Client: request flow** — settings sheet, generating card with server elapsed, polling schedule, cancellation of polling on leave | `StrengthApp/Core/*`, `Features/Today`, `Features/Workout` | client unit tests for the poll schedule and settings round-trip |
| T9 | **Client: authoritative recovery** — reconcile on launch and foreground, plans/current over cache/journal, clear superseded/expired, preserve the workout timer | `StrengthApp/Core/AppModel.swift` | the foreground reconciliation tests in §11 |
| T10 | **Close-out** — docs status updates, `ROADMAP` §4.30, acceptance run on the simulator against a temporary DB with the resolver on | docs, `ROADMAP.md` | acceptance 1–10 demonstrated; default suite, docs tests and `ruff` pass |

Sequencing notes:

- T1–T3 must be merged before any client work: the client cannot poll a route that does not exist.
- T4 and T5 are one unit of review; a 202 with no read route is unusable.
- T6 changes an existing accepted route, so the Phase 2 start tests are re-read, not rewritten: the
  only new branch is the legacy `prescription_id`.
- T8/T9 are client-only and can proceed against a temporary server once T4–T7 are merged.
- Take the §13.1 backup immediately before applying T1 to the live database, not before the branch
  is written.

## 16. Documentation consistency review (2026-11-08)

Checked every public document that mentions the iOS prescription path. Found and resolved:

| stale claim | where | resolution |
|---|---|---|
| "hands it to a worker thread" — implied one thread per request | this contract §4.1/§4.4 | replaced by the single bounded dispatcher (§4.4) |
| Startup sweep "marks orphaned rows `error`/`interrupted`" — contradicted the queue-is-the-table design | this contract §4.4, §11 | reset to `queued` and retried instead |
| One `expires_at` serving two meanings | this contract §3 | split into `request_expires_at` and `plan_expires_at` |
| `POST /api/ios/v1/prescriptions` returns the plan synchronously | `docs/API.md` route table and the "Issued plans" bullet | marked as current behaviour with the R7 change called out |
| `ios_issued_plan` column list without status or deadlines | `docs/DATA-MODEL.md` §20 | pending-change note added, pointing at §3 and §3.1 |
| "The prescription is stored at issue" | [the iOS client plan](https://github.com/georgesdib/StrengthApp/blob/development/docs/IOS-CLIENT-PLAN.md) §6 increment table | R7 row added with the new persistence rule |
| "R2 deferred" | plan §4.30 and this contract | R2 marked absorbed by `plans/current` |
| "specified, not implemented" for R7 | plan status header, §11 next task, manifest, roadmap | all say approved 2026-11-08, not started |

Deliberately **not** changed: the Phase 2 contract's accepted prose. It keeps its historical text
with inline "superseded by" markers, because rewriting an accepted contract would destroy the record
of what was agreed.

Remaining known inconsistency, accepted: `docs/DATA-MODEL.md` §20 and `docs/API.md` describe the
Phase 2 shape until T1 and T4 land. Both carry an explicit pending-change note, so no reader can
mistake the description for current behaviour.

## 17. Implementation record (2026-11-08)

Where the shipped code differs from the specification above, and why. Everything else is current
behaviour.

| area | spec | implemented | why |
|---|---|---|---|
| storage | status, settings, two deadlines | adds `build_inputs_json` | The scheduled event decision and independent drop confirmation must be frozen at request time; the build runs seconds later in another thread. The readiness acknowledgement was frozen too until it was retired (migration `0092`). |
| pre-flight | "name the count and a sample id" | a CHECK/FK failure that `db.migrate` surfaces as `MigrationError` | SQLite cannot raise a custom message with a row count from a migration; the invariant is enforced and the rebuild rolls back, which is the property that matters. |
| startup sweep | reset `building` to `queued` | same | Nothing is published before the guarded publish, so a retry is safe. |
| settings validation | accessory coupling returns 400 at request time | accessory sessions surface as a build error (`error_code = resolver_build_failed`) | The coupling lives inside `build_prescription`, which also decides whether the resolver is enabled; pre-validating it here would duplicate a rule. |
| worker tests | `tests/test_ios_plan_requests.py` | `tests/test_ios_workflow.py` | They share the live-server fixture and the same concerns; a second file would duplicate the fixture. |
| acceptance | simulator pass | built, unit-tested (71) and exercised live against a throwaway server | The live UI flow passed; the resolver was off, so its timing is still the ODROID benchmark rather than a measurement on this host. |

**Additive 2026-12-05.** The issued plan may carry `injury_modified` when an **active injury**
caused the resolver to omit a slot with no eligible candidate, or `modified_session` for any other
empty-pool omission. Both notes carry `applied`, the omitted slots with their per-slot `cause`,
`reason` and counted exclusions, and the omitted required patterns; the plan stays startable and the
client must show what was omitted and why. When no main lift is eligible, the request ends with
`409 no_session_available` carrying `reasons` and `suggestions` in the body and in `details`; this
is not retryable. The asynchronous request stores the same `reasons` and `suggestions` and returns
them inside the plan-state `error` object, so `GET /api/ios/v1/plans/current` and `/today` do not
lose the recovery facts after the worker exits. These fields are additive and optional.

Client surface added: `PlanSettings`, `PlanRequestAck`, `PlansStateResponse`, `PlanProgress`;
`IOSAPIClient.planState`; `AppModel` polling with the 1/2/5/10 s schedule, foreground
reconciliation and the `generating` state; a Today settings sheet, generating card and Stop
waiting. The client's own unit tests were updated to the new API and fixtures.

## 18. References

- [`IOS-CLIENT-PLAN.md`](https://github.com/georgesdib/StrengthApp/blob/development/docs/IOS-CLIENT-PLAN.md) — phase boundary, invariants, rollback gates.
- [`IOS-PHASE-2-CONTRACT.md`](https://github.com/georgesdib/strength-app/blob/main/docs/contracts/IOS-PHASE-2-CONTRACT.md) — the surface this amends.
- [`API.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/reference/API.md), [`DATA-MODEL.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/architecture/DATA-MODEL.md) — current route and schema reference.
