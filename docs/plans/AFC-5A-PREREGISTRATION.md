# AFC-5a pre-registration — historical evaluation of adaptation candidates

**Status:** **Draft for owner approval at trigger; prepared 2026-12-18, revised 2026-12-21.**
Not approved, not locked, not run. The owner deferred approval until the rolling count-only gate
in §3–§4 is first met; the earlier fixed-window approval was withdrawn the same day before any
analysis ran. No e1RM trend, stagnation classification or adaptation-candidate result has been
inspected.

**Authority:** [AFC plan](AFC.md) §7 and `DEC-AFC-09` (scoped 2026-11-13); the Phase 5A gate
closed on 2026-12-18 without Phase 5B (`DEC-MON-05`).

**Owner:** the athlete.

**Approval rule.** The owner approves this document in writing when the rolling count-only gate
is first met, recording the trigger date and frozen 12-week window. Before that this document
is a draft and no analysis may run. After approval the window, cohort, definitions and decision
rule are frozen. Any further change is a new pre-registration. The analysis is run once. This
document cannot authorise AFC-5b or AFC-5c.

---

## 1. Purpose and limits

AFC-5 is the separate, evidence-gated prescription-adaptation initiative. AFC-5a is its
historical, analysis-only stage: a report on whether the two in-scope adaptation levers can be
studied in stored training history. It produces no proposal and changes no prescription.

The record contains one observed training path. There is no randomised or otherwise
identified counterfactual, so this analysis cannot estimate whether a load or set-count
adaptation would cause a better e1RM trend. It is a **historical candidate-opportunity report**,
not an effect estimate. A pass authorises drafting the AFC-5b shadow-rule specification only.
AFC-5b/5c still require their own decision and the separate safety gate.

## 2. Scope

**Levers in scope:** external load within the current prescription's intent, and set count
within the existing volume policy.

**Out of scope permanently:** exercise selection or rotation, deload timing, session type, RIR
target changes, and anything a Phase 5A instrument reads. No new data capture or schema. The only
runtime change is the read-only gate monitor described in §12; it adds no training data, writes or
analysis output.

## 3. Data and cohort

- Source: the local server SQLite store, read-only. No writes, no export, no row-level data in
  the public repository.
- **Analysis window:** the first rolling 12-week window ending on a date when the count-only H0
  yield gate in §4 is met. A read-only server monitor checks the rolling 12-week period ending
  today; at the first trigger the window's start and end are frozen and recorded (§12). The
  window is not changed after the trigger, and no later window is searched. If the gate is never
  met, no window is frozen and no analysis runs.
- **Comparable session:** a completed app-tracked workout with a prescription snapshot and
  available adherence, not abandoned, technique or voided, following the AFC-3 comparability
  rules. Imported sessions are excluded for this protocol because they do not carry a
  prescription snapshot; they cannot support a within-prescription adaptation analysis.
- A comparable session counts for the window gate if it has at least one clean working set for
  a main lift. A target lift requires at least **8 comparable sessions containing that lift**.

## 4. Outcome and definitions

**H0 — yield gate (reported first).** In the frozen window, at least **20 comparable sessions**
for the study and at least **8 comparable sessions** containing a target main lift. Below either
minimum the verdict is `inconclusive`; the e1RM outcome is not analysed and no threshold is
loosened.

**Outcome (single): e1RM trend at stable effort.**

- e1RM source: per-session best **raw formula** e1RM (Epley with RIR, `epley_rir_v1`) from clean
  working sets for the exact lift, with no calibration factor, no decay and no measured override.
  The raw performance series is deliberately separate from the prescription load base.
- **Stable effort:** the median logged working-set RIR for the lift in the window lies inside
  the lift's target RIR band widened by the engine's ±1 RIR tolerance (default target 2–3,
  therefore 1–4), with usable RIR on at least 8 comparable sessions. Fewer RIR-bearing sessions
  or a median outside that band means `unknown`, never stagnant.
- **Trend:** ordinary least-squares slope of the per-session best e1RM (kg) against weeks from
  the start of the window; report the 95% confidence interval. **No positive trend** means the
  point slope is ≤ 0.
- **Stagnation:** a target main lift with at least 8 comparable sessions, stable effort, and no
  positive e1RM trend. Otherwise `unknown`.

The 12-week window, the 20-session study minimum and the 8-session stagnation minimum are
inherited from `DEC-AFC-09`. They are not retuned after seeing the result.

## 5. Analysis

1. Report the H0 yield counts and exclusions. If H0 is not met, stop at `inconclusive`.
2. For each main lift meeting the lift-level sample minimum, compute the stable-effort check and
   the raw e1RM slope.
3. Label each lift `stagnant at stable effort` or `unknown` using §4. Report per-lift results
   and the candidate list. No prescription proposal is generated.
4. Report limitations and the absence of a counterfactual. No causal or efficacy claim is made.

**Historical candidate-opportunity question:** does the frozen window contain at least one main
lift that is stagnant at stable effort under the fixed definition?

