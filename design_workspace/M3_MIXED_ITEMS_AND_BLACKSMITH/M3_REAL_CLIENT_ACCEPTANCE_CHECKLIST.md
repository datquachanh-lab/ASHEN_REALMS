# M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Sandbox Target:** `.runtime_sandbox/m3_s4_sandbox/` (`127.0.0.1:25569`, Paper `1.21.4`, `online-mode=false`, tester `AshenTester1`, `localhost`-only)
> **Overall Status:** `FIXTURE READY — AWAITING OWNER PLAYTEST` (Infrastructure & `RC-01` verified; `RC-02..RC-23` & `RC-19A/19B` `NOT EXECUTED — AWAITING OWNER PLAYTEST`)

---

## 1. Verified Pre-Playtest Infrastructure & Initial Client Evidence

| Check | Status | Evidence |
|---|---|---|
| Paper `1.21.4` Startup & `localhost`-only binding | `PASS` | `server-ip=127.0.0.1`, `server-port=25569`, `AshenRPG` `974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154` |
| `AshenRPG` Plugin Enabled & SQLite Schema V3 | `PASS` | `AshenRPG v1.0.0-SNAPSHOT enabled successfully.`, `SCHEMA=[1, 2, 3]`, `INTEGRITY=ok` |
| Runtime YAML 7-World Sync | `PASS` | `items.yml` (`floor: 1..7`), `runes.yml`, `recipes.yml`, `enhancement.yml` match `src/main/resources/config/` SHA-256 |
| Real-Client Connection & `AshenTester1` Fixture | `PASS` | `uuid=c7f9d343-b29f-3ace-8933-77b48e5cbc0d`, `race=drakari`, `class=vanguard`, `level=50`, `gold=10,000,000`, `unlocked_floors=[1..7]`, `14` mats × `1000`, `7` stones × `1000`, `6` runes × `10`, `12` items, `7` equipped, `pity_state` seeded |

---

## 2. Sandbox Control Commands

Chạy từ thư mục gốc workspace (KHÔNG chạm `server/` hay `test_runtime_server/`):

```powershell
# Re-seed idempotent fixture (an toàn chạy lại, không nhân bản item)
powershell -ExecutionPolicy Bypass -File .runtime_sandbox/m3_s4_sandbox/seed_m3_sandbox_fixtures.ps1

# Khởi động Paper 1.21.4 sandbox tại 127.0.0.1:25569
powershell -ExecutionPolicy Bypass -File .runtime_sandbox/m3_s4_sandbox/start_m3_sandbox.ps1

# Dừng sandbox sạch khi hoàn tất
powershell -ExecutionPolicy Bypass -File .runtime_sandbox/m3_s4_sandbox/stop_m3_sandbox.ps1
```

---

## 3. Blacksmith GUI & Real-Client Playtest Scenarios (`RC-01..RC-23`)

