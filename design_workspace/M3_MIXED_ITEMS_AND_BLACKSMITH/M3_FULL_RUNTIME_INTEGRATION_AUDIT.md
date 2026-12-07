# M3_FULL_RUNTIME_INTEGRATION_AUDIT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Scope:** End-to-End Integration Audit across M1, M2.1, M2.2, WP-01..WP-06, WP-03, and M3

---

## 1. Incident Register & Resolutions

| Incident | Root Cause | Fix & Evidence | Status |
|---|---|---|---|
| `M3-RUNTIME-001` | Stale runtime `items.yml` with `floor: 8..14` | Synced `src/main/resources/config/*.yml` (`7` worlds × `2` = `14` materials, `floor: 1..7`) | `FIXED & VERIFIED` |
| `M3-RUNTIME-002` | `BlacksmithGui.handleClick` called `player.openInventory(...)`, firing `InventoryCloseEvent` -> `sessions.remove(uuid)` -> silent `state == null` return on `ACTION_SLOT` | In-place `refreshView` (`populateInventory`), `suppressingClose`, main-thread delivery, 21-slot `CONTENT_SLOTS`, `[BlacksmithTx]` telemetry ([M3_RUNTIME_002_RESOLUTION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_RUNTIME_002_RESOLUTION_REPORT.md)) | `FIXED (ADAPTER PASS) — REAL-CLIENT RETEST READY` |
| `M3-RUNTIME-003` | Sandbox `"world"` not in `PaperCombat.TOWER_WORLDS` and no `combat.yml` present -> `combat.managed("world") == false` blocked `DodgeListener` | Created `.runtime_sandbox/m3_s4_sandbox/plugins/AshenRPG/combat.yml` with `combat-worlds` including `"world"` & `debug-telemetry: true` ([M3_RUNTIME_003_DASH_RESOLUTION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_RUNTIME_003_DASH_RESOLUTION_REPORT.md)) | `FIXED (ADAPTER PASS) — REAL-CLIENT RETEST READY` |
| `M3-RUNTIME-004` | (A) Same missing `combat.yml` blocked `PaperSkills.input`; (B) `PlayerConnectionListener` never called `EquipmentManager.loadFromDatabase` on join or `invalidate` on quit | Added `combat.yml`, wired `EquipmentManager.loadFromDatabase` into `PlayerConnectionListener.completeJoinAsync` & `invalidate` on quit, plus `[SkillDebug]` telemetry ([M3_RUNTIME_004_SKILL_RESOLUTION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_RUNTIME_004_SKILL_RESOLUTION_REPORT.md)) | `FIXED (ADAPTER PASS) — REAL-CLIENT RETEST READY` |

---

## 2. Listener & Subsystem Routing Audit

- **`AshenRPG.onEnable()`:** Registers `PlayerConnectionListener` (with `EquipmentManager` join hydration), `GuiListener`, `BlacksmithMenuListener`, `PaperCombat` (`DeathPenaltyListener`, `CombatDamageListener`, `DodgeListener`), `PaperSkills` (`SkillInventoryListener`, `PaperSkills`), `PaperHudBridge`, and `AshenCommand` (`/ashen`, `/arpg`).
- **`PaperCombat` & `DodgeListener`:** `F` swap (`PlayerSwapHandItemsEvent`) + double-`Shift` (`PlayerToggleSneakEvent`) on Slots `1..7` in managed worlds (`combat.yml`).
- **`PaperSkills` & `SkillHotbar`:** Slot 1 (`Left-Click` Basic Attack / `WeaponPowerBridge`), Slots 2–5 (`Right-Click` Class Skills), Slot 6 (`Right-Click` Race Skill `dragon_roar`), Slot 7 (`Right-Click` Ultimate `unbreakable`).
- **`BlacksmithGui` & `BlacksmithMenuListener`:** All 6 tabs (`CRAFT_T1`, `TIER_UPGRADE`, `REPAIR`, `RUNE_INFUSION`, `STONE_FUSION`, `STAT_PREVIEW`) verified against SQLite V3.