## 6. Decision rule (proposed interpretation)

| Verdict | Condition | Consequence |
|---|---|---|
| `pass` | H0 yield met **and** at least one main lift is stagnant at stable effort | Authorises drafting the AFC-5b shadow-rule specification only; no implementation, code or proposal |
| `fail` | H0 yield met **and** no main lift is stagnant at stable effort | Stop; do not proceed to a 5b design on this evidence |
| `inconclusive` | H0 yield not met | Stop; report what would be needed; no retuning, no alternative window in this registration |

This decision rule tests candidate opportunity, not benefit. There is no pre-registered effect
threshold because this record cannot identify an adaptation effect. The owner must confirm this
interpretation before approval; a numerical effect comparison would require a different design.

If the owner requires a different decision rule, it must be written here before the one run.

## 7. Analysis rules

1. **One look.** Run once under the approved definitions. No re-run with a different exclusion,
   threshold or window to obtain a pass.
2. **No data dredging.** After the trigger window is frozen, no subgroup or alternative-window
   search; lift results are descriptive. The pre-registered rolling trigger is the only
   window-selection mechanism.
3. **Deviations are recorded** in the report with date and reason, and cannot change the verdict.
4. **Uncertainty is reported** with every slope; small cells are reported descriptively and not
   interpreted.
5. **Privacy.** Row-level output and the generated report stay under `private/`; the public
   record carries method, thresholds, aggregate verdict and caveats only. No exact single-athlete
   counts are committed.
6. **No analysis runtime change.** The analysis writes no database table, API route, CLI, web
   panel or client field. The gate monitor is a read-only, non-persistent status: the server
   computes the rolling count-only check and renders it in the Today page web UI follow-up
   section; it exposes no outcome metrics and is not the analysis run.

## 8. Deliverables (if approved)

| Item | Location | Committed? |
|---|---|---|
| This pre-registration | `docs/plans/AFC-5A-PREREGISTRATION.md` | yes, draft pending trigger approval |
| Read-only analysis tool or one-off script | to be agreed; no app surface | not part of this draft |
| Report and machine-readable result | `private/docs/` | **no** |
| Public method/result record | this document plus the AFC plan | aggregate only |

## 9. Decisions required before approval

1. Confirm that AFC-5a is a **candidate-opportunity report**, not an effect estimate. If an
   effect estimate is expected, stop: one observed training path cannot identify it without
   stronger assumptions.
2. Confirm the comparability definition above, including exclusion of imported sessions.
3. Confirm the rolling trigger rule: the first rolling 12-week window meeting the count-only gate
   becomes the fixed analysis window, with no later window searched.
4. Confirm the stable-effort operationalisation (target band ±1 RIR) and the OLS trend rule.
5. Confirm the decision rule and that a pass authorises only a 5b shadow-design draft.

## 10. Approval checklist

- [ ] Owner has confirmed the interpretation in §1 and §6.
- [ ] Owner has confirmed the cohort, rolling-trigger window rule, stable-effort and trend
      definitions.
- [ ] Owner has approved the decision rule in writing.
- [ ] A read-only gate check or monitor is recorded separately and is not treated as
      the one analysis run.

## 11. Pre-run availability check on the earlier fixed window (2026-12-18)

A read-only availability check was performed on 2026-12-18 at the owner's request; it did not
change any definition or threshold above. Using the AFC-3 comparable-session definition in the
previously proposed fixed window (2026-09-25 to 2026-12-18), the primary cohort was below the H0
minimum of 20 comparable sessions, and no main lift reached the 8-session minimum. The H0 yield
gate was therefore not met at that time. No e1RM outcome, RIR median, trend
or stagnation classification was inspected, and no analysis was run. The thresholds were not
loosened. This check is the historical record of that window and is not the rolling trigger
monitor described in §12.

## 12. Rolling monitor, trigger and approval

- **Gate monitor.** The server computes a read-only rolling check of the 12-week period ending
  today and renders it in the Today page web UI follow-up section. It shows only the H0 yield
  status, the gate-eligible session count, the best main-lift count and exclusion counts. It
  does not display or compute e1RM, RIR medians, trends or stagnation, and it does not write
  to the database.
- **Trigger rule.** The first date on which the rolling window meets the §4 H0 yield gate is
  the trigger. At that moment the window's start and end are frozen and recorded in this
  document. No later window is searched. If the gate is never met, no window is frozen and the
  analysis never runs.
- **Approval and run.** The window is frozen first; the owner then approves this pre-registration
  in writing at the trigger, recording the approval wording and date here. The one analysis run
  follows approval. A passing monitor status alone does not start the analysis.
- **Revision decision (2026-12-21).** The owner instructed that this pre-registration be edited
  in place to use the rolling gate; the earlier fixed-window approval was withdrawn the same
  day. Approval is deferred to the trigger.
- **Current status:** draft; not approved, not locked, not run. No e1RM outcome, RIR median,
  trend or stagnation classification has been inspected.
