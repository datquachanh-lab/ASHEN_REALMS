# M3_UX_44_TECHNICAL_QA_AND_EXPORT_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Validator:** `AGENT-08 (tech-qa-r2)` (`#112`, `#117`)  
> **Verdict:** `BLENDER_RENDER_VALIDATED` + `EXPORT_STATIC_VALIDATED` · `CLIENT_TEST_PENDING`

---

## 1. Blender Mesh & Texture Static Checks

| Domain | `.blend` Verified | Geometry Integrity | Texture & UV Compliance |
|---|---|---|---|
| **Weapons R2** | `82` `_r2.blend` (`93.6–103.1 KB`) + `40` `_r1.blend` | `ngons=0`, `non_manifold=0`, `zero_area=0`, `transforms_applied=True`; `7–42` cuboids, `84–504` tris | `103` `64x64` RGBA + `28` R1 `256x256` RGBA (valid power-of-2), `Closest` sRGB |
| **Characters R2** | `14` `_r2.blend` + `14` `_r1.blend` | `ngons=0`, `non_manifold=0`, `transforms_applied=True` | Orthogonal `box_uv=True` 1:1 pixel-to-texel mapping |
| **Armor R2** | `16` `_r2.blend` (`95.8–98.2 KB`) + `16` `_r1.blend` | `ngons=0`, `non_manifold=0`, `transforms_applied=True`; `288–624` tris/set | `64x64` `Closest` sRGB atlases + `32` `64x32` worn fallback layers |

---

## 2. Minecraft Java `1.21.4` (`pack_format: 46`) Resource Pack Validation

- **Source Directory:** `asset_workspace/m3_ux/prototype_pack/`
- **Packaged ZIP:** `asset_workspace/m3_ux/exports/ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip`
  - **Size:** `1,187,835` bytes
  - **File Count:** `727` files (`226` `items/*.json`, `226` `models/item/*.json`, `16` `equipment/*.json`, `254` `.png`, `5` `.mcmeta`, `1` `pack.mcmeta`)
  - **ZIP Integrity:** `testzip=None`, `has_pack_mcmeta=True`
  - **Path Normalization:** `7` unreferenced uppercase `skill/overlays/*.png` paths normalized to lowercase inside the ZIP for strict `1.21.4` `ResourceLocation` compliance.
- **Schema & Bounds Checks:**
  - `131` `items/weapon/*.json`, `131` `models/item/weapon/*.json`, `131` `textures/item/weapon/*.png` — `0` JSON/schema errors, `0` missing texture refs, `0` OOB elements `[-16, 32]`, `0` invalid UVs `[0, 16]`.
  - `64` `items/armor/*.json`, `64` `models/item/armor/*.json`, `16` `equipment/*.json`, `32` `64x32` worn fallback PNGs — `0` JSON/schema errors, `0` missing refs, `0` OOB elements, `0` invalid UVs.
  - `13` Blacksmith tab PNGs in `prototype_pack/assets/ashen/textures/gui/sprites/ui/blacksmith_tabs/` (lowercase, exact 6 primary tabs + `action_socket_repair.png`).
  - `41/41` tooltip PNGs verified against `tooltip_viewport_matrix.json` with `0` dimension mismatches.

---

## 3. Client `/give` Command Manifest

- **File:** `asset_workspace/m3_ux/exports/CLIENT_GIVE_COMMANDS.txt` (`71` lines)
- **Commands:** `58` exact Minecraft Java `1.21.4` `/give` commands:
  - `13` representative weapons (`minecraft:item_model`, `minecraft:tooltip_style="ashen:bronze"`)
  - `10` armor sets × `4` pieces = `40` armor commands (`minecraft:item_model`, `minecraft:equippable`, `minecraft:tooltip_style="ashen:bronze"`)
  - `4` skill icon items + `1` `ashen:bronze` tooltip demo
  - `0` missing asset IDs.

---

## 4. Known Technical Limitations

1. **Live Client Test Pending:** `ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` has passed static validation only (`EXPORT_STATIC_VALIDATED`); live Paper/Vanilla `1.21.4` client loading is `CLIENT_TEST_PENDING`.
2. **Vanilla `1.21.4` Worn Armor (`CLIENT_LIMITATION`):** `equippable` renders `64x32` 2D biped layers on worn entities, not custom 3D voxel geometry. BetterModel remains `UNAPPROVED`.
