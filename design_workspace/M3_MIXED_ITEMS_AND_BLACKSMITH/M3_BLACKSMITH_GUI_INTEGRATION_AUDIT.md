# M3_BLACKSMITH_GUI_INTEGRATION_AUDIT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Scope:** Full 6-Tab Paper GUI & Event Routing Audit (`BlacksmithGui` + `BlacksmithMenuListener` + `TransactionCoordinator`)

---

## 1. Event Routing & Listener Verification

1. **Listener Registration (`AshenRPG.java:358-359`):** `BlacksmithMenuListener(blacksmithGui)` registered cleanly on `PluginManager`.
2. **Inventory Protection (`BlacksmithMenuListener.java:29-62`):** `EventPriority.HIGHEST`, `ignoreCancelled = false`, cancels all clicks & drags on `AshenGuiHolder(BLACKSMITH)`, allows only `LEFT` / `RIGHT` clicks inside `topInventory` (`0..53`).
3. **Session Preservation Fix (`BlacksmithGui.java`):** In-place `refreshView` (`populateInventory`) eliminates `InventoryCloseEvent` session wipe on tab/content click, backed by `suppressingClose` guard and fallback session recovery.
4. **Main-Thread Delivery (`BlacksmithGui.java`):** `deliverCraftedItem` dispatches `PlayerInventory` checks and `addItem` onto the Paper main thread when invoked from `ashen-db-worker`.

---

## 2. Six-Tab Integration Matrix

| Tab | Raw Slot | Content / Selection | Action Slot (`40`) Wiring | Automated Adapter/DB Test | Real-Client Status |
|---|---|---|---|---|---|
| `CRAFT_T1` | `0` | `21` slots (`10..16, 19..25, 28..34`) fit all `18` T1 recipes; material display names resolved | `DualMaterialCraftingEngine.craft` (`T1`, `A+B`, `Gold`, main-thread `ItemStack` delivery, `HIDE_ATTRIBUTES`) | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-02` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `TIER_UPGRADE` | `1` | Equipped items (`10..16`), shows `Current Tier`, `Next Tier`, `MAX TIER`, `Stone`, `Gold`, `Pity` | `TierUpgradeEngine.upgrade` (`T1..T7` cap, `revision` check) | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-04..RC-06` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `REPAIR` | `2` | Equipped items (`10..16`), shows durability & repair gold cost | `EquipmentRepairService.repair` | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-07..RC-08` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RUNE_INFUSION` | `3` | Equipped items (`10..16`) + 6 Runes (`28..33`), zero slot overlap | `RuneInfusionService`: `repairBrokenSocket` -> `unlockSocket` -> `infuseRune` | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-09..RC-10` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `STONE_FUSION` | `4` | `T1..T6` -> `T2..T7` (`5:1`) on slots `10..15` | `StoneFusionEngine.fuse` (`5:1`, `100g`, `max-tier: T7`) | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-11..RC-12` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `STAT_PREVIEW` | `5` | Equipped items (`10..16`), non-mutating `equipmentManager.previewEquip` | Info message (`non-mutating`, no DB write) | `PASS` (`BlacksmithGuiIntegrationTest`) | `RC-13` `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
