# Paid Apple Developer Program — unlocks and deferred remote-push invalidation

**Status:** Deferred 2026-12-24. Recorded at the owner's request; not approved, not scheduled,
and no account or entitlement change is implied. The phone app, watch app and widgets are signed
under the free personal team today, with seven-day profile expiry and the weekly renewal
([IOS-CLIENT-PLAN.md](IOS-CLIENT-PLAN.md), Phase 0;
[SIGNING.md](https://github.com/georgesdib/StrengthApp/blob/development/docs/operations/SIGNING.md)).

**Owner:** the athlete. **Related:** [iOS client phase plan](IOS-CLIENT-PLAN.md),
[Training Intelligence plan](TRAINING-INTELLIGENCE.md),
[ADR-INT-019](../decisions/TRAINING-INTELLIGENCE-ADR.md).

## 1. Decision needed

The owner does not hold a paid Apple Developer Program membership. This item records what that
membership would unlock for the project, and the one concrete use case currently wanted, so the
choice can be made later without reopening the analysis. No part of this plan has started.

## 2. What a paid membership unlocks

| Unlock | Relevance here | Current status |
|---|---|---|
| **APNs remote push** | Server-to-phone invalidation and attention signals (section 3). The Push Notifications capability is not available to the free personal team. | Deferred; use case below. |
| **Watch app installation through the iPhone's Watch app** | On a personal team, `installd` refuses a free-profile watch app from the companion path; the documented workaround pushes with `install-watch.sh`, and the Watch app then shows as not installed. A paid team lifts that limit. | Not planned; the workaround exists. |
| **Longer signing validity** | Personal-team profiles expire after seven days and need the weekly renewal routine; a paid team removes that routine. Switching teams changes the Keychain access group, so expect exactly one re-pair ([IOS-CLIENT-PLAN.md](IOS-CLIENT-PLAN.md), Phase 0). | Not planned; operational convenience. |
| **TestFlight and App Store distribution** | Over-the-air distribution to registered testers or the App Store; relevant only if the app ever leaves the owner's devices. | Not planned; the app is owner-only and the server stays private. |
| **iCloud/CloudKit and other paid-only entitlements** | No current plan uses iCloud or CloudKit. Any such use would need its own privacy and contract decision. | Not planned. |

**Not unlocked by a paid membership alone:** Private Cloud Compute. It requires the managed
`com.apple.developer.private-cloud-compute` entitlement and Apple's eligibility approval, which is
why INT-4c was parked and then withdrawn (`ADR-INT-015`); a paid account does not make PCC
available.

## 3. Deferred use case — remote push as an invalidation signal

**Status:** deferred; requires the paid membership, an approved cross-repository change and a
decision on remote reachability. Not started.

**Problem.** The server is authoritative for plans and workouts while the phone caches them for
offline use. If a plan or workout is amended or invalidated while the phone is away from the home
network, the app can keep presenting the stale copy until its next connection. The owner wants the
server to be able to tell the phone that a cached plan or workout is no longer valid and that it
must connect before acting.

**What APNs can do.** The home server can send a push from behind NAT through an outbound HTTP/2
connection to Apple (`api.push.apple.com:443`), so the server does not need a public listener. The
phone receives it on any internet connection. That is enough to mark cached state stale and tell
the athlete to connect before training.

**What it cannot do.** APNs is one-way: the phone cannot send data or an acknowledgement to the
server through it, and it is not a data channel. A push does not create a route to the server. The
current client plan reaches the server only on the trusted home LAN, with no public exposure,
port forwarding, VPN or Tailscale ([IOS-CLIENT-PLAN.md](IOS-CLIENT-PLAN.md), Phase 0 and section
7). Remote reachability is a separate decision; the push can still invalidate cached state and
warn the athlete while the refresh waits for a path to the server.

**Design constraints (if pursued; not an approved design).**

- **A hint, not authority.** The server remains the source of truth; the client fetches the
  authoritative state and never derives a training decision from the push.
- **Revision-based and idempotent.** The payload carries an entity id and a monotonically
  increasing revision; the client refreshes when its cached revision is behind. A missed, delayed
  or duplicated push must not resurrect stale state. The foreground and launch revision check
  stays the safety net; the push only narrows the window between connections.
- **Minimal payload.** Kind, id and revision only — no training, health or clinical detail. The
  payload transits Apple and may render on a lock screen.
- **Coalesce.** Use `apns-collapse-id` so repeated amendments replace one pending notification.
- **Delivery mode.** Silent `content-available` pushes are best-effort: throttled, deferred in
  Low Power Mode and not delivered when the user has force-quit the app. A visible alert ("Plan
  amended — connect before training") is more reliable when the athlete must act before training.
- **Server work.** An APNs auth key, a device-token registry (new personal data) and an outbound
  sender triggered by change events. No scheduler is needed for invalidation, unlike the reminder
  use case rejected in `ADR-INT-019`.
- **Not a revival of the daily reminder push.** `ADR-INT-019` rejected APNs for the daily reminder
  and INT-10's exclusions keep that surface local. This item is only the invalidation signal;
  using push for reminders would need its own decision.

## 4. When to revisit

Revisit when the owner has, or is considering, a paid membership and either wants the stale-state
window closed or one of the other unlocks matters. Otherwise the free personal team remains
sufficient and no work starts.

