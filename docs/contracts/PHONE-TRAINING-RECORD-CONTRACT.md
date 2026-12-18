> **Canonical shared contract.** This contract defines the cross-repository ownership, one-way
> export, one-time seed and config-bundle rules for the phone-owned training record. Backend
> implementation, migrations and tests remain in `georgesdib/strength-training-app`; client
> implementation and Apple acceptance remain in `georgesdib/StrengthApp`.

# Phone training record and export — contract

**Status:** **Deferred 2026-12-18; not in force.** The owner deferred the on-device engine.
Owner decisions are recorded, no implementation has started, and current behaviour remains
server-canonical under the existing offline-execution contracts. This contract is retained for
the future if the engine direction resumes. The governing plan is
[PHONE-TRAINING-RECORD.md](../plans/PHONE-TRAINING-RECORD.md).

## 1. Roles and directions

| Role | Party | Responsibility |
|---|---|---|
| Record owner and writer | iPhone | Sole writer of the training record; mints identities; exports snapshots. |
| Analytics consumer | Server | Imports phone exports, recomputes derived values, serves analytics and display. |
| Config author | Server | Authors and publishes versioned config/rules/catalogue bundles. |
| Prescription host | Server and, separately, the phone | The server keeps its own prescribing capability; the phone engine is a separate decision. |

| Transfer | Direction | Frequency | Content |
|---|---|---|---|
| Export snapshot | phone → server | owner-triggered | training record, prescriptions, provenance |
| History seed | server → phone | once before cutover | existing training record and initial config bundle |
| Config bundle | server → phone | versioned, read-only, with bundled fallback | rules, config, catalogue |
| Training records or prescriptions | server → phone | never after the seed | — |
| Sync or merge | none | — | — |

**Training record:** the raw facts the athlete produced plus issued prescriptions. It includes
sessions/workouts, sets, recorded events (including edits, substitutions, removals and voids),
form ratings, session feedback, cardio logs, measurements, symptoms and illness, VBT
calibrations, profile/settings, constraints, exercise suitability/overrides, declared breaks and
prescriptions/plans with their provenance.
**Derived data:** anything computed for analysis from the record (for example e1RM features,
volume/exposure, analytics builds and derived tables). It is never exported from the phone.
**Config bundle:** the rule documents, resolved configuration/settings, taxonomy and exercise
catalogue. It is provisioned separately and is not part of the training record.

## 2. Normative rules

1. The phone is the sole writer of the training record. After cutover the server's analysis store
   is a derived projection, written only by its importer.
2. No sync, merge or conflict resolution exists. A transfer must never create a second writable
   copy of the record.
3. The server must not send training records or prescriptions to the phone except the one-time
   seed. After the seed, that path does not exist.
4. The one-time seed is the only server-to-phone transfer of training records. It may be retried
   until complete; after cutover it is never repeated.
5. Existing server-created records may be included only in the one-time seed. After the seed no
   server-created training record or prescription may reach the phone or appear in a phone-bound
   payload; server-local records stay server-only.
6. The server owns config/rules/catalogue; the phone receives it only as versioned, read-only
   bundles and never writes it back. A bundled copy is allowed as the offline fallback.
7. The phone must operate with no server using its local record and bundled config. A fetch is
   an optional refresh.

## 3. Export snapshot

- The export is a versioned, plain-data snapshot. Major format version, schema version, writer
  identity, snapshot identifier, generated time, record date range, producing engine version and
  config/rules version are recorded. Unknown versions are rejected, not guessed.
- It is self-contained: it carries every fact required to recompute derived values and analytics
  and the provenance required to interpret prescriptions. It carries no derived values.
- Every entity has a stable identifier minted at creation that survives the seed and every
  export. Identifiers are never reused.
- Changes, removals and voids are represented; nothing is silently dropped.
- It contains no pairing tokens, credentials, API keys or machine-specific paths.
- Full-snapshot versus incremental export, the stable-identity scheme and the exact field schema
  are settled in P0; the semantics in this contract apply either way.

## 4. Server import

- Validate the entire snapshot before any state changes; reject unknown versions and invalid
  snapshots with a typed error and no partial state.
- Recompute all derived/analytics values from the record; never accept derived values from the
  phone.
- Import into staging and swap atomically; a failed import leaves the previous analysis view
  intact.
- The import is idempotent: the same snapshot or stable identity applied twice creates no
  duplicates.
- Preserve the engine and config/rules versions for provenance and interpretation.
- Keep imported records distinct from server-local records. Never return either to the phone.

## 5. One-time seed and cutover

- The seed is a server snapshot of the existing training record plus the initial config bundle,
  using the same record semantics as an export in the reverse direction. It is the only
  server-to-phone training-record transfer.
- It is the initial phone record, not a sync baseline. It must be complete enough for future
  prescriptions and server analytics; it may be retried until the phone accepts it.
- Cutover is explicit: the phone becomes the writer and the existing device ledger/replay path is
  migrated or retired so there is never a second writer. The cutover work package amends the
  affected sections of UNIFIED-OFFLINE-EXECUTION, OFFLINE-EXECUTION-RELIABILITY and the
  iOS/watchOS contract.
- Cutover requires a phone-side prescription engine. Without one, the phone cannot obtain fresh
  prescriptions under rule 3; the engine choice is the backend Rust resolver port plan §12.
- Server-local records stay server-only across cutover.

## 6. Config bundle

- Published by the server as an immutable, versioned, read-only bundle. A change is a new
  version.
- Carries the rule documents, configuration/settings, taxonomy and catalogue needed to interpret
  the record and, when the phone has an engine, to produce prescriptions.
- Pre-resolved configuration versus raw YAML merged on the phone is settled in P0. The phone
  records the bundle version used with each prescription and export.
- The server retains the versions referenced by records it analyzes.
- The bundle contains no training data, tokens or secrets and is not accepted back from the
  phone.

## 7. Security and privacy

- The record, export and seed contain personal health data, and the config bundle may contain
  personal settings and policy. Treat the export file, phone store and bundles as private:
  protect them at rest and in transfer.
- A transfer stays on the trusted home network or another owner-controlled path; the server is
  never exposed publicly. Transport details are settled in P0.
- The import must not log the full record or health values. Tests and fixtures use synthetic
  data only; real exports are never committed.
- A snapshot must not carry credentials or pairing secrets.

## 8. Versioning and compatibility

- The snapshot format, this contract and the config bundle are versioned independently. A
  consumer that does not recognize a version rejects it.
- Additive changes stay within a major version; breaking changes require a new major version and
  an explicit migration. The phone must not send an export the server cannot read.
- Recorded engine and config versions are provenance; a later host does not rewrite them.

## 9. Acceptance

The contract is accepted when:

- the P0 schema round-trips and validates;
- a phone export imports into a fresh server analysis view and the recomputed analytics match a
  server build from the same facts;
- re-importing the same snapshot is idempotent, and an invalid or unknown-version snapshot leaves
  the previous view unchanged;
- a test proves the server exposes no phone-bound training-record or prescription path after the
  seed;
- the config fetch works with the bundled fallback and the version is recorded;
- the existing ledger/replay path is migrated or retired with no second writer.

The plan's §6 work packages and §8 acceptance hold the delivery order. The plan's §7 open
questions are settled in P0 unless a work package owns them.
