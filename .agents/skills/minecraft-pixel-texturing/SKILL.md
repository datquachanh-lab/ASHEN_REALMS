---
name: minecraft-pixel-texturing
description: Author and apply crisp pixel-art textures in Blender 5.3+ for Minecraft block models and Medieval RPG assets. Enforces Closest (Nearest-Neighbor) filtering, pixel-grid UV alignment, and sRGB-accurate palettes.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# Minecraft Pixel Texturing (ASHEN REALMS)

Use this skill whenever creating or assigning pixel-art textures and materials in Blender for Minecraft-style models.

## Mandatory Blender Shader Rules (5.3+)
- **Image Texture Interpolation**: ALWAYS set `tex_node.interpolation = 'Closest'` (Nearest-Neighbor). Never leave it on `'Linear'` or `'Cubic'`, which blurs pixel art.
- **Color Space**:
  - Albedo / Base Color textures: `image.colorspace_settings.name = 'sRGB'`
  - Emissive / Runic glow masks: `'sRGB'` (or `'Non-Color'` if used as a factor)
  - Roughness / Metallic maps (if used for lookdev): `'Non-Color'`
- **Node Lookup**: Always locate nodes by `node.type` (`'BSDF_PRINCIPLED'`, `'TEX_IMAGE'`, `'OUTPUT_MATERIAL'`), never by localized display name. Do not set deprecated `material.use_nodes`.
- **Roughness & Specular**: Keep medieval stone/cloth/skin matte (`Roughness = 0.75–0.95`, `Specular IOR Level = 0.2–0.35`) and forged iron/gold/bronze slightly crisper (`Metallic = 0.7–0.9`, `Roughness = 0.35–0.55`) while preserving pixel-art readability.

## Pixel-Grid UV Mapping
- UV island edges must snap cleanly to exact pixel boundaries (`1 / texture_width`).
- Maintain consistent **texel density** across the model (exact resolution such as `16×`, `32×`, `64×`, or higher remains flexible until the target runtime pipeline is verified).
- Add `0` bleeding across unrelated UV islands.

## Texture Creation & Palette Discipline
- Create programmatic pixel textures via `bpy.data.images.new(name, width=W, height=H, alpha=True)` and `img.pixels.foreach_set(...)` (remember Blender's bottom-up row order and linear/sRGB buffer handling).
- Use `Standard` view transform (or note `AgX` vs `Standard` explicitly) during color verification so pixel colors match the intended palette.
