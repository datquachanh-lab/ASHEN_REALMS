# R5.4.1 Helmet Compatibility Report (`R541-TECH-001`)

- Fixed missing outliner UUIDs in `human_male_r541_dynamic_armor.bbmodel` by cloning `human_male_r53_dynamic_armor.bbmodel` and replacing only non-armor `head` children.
- Updated `AshenR5SandboxHarness.applyArmorState()` so equipping `helmet_t1` or `helmet_t7` hides all 5 hair bones (`hair_crown`, `hair_fringe`, `hair_side_r`, `hair_side_l`, `hair_back`) via `TogglePart.FALSE`, and unequipping/relogging restores 100% of original hair (`TogglePart.TRUE`).
- Verified across all 12 states (`no_helmet`, `equip_t1`, `remove_t1`, `equip_t7`, `t7_to_t1`, `t1_to_t7`, `repeat_*`, `head_tracking`, `relog_restore_via_onJoin`) with zero hair protrusion in `R541_HELMET_T1_{FRONT,SIDE,BACK}.png`, `R541_HELMET_T7_{FRONT,SIDE,BACK}.png`, and `R541_HELMET_TOGGLE_DEMO.mp4`.
