# M3_UX_02_HUD_AND_SKILL_HOTBAR.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06

---

## 1. `WP-UX01` — High Fantasy RPG HUD (`PaperHudBridge` + `ActionBarFormatter`)

- Đọc realtime từ `HudSnapshotCollector` (`ResourceManager`, `CombatLife.Status`, `CastArbiter`), **không** thay đổi công thức resource M2.2.
- Hiển thị trên ActionBar: `HP/MaxHP (+Shield)`, `MP/MaxMP`, `STA/MaxSTA`, `POISE/MaxPOISE`, **Dash status** (`Sẵn sàng | Xs`), và `CAST` / `CD` / `STAGGER` / `IFRAME`.
- Khả năng căn chỉnh pixel & glyph width sẽ được kiểm chứng trong **Proto-2 (`M3_UX_13`)** ở GUI Scale `2 / 3 / 4`.

---

## 2. `WP-UX02` — Skill Hotbar (Giữ nguyên Slot `1..7` & Input Bindings)

- **Tuyệt đối giữ nguyên Slot `1..7` (`index 0..6`), không tự ý chiếm Slot `8/9`.**
- **Cooldown Display:** Dùng `UseCooldownComponent` (`setCooldownGroup`, đã có ở `PaperHotbar.java:112-115`) đọc từ `CastArbiter.peekCooldownView` / `tutorialCd`, **tuyệt đối KHÔNG dùng stack count** vì `PaperHotbar.matches` (`line 81`) yêu cầu `stack.getAmount() == 1`.
- **Priority của 7 Visual States (cao -> thấp):**
  1. `DISABLED` (`Stagger` / `Stun` / `Safe-zone` / chưa chọn Class)
  2. `CASTING` (đang tụ lực `cast-time-sec > 0`)
  3. `COOLDOWN` (`activeSkillRemainingNanos > 0`)
  4. `INSUFFICIENT_RESOURCE` (thiếu `MP` hoặc `STA` so với `SkillCostCalculator`)
  5. `ULTIMATE_READY` (chỉ áp dụng Slot 7 khi `READY`)
  6. `SELECTED` (đang cầm slot đó trên tay)
  7. `READY`

### Danh mục `31` Skill ID thực tế từ `src/main/resources/config/skills.yml` (Không invent ID)

- **Vanguard (`6`):** `basic_vanguard` (1), `shield_bash` (2), `heavy_strike` (3), `iron_wall` (4), `counter_stance` (5), `unbreakable` (7)
- **Arcanist (`6`):** `basic_arcanist` (1), `arcane_bolt` (2), `flame_burst` (3), `frost_nova` (4), `arcane_shield` (5), `meteor_fall` (7)
- **Ranger (`6`):** `basic_ranger` (1), `precise_shot` (2), `rapid_volley` (3), `hunter_trap` (4), `shadow_step` (5), `rain_of_arrows` (7)
- **Warden (`6`):** `basic_warden` (1), `healing_light` (2), `sacred_shield` (3), `purifying_wave` (4), `guardian_bond` (5), `divine_sanctuary` (7)
- **7 Races (Slot 6):** `human_resolve` (`human`), `elven_focus` (`high_elf`), `mountain_stance` (`dwarf`), `dragon_roar` (`drakari`), `predator_instinct` (`beastfolk`), `veil_of_shadow` (`umbrakin`), `celestial_blessing` (`seraphim`).
