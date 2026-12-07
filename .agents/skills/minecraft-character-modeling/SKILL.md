---
name: minecraft-character-modeling
description: Build original Minecraft-style blocky character models in Blender 5.3+ for ASHEN REALMS: THE ETERNAL TOWER. Supports Classic (4px arm) and Slim (3px arm) body types independently of male/female silhouette variants, plus modular ears, horns, tails, and wings. Enforces block-first geometry, pixel-unit alignment, and Front/Side/Back verification.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.1.0"
---

# Minecraft Character Modeling (ASHEN REALMS)

Use this skill when creating playable races, NPCs, bosses, or humanoid enemies in Blender for **ASHEN REALMS: THE ETERNAL TOWER**.

## Core Proportions & Body Types (Classic vs Slim)
- **1 Minecraft pixel = 1/16 block unit** (`0.0625 m` in Blender when `1.0 m = 1 block`). Keep box dimensions aligned to clean pixel increments.
- **Standard Humanoid Baseline (32 px tall = 2.0 blocks)**:
  - Head: `8 × 8 × 8 px` (optional outer helm/hat layer)
  - Torso: `8 × 4 × 12 px`
  - Legs (×2): `4 × 4 × 12 px`
  - Arms (×2) — **independent of gender**:
    - **Classic**: `4 × 4 × 12 px` (available for both male and female characters)
    - **Slim**: `3 × 4 × 12 px` (available for both male and female characters)

## Male & Female Variant Rules
- Support both **Male** and **Female** variants via clean collection/mesh separation (`Body_Variant`, `Armor_Shared`, etc.) without forcing `4px = male` or `3px = female`.
- Both male and female models can use either **Classic (4px)** or **Slim (3px)** arms depending on character/class/armor design.
- Never use high-poly organic curves, Subdivision Surface, or anime proportions. Express character silhouettes through blocky armor layers, pauldrons, tunics, belts, and headgear blocks.

## Modular Attachments & Blueprint Compliance
- **Do not alter the 7 locked races** defined in `MASTER_BLUEPRINT.md`.
- Build **ears, horns, tails, and wings** as separate, cleanly named child objects parented to their respective attachment anchors (`Ear_L`, `Ear_R`, `Horn_L`, `Horn_R`, `Tail_01..0N`, `Wing_L`, `Wing_R`) so they can be toggled or rigged independently.

## Originality & Aesthetic Guardrails
- Original **Medieval RPG** designs only; **never** copy anime characters or existing commercial games.
- Prioritize cube/box geometry (`bmesh.ops.create_cube` / `from_pydata` boxes). Apply transforms (`rot=0, scale=1`) on every part.
- Do not impose arbitrary polygon or texture limits until verified by the target export pipeline.

## Verification Gate
1. Inspect orthographic **Front**, **Side**, and **Back** views plus **3/4** view.
2. Verify zero z-fighting between base body and outer armor/clothing layers.
3. Run `blender-asset-qa` or `ashen-realms-model-quality-assurance` before handoff.
