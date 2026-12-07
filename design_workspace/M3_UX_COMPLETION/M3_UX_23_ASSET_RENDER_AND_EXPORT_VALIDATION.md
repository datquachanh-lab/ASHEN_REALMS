# M3_UX_23 — ASSET RENDER AND EXPORT VALIDATION

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** M3-UX-01 — Phase UX-S0  
**Date:** 2026-12-06  

---

## 1. Blender Render Verification

- **Artifact:** `asset_workspace/m3_ux/qa/blender_connection_test.png` (`38,943` bytes)
- **Engine:** `BLENDER_EEVEE` (Blender `5.3.0`)
- **Verified Capabilities:** Mesh creation, UV layer mapping (`UV_LAYERS: 1`), Principled BSDF shading, Armature creation (`ARMATURE_OK: True`), glTF 2.0 & OBJ I/O (`True`).

---

## 2. Minecraft `1.21.4` Resource Pack Prototype Validation (`prototype_pack/`)

Executed automated validation script over `asset_workspace/m3_ux/prototype_pack/` (`asset_workspace/m3_ux/qa/prototype_pack_validation.json`):

| Check | Result | Notes |
| :--- | :--- | :--- |
| `pack.mcmeta` (`pack_format: 46`) | **PASS** | Valid Minecraft `1.21.4` pack descriptor |
| `assets/ashen/items/weapon/*.json` | **28/28 PASS** | Valid `1.21.4` `minecraft:model` item definitions |
| `assets/ashen/models/item/weapon/*.json` | **28/28 PASS** | Valid `minecraft:item/handheld` model definitions |
| `assets/ashen/textures/item/weapon/*.png` | **28/28 PRESENT, 28/28 NON-SQUARE** | Dimensions are `185..195 x 64..71` (`w != h`) |

### Critical Technical Finding (`NON-SQUARE SPRITES`)
All `28` `<race>_<class>.png` sprites in `VREF-WPN-3D` have non-square dimensions (`185..195 x 64..71`). In Minecraft `1.21.4`, `item/handheld` maps UVs `[0, 0, 16, 16]` across a `1:1` square quad; feeding a ~`2.8:1` rectangular texture directly into `item/handheld` squashes the weapon vertically unless:
1. **Option 1 (2D Pad):** Pad each sprite transparently onto a square `256x256` canvas at 45° diagonal orientation (matching `WCB-07` Inventory Icons), OR
2. **Option 2 (3D Voxel Model — Recommended):** Reconstruct 3D voxel cuboid models in Blender (`CASE B`) and export true 3D Minecraft item JSON + `16x16`/`32x32` UV atlas.
