# M3_UX_49 — Prototype Resource Pack Static Validation

> **Path:** `asset_workspace/m3_ux/prototype_pack/` · **Total Files:** `537`  
> **Validator:** `AGENT-08` (`tech-qa`, `#48`, `#54`, `#61`, `#80`)  
> **Status:** `EXPORT_STATIC_VALIDATED` · `CLIENT_TEST_PENDING`

## 1. Pack Structure (`pack_format: 46` — Minecraft Java `1.21.4`)
- `pack.mcmeta`: Valid `pack_format: 46`.
- **Weapons (`136` JSONs + `68` PNGs)**:
  - `68` `items/weapon/*.json` (`40` 3D + `28` 2D fallback) & `68` `models/item/weapon/*.json`.
  - `40` `64x64` 3D atlases + `28` `256x256` 2D fallback PNGs in `textures/item/weapon/`.
- **Armor (`144` JSONs + `48` PNGs)**:
  - `64` `items/armor/*.json`, `64` `models/item/armor/*.json`, `16` `equipment/*.json` (`humanoid` + `humanoid_leggings`).
  - `16` `textures/item/armor/*.png` (`64x64`) + `32` `textures/entity/equipment/{humanoid,humanoid_leggings}/*.png` (`64x32`).
- **Skills (`62` JSONs + `38` PNGs)**: `31` `items/skill/*.json`, `31` `models/item/skill/*.json`, `31` `textures/item/skill/*.png`, `7` `overlays/*.png`.
- **Tooltips & UI (`40` files)**: `18` `textures/gui/sprites/tooltip/*` (incl. `ashen:bronze` nine-slice) + `22` `textures/gui/sprites/ui/*`.

## 2. Static Validation Checks (0 Errors)
- 0 JSON syntax errors across all item/model/equipment/mcmeta files.
- 0 invalid rotations (all in `{-45, -22.5, 0, 22.5, 45}`).
- 0 out-of-bounds elements (`[-16, 32]`) and 0 out-of-bounds UVs (`[0, 16]`).
- 0 missing `ashen:` texture or model references.
- **Boundary:** Static validation does NOT replace live Paper `1.21.4` client testing (`CLIENT_TEST_PENDING`).
