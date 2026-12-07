# M3_UX_46 — Domain E: UI Components & Blocked Full Layouts Report

> **Owner:** `AGENT-05` (`ui-artist`, `#44`)  
> **QA:** `AGENT-07` (`#47`) · `AGENT-08` (`#48`)  
> **Status:** Partial `INTERNAL_QA_PASSED` (`AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING`) | Full Layouts **`BLOCKED`**

## 1. Unblocked Deliverables (`ACTUAL_COMPLETED`)
- `asset_workspace/m3_ux/textures/ui/` (`23` PNGs excluding Domain C profile):
  - **10 `vis_*` Components** (`components/`): `vis_slot_bronze`, `vis_slot_selected`, `vis_bar_hp`, `vis_bar_mp`, `vis_bar_sta`, `vis_bar_poise`, `vis_btn_primary`, `vis_btn_secondary`, `vis_divider_bronze`, `vis_header_bar`.
  - **12 Blacksmith Tab Sprites** (`blacksmith_tabs/`): 6 tabs (`FORGE_CRAFT`, `TIER_UPGRADE`, `STONE_FUSION`, `REPAIR`, `RUNE_INFUSION`, `SOCKET_REPAIR`) × active/inactive.
  - **1 Contact Sheet**: `_domain_e_unblocked_sheet.png`.
- Staged `22` UI PNGs in `prototype_pack/assets/ashen/textures/gui/sprites/ui/`.
- **Visual QA (`#47`)**: `INTERNAL_QA_PASSED` (**92/100**, partial scope).
- **Tech QA (`#48`)**: `EXPORT_STATIC_VALIDATED` (24x24 slots/tabs, 128x12 bars, 96x24 buttons, 128x8 divider, 128x20 header).

## 2. `BLOCKED` Full Layouts (`DOMAIN_E_STATUS.json`)
- **`VREF-HUD-BRONZE` full HUD layout**: **`BLOCKED`** — reference image `MISSING_BLOCKED` from Drive and `.user_uploaded/*.zip` (`#39`).
- **`VREF-BLACKSMITH-BRONZE` full Blacksmith GUI layout**: **`BLOCKED`** — reference image `MISSING_BLOCKED` from Drive and `.user_uploaded/*.zip` (`#39`).
- Unblocking requires Project Owner to supply the two reference images or explicitly authorize `VREF-UI-MAIN` palette derivation (`OPEN-UX-S0-02`).
