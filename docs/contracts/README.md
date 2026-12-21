# Server/client contracts — canonical index

These contracts define cross-repository behavior and are authoritative in this portfolio repository. Server implementation, migrations, executable tests and API reference remain in `georgesdib/strength-training-app`; client implementation and Apple-specific acceptance remain in `georgesdib/StrengthApp`.

| Canonical contract | Scope | Current status | Implementation owner |
|---|---|---|---|
| [iOS Phase 1](IOS-PHASE-1-CONTRACT.md) | Pairing, authenticated read-only facade, acceptance | Completed (as recorded in linked plan) | Backend + iOS |
| [iOS Phase 2](IOS-PHASE-2-CONTRACT.md) | Online strength workflow, readiness, workout lifecycle | Completed; later amendments are cross-linked, including the 2026-12-20 manual-recovery error codes (strength-app#6) and exercise setup-note read/write routes (2026-12-20) | Backend + iOS |
| [iOS Phase 3A](IOS-PHASE-3A-CONTRACT.md) | HealthKit readiness import | Completed/owner-accepted per linked plan | Backend + iOS |
| [iOS Phase 4](IOS-PHASE-4-CONTRACT.md) | Offline capture and ordered replay | Completed/owner-accepted per linked plan; 2026-12-20 pointers to manual-workout recovery (strength-app#6) and exercise setup-note journaling | Backend + iOS |
| [iOS R7](IOS-R7-CONTRACT.md) | Asynchronous prescription request | Completed per source plan; 2026-11-19 amendment adds the tri-state intent, frozen plan and execution view; 2026-11-28 amendment records the constraint refusals (`constraint_veto`, `409 plan_not_executable`); 2026-12-20 amendment adds daily 02:00 Europe/London pre-generation, the London plan expiry (later of `ready_at + 1h` and 22:00 on `for_date`, fixed TTL retired) and fingerprint invalidation; 2026-12-20 amendment adds explicit manual-workout recovery of a definitively refused captured start (strength-app#6); 2026-12-21 amendment makes pre-generation skip active declared breaks | Backend + iOS |
| [iOS R8](IOS-R8-CONTRACT.md) | Active-workout plan editing | Completed per source plan; plan-edit surface superseded in part 2026-11-19 | Backend + iOS |
| [watchOS Phase 6](IOS-WATCH-CONTRACT.md) | Watch companion contract | Phase 6.7 owner-confirmed 2026-11-14 (W1–W12 and R); 2026-11-19 amendment for frozen plans and execution substitutions; §14.3 manual-workout recovery 2026-12-20 (strength-app#6) | Backend + iOS/watchOS |
| [Training Intelligence](TRAINING-INTELLIGENCE-CONTRACT.md) | Envelope, evidence rules, MCP tools/resources, error semantics, limits, iOS native adapter | Implemented 2026-11-15 (MCP, REST and iOS adapters) | Backend + iOS |
| [Phone training record and export](PHONE-TRAINING-RECORD-CONTRACT.md) | Phone-owned training record, one-way export, one-time seed, config bundle | Deferred 2026-12-18 (on-device engine deferred; not in force; no implementation started) | Backend + iOS |

The Training Intelligence plan is in [`../plans/TRAINING-INTELLIGENCE.md`](../plans/TRAINING-INTELLIGENCE.md). The iOS client plan is in [`../plans/IOS-CLIENT-PLAN.md`](../plans/IOS-CLIENT-PLAN.md). The phone-owned training record plan is in [`../plans/PHONE-TRAINING-RECORD.md`](../plans/PHONE-TRAINING-RECORD.md). The backend HTTP API reference, Python architecture, schemas, migrations and implementation details remain backend-owned; this contract index does not replace those documents.
