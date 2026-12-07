---
name: ashen-realms-art-direction
description: Master visual and art-direction standard for ASHEN REALMS: THE ETERNAL TOWER in Blender. Defines the Medieval RPG + Minecraft Block Model + Pixel Art aesthetic, Blueprint-faithful race alignment, and strict anti-anime/anti-copying guardrails.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.1.0"
---

# ASHEN REALMS Art Direction (The Eternal Tower)

Use this skill as the visual north star before designing any character, race, class gear, weapon, boss, or environment piece for **ASHEN REALMS: THE ETERNAL TOWER**.

## Visual Pillars
1. **Minecraft Block Model Foundation**: Every asset must read immediately as authentic blocky Minecraft-style geometry—clean cuboids, stepped silhouettes, crisp flat faces.
2. **Medieval RPG Tone**: Grounded medieval RPG craft—forged iron/steel, tarnished bronze/brass, leather, linen/wool, carved stone, and timber appropriate to each Eternal Tower floor and faction (do not default everything to grimdark/dark-fantasy unless specified for a specific boss/floor).
3. **Crisp Pixel Art Textures**: Nearest-neighbor (`Closest`) pixel textures, high-value contrast on silhouettes, readable at gameplay distance without visual noise. Texture resolution and polygon budgets remain flexible (`PENDING` final runtime pipeline verification).
4. **100% Original Design**: No copying characters, armor sets, or weapons from anime, manga, or existing commercial games.

## Race & Body Guidelines
- **Respect `MASTER_BLUEPRINT.md`**: Never alter or override the 7 locked races defined in `MASTER_BLUEPRINT.md` (Human, High Elf, Dwarf, Drakari, Beastfolk, Umbrakin, Seraphim).
- **Classic (4px) & Slim (3px) Independence**: Both Classic and Slim arm proportions are body-type choices independent of male/female character variants.
- **Attachments**: Support modular ears, horns, tails, and wings cleanly separated for rigging and per-race customization.

## Color & Lighting Standard
- Neutral slate studio backdrop (`#1E2026` to `#2A2D35`) for inspection, warm key light + cool rim light so metallic, leather, stone, and emissive accents separate clearly.
