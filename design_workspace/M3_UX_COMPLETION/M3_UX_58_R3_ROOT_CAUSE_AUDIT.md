# M3_UX_58_R3_ROOT_CAUSE_AUDIT.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Forensic root-cause analysis (RC-01..RC-07) explaining why R2 failed live MC 1.21.4 inspection despite 92-95/100 R2 QA scores.

## Forensic Root Causes (RC-01 .. RC-07)
1. **RC-01 (`R3-DEF-001`, `R3-DEF-011`)**: R2 weapon exports spanned up to `34.0u` (`y=[-4.0, 26.25]` on `human_vanguard_t1.json`, `96/131` weapons >16u) while applying `firstperson_righthand` scale `[0.68,0.68,0.68]`. Static QA only checked `[-16, 32]` JSON bounds, not `span * scale`.
2. **RC-02 (`R3-DEF-002`)**: R2 exporter packed 8 procedural swatches into a 64x64 PNG and mapped `[0,0,4,4]`..`[12,0,16,4]` UVs to all faces (`103/131` weapons). Blender studio lighting masked the flat swatches.
3. **RC-03 (`R3-DEF-003..006`)**: Vanilla 1.21.4 `equippable` uses 64x32 2D layers. R2 generated `16/16` `humanoid/*.png` with `0/2048` transparent pixels (`0/64` face cutout at `(8,8)-(16,16)`) and identical pixels (`0/2048` diff) for `t1` and `t7`.
4. **RC-04 (`R3-DEF-007`)**: `prototype_pack/` lacked `models/item/character/` and `items/character/`, causing black-magenta missing model cubes in-client.
5. **RC-05 (`R3-DEF-008`)**: All `31/31` skill icons were 32x32 opaque (`0/1024` alpha=0) 8-color line art inside `minecraft:item/generated`.
6. **RC-06 (`R3-DEF-009`, `R3-DEF-010`)**: `CLIENT_GIVE_COMMANDS.txt` (58 commands) omitted `minecraft:attribute_modifiers` suppression (`0/58`) and used English mock lore.
7. **RC-07 (`R3-DEF-012`)**: R2 QA (`92-95/100`) relied on Cycles renders and static schema checks while `CLIENT_TEST_PENDING` hid all 6 in-client failure modes.
