# M3_UX_42_BLENDER_PRODUCTION_MANIFEST.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Tooling:** Blender `5.3.0` headless via `asset_workspace/m3_ux/scripts/ashen_blender_kit.py`  
> **Non-Destructive Guarantee:** All R1 `.blend` files (`*_r1.blend`) are preserved intact alongside R2 revisions (`*_r2.blend`).

---

## 1. Blender `.blend` Inventory Summary

| Domain | R1 `.blend` (Preserved) | R2 `.blend` (New/Fixed) | Total `.blend` | Render PNGs | Build Script |
|---|---:|---:|---:|---:|---|
| **Domain A — Weapons** | `40` | `82` | `122` | `824` | `build_domain_a_weapons_r2.py` |
| **Domain B — Characters** | `14` | `14` | `28` | `98` | `build_domain_b_characters_r2.py` |
| **Domain D — Armor** | `16` | `16` | `32` | `272` | `build_domain_d_armor_r2.py` |
| **Total** | **70** | **112** | **182** | **1,194** | — |

---

## 2. Domain-by-Domain Technical Specifications

### Domain A — Weapons (`82` `_r2.blend`)
- **R2 Fixes (`19` models):** `dwarf_vanguard_t1`, `beastfolk_vanguard_t1`, `seraphim_vanguard_broadsword_t1..t7`, `human_vanguard_t1..t7`, `drakari_arcanist_t1`, `umbrakin_warden_t1`, `high_elf_ranger_t1`.
- **9 Secondary Lines (`63` models = `9` lines × `7` races at T1):** `vanguard_longsword`, `vanguard_warhammer`, `arcanist_staff`, `arcanist_grimoire`, `arcanist_wand`, `ranger_crossbow`, `ranger_twin_daggers`, `warden_halberd`, `warden_runic_blade`.
- **Mesh Stats (`domain_a_r2_build_summary.json`):** `82/82` verified; cuboids `7–42` (avg `15.2`), tris `84–504` (avg `182.6`), `0` ngons, `0` non-manifold, `0` zero-area faces, `64x64` `Closest` sRGB textures.

### Domain B — Characters (`14` `_r2.blend`)
- **Scope:** `7` races (`human`, `dwarf`, `high_elf`, `drakari`, `umbrakin`, `beastfolk`, `seraphim`) × `2` genders (`male` Classic `4px` arm, `female` Slim `3px` arm + `tunic_skirt`).
- **R2 Fixes:** Added `box_uv=True` proportional 1:1 pixel-to-texel orthogonal projection in `ashen_blender_kit.py`, replaced diagonal hair/pelt patterns with vertical-strand orthogonal textures, and rebuilt racial headgear, feathered wings, wolf-pelt hood/ears, bone pauldrons, swept dragon horns/tail, and dwarf twin braids.
- **Mesh Stats:** `14/14` verified (`ngons=0`, `non_manifold=0`, `transforms_applied=True`); `7` views per character (`front`, `back`, `left`, `right`, `three_quarter`, `transparent`, `uv`) = `98` PNGs.

### Domain D — Armor (`16` `_r2.blend`)
- **Scope:** `16` modular sets (`64` pieces: `helmet`, `chestplate`, `leggings`, `boots`), `288–624` tris per set, `0.0004 m` z-fight inset, `64x64` `Closest` sRGB atlases.
- **R2 Fixes:** Open-face/diadem/horn-slotted/ear-slotted helmets (`DEF-R2-ARM-01`), zero floating detached diamond cubes (`DEF-R2-ARM-02`), and `16/16` Male (`*_equipped.png`) + `16/16` Female (`*_equipped_female.png`) renders on `_r2` character bases (`DEF-R2-ARM-03`) without polluting the armor `.blend` files (`272` armor render PNGs total).
