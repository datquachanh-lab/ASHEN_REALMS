# R5.4.1 Automatic Player Locomotion Validation (`R541-TECH-003`)

- **Honest Root-Cause Finding:** BetterModel 2.2.0 `bm disguise` attaches a `PlayerTracker` to `ServerPlayer`, which does not automatically play `walk`/`run`/`jump`/`sneak` limb clips on client-authoritative player movement.
- **Sandbox Mitigation:** Added a 2-tick `tickPlayerLocomotion()` driver in `AshenR5SandboxHarness` (sandbox-only) that detects `(x,z)` delta, `isSprinting()`, `isSneaking()`, and `!isOnGround()`, transitioning `tr.animate(walk|run|jump|sneak|idle)`.
- **Measured Evidence (`r541_qa_run.json` & `R541_PLAYER_LOCOMOTION.mp4`):**
  - `idle_before`: `animState=idle`, ROI MAD `0.453`
  - `sprint_Ctrl_W`: moved `z=6.00 -> 12.96`, `sprint=true`, `animState=run`, ROI MAD `13.467` (visible arm/leg swing verified in `loco_v2_04.png`)
  - `jump_Space`: `y=-60.00 -> -58.75`, `onGround=false`, `animState=jump`, ROI MAD `14.124`
  - `sneak_Shift`: `sneak=true`, `animState=sneak`, ROI MAD `17.314`
  - `idle_restored`: `sneak=false`, `animState=idle`
