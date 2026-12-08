# Visibility Isolation

The installed API stores hidden viewers by UUID in the render pipeline. The harness supplies only `BukkitAdapter.adapt(owner)` for an owned tracker; it does not apply global entity visibility or the entity-level `hidehead` debug operation. Owner-only scope is supported by code and the single-client runtime `selfHidden=true` observation. A second client was not available, so actual other-viewer rendering remains `PENDING_MULTIPLAYER` (CAM-18).

Model visibility in third person was directly observed after `/r5cam selfhide off`. F5 with selfhide still on showed no model. `CAM_F5_TRANSITION.mp4` and its per-frame state log retain the manual state changes. No NPC observation is represented as multiplayer proof.
