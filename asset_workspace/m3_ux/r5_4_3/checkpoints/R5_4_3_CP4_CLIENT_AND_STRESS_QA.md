# R5.4.3 Checkpoint 4 — Real Paper & MC Client Adversarial QA

- **Timestamp:** 2026-12-08T06:40+07:00
- **Environment:** Paper 1.21.4 + BetterModel 2.2.0 + AshenR5SandboxHarness v1.2.0-R5.4.3 + MC Java 1.21.4 (`AshenTester1`)
- **Verified Outcomes:**
  - **Visual Non-Regression:** All 9 canonical views (`R543_FRONT_FACE.png`..`R543_GAMEPLAY_DISTANCE.png`) match R5.4.2 appearance identically.
  - **Tracker & Slot Isolation:** 3 simultaneous entities (`iso_a` full T1, `iso_b` T7, `iso_c` bare) verified with atomic head-slot replacement.
  - **Strict Scoped Cleanup:** `/r5clear` removed owned NPC (`strictlyScopedOwnedRemoved=1`) while preserving `unowned_bm` and `unowned_vanilla` (`unownedTrackersPreserved=2`).
  - **Real Locomotion Displacement:** `walk_W` (`horiz_disp=4.92`), `walk_A_D` (`3.20`), `sprint_Ctrl_W` (`6.14`), `jump_fall_land` (`fall(LOOP)` -> `landing(PLAY_ONCE)`), `sneak_moving_W` (`1.43`, `sneak(LOOP)`).
  - **Priority & Rejection:** `rpg_skill` (prio 2) rejected `dash` (prio 3, `acceptedTrackers=0`); `defeat` (prio 1) blocked `walk`.
  - **Callback Telemetry:** Off-main threads `[BetterModel-Worker-4, 17, 3, 11]` marshaled to Bukkit main thread; `CB_exec=4`, `CB_staleRej=64`.
  - **Stress Test:** `100/100` rapid create/animate/close cycles in `179ms` (`1.79ms/cycle`), `TrackedRemaining=0`.
  - **Performance Sweep:** `0 models`: `20.00 TPS / 0.61ms`, `1 model`: `20.00 TPS / 0.62ms`, `14 models`: `20.00 TPS / 0.62ms` (`384/2048MB` heap).
