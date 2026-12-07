# M3_INPUT_AND_CONTROL_GUIDE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Sandbox Playtest Controls (`AshenTester1`: Drakari / Vanguard)
> **Source Basis:** `DodgeListener.java`, `SkillHotbar.java`, `PaperSkills.java`, `config/skills.yml`, `AshenCommand.java`
> **Date:** 2026-12-06

---

## 1. Bảng Phím & Thao Tác Kích Hoạt Thực Tế (`AshenTester1`)

| Hotbar Slot / Action | Key / Click | Skill ID (`Vanguard` + `Drakari`) | Cost | Cooldown | Ghi chú từ Source |
|---|---|---|---|---|---|
| **Dash / Dodge** | **`F`** *(Swap Hand)* hoặc **Nhấn đúp `Shift`** trong `300ms` | `DodgeMovement` | `25.0 STA` (`22.5 STA` cho Umbrakin) | `1.20s` (sàn `1.10s`) | Phải đứng trong world có trong `combat-worlds` và cầm Slot `1..7` |
| **Slot 1** (Index `0`) | **Left-Click** *(Chuột trái)* | `basic_vanguard` | `0` | `1.00s` | `SkillHotbar.Input.admit`: Slot 1 bắt buộc `left = true` |
| **Slot 2** (Index `1`) | **Right-Click** *(Chuột phải)* | `shield_bash` | `18 STA` | `7.00s` | `SkillHotbar.Input.admit`: Slot 2–7 bắt buộc **Right-Click** (`left = false`) |
| **Slot 3** (Index `2`) | **Right-Click** *(Chuột phải)* | `heavy_strike` | `26 STA` | `9.00s` | Melee heavy strike |
| **Slot 4** (Index `3`) | **Right-Click** *(Chuột phải)* | `iron_wall` | `22 MP` | `18.00s` | Defensive DR buff |
| **Slot 5** (Index `4`) | **Right-Click** *(Chuột phải)* | `counter_stance` | `18 STA` | `12.00s` | Parry / counter window |
| **Slot 6** (Index `5`) | **Right-Click** *(Chuột phải)* | `dragon_roar` *(Drakari Race Skill)* | `15 STA` | `24.00s` | Cast `0.35s`, adaptive stat |
| **Slot 7** (Index `6`) | **Right-Click** *(Chuột phải)* | `unbreakable` *(Vanguard Ultimate)* | `MP/STA` | Ultimate CD | Ultimate skill |

---

## 2. Lệnh Kiểm Tra Trong Game

- `/ashen profile` (hoặc `/arpg profile`) — Xem Race, Class, Level, Gold, HP/MP/STA/Poise và chỉ số thực tế sau khi cộng Equipment + Set Bonus + Runes.
- `/ashen blacksmith` (hoặc `/arpg blacksmith`) — Mở GUI Lò Rèn 6 tab:
  1. `CRAFT_T1`: Click chọn món (hiển thị 18 công thức) -> click **Cái Đe** (`slot 40`) để rèn.
  2. `TIER_UPGRADE`: Click chọn món đang mặc -> click **Bàn Rèn** (`slot 40`).
  3. `REPAIR`: Click chọn món hỏng -> click **Đá Mài** (`slot 40`).
  4. `RUNE_INFUSION`: Click chọn món + chọn Rune -> click **Bàn Phù Phép** (`slot 40`).
  5. `STONE_FUSION`: Click chọn tier đá `T1..T6` -> click **Cụm Thạch Anh Tím** (`slot 40`).
  6. `STAT_PREVIEW`: Click chọn món để xem trước chỉ số tier kế tiếp (non-mutating).
- `/ashen admin info AshenTester1` — Kiểm tra thông tin chi tiết nhân vật (quyền `op` / `ashenrpg.admin`).
