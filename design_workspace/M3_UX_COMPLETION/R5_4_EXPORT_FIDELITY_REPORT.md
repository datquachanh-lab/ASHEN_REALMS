# ASHEN REALMS — R5.4 Blender → Blockbench → BetterModel Export Fidelity Report (Phase 8 & Phase 9)

- **Editable Sources:**
  - `asset_workspace/m3_ux/r5_4/blender/human_male_r54.blend`
  - `asset_workspace/m3_ux/r5_4/bbmodel/human_male_r54.bbmodel`
  - `asset_workspace/m3_ux/r5_4/bbmodel/human_male_r54_turn_hotfix.bbmodel` (§20 Y-yaw turn fix)
  - `asset_workspace/m3_ux/r5_4/bbmodel/human_male_r54_dynamic_armor.bbmodel` (§15 T1/T7 helmet compatibility)
- **Coordinate & Rotation Fidelity:**
  - Exact mapping `bb_x = -bl_x`, `bb_y = bl_z`, `bb_z = bl_y`, `bb_rot = [rx, rz, -ry]`.
  - All `47` head+hair cuboids and `5` child hair bones (`hair_crown`, `hair_fringe`, `hair_side_r`, `hair_side_l`, `hair_back`) under `head` pivot `[0, 24, 0]` loaded in BetterModel 2.2.0 (`bm reload`) and rendered in MC 1.21.4 (`0` warnings/errors in `.minecraft/logs/latest.log`).
  - Side-by-side comparison in `R5_4_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png` confirms tilted fringe, crown ridges, side locks, and rear hair match between Blender 5.3 and live MC 1.21.4.
- **Phase 9 Helmet Compatibility Note:**
  - `human_male_r54_dynamic_armor.bbmodel` (`96` elements) equips `helmet_t1` (`R54_HELMET_T1.png`) and `helmet_t7` (`R54_HELMET_T7.png`) cleanly without obscuring the face. Because R5.4's hair is wider/deeper than R5.3, outer `hair_side_*` and `hair_back` tufts slightly protrude past the helmet sides/back (`AshenR5SandboxHarness` currently toggles `hair_crown` only). Recorded honestly for future `TogglePart` rule refinement.
