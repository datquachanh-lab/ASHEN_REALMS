# R5.4.3 Execution Plan — BetterModel Technical Hardening & Adversarial Validation

- **Baseline Commit:** `e142b904f7e1c7d27d69fe1e6cb4a89edae10756` (`R5.4.2`)
- **Mode:** Technical Hardening Only — No Artistic Redesign, No Production Integration, No Git Commit/Push

## Phases
1. **Phase 0 — Setup & API Audit:** Verify protected baselines & R5.4.2 artistic SHA-256s, back up sandbox harness, inspect BetterModel 2.2.0 `Tracker`/`PlayerTracker` bytecode.
2. **Phase 1 — Source Audit & Modular Refactor (`sandbox_harness`):**
   - `EquipmentLoadout.java` (`HEAD/CHEST/LEGS/FEET` slot exclusivity + allowlist)
   - `VisibilityComposer.java` (layered `BASE_MODEL` / `EQUIPMENT` / `ENTITY_SCOPED_DEBUG_HIDEHEAD`)
   - `AnimationController.java` (priority 1..10, `System.nanoTime()`, `IdentityHashMap<Object, ManagedTrackerState>`, monotonic `trackerGeneration` & `playbackGeneration`, 2-tick idle hysteresis, teleport/world suppression)
   - `OwnedResourceRegistry.java` (strict UUID/tag/tracker ownership; zero global registry sweeps)
   - `AshenR5SandboxHarness.java` (`v1.2.0-R5.4.3`, main-thread callback marshaling + thread telemetry, `handleCloseEvent` pruning, `/r5npc spawn_unowned|spawn_vanilla|remove_unowned`, `/r5stress <cycles>`, isolated `/r5state`)
3. **Phase 2 — Automated Java 21 Test Suite (9 Categories):** Run offline via JUnit 5.11.4 + reflection runner against compiled harness classes.
4. **Phase 3 — Real Paper 1.21.4 + MC 1.21.4 Adversarial QA:** Real client locomotion displacement (`W`, `A/D`, `Ctrl+W`, `Shift+W` moving sneak, `Space` jump/fall/land), interruptions, equipment exclusivity, `/r5stress 100`, unowned NPC isolation, 9+ screenshots, 8 `.mp4` videos, performance sampling (`0/1/14`).
5. **Phase 4 — Documentation, Manifests, Visual Non-Regression Sheet & Review Package:** Produce all 17 reports, `R5_4_3_FINAL_AUDIT_REPORT.json`, 9 manifests, `R5_4_3_VISUAL_NON_REGRESSION.png`, and `ASHEN_REALMS_M3_UX_S0_R5_4_3_TECHNICAL_REVIEW.zip`.
6. **Phase 5 — Clean Shutdown & Final Baseline Verification:** Close client & Paper sandbox, verify ports closed, re-verify all SHA-256 hashes & `git HEAD`.
