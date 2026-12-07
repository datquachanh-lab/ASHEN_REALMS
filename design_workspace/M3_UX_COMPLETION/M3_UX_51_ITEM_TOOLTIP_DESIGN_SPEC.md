# M3_UX_51_ITEM_TOOLTIP_DESIGN_SPEC.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (`VIS-10`, **Revision 2 — R2**)  
> **Status:** `INTERNAL_QA_PASSED` (`#97`, `#112`) · `AWAITING_OWNER_ACCEPTANCE` (`OPEN-UX-S0-02-TOOLTIP-REF`)

---

## 1. Visual Design System (`ASHEN REALMS — ANTIQUE BRONZE ITEM TOOLTIP`)

- **Palette:** Antique Bronze frame (`#B88A44` / `#8C6239`), deep obsidian-parchment backing (`#1C1410` / `#2A1E17`), `#49352D` section dividers, and rarity-coded header bars (`Common`, `Uncommon`, `Rare`, `Epic`, `Legendary`, `Mythic`).
- **Rendering Architecture Distinction:**
  1. **Static PNG Mockup Suite (`41` PNGs):** Pre-rendered visual design cards in `asset_workspace/m3_ux/textures/tooltips/` for Owner visual review and viewport budget verification.
  2. **Vanilla `1.21.4` Dynamic Lore Rendering (`ashen:bronze`):** Runtime item tooltips use `minecraft:tooltip_style="ashen:bronze"` nine-slice `48x48` sprites (`bronze_background.png/.mcmeta`, `bronze_frame.png/.mcmeta`) wrapping Vanilla `custom_name` and `lore` text components dynamically.

---

## 2. Player-Facing Copy Rules (`DEF-R2-TTP-02` Resolved)

- **Zero Internal Code Identifiers:** Never expose Java class/method names (`EquipmentManager.previewEquip`, `previewEquip()`, `Non-mutating ThreadLocal`, `0 DB/Cache Mutation`) or internal asset IDs (`mat_floor_*`, `stone_t*`, `rune_*`, `wpn_*`) in player-facing tooltips.
- **Approved Preview Labels:** Use `Stat Comparison Preview` / `Preview Only`.
- **Vanilla Attribute Suppression:** Override `DataComponentTypes.ATTRIBUTE_MODIFIERS` (empty, `show_in_tooltip: false`) rather than relying solely on `HIDE_ATTRIBUTES`.
