# M3_RUNTIME_002_RESOLUTION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Incident:** `M3-RUNTIME-002` — Crafting T1 click in `/ashen blacksmith` produced no item, no gold debit, no ledger entry, and no feedback
> **Date:** 2026-12-06
> **Status:** `ROOT CAUSE FIXED & VERIFIED IN ADAPTER/DB REGRESSION — REAL-CLIENT RETEST READY`

---

## 1. Preserved Runtime Evidence (Phase 1)

- **Evidence Backup:** `.backups/m3_runtime_002_evidence_20261206_083716/{latest.log, ashen_realms.db}`
- **`latest.log`:** `AshenTester1` (`c7f9d343-b29f-3ace-8933-77b48e5cbc0d`) logged in cleanly (`08:29:16`) and executed `/ashen blacksmith` 4 times (`08:30:23`, `08:31:25`, `08:32:41`, `08:33:45`) with **0** exceptions or transaction logs.
- **Sandbox SQLite DB (`ashen_realms.db`):**
  - `players`: `gold = 10000000`, `race = drakari`, `player_class = vanguard`, `level = 50`, `tutorial_completed = 1`.
  - `material_balances`: `27` rows (`10..1000`).
  - `item_instances`: `12` rows (unchanged).
  - `item_tx_ledger`: **`[]` (`0` rows)** — confirming the click never reached `TransactionCoordinator`.

---

## 2. Exact Root Cause & Source Evidence (Phase 2)

1. **Primary Root Cause (`BlacksmithGui.java` + `BlacksmithMenuListener.java`):**
   - In `BlacksmithGui.handleClick(...)` (previously lines `233` & `247`), clicking any Tab or any recipe/item/rune/fusion icon called `player.openInventory(buildInventory(player, state))`.
   - In Paper/Bukkit, calling `player.openInventory(newInv)` while an inventory is already open **synchronously fires `InventoryCloseEvent`** on the previous `AshenGuiHolder(BLACKSMITH)` inventory.
   - `BlacksmithMenuListener.onInventoryClose(...)` (`BlacksmithMenuListener.java:65-71`) called `blacksmithGui.onClose(player.getUniqueId())`, which executed `sessions.remove(uuid)` (`BlacksmithGui.java:206`).
   - Consequently, clicking a recipe **deleted the player's `SessionState`**, so the subsequent click on `ACTION_SLOT` (`slot 40`) hit `if (state == null) { return; }` (`BlacksmithGui.java:221`) and **failed silently** without invoking `TransactionCoordinator` or sending feedback.
2. **Additional Integration Gaps Found & Fixed:**
   - **Off-Main-Thread Delivery:** `deliverCraftedItem` previously mutated `PlayerInventory` directly from `ashen-db-worker`. Now dispatches synchronously to the Paper main thread when `!Bukkit.isPrimaryThread()`.
   - **14 vs 18 Recipe Slot Overflow:** `CONTENT_SLOTS` previously had `14` slots, hiding `4` of the `18` T1 recipes. Expanded to `21` slots (`10..16`, `19..25`, `28..34`).
   - **Reconciliation Double-Return Edge Case (`TransactionCoordinator.java:345`):** Added `if (deliveredTxIds.contains(record.txId())) continue;` so `reconcilePendingDeliveries` never re-scans a transaction just delivered in the pending pass.
   - **Usability (Phase 8):** Resolved `MaterialDefinition::displayName` in `CRAFT_T1` lore instead of raw `mat_floor_01`, added `ItemFlag.HIDE_ATTRIBUTES` / `HIDE_ENCHANTS` / `HIDE_ADDITIONAL_TOOLTIP` to delivered items, and added clear selection + feedback lore on `ACTION_SLOT` across all 6 tabs.

---

## 3. Changed Files

- [BlacksmithGui.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/gui/BlacksmithGui.java) — In-place `refreshView` (`populateInventory`), `suppressingClose` guard, session recovery (no silent return), `[BlacksmithTx]` telemetry, main-thread `deliverCraftedItemOnMainThread` with `HIDE_ATTRIBUTES`, 21-slot `CONTENT_SLOTS`, display-name materials, and 6-tab `ACTION_SLOT` feedback.
- [TransactionCoordinator.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/crafting/TransactionCoordinator.java) — Skip `deliveredTxIds` in `findDeliveredByOwner` pass.
- [BlacksmithGuiIntegrationTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/gui/BlacksmithGuiIntegrationTest.java) — Added adapter & end-to-end 6-tab SQLite V3 integration regression suite.

---

## 4. Verification, Packaging & Protected Artifacts

- **Full Regression (`mvn clean package`):** `BUILD_EXIT_CODE=0`, **`702/702 PASS`** across **`68` suites** (`700` baseline + `2` new GUI integration tests; `0` fail, `0` error, `0` skip, `DIFF=0`).
- **Candidate JAR (`target/AshenRPG.jar`):**
  - SHA-256: `7419799B9503AE14BED502C44656ACF61F7C23155C04018509DA1311ADFD96FB`
  - Size / ZIP: `15,158,378` bytes, `550` entries, `CRC_ERRORS=0`, `TEST_OVERLAP=0`.
- **Protected Artifacts (`UNCHANGED`):**
  - `git log -n 1`: `f150f01` (`m2.2-wp03-complete`, no Git mutation).
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`.
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`.
- **Remaining Real-Client Verification:** `RC-02..RC-23` and `RC-19A/19B` remain `NOT EXECUTED — AWAITING OWNER PLAYTEST` in [M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md).