| ID | Tab / Flow | Hướng dẫn thao tác cụ thể cho Owner | Expected Result | Status |
|---|---|---|---|---|
| `RC-01` | Open GUI | Đăng nhập `AshenTester1` vào `127.0.0.1:25569`, chạy `/ashen blacksmith` (hoặc `/arpg blacksmith`) | Mở GUI có đủ 6 tab: `CRAFT_T1`, `TIER_UPGRADE`, `REPAIR`, `RUNE_INFUSION`, `STONE_FUSION`, `STAT_PREVIEW` | `PASS` *(Verified by Owner initial client session)* |
| `RC-02` | `CRAFT_T1` | Chọn tab `CRAFT_T1`, bấm craft `Ashen Greatsword` (`wpn_vanguard_greatsword`, tốn `4 mat_floor_01 + 2 mat_floor_02 + 150g`) | Trừ đúng `4/2` nguyên liệu + `150g`; nhận đúng 1 `ItemStack` `[T1]` trong inventory | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-03` | `CRAFT_T1` | Chọn công thức hoặc tạo tình huống thiếu material/gold (hoặc dùng `/ashen admin` test user mới) | Từ chối sạch, không trừ vật liệu/gold, không phát sinh item | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-04` | `TIER_UPGRADE` | Đặt vũ khí `[T1]` mới craft vào tab `TIER_UPGRADE`, bấm nâng cấp `T1 -> T2` (`stone_t1` + `200g`) | Thành công (85%) hoặc tăng pity counter; tiêu hao đúng `2 stone_t1 + 200g` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-05` | `TIER_UPGRADE` | Với `pity_state` đã seed sẵn (`target_tier=2: fail_count=2`, `target_tier=3: fail_count=3`), thực hiện nâng cấp khi chạm ngưỡng pity (`3` hoặc `4`) | Lần chạm ngưỡng pity thành công 100% và reset pity counter của tier đó về `0` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-06` | `TIER_UPGRADE` | Đặt vũ khí `T7` (`wpn_vanguard_warhammer`) vào tab `TIER_UPGRADE` | Bị chặn ở `MAX TIER (T7)`, không trừ stone/gold | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-07` | `REPAIR` | Đặt món hỏng (`durability = 0/110`) vào tab `REPAIR`, bấm sửa | Trừ đúng gold (`10 + 110 * 2 = 230g`), phục hồi `110/110` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-08` | `REPAIR` | Đặt món đang full durability vào tab `REPAIR` | Từ chối sạch, không trừ gold | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-09` | `RUNE_INFUSION` | Tab `RUNE_INFUSION`: mở khóa socket (`250g`), khảm Rune (`300g`, 75% thành công; nếu fail đánh dấu `BROKEN`) | Unlock/infuse đúng chi phí; khi fail hiển thị `BROKEN` socket đúng quy tắc | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-10` | `RUNE_INFUSION` | Dùng vũ khí có `broken_sockets = 1` (`wpn_vanguard_longsword` T3), bấm sửa Broken Socket (`500g`) | Trừ `500g`, `broken_sockets` về `0`, cho phép khảm lại rune | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-11` | `STONE_FUSION` | Tab `STONE_FUSION`: chọn `stone_t1` -> ghép 5:1 lên `stone_t2` (`100g`) | `stone_t1` giảm `5` (`1000 -> 995`), `stone_t2` tăng `1` (`1000 -> 1001`), gold giảm `100g` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-12` | `STONE_FUSION` | Thử chọn `stone_t7` trong `STONE_FUSION` | Bị chặn ở `max-tier: T7`, không trừ stone/gold | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-13` | `STAT_PREVIEW` | Mở tab `STAT_PREVIEW` khi đang mặc bộ `ashen_sentinel_set` + vũ khí `T7` | Hiển thị đúng tier, rarity, durability, sockets, rune bonuses, set bonus `2/4/6` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-14` | Inventory/Click Guard | Thử Shift-click / double-click / kéo item vào các ô nút GUI | Không duplicate item, không kẹt item trong GUI, đóng GUI (`ESC`) trả item an toàn | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-15` | Equipment & Class Gate | Thử trang bị vũ khí khác class (nếu có item Arcanist/Ranger/Warden) | Bị chặn theo `CLASS_BOUND`, không cộng Weapon Power/stats | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-16` | Equipment & Set Bonus | Mặc đủ 2 -> 4 -> 6 mảnh `ashen_sentinel_set` + Ring + Amulet, đối chiếu `/ashen profile` | Chỉ số `DEF`, `VIT`, `STR`, `RES`, `CRIT` tăng đúng mốc `2/4/6` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-17` | Durability & Death Penalty | Cho nhân vật chết khi đang trang bị giáp/vũ khí | Durability giảm 10%; item về `0` durability không còn cộng stats | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-18` | Persistence & Relog | Thoát server (`Disconnect`) rồi vào lại `127.0.0.1:25569` | Toàn bộ Gold, Level 50, Drakari/Vanguard, materials, stones, runes, items giữ nguyên 100% | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-20` | **Full-Bag Pending Delivery** | Lấp đầy 36 ô túi đồ (ví dụ đá cuội/đất), vào `CRAFT_T1` bấm craft 1 món; sau đó vứt bớt 1 ô trống rồi mở lại `/ashen blacksmith` hoặc relog | Lúc túi đầy: trừ material/gold, giữ trạng thái pending; khi có 1 ô trống & mở lại GUI/relog -> nhận đúng 1 item | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-21` | **Delivery / Ack / Save Reconciliation** | Ngay sau khi craft thành công, thoát nhanh hoặc chạy `stop_m3_sandbox.ps1` rồi `start_m3_sandbox.ps1` và vào lại | Không double debit gold/materials, không duplicate item, không mất item đã craft | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-22` | **Runtime Reconnect & Server Restart** | Chết 1 lần trước restart (`-10%` durability), chạy `stop_m3_sandbox.ps1` -> `start_m3_sandbox.ps1`, vào lại và chết lần 2 | Lần chết cũ không trừ lại; lần chết mới sau restart trừ đúng 10% durability | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-23` | **Before/After Stat & Equipment Evidence** | Chạy `/ashen profile` (và mở tab `STAT_PREVIEW` trong `/ashen blacksmith` hoặc `/ashen admin info AshenTester1`) trước & sau khi tháo/mặc vũ khí `T1 -> T4 -> T7` + Set `6` mảnh | Ghi lại giá trị `HP/MP/STA`, `STR/DEF/VIT/RES/CRIT` before/after khớp `StatManager` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |

---

## 4. Tách biệt Visual Acceptance (Vanilla Placeholder vs Custom 3D Rendering)

> [!IMPORTANT]
> Không yêu cầu Owner làm lại bất kỳ model 3D nào đã **LOCK**.

| ID | Category | Scope | Expected Result | Status |
|---|---|---|---|---|
| `RC-19A` | **Vanilla Placeholder Acceptance** | Chạy không resource pack: kiểm tra `placeholderKey` (`IRON_SWORD`, `BLAZE_ROD`, `BOW`, `MACE`, `IRON_HELMET..BOOTS`, `GOLD_NUGGET`, `EMERALD`) | Mọi item, đá, nguyên liệu, rune hiển thị đúng icon Vanilla, tên và lore `[T1]..[T7]`, không có `AIR` | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
| `RC-19B` | **Custom 3D Rendering Acceptance** | Khi nạp resource pack chứa các model từ 3 thư mục Google Drive đã LOCK (`modelKey`, `armorLayerKey`, UI `#49352D`) | Custom model vũ khí, giáp equipped layer, rune/stone/material icons và UI chrome hiển thị đúng trên client 1.21.4 | `NOT EXECUTED — AWAITING OWNER PLAYTEST` |
