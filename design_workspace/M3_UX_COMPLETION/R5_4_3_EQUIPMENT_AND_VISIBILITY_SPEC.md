# R5.4.3 Equipment Exclusivity & Visibility Spec

- **Slot Exclusivity (`R543-AUDIT-04`):** `EquipmentLoadout` stores one active piece per `Slot` (`HEAD`, `CHEST`, `LEGS`, `FEET`), atomically replacing `helmet_t1` <-> `helmet_t7`.
- **Visibility Composition (`R543-AUDIT-05`):** `VisibilityComposer.compose(loadout, hideHead)` enforces hair suppression when any helmet is active, and head+helmet suppression in debug `hidehead` mode while preserving chest/legs/feet armor.
- **BetterModel 2.2.0 Honesty Note:** `Tracker.update(...)` has no per-viewer `PlatformPlayer` overload in BetterModel 2.2.0; therefore `FIRST_PERSON_CAMERA` remains `PARTIAL_PASS` pending per-viewer bone filtering or dedicated first-person arm split.
