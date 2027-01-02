# Resolver decision ownership and on-device adapter contract

**Status:** Active 2026-12-31: PR 0 (ownership ledger and this contract) merged as
strength-training-app#115 and strength-app#19; PR 1 (compact derivations) is merged as
strength-training-app#118 at input schema v18; PR 2 (raw safety facts) is merged as
strength-training-app#119 at input schema v19; PR 3 (raw training-history facts) is merged as
strength-training-app#121 at input schema v21; PR 4 (raw volume-history facts) is merged as
strength-training-app#124 at schema v22; PR 5 is merged as
strength-training-app#127 at schema v23. On 2026-12-30 the owner directed that the runtime
independent validity guard be retired and that VBT target calibration move into the core; the
server implementation is in
[strength-training-app#136](https://github.com/georgesdib/strength-training-app/pull/136)
(schema v25). On 2026-12-31 the owner selected option B for the offline load catalogue: the exact
precomputed table (`load-catalogue/v2`, schema v26) is core-derived and returned beside the plan
in the same resolver call for iOS issuance; the server implementation is
[strength-training-app#146](https://github.com/georgesdib/strength-training-app/pull/146) and the
client decoder is [StrengthApp#73](https://github.com/georgesdib/StrengthApp/pull/73), both
merged on 2026-12-31 (client `88280c2` first, then server `2d979fa`) and deployed on
2027-01-01. The server-side adapter tracker strength-training-app#126 is closed
(2027-01-01; see Post-stack adapter tracking); on-device work is tracked in StrengthApp#71; no
on-device adapter exists. This plan records the cross-repository boundary for the Rust resolver after issue [#96](https://github.com/georgesdib/strength-training-app/issues/96).
It does not revive the deferred [server-sidecar port](https://github.com/georgesdib/strength-training-app/blob/development/docs/plans/RUST-RESOLVER-PORT.md)
or the deferred [phone-owned training record](PHONE-TRAINING-RECORD.md), and it does not put the
phone-owned training record contract into force.

**Tracking issue:** [strength-training-app#98](https://github.com/georgesdib/strength-training-app/issues/98)
(move adapter decision logic to Rust / on-device adapter design). The field-by-field server
ledger is [RUST-INPUT-OWNERSHIP.md](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/reference/RUST-INPUT-OWNERSHIP.md).

## Owner decisions (2026-12-28; extended 2026-12-31)

1. **Raw history in the input document:** yes. The document may carry bounded raw rows (clean
   sets, symptom/injury logs, suitability ratings, constraint records, block/calendar state)
   plus resolved YAML; the core derives decisions from them. The document stays in memory only;
   snapshots keep the hash and diagnostics, not the rows.
2. **On-device adapter:** none exists yet. This stack delivers the server-side derivation moves
   and a written host-adapter contract only; no Swift adapter or Rust FFI work is in scope.
3. **Deload:** the core owns scheduled/reactive/local trigger and scope. Athlete acceptance,
   deferral and the issuance ledger stay adapter state and are supplied as typed facts.
4. **Typed severity derivation and calibration fits:** move into the core, including the
   flare/back-flare severity derivation and the continuity and VBT calibration fits, not just
   their application.
5. **Runtime validity guard (2026-12-30):** retired from the request path.
   When the Rust flag is on, the core's typed result is the training-decision
   authority; there is no per-request Python re-derivation or independent
   guard, and no CI certification gate is required. The offline
   `rust_validity` checker remains development/test tooling only.
6. **Load catalogue (2026-12-31):** the flag-on iOS load catalogue is the exact precomputed
   table derived by the core and returned in the same resolver call; the phone is lookup-only
   for it. The Python v1 builder remains the flag-off path. See
   [strength-training-app#137](https://github.com/georgesdib/strength-training-app/issues/137).

## Scope and non-goals

In scope: the server Rust core and its Python adapter; the server-side ownership ledger; this
cross-repository decision record and the future host-adapter contract.

Non-goals: an iOS adapter implementation or Rust FFI; API, snapshot or UI changes; changing the
flag-off Python resolver; reviving the deferred server-sidecar port or phone-owned training
record; moving template/pool/config-projection resolution.

In scope for the current extensions: retiring the runtime independent validity guard, returning
the conversion facts from the core, moving the VBT target ladder into the core, and (2026-12-31)
deriving the exact flag-on iOS load catalogue in the core. The independent checker is retained
offline for tests/tools, not as a request-path gate; no CI certification gate is added.

## Ownership rule

- **Core derivation:** anything that selects, fits or derives a value affecting the
  prescription. The adapter supplies raw dated records plus resolved YAML/config; the core
  derives the value.
- **Adapter fact:** raw host data, taxonomy/catalogue projection, resolved YAML/config value or
  request structure. On-device, the adapter supplies the same raw fact from its own record or
  config bundle. It must not contain a second training decision.
- **Permanent adapter:** host state, persistence, entropy and output conversion. Not policy.
  The independent checker is offline test tooling, not a request-path gate.

Under this rule, the `on-device adapter equivalent` of a listed derivation is the data-access
side only: bounded raw-row extraction, as-of reconstruction, config projection, host state,
persistence and conversion. No listed decision is assigned to a Swift or Python decision
equivalent; duplicating a decision in another language is what this plan
removes.

## Classification summary

| Inventory item | Bucket | Plan |
|---|---|---|
| Deload decision (scheduled/reactive/scope/acceptance) | Core derivation, acceptance split | PR5: core derives trigger and scope; acceptance/deferral/issuance stays adapter state. |
| Injury/flare state derivation | Core derivation | PR2: raw injury and symptom rows; includes back-flare state and policy. |
| e1RM basis / exposure / dwell history | Core derivation | PR3: e1RM basis/decay, dwell counts and last-used; PR1: exposure. |
| Eligibility / veto / suitability facts | Core derivation | PR2: raw ratings, constraints, registry/config and injury state. |
| `top_set_would_apply` | Core derivation | PR1: folded with the existing `top_set_lift_ineligible` policy classification. |
| Volume landmark / band facts | Core derivation | PR4: bounded multi-week history, breaks, injury blocks and YAML landmarks. |
| DUP cycle resolution | Core derivation | PR1: YAML cycle, schemes/allowlists and the block-week anchor. |
| Continuity gap / anchor | Core derivation | PR1: last-used date and basis; calibration fit in PR3. |
| Per-lift adjustment derivation | Core derivation | PR2: injury ceiling; PR3: history components and VBT calibration. |
| Substitution pre-validation | Core derivation + adapter mapping | PR2: delete the duplicated eligibility mirror; core returns the typed reason and the adapter maps it. |
| Snapshot / seed lookup | Permanent adapter | Host storage, entropy and seed reuse; no training decision. |
| Conversion | Permanent adapter | Output-to-host conversion only. There is no per-request independent validity guard; an offline checker remains test tooling. |

The full field audit is broader than the original 12 items. `load_fact` (shape, prior-load
evidence and the PRG-DP-001 progression decision), dwell/last-used, `session.hinge_day`,
`top_set_lift_ineligible`, top-set `top_rir`/taper, `back_flare_policy`, `spinal.spent` and the
history-derived trim inputs were also adapter-derived and are assigned to the same PRs in the
server ledger. `previous_choice` remains a raw plan-state fact. Template/pool/permitted-pattern
resolution and taxonomy/catalogue mappings remain adapter-resolved input structure for now
(the existing finite-pool contract); several are code-defined mappings and are named in the
ledger for a separate YAML-authority audit.

## On-device adapter contract (future host)

This section is normative for an on-device host when one is scheduled. It does not describe an
existing adapter; the Python server adapter is the only adapter today.

### Host adapter duties

1. Read host-owned records and the supplied config bundle. Export bounded raw rows with stable
   identity, units, event date and recorded-at date, plus void/supersede/session tags. Do not
   pre-apply policy thresholds or known-as-of decisions.
2. Supply host state and request facts: session date/type, block/calendar anchors, competition
   date, profile settings, request flags (top-set intent, technique/minimum, forced slot, iOS
   load-catalogue request), the deload acceptance/deferral/issuance ledger state and the seed/pin.
3. Call the shared core (today the server sidecar; future host: FFI/static library). A missing
   core, invalid document, invalid output or typed infeasibility fails the prescription; there
   is no fallback to a second resolver implementation.
4. Persist the core output, snapshot, seed and diagnostics. The snapshot keeps the input hash
   and diagnostics, not the raw input document or raw history rows.
5. Convert output to the host model. There is no per-request independent
   validity guard. Offline tests may use separately restated checks; they
   must not call the core's derivation code.
6. Keep no policy or decision derivation in the adapter. Resolved YAML/config is supplied
   fail-fast; missing configuration fails, never gets a code default; missing/unknown raw data
   stays unknown, never optimistic.

### Raw-fact rules

- Every raw row carries the event date and the recorded-at date; the core applies known-as-of
  filtering. The adapter only bounds the window and maps identities/units.
- History sections are bounded to the windows the derivation needs. A full-history fit (for
  example continuity or VBT calibration) is named and measured, not smuggled in as a current
  snapshot.
- The input document is in memory only. It is never logged or persisted; committed fixtures are
  synthetic and contain no owner health data.
- Schema versions are clean-slate; the core rejects an unknown version rather than guessing or
  shimming.
- A host adapter may change how facts are gathered from its store, but not what counts as a raw
  fact, a decision or a permanent adapter step without amending this plan and the server ledger.

### Conformance

When adapter work is scheduled, each moved derivation gets shared synthetic fixtures and
expected core vectors. The host adapter must reproduce the raw facts from its own store. Offline
test tooling may independently check the results; no parity test may pass by having the two
implementations call the same decision code.

## Stacked implementation plan

PR 0 is two coordinated documentation changes because the shared contract belongs in this
portfolio and the field-level ledger belongs with the Rust code: the server ledger and this
plan.

| PR | Repository | Scope | Status |
|---|---|---|---|
| PR 0 | strength-training-app + portfolio | Field-by-field ownership ledger and on-device adapter contract; no behaviour change. | Merged (strength-training-app#115, strength-app#19). |
| PR 1 | strength-training-app | Compact derivations already representable: DUP cycle, block-start to block-week anchor, continuity gap/anchor, session hinge-day from the YAML session types, competition-window top-set resolution, `top_set_would_apply`/`top_set_lift_ineligible`, exposure. | Merged (strength-training-app#118, input schema v18). |
| PR 2 | strength-training-app | Raw safety facts: injury/flare/back-flare state, eligibility/veto/suitability/injury facts, per-lift injury ceiling, removal of the substitution pre-validation duplicate. | Merged (strength-training-app#119, input schema v19). |
| PR 3 | strength-training-app | Raw training-history facts: e1RM basis/decay, dwell/last-used, load facts/progression evidence, per-lift components, continuity/VBT calibration. | Merged (strength-training-app#121, input schema v21). |
| PR 4 | strength-training-app | Raw volume-history facts: volume done/target/band, under-MEV, trim history inputs, scaled spinal spent. | Merged (strength-training-app#124, input schema v22). |
| PR 5 | strength-training-app | Deload decision trigger/scope; acceptance/deferral/issuance remains adapter state. | Merged (strength-training-app#127, input schema v23). |

### 2026-12-30 authority and VBT target extension (strength-training-app#136)

- Retire the runtime independent validity guard and return the conversion candidate facts
  from the core.
- Move the full VBT target ladder (lift, family, pooled; bands, fits, provenance, notes)
  into the core; flag-on plan target stamping and the Web VBT status endpoint consume it.
- Output schema v25 adds `adapter.candidates` and `adapter.vbt`. The flag-off Python
  resolver is unchanged.
- No CI certification gate is added; the offline checker and tests remain development
  tooling.

Each code PR carries a clean-slate schema bump, resolved-YAML fail-fast configuration,
core-owned derivation, synthetic tests, documentation updates, bounded raw windows and exporter
performance measurement. Independent checker re-derivation remains optional offline test
tooling, not a runtime gate. Flag-off Python behaviour is
unchanged by the server derivation moves, with one documented exception: the structural injury
profile overrides (flare boundary and back-flare region) apply to the Rust resolver only;
flag-off Python keeps the YAML boundary and its fixed `low_back` back-flare semantics, while
ceiling and excluded-region overrides remain shared (issue #98 PR 2). The under-MEV
injury-blocked group's known-as-of signal moved into the core in PR 4; no adapter-side
injury-signal derivation remains on the flag-on path.

### 2026-12-31 exact load-catalogue extension (strength-training-app#137)

The owner selected option B after `load-catalogue/v1` failed the exactness gate against the
forced-substitution path. The flag-on iOS load catalogue is the exact precomputed table
`load-catalogue/v2`, derived by the core and returned beside the plan in the same resolver call.

- **Core-owned decision:** the table states, for every taxonomy exercise, the solved load and
  effective RIR for the plan's essential and accessory shapes over the current grid (reps 1–20,
  RIR 0–5), availability with its typed refusal reason, set cap/delta, erector dose and VBT
  targets by rep count. Derivation reuses the forced path's own history, safety, eligibility,
  modifier, slot-reduction and load-solve primitives; it is not a second training-policy
  implementation and not a phone-side calculation.
- **Phone is lookup-only:** for v2 the client reads the cell for the exercise, shape, reps and
  RIR, applies the stated set delta and cap, uses the load/dose ceiling already carried by the
  cells, and reads the VBT target at the rep count. It applies no Epley or modifier arithmetic
  to choose a load and does not extrapolate outside the stated grid. An unavailable exercise or
  a null cell keeps its stated reason rather than falling back to a computed load.
- **Adapter duties unchanged:** the host supplies the request facts (only iOS issuance requests
  the catalogue; web, preview and what-if builds do not), stores and transports the returned
  JSON beside the issued plan, and verifies a client-applied prefill against the issued snapshot.
  It does not derive the table. The request is best-effort: failure omits the catalogue with a
  typed error and the plan stands.
- **Legacy path:** flag-off issuance still uses the Python-built `load-catalogue/v1`. There is no
  Python fallback on the flag-on Rust path and no cross-plan catalogue cache.
- **Implementation status 2026-12-31:** server
  [strength-training-app#146](https://github.com/georgesdib/strength-training-app/pull/146)
  (schema v26, merge commit `2d979fa`) and client
  [StrengthApp#73](https://github.com/georgesdib/StrengthApp/pull/73) (merge commit `88280c2`) are
  merged and deployed (2027-01-01). The client decode must be installed before the server flag-on path emits
  v2; older clients decode only v1. The shared offline and watch contracts are amended in this
  repository.

## Post-stack adapter tracking

- Server-side adapter work after PR 5: strength-training-app#126, closed 2027-01-01. Owner
  decisions recorded there: the programme forecast stays on the Python path; the permanent adapter
  duties are accepted, except the explicit accessory-session set cap, which moved to the core
  (strength-training-app#155, deployed 2027-01-01); the flag-off Python resolver is kept for now, with its retirement
  to be decided in strength-training-app#156. Training decisions Python still makes with the flag
  on, including accessory session shaping, are listed in strength-training-app#157, planned in
  strength-training-app#158.
- **#157 progress (2027-01-01):** plan steps 0-3 are merged (strength-training-app#159, #160, #161,
  #162; input schema v29) and deployed (2027-01-01). Flag-on, swaps, additions and the offline load
  catalogue keep the plan's deload (the stored core decision is sent back as
  `deload.frozen_decision`); the core solves swapped set-group loads and owns the top-set resize;
  and web amendments take warm-ups from `resolver-cli --plan-only`. Step 4 is merged
  (strength-training-app#163; input schema v30, not yet deployed): the core picks and fills
  accessory-only sessions from the whole pool. Not moved: session selection, illness recovery,
  volume drop, velocity targets, the post-build constraint check, item building, and time and
  load-stack figures (steps 5-9), then the docs step. The phone catalogue check (v1 format only) still re-solves a group shape in Python.
- **#157 remaining steps (written 2027-01-02):** steps 5-10 and follow-ups are in review as stacked
  pull requests (strength-training-app#164 onwards), not merged or deployed; they take the input
  schema to v34 or later. Once merged, the core also picks the session, shapes illness recovery,
  chooses velocity targets, states the constraint verdict, executability issues, session minutes,
  load stack and intensity, supplies the provenance items are built from, and rechecks constraints
  when a workout starts; the volume drop is not applied. The phone catalogue check reads the core's
  table; only the older v1 catalogue format re-solves loads in Python. For an on-device host
  (StrengthApp#71), those outputs are part of the core contract, not host logic.
- On-device adapter implementation and conformance, including the prerequisite audits moved from
  #126: StrengthApp#71.

## Out of scope and open boundary

- Template, pool, permitted-pattern and required-pattern resolution stays the adapter's finite
  input contract for this stack. An on-device host would need to reproduce that config/template
  resolution; that is a separate decision.
- Taxonomy/catalogue projections remain adapter facts (these are the exercise taxonomy inputs,
  not the 2026-12-31 load-catalogue table, which is core-derived). Code-defined mappings named
  in the server ledger need a separate YAML-authority review, not this stack.
- Post-core host steps (VBT target stamping from the core result, finalisation, persistence and
  notes not carried by the core) are outside the input ledger and need a separate audit before
  an on-device host prescribes. The 2026-12-31 exact load-catalogue table is core-derived and
  returned by the core; only request construction, storage/transport, verification of a
  client-applied prefill and client lookup are host/adapter steps. These host steps are not
  silently counted as solved by this plan.
- The deferred Rust resolver port and the phone-owned training record remain deferred; this plan
  neither amends nor revives them.
