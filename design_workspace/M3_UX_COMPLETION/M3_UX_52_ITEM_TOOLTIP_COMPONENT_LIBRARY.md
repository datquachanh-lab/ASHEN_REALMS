# M3_UX_52_ITEM_TOOLTIP_COMPONENT_LIBRARY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (`VIS-10`, **Revision 2 — R2**)  
> **Pack Target:** `asset_workspace/m3_ux/prototype_pack/assets/ashen/textures/gui/sprites/tooltip/` (`18` files)

---

## 1. Minecraft `1.21.4` `tooltip_style` Sprite Components (`ashen:bronze`)

| Sprite / Metadata File | Dimensions / Type | Purpose |
|---|---|---|
| `bronze_background.png` + `bronze_background.png.mcmeta` | `48x48` nine-slice | Antique Bronze dark backing panel for `minecraft:tooltip_style="ashen:bronze"` |
| `bronze_frame.png` + `bronze_frame.png.mcmeta` | `48x48` nine-slice | Antique Bronze ornate corner & border frame overlay |
| `rarity_bar_{common,uncommon,rare,epic,legendary,mythic}.png` | `6` PNGs | Rarity header accent bars |
| `socket_{empty,filled,locked,broken}.png` | `4` PNGs | Rune socket state glyphs (`0..3` sockets) |
| `divider_bronze.png`, `tag_badge.png` | `2` PNGs | Section divider & soulbound/tier badge sprites |

---

## 2. Reusable Tooltip Card Sections

1. **Header Block:** Item Name (rarity color, `italic: false`), Tier Badge (`[T1]`–`[T7]`), Class/Race Gate, Bind State.
2. **Primary Combat Block:** `DMG`, `Crit%`, `ASPD` (weapons) or `DEF`, `HP`, `Poise` (armor).
3. **Secondary Stat & Rune Socket Block:** Up to `3` Rune Sockets (`Empty`, `Filled`, `Locked`, `Broken`).
4. **Footer / Comparison Block:** `Stat Comparison Preview` / `Preview Only` delta indicators (`+` green / `-` red).
