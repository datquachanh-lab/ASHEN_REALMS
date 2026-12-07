# R5.4.3 Modular Architecture Refactor

Refactored monolithic R5.4.2 harness into 5 cohesive Java 21 classes under `asset_workspace/m3_ux/r5_4_3/sandbox_harness/`:
1. `EquipmentLoadout.java` — `HEAD/CHEST/LEGS/FEET` slot exclusivity & allowlist.
2. `VisibilityComposer.java` — Layered visibility (`BASE_MODEL`, `EQUIPMENT`, `ENTITY_SCOPED_DEBUG_HIDEHEAD`) with invariant assertions.
3. `OwnedResourceRegistry.java` — Strict tag/UUID ownership registry; eliminates global `EntityTrackerRegistry.registries()` sweeps.
4. `AnimationController.java` — Priority arbitration (`1..10`), `System.nanoTime()`, `IdentityHashMap<Object, ManagedTrackerState>`, monotonic generation tokens, and 2-tick idle hysteresis.
5. `AshenR5SandboxHarness.java` (`1.2.0-R5.4.3`) — Bukkit command wiring, `handleCloseEvent` cleanup, main-thread callback marshaling, `/r5stress`, and adversarial `/r5npc` subcommands.
