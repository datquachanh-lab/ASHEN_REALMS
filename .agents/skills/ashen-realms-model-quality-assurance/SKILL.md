---
name: ashen-realms-model-quality-assurance
description: Mandatory QA gate for all ASHEN REALMS Blender models. Verifies block-first geometry, Front/Side/Back orthographic renders, Closest pixel-texture filtering, male/female & attachment hierarchy, zero z-fighting, applied transforms, and honest export format compliance.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# ASHEN REALMS Model Quality Assurance

Run this QA gate on **every** Blender asset before marking it complete.

## Mandatory Inspection Checklist
1. **Multi-Angle Visual Check (Required)**:
   - Render or capture **Front**, **Side**, and **Back** orthographic views (plus **3/4** hero view).
   - Visually inspect all three orthographic angles for floating parts, clipping, asymmetrical mistakes, and silhouette readability.
2. **Geometry & Block Integrity**:
   - Block/voxel-first geometry (no accidental high-poly Subdivision/Sculpt blobs).
   - Zero z-fighting or coplanar black patches on overlapping armor/trim layers.
   - All transforms applied (`Location` intentional, `Rotation = (0,0,0)`, `Scale = (1,1,1)`).
   - Consistent outward face normals (`recalculate_normals` / no inverted faces).
3. **Pixel Texture & Shader Check**:
   - All `TEX_IMAGE` nodes use `interpolation = 'Closest'`.
   - Color textures use `'sRGB'`; data maps use `'Non-Color'`.
   - Texel density is uniform and UV islands align to pixel boundaries.
4. **Variant & Attachment Check (Characters)**:
   - Male and female variants (if applicable) cleanly organized and non-clipping.
   - Ears, horns, tails, and wings parented to proper sockets/bones with clean pivots.
5. **Export & Dynamic Budget Policy**:
   - Target format matches runtime (`MC 1.21.4 Item JSON` / `BetterModel .bbmodel`). Never claim `.glb`/`.fbx` is directly usable in vanilla Minecraft Java.
   - Follow **Dynamic Benchmark Budget** (`OWNER-ART-03`): do not invent arbitrary hard caps; evaluate texture resolution, cuboid count, bone count, and Display Entity impact against `docs/art/DYNAMIC_MODEL_BUDGET_PROPOSAL.md`.
6. **Runtime & Evidence Reporting**:
   - Distinguish **Blender Export QA**, **Server Log/Pack QA** (`BetterModel` load & `build.zip`), and **Minecraft Client Visual QA** (mark `MANUAL OWNER TEST REQUIRED` if client was not launched).
   - Report measured object count, triangle/cuboid count, bounding box dimensions, texture resolutions, and exact file paths of inspected Front/Side/Back renders.
