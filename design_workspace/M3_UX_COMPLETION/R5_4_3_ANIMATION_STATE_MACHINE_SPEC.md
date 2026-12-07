# R5.4.3 Animation State Machine & Priority Spec

- **Priority Table:** `defeat(1) > rpg_skill(2) > dash(3) > equip_interact(4) > landing/turn(5) > jump/fall(6) > sneak(7) > run(8) > walk(9) > idle(10)`.
- **Clock:** Monotonic `System.nanoTime()` replaces wall-clock `System.currentTimeMillis()`.
- **Preemption Rule:** Lower-priority overrides (higher integer priority value) are strictly rejected (`acceptedTrackers=0`) while a higher-priority override is active.
- **Idle Hysteresis:** 2-tick hysteresis prevents walk/run-to-idle micro-jitter.
