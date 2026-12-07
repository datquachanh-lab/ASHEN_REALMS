# M3_UX_64_R3_NATIVE_1214_TOOLTIPS_SPEC.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Native Minecraft 1.21.4 tooltip_style (ashen:bronze) specification, 30 Vietnamese mock lore specs, and Scale 2/3/4 viewport safety.

## Native `ashen:bronze` Implementation
- **18 Sprite Files:** Nine-slice `48x48` `bronze_background.png`, `bronze_frame.png`, `background.png`, `frame.png` (+ `.mcmeta`), `rarity_bar_*.png` (`32x4`), and `socket_{locked,empty,infused,broken}.png` (`16x16`).
- **30 Tooltip Specs:** Covers all 11 item categories, 6 rarities, `T1..T7`, `1/2/3` sockets x `4` states, `ashen_sentinel_set` `2/4/6`, Compact (`Scale 4` safe for `320x180` logical viewport) and Detailed/Comparison variants.
- **Compliance (`R3-DEF-009`, `R3-DEF-010`):**
  - `100%` localized Vietnamese lore tagged `[DỮ LIỆU MÔ PHỎNG]`.
  - `minecraft:attribute_modifiers={modifiers:[],show_in_tooltip:false}` applied ONLY on isolated mock `/give` previews.
  - Zero invented RPG fields (`ASPD`, `Attack Speed`, `Soulbound`, `Crit Damage %`, `Level Restriction`).
