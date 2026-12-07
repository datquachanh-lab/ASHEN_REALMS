# M3_UX_51 — Consolidated Technical QA Report (`AGENT-08`)

> **Auditor:** `AGENT-08` (`tech-qa`, `#48`, `#54`, `#61`, `#72`, `#80`)  
> **Status:** `BLENDER_RENDER_VALIDATED` · `EXPORT_STATIC_VALIDATED` · `CLIENT_TEST_PENDING`

## 1. Blender Geometry & Material Validation (`BLENDER_RENDER_VALIDATED`)
- **Weapons (`40` `.blend`)**: `192–396` tris (`11,940` total), `320` renders, `0` ngons, `0` non-manifold edges, `0` zero-area faces, `40/40` `transforms_applied=true`, `64x64` sRGB `Closest`.
- **Characters (`14` `.blend`)**: `180–372` tris (`3,852` total), `98` renders, `0` ngons, `0` non-manifold edges, `0` zero-area faces, `14/14` `transforms_applied=true`, `64x64` sRGB `Closest`.
- **Armor (`16` `.blend` / `64` pieces)**: `288–624` tris (`8,016` total), `256` renders, `0` ngons, `0` non-manifold edges, `0` zero-area faces, `16/16` `transforms_applied=true`, `64x64` sRGB `Closest`.

## 2. Static Export & Compatibility (`EXPORT_STATIC_VALIDATED`)
- `prototype_pack/` (`pack_format: 46`, `537` files): `0` JSON/mcmeta errors, `0` invalid rotations, `0` out-of-bounds elements/UVs, `0` missing `ashen:` refs.
- **Mitigations Applied**: `bronze_background.*` / `bronze_frame.*` added for `minecraft:tooltip_style = "ashen:bronze"` (`#50`, `#54`); `item_comparison_stacked.png` (`370x410`) added for `1280x720 @ GUI Scale 3/4` (`#50`).
- **Documented `CLIENT_LIMITATION`**: Vanilla `1.21.4` `equipment/` renders worn armor as 2D `64x32` layers (`ARMOR_TECH_NOTES.md`).

## 3. Pending Client Verification (`CLIENT_TEST_PENDING`)
Live Paper `1.21.4` resource pack loading, in-hand/GUI transforms, `ashen:bronze` tooltip rendering, GUI Scale 2/3/4 visual checks, and 2D armor fallback rendering remain `CLIENT_TEST_PENDING`.
