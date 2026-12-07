# R5.4.3 Tracker Lifecycle & Scoped Cleanup Spec

- **Identity Keying (`R543-AUDIT-02`):** `IdentityHashMap<Object, ManagedTrackerState>` keys state by exact `EntityTracker` reference plus monotonic `trackerGeneration`.
- **Close Hooks:** `tr.handleCloseEvent(...)` schedules immediate removal on the main thread; periodic `pruneClosedTrackers` removes closed trackers.
- **Strict Cleanup (`R543-AUDIT-03`):** `/r5clear` iterates ONLY `OwnedResourceRegistry.clearOwnedOnly(...)`, preserving `unowned_bm` and `unowned_vanilla` entities (`unownedTrackersPreserved=2`).
