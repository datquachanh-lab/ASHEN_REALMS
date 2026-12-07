---
name: minecraft-voxel-modeling
description: Build voxel and Minecraft-block props, weapons, furniture, and modular dungeon architecture in Blender 5.3+ using integer-grid cubes, batched per-material/palette meshes, and z-fighting prevention.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# Minecraft Voxel Modeling (ASHEN REALMS)

Use this skill for block-based props, weapons, shields, Eternal Tower architecture, and voxel dioramas in Blender.

## Block-First Construction Rules
- **Grid discipline**: Align all voxel/block primitives to a `1/16` block grid (`0.0625 m`) or `1/32` (`0.03125 m`) for fine weapon/rune inlays.
- **Direct mesh construction**: For large voxel assemblies, build with `mesh.from_pydata` or batched `bmesh` cubes grouped by material/collection rather than thousands of `bpy.ops.mesh.primitive_cube_add` calls.
- **Zero z-fighting**:
  - Adjacent coplanar faces inside a single static mesh must either be merged/culled at interior seams or offset by a deterministic epsilon (`0.0005–0.001 m`) if kept as distinct overlapping layers.
  - Overlapping detail trims (metal bands, runes, straps) must sit `0.25–0.5 px` proud of the base surface.
- **No non-blocky modifiers**: Avoid `SUBSURF`, `DISPLACE`, or `SMOOTH` shading. Keep flat-shaded crisp edges (`use_smooth = False`).

## Naming & Scene Organization
- Organize into collections: `Voxel_Base`, `Voxel_Trim`, `Voxel_Attachments`, `Preview_Studio`.
- Name every object deterministically (`PR_Torch_01`, `WP_Greatsword_Blade`, `AR_Tower_Pillar_01`).
- Always apply `Location / Rotation / Scale` (`scale = (1, 1, 1)`) before UV unwrapping or export.

## Verification Gate
- Check **Front**, **Side**, and **Back** orthographic views to ensure no floating voxels, unintended gaps, or coplanar black patches.
- Report exact object count, triangle count, and bounding box dimensions in block units.
