# M3_RUNTIME_004_SKILL_RESOLUTION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Incident `M3-RUNTIME-004`
> **Date:** 2026-12-06
> **Status:** `ROOT CAUSES FIXED & VERIFIED IN ADAPTER/DB REGRESSION — REAL-CLIENT RETEST READY`

---

## 1. Root Causes & Source Evidence

1. **Root Cause A — Sandbox `"world"` not managed (`PaperSkills.java:247` & `PaperCombat.java:195-201`):**
   - `PaperSkills.input(Player p, boolean left, boolean mainHand)` (`PaperSkills.java:247`) kiểm tra `if(index>=7 || !combat.managed(p.getWorld())) return marked;`.
   - Do sandbox thiếu `combat.yml`, world `"world"` không nằm trong `TOWER_WORLDS`, khiến toàn bộ Basic Attack (Slot 1), Class Skills (Slots 2–5), Race Skill (Slot 6), và Ultimate (Slot 7) bị chặn hoàn toàn.
2. **Root Cause B — `EquipmentManager` never hydrated from SQLite V3 on Join (`PlayerConnectionListener.java` & `EquipmentManager.java:171`):**
   - `EquipmentManager.loadFromDatabase(...)` tồn tại ở `EquipmentManager.java:171`, nhưng `PlayerConnectionListener.completeJoinAsync(...)` chưa từng gọi khi người chơi đăng nhập, và `onPlayerQuit` chưa gọi `equipmentManager.invalidate(uuid)`.
   - Hệ quả: Khi `AshenTester1` đăng nhập, `EquipmentManager` trong RAM rỗng (`0` món), làm `StatManager` thiếu toàn bộ chỉ số từ 7 món trang bị + Set Bonus + Runes, `WeaponPowerBridge` rơi về `UNEQUIPPED` thay vì `T7` Warhammer (`EQUIPPED_VALID`), và các tab `TIER_UPGRADE`/`REPAIR`/`RUNE_INFUSION`/`STAT_PREVIEW` không thấy trang bị đang mặc.

## 2. Fixes & Telemetry Implemented

- **Sandbox `combat.yml`:** Bật `"world"` trong `combat-worlds` và `debug-telemetry: true` tại `.runtime_sandbox/m3_s4_sandbox/plugins/AshenRPG/combat.yml`.
- **Equipment Join Hydration & Quit Cleanup:**
  - Cập nhật [AshenRPG.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/AshenRPG.java) và [PlayerConnectionListener.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java) để nạp `equipmentManager.loadFromDatabase(conn, equipmentRepository, itemRepository, uuid)` trước `statManager.recalculate(data, joinEpoch)` và invalidate sạch khi quit/session invalidated.
- **Diagnostic Telemetry ([PaperSkills.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java)):** Ghi `[SkillDebug]` một lần theo từng thao tác input khi `combat.debugTelemetry()` bật (`WORLD_NOT_MANAGED`, `SLOT_OUT_OF_RANGE`, `NOT_READY_OR_STAGGERED`, `skill`, `matches`, `accepted`).
- **Regression Test ([M3RuntimeIntegrationHardeningTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/listeners/M3RuntimeIntegrationHardeningTest.java)):** Xác minh join hydration từ SQLite V3, `WeaponPowerBridge.resolve` trả `EQUIPPED_VALID`, và đủ 7 slot Hotbar (`Left-Click` slot 1, `Right-Click` slots 2–7) cho `Drakari` + `Vanguard`.

## 3. Remaining Verification

- Owner retest thực tế Slot 1 (Left-Click), Slots 2–7 (Right-Click), và `/ashen profile` trên `127.0.0.1:25569`.
