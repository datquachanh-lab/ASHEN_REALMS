# M3_UX_55 — Project Owner Acceptance Checklist (`AWAITING_OWNER_ACCEPTANCE`)

> **Important:** All completed deliverables in `M3-UX-S0` are `INTERNAL_QA_PASSED` and `AWAITING_OWNER_ACCEPTANCE` (`CLIENT_TEST_PENDING`); none have Owner sign-off or live-client sign-off yet.

## 1. Visual Review via Local Gallery
Open `asset_workspace/m3_ux/gallery/index.html` in a browser and review:
- [ ] **Domain A (Weapons)**: 40 3D voxel weapons (28 racial T1 + 12 T2–T7 showcase models) + 28 `256x256` 2D fallbacks.
- [ ] **Domain B (Characters)**: 14 Race×Gender voxel models (Classic 4px vs Slim 3px, ears/horns/tails/wings, inferred back/side geometry).
- [ ] **Domain C (`umbrakin_female` Profile)**: `character_profile_umbrakin_female.png` (`1448x1086`).
- [ ] **Domain D (Armor)**: 16 modular armor sets (64 pieces) + equipped previews + Vanilla `1.21.4` 2D worn `CLIENT_LIMITATION` acknowledgment.
- [ ] **Domain E (Unblocked UI)**: 10 `vis_*` components + 12 Blacksmith tab sprites.
- [ ] **Domain F (Skills)**: 31 skill icons (`skills.yml` 1:1) + 7 state overlays.
- [ ] **VIS-10 (Tooltips)**: 37+1 Antique Bronze tooltip mockups (incl. `item_comparison_stacked.png`).

## 2. Blocker & Next-Step Decisions Required
- [ ] **Unblock `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE`**: Upload missing reference images or authorize `VREF-UI-MAIN` palette derivation (`OPEN-UX-S0-02`).
- [ ] **Authorize Live Client Test (`CLIENT_TEST_PENDING`)**: Load `asset_workspace/m3_ux/prototype_pack/` on Paper `1.21.4` test client and capture GUI Scale `2/3/4` screenshots (`UX-QA-06`, `UX-QA-07`, `UX-QA-10`).
- [ ] **Gate `UX-S1..UX-S4`**: Remains `NOT_GRANTED` until Owner signs off above.
