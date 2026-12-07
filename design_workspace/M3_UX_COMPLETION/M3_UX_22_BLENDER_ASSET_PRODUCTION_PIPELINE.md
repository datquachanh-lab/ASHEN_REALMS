# M3_UX_22 — BLENDER ASSET PRODUCTION PIPELINE

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** M3-UX-01 — Phase UX-S0  
**Date:** 2026-12-06  
**Blender Verified Version:** `5.3.0` (`BLENDER_EEVEE`, glTF 2.0 & OBJ verified)

---

## 1. Asset Ingestion Decision Tree (`CASE A / B / C`)

| Case | Input Available | Pipeline Action | Current M3-UX-01 Status |
| :--- | :--- | :--- | :--- |
| **CASE A** | `.bbmodel` / `.blend` / `.glb` / `.obj` + textures | Import into `asset_workspace/m3_ux/blender/`, validate scale/pivot/UV/rig, export Minecraft JSON/BBModel/2D sprites | **NOT APPLICABLE** — 0 3D source files found in Drive |
| **CASE B** | 2D `CONCEPT_IMAGE` / `REFERENCE_IMAGE` only (Multi-View `WCB-*`, `ACB-*`, `Race-Gender.webp`) | **Requires explicit Owner `BLENDER_RECONSTRUCTION_AUTHORIZATION`**: Reconstruct low-poly/voxel 3D geometry in Blender `5.3.0` strictly matching `WCB-01..07`, `ACB-*`, and the 14 locked character designs; bake/align 16–32px pixel-art textures; export `.blend` + `.glb` + Minecraft `1.21.4` item JSON + renders | **ACTIVE GATE — AWAITING OWNER AUTHORIZATION** |
| **CASE C** | Missing both 2D reference and 3D source (`VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`) | Stop, mark `BLOCKED`, request source export from Owner | **BLOCKED ON `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE`** |

---

## 2. Blender → Minecraft `1.21.4` Production Pipeline (When Authorized)

1. **Reference Alignment:** Load `WCB-*` / `ACB-*` / `Race-Gender.webp` as orthographic background planes in Blender (`Front`, `Side`, `Top`) matching `Multi View` in `WCB-07` (`09d13b07...png`).
2. **Voxel-Accurate Modeling:** Construct cuboid-aligned voxel meshes (integer pixel grid units `1/16` block, no arbitrary smooth organic subdivisions that break Minecraft voxel style).
3. **UV & Pixel-Art Texturing:**
   - Strictly `NEAREST` texture filtering (no blurry bilinear interpolation).
   - Square power-of-two UV atlases (`32x32` / `64x64` / `128x128` / `256x256`).
4. **Pivot & Display Transforms:**
   - Weapons: grip center at `[8, 0, 8]` / origin aligned to right-hand `thirdperson_righthand` & `firstperson_righthand` display transforms.
   - GUI Icons (`Inventory Icons` in `WCB-07`): `gui` display transform + optional 2D baked `16x16`/`32x32` icon sprite.
5. **QA Renders (`BLENDER_EEVEE`):** Front, Side, 3/4 Perspective, and Turntable preview saved to `asset_workspace/m3_ux/renders/` before any Resource Pack bundling.
