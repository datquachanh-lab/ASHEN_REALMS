# M3_UX_26 — PROTOTYPE OWNER ACCEPTANCE PACKAGE

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** M3-UX-01 — Phase UX-S0 Stop Gate  
**Date:** 2026-12-06  

---

## 1. Stop Gate Declaration

**Current Gate:**  
`M3 UX-S0 — PARTIAL ASSET DISCOVERY COMPLETE — EXACT ASSET BLOCKERS REPORTED`  
*(and `M3 UX-S0 — BLENDER RECONSTRUCTION AUTHORIZATION REQUIRED`)*

---

## 2. Summary of Verified Work (`UX-S0`)

1. **Blender `5.3.0` Integration:** Verified live via `blender` MCP (`BLENDER_EEVEE`, UV, Principled BSDF, Armature, glTF 2.0, OBJ, test render `asset_workspace/m3_ux/qa/blender_connection_test.png`).
2. **Drive Asset Import (`UX-S0A`):** Imported **76/76** unique files across `VREF-UI-MAIN` (`29`, mirrored in `VREF-UI-MODELS`), `VREF-ARM-3D` (`11`), and `VREF-WPN-3D` (`36`) into `asset_workspace/m3_ux/originals/` and `staging/` with full SHA-256 & dimension manifest (`imported_assets_manifest.json`).
3. **Isolated Resource Pack Prototype (`UX-S0B`):** Built & validated `asset_workspace/m3_ux/prototype_pack/` (`pack_format: 46` for `1.21.4`, `28` `items/weapon/*.json`, `28` `models/item/weapon/*.json`, `28` `<race>_<class>.png` textures).

---

## 3. Exact Open Decisions Required From Project Owner

| Decision ID | Question / Blocker | Recommended Option |
| :--- | :--- | :--- |
| **`OPEN-UX-S0-01`** | **3D Source Files Missing (`0` `.bbmodel`/`.blend`/`.glb`/`.obj` in Drive):** Authorize Blender `5.3.0` `CASE B` 3D Voxel Reconstruction of the `28` weapons (from `WCB-01..07` Multi-View specs) and armor/character models, OR provide original `.bbmodel`/`.blend` files? | **Option A (Recommended):** Authorize Blender `5.3.0` 3D Voxel Reconstruction starting with `28` Weapons (`WCB-01..07`) + pad/bake `256x256` GUI icons; **OR Option B:** Upload `.bbmodel`/`.blend` sources to Drive. |
| **`OPEN-UX-S0-02`** | **`VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` Missing from Drive:** Export/upload those two UI concept images to `VREF-UI-MAIN`, or authorize deriving them strictly from `VREF-UI-MAIN` (`#49352D`, Purple Stone, Antique Gold, Parchment) palette? | Upload `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` to Drive if already designed, otherwise authorize `VREF-UI-MAIN` palette derivation. |
| **`OPEN-UX-S0-03`** | **Sprite Aspect Ratio (`28/28` non-square `185..195 x 64..71`):** Approve square `256x256` canvas padding (45° diagonal for 2D fallback) alongside 3D voxel export? | Approve `256x256` square padding for 2D fallback + 3D voxel models for in-hand display. |
