# M3_UX_41 — Blender 5.3.0 Kit & Technical Standards

> **Owner:** `AGENT-06` (`blender-tech`, `#40`) · **Script:** `asset_workspace/m3_ux/scripts/ashen_blender_kit.py`  
> **QA Status:** `BLENDER_RENDER_VALIDATED` · `INTERNAL_QA_PASSED`

## 1. Verified Kit Capabilities
Verified in headless Blender 5.3.0 (`blender-launcher.exe -b --python`):
- `reset_scene()`: Full scene cleanup leaving 0 leftover objects.
- `build_voxel_cuboid()` & `build_voxel_batch()`: Integer-grid voxel construction with applied transforms, 0 non-manifold edges, 0 zero-area faces, and deterministic z-fighting inset.
- `create_pixel_atlas_material()`: Enforces `Closest` (Nearest-Neighbor) texture filtering and `sRGB` color space on `64x64` RGBA atlases.
- `setup_studio_lighting()`: `#1E2026` slate backdrop with warm key, cool rim, and soft fill lights.
- **8 Standardized Cameras:** `front`, `back`, `left`, `right`, `top`, `three_quarter`, `transparent`, `icon` (verified in `asset_workspace/m3_ux/qa/kit_test_{front,three_quarter,transparent,icon,uv}.png`).
- `export_uv_layout()`, `export_geometry_stats_json()`, and `export_mc_item_json()` (enforces Minecraft Java `1.21.4` rotations `{-45, -22.5, 0, 22.5, 45}`, bounds `[-16, 32]`, UVs `[0, 16]`, and exports `thirdperson_righthand`, `firstperson_righthand`, `gui`, `ground`).

## 2. Exclusive Blender Lock Protocol
All 3D production ran sequentially under an exclusive Blender lock (`blender-tech` -> `weapon-artist` -> `character-artist` -> `armor-artist` -> `RELEASED`), preventing concurrent `.blend` or GPU contention.
