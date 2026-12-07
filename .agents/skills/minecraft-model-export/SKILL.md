---
name: minecraft-model-export
description: Export Blender 5.3+ Minecraft-style models to the correct target formats. Covers verified Blender-to-Minecraft Java 1.21.4 Item JSON (pack_format 46) and Blender-to-Blockbench (.bbmodel 4.10) pipelines, coordinate/pivot conversion, and format boundaries (never assuming GLB/FBX work directly in vanilla Minecraft Java).
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, Blockbench 5.2.4, BetterModel 2.2.0 (Java 21 / Paper 1.21.4).
metadata:
  author: ashen-realms
  version: "1.1.0"
---

# Minecraft Model Export (ASHEN REALMS)

Use this skill whenever exporting models from Blender for **ASHEN REALMS** or Minecraft-related pipelines.

## Critical Format Rule (Do NOT Violate)
- **NEVER assume `.glb` or `.fbx` can be used directly in vanilla Minecraft: Java Edition.**
  - **Blender 5.3.0** natively exports `.glb`, `.fbx`, `.obj`, `.usd`, `.stl`, `.ply`, and **does NOT** have native `.bbmodel`, Minecraft Java `.json`, or Bedrock `.geo.json` exporters.
  - **Blockbench 5.2.4** (`Blockbench.exe`) is an Electron GUI app with **no headless CLI converter**; automated conversion from Blender to `.bbmodel` or Java `.json` must use a verified JSON exporter script (e.g. `art/pipeline_tests/tools/build_and_export_test_assets.py`).

## Verified Pipelines (Phase 1.1)
1. **Pipeline A – Item (Minecraft Java 1.21.4 Resource Pack, `pack_format: 46`)**:
   - Item model JSON: `assets/<namespace>/models/item/<id>.json`
   - 1.21.4 Item definition JSON: `assets/<namespace>/items/<id>.json` (`{"model": {"type": "minecraft:model", "model": "<ns>:item/<id>"}}`)
   - Texture PNG: `assets/<namespace>/textures/item/<id>.png`
2. **Pipeline B/C – Animated Entity & Attachments (`.bbmodel` -> BetterModel 2.2.0)**:
   - Export `.bbmodel` (`format_version: "4.10"`, `model_format: "bedrock"`, `box_uv: false`) with embedded PNG texture (`data:image/png;base64,...`), `elements`, `outliner` bone hierarchy, and `animations`.
   - **Coordinate & Pivot Conversion**: Blender Z-up `(X, Y_depth, Z_up)` maps to Minecraft/Blockbench Y-up `(X, Y_up, Z_depth)` in `1/16` block (`0.0625 m`) pixel units.

## Pre-Export Checklist
1. Confirm the **exact target runtime** (MC 1.21.4 Item Resource Pack vs BetterModel `.bbmodel`).
2. Apply all transforms (`Rotation = (0,0,0)`, `Scale = (1,1,1)`) and verify unit scale (`1 px = 0.0625 m`).
3. Export `.png` pixel textures with clean pixel boundaries and zero bilinear blur (exact texture size limits follow the dynamic benchmark policy).
4. Validate output JSON/ZIP structure and SHA-1 (for server Resource Packs) before runtime testing.
