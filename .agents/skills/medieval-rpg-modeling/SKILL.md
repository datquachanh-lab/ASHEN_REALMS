---
name: medieval-rpg-modeling
description: Design and model original Medieval RPG gear, weapons, shields, armor sets, relics, and dungeon props in Blender 5.3+ using blocky Minecraft-compatible geometry.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.1.0"
---

# Medieval RPG Modeling (ASHEN REALMS)

Use this skill for original Medieval RPG assets (swords, halberds, staves, shields, plate/leather/robe armor, altars, torches, banners, boss props) built in block-first geometry.

## Design Rules
- **Blocky Medieval Craft**: Express bevels, fuller grooves, crossguards, rivets, and armor plates using stepped rectangular prisms/boxes, NOT high-poly sculpted curves or subdivision meshes.
- **Originality**: Create grounded, original Medieval RPG silhouettes (not defaulting to dark-fantasy unless a specific asset calls for it). **Never** copy anime weapon proportions or assets from other games.
- **Reference Proportions** (adjustable per asset without hard polygon/texture caps until pipeline verification):
  - **1H Sword / Mace**: `14–18 px` typical length, `1–2 px` grip centered on `hand_socket`.
  - **2H Greatsword / Halberd**: `24–32 px` typical length, clear pommel, crossguard, and blade/head silhouette.
  - **Shield**: `10–14 px` wide × `14–18 px` tall, `1–2 px` thick with distinct boss/rim trim.
  - **Armor Layers**: Base tunic, belt/straps, and pauldrons/cuirass offset cleanly so parts stack without z-fighting.

## Material & Detail Hierarchy
- Forged steel/iron, tarnished brass/bronze, boiled leather, coarse wool/linen, weathered obsidian/basalt, and subtle glowing ash/ember runes.
- Keep silhouettes readable at both close-up inspection and gameplay distance (`128 px` tall).

## Verification
- Inspect **Front**, **Side**, and **Back** views, verify grip/pivot at `(0, 0, 0)` for held items, and verify all transforms are applied (`scale = (1, 1, 1)`).
