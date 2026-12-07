# M3_UX_48 — VIS-10: Antique Bronze Tooltip Suite Report

> **Owner:** `AGENT-05` (`ui-artist`, `#44`, `#50`)  
> **QA:** `AGENT-07` (`#47`) · `AGENT-08` (`#48`, `#54`)  
> **Status:** `ACTUAL_COMPLETED` · `INTERNAL_QA_PASSED` · `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING`

## 1. Deliverables & Counts
- **38 Tooltip PNGs** in `asset_workspace/m3_ux/textures/tooltips/`:
  - `37` Antique Bronze mockups covering 11 item categories, 6 rarities (`COMMON 1.00x`..`MYTHIC 1.75x`), `T1..T7` (`1.00x..2.35x`), 4 socket states, broken (`290g` repair), equipped, class-restricted, Compact vs Detailed, and read-only `previewEquip` comparison.
  - `1` vertical-stacked comparison mockup `item_comparison_stacked.png` (`370x410` RGBA, added in `#50` for `1280x720 @ GUI Scale 3/4` safety).
- **18 Minecraft `1.21.4` `tooltip_style` Files** in `prototype_pack/assets/ashen/textures/gui/sprites/tooltip/`:
  - `bronze_background.png` (`48x48` RGBA) + `.mcmeta` (`nine_slice` border `8`), `bronze_frame.png` (`48x48` RGBA) + `.mcmeta` (`nine_slice` border `6`) so `minecraft:tooltip_style = "ashen:bronze"` resolves natively (`#49`, `#50`, `#54`), plus `background.*`, `frame.*`, `6` `rarity_bar_*.png` (`32x4`), `4` `socket_*.png` (`16x16`).

## 2. QA & GUI Scale Analysis
- **Visual QA (`#47`)**: `INTERNAL_QA_PASSED` (**98/100** — Accuracy 30/30, Readability 20/20, Hierarchy 15/15, Visual Consistency 15/15, Vanilla Compat 9/10, Localization 9/10).
- **Tech QA (`#48`, `#54`)**: `EXPORT_STATIC_VALIDATED`. Single-card tooltips fit `1280x720` & `1920x1080` at Scales 2/3/4; side-by-side `item_comparison_preview.png` overflows at `1280x720 @ Scale 3/4`, mitigated by `item_comparison_stacked.png`. `CLIENT_TEST_PENDING`.
