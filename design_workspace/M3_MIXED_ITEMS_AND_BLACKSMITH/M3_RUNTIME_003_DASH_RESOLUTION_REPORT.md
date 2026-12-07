# M3_RUNTIME_003_DASH_RESOLUTION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Incident `M3-RUNTIME-003`
> **Date:** 2026-12-06
> **Status:** `ROOT CAUSE FIXED & VERIFIED IN ADAPTER REGRESSION — REAL-CLIENT RETEST READY`

---

## 1. Root Cause & Source Evidence

- **Observed Symptom:** Owner không thể kích hoạt Dash (`F` hoặc nhấn đúp `Shift`) trong sandbox `127.0.0.1:25569` dù `AshenTester1` đã có Race `Drakari`, Class `Vanguard`, Level `50`, đủ `STA`.
- **Exact Root Cause (`PaperCombat.java:33-35, 127-128, 195-201` + `DodgeListener.java:42-46`):**
  1. `DodgeListener.eligible(Player p)` (`DodgeListener.java:44`) yêu cầu `combat.managed(p.getWorld())`.
  2. `PaperCombat.managed(World)` (`PaperCombat.java:195-201`) đọc `combat-worlds` từ `combat.yml`; nếu `combat-worlds` rỗng thì chỉ chấp nhận `world_nexus` hoặc `TOWER_WORLDS` (`floor_01_valthera .. floor_07_aurelion, world_eternal_nexus`).
  3. Sandbox Paper `1.21.4` mặc định spawn người chơi tại world **`"world"`** (`latest.log`: `at ([world]-53.5, 73.0, 162.5)`), và trước đó chưa có tệp `combat.yml` trong `.runtime_sandbox/m3_s4_sandbox/plugins/AshenRPG/`.
  4. Do đó `combat.managed(world)` trả về `false`, làm `DodgeListener.eligible` luôn từ chối Dash.

## 2. Fix & Telemetry Implemented

- **Sandbox Config:** Tạo `.runtime_sandbox/m3_s4_sandbox/plugins/AshenRPG/combat.yml` khai báo `combat-worlds` gồm `"world"` và 7 world của Eternal Tower, đồng thời bật `debug-telemetry: true` (chỉ dành cho sandbox; mặc định `false` trong `PaperCombat.debugTelemetry()`).
- **Diagnostic Telemetry ([DodgeListener.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/listeners/DodgeListener.java)):** Ghi log `[DashDebug]` một lần khi nhận input `swap`/`sneak` nếu `combat.debugTelemetry()` bật (không spam mỗi tick).
- **Regression Test ([M3RuntimeIntegrationHardeningTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/listeners/M3RuntimeIntegrationHardeningTest.java)):** Xác minh `PaperCombat.managedWorld` (giữ nguyên contract cũ khi `combat-worlds` rỗng), `SkillHotbar.swap`, `DodgeMovement.apply` (`-25.0 STA`, `0.40s` i-frames), và `CombatLife.pressShift` double-tap.

## 3. Before / After & Remaining Verification

- **Before:** Nhấn `F` / đúp `Shift` trong `"world"` bị chặn im lặng bởi `combat.managed("world") == false`.
- **After:** `"world"` được cấu hình trong `combat.yml` (`combat-worlds`), Dash kích hoạt đầy đủ qua `F` và đúp `Shift` với `[DashDebug]` telemetry.
- **Remaining Verification:** Owner retest thực tế trên client 1.21.4 tại `127.0.0.1:25569`.
