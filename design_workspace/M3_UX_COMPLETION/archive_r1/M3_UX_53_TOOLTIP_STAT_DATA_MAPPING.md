# M3_UX_53 — Known Limitations, Inferences & Pending Client Tests

## 1. Vanilla `1.21.4` Worn Armor `CLIENT_LIMITATION`
- Documented in `asset_workspace/m3_ux/renders/armor/ARMOR_TECH_NOTES.md` and verified in `#80`/`#81`.
- Minecraft Java `1.21.4` `equipment/` layer definitions render worn armor on players as **2D `64x32` biped textures** (`humanoid` + `humanoid_leggings`).
- Full 3D armor models (`items/armor/*.json` & `models/item/armor/*.json`) render in inventory/GUI/hand; custom 3D worn armor on player bodies requires BetterModel or Display Entities in a later implementation milestone.

## 2. GUI Scale `3 / 4` Side-by-Side Tooltip Overflow
- Calculated in `#48`: at `1280x720 @ Scale 3` (`426x240` logical) and `Scale 4` (`320x180` logical), side-by-side comparison (`item_comparison_preview.png`, `~430+` logical px) overflows horizontally.
- **Mitigation:** `item_comparison_stacked.png` (`370x410`) added in `#50` for vertical stacking on narrow logical viewports.

## 3. Inferred Character Back/Side Geometry
- Documented in `asset_workspace/m3_ux/renders/characters/CHARACTER_DESIGN_NOTES.md`.
- `VREF-UI-MAIN` provides 2D front and 3/4 views; back/side details (cape folds, hair backs, tail/wing attachment sockets) were inferred consistently with each race's silhouette and palette.

## 4. `CLIENT_TEST_PENDING` Scope
All `537` files in `prototype_pack/` are `EXPORT_STATIC_VALIDATED` only; live Paper `1.21.4` loading, `ashen:bronze` tooltip rendering, in-hand/GUI display transforms, and GUI Scale 2/3/4 visual checks remain `CLIENT_TEST_PENDING`.
