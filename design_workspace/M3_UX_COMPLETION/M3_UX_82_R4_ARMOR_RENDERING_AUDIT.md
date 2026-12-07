# M3_UX_82_R4_ARMOR_RENDERING_AUDIT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#178`, `board:#181`, `asset_workspace/m3_ux/r4/manifests/R4_RENDERING_ARCHITECTURE_DECISION.json`  
**Scripts:** `asset_workspace/m3_ux/r4/scripts/build_r4_armor_pilot.py`

---

## 1. 3D Armor Item Pilot (8 Pieces: Human Vanguard T1 & T7)

- **Re-authored Pieces:** `helmet`, `chestplate`, `leggings`, `boots` for `human_vanguard_t1` and `human_vanguard_t7` (`r4/blender/armor/*_r4.blend`), textured with `128x128` `sRGB` `Closest` atlases (`r4/textures/armor/human_vanguard_{t1,t7}_128.png`).
- **Artistic Upgrades:** Sculpted gorgets, 3-layer pauldrons, articulated chest crests, visored T1 steel/bronze helm vs. 5-point crowned + dorsal-plumed royal T7 helm (bright silver-steel, royal gold, cyan arcane trim). Zero waffle grids, zero `(x+y)%2` checkerboards, zero barcode stripes.
- **Export & Transforms:** Calibrated `gui`/`firstperson`/`ground` MC 1.21.4 display transforms (`oob=[]` within `[-16, 32]`), 9-view renders + `1280x720` `fp_preview.png`, and `armor_r2_r3_r4_comparison.png` (`1404x2224`).

## 2. 64x32 Native Worn Equipment Textures (16/16 Sets Reformed)

- Repainted UV-accurate `64x32` `humanoid/` and `humanoid_leggings/` textures for `human_vanguard_t1` & `human_vanguard_t7` with `alpha=0` face cutouts `(8,8)-(16,16)`, shaded layered plate/scale sleeves, contoured breastplate + crest, and Hat-layer visor/crown+plume.
- Carried forward and **removed all `(x+y)%2` checkerboards on the other 14 equipment sets** in `prototype_pack_r4/assets/ashen/textures/entity/equipment/` (`16/16` `humanoid/` and `16/16` `humanoid_leggings/` verified `0` checkerboard violations and `16/16` `alpha=0` face cutouts).
- Rendered 1:1 Vanilla Biped worn previews (`r4/renders/worn_armor/human_vanguard_t{1,7}_vanilla_worn_preview.png`).

## 3. Separated Armor QA Breakdown (`board:#181`)

| QA Dimension | Verdict | Score | Notes |
| :--- | :--- | :--- | :--- |
| `ARMOR_ITEM_ARTISTIC_QA` | `PASS` | `93/100` | Zero waffle/checkerboard/barcode; strong T1 vs T7 contrast |
| `ARMOR_ITEM_EXPORT_QA` | `PASS` | `94/100` | `prototype_pack_r4/` `oob=[]`, valid `equippable` asset_id |
| `NATIVE_EQUIPMENT_TEXTURE_QA` | `PASS` | `93/100` | `16/16` `64x32` `alpha=0` face cutout, 0 checkerboards |
| `CUSTOM_WORN_GEOMETRY_QA` | `CLIENT_LIMITATION` | `N/A` | Vanilla 1.21.4 `equipment/` renders `64x32` biped layers only |
