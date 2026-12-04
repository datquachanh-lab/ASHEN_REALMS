# 08 – MÔ HÌNH TIẾN TRÌNH & KINH TẾ TÀI NGUYÊN (Lv 1 → Lv 50+)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Trạng thái:** `CONSENSUS` (`PROPOSED` / `PENDING_OWNER` — Hoàn toàn tương thích SQLite Schema v2 và M2.1 Option A)

---

## 1. Cập nhật Đề xuất `config/stats.yml` & Sửa lỗi `StatConfig.baseStatsForLevel`

### 1.1. Tách tăng trưởng `CRIT` khỏi 8 chỉ số còn lại (`DEC-01`)
Trong M2.1 `StatConfig.java` (dòng 169–181), `per-level-stat-growth` cộng đều vào cả `CRIT` (vốn kẹp `[0..100]`). Trong M2.2, `StatConfig` bắt buộc tách thành **2 khóa**:
- `per-level-stat-growth: 2.0` → áp dụng cho **8 chỉ số**: `STR, INT, VIT, AGI, DEX, WIS, DEF, RES`.
- `per-level-crit-growth: 0.10` → áp dụng riêng cho **`CRIT`** (`5.0%` ở Lv 1 → **`9.9%`** ở Lv 50 trước modifier Class/Gear). Nếu file `stats.yml` cũ thiếu khóa này, mặc định fallback `0.0` (bảo toàn `110/110` tests M2.1).
- Ngưng dùng block `base-stats` trùng lặp trong `config.yml` (`stats.yml` là nguồn chuẩn duy nhất).

### 1.2. Hệ số Scale Tài nguyên (`stats.yml` — `DEC-01`)
- `base-stats`: `10.0` cho 8 chỉ số, `crit: 5.0` (`PLACEHOLDER` tiếp tục giữ từ M1, `PENDING_OWNER`).
- `base-resources`: `hp: 100.0` *(Xem `OPT-01`: tùy chọn nâng lên `150.0` để giảm áp lực burst Lv 5)*, `mp: 50.0`, `sta: 100.0`, `poise: 50.0`.
- `scaling`:
  - `vit-to-hp: 10.0` (`+10 MaxHP` / 1 điểm `VIT`)
  - `wis-to-mp: 4.0` (`+4 MaxMP` / 1 điểm `WIS`, giữ ở `4.0` thay vì `5.0` để tránh lạm phát MP cuối game)
  - `agi-to-sta: 1.0` (`+1 MaxSTA` / 1 điểm `AGI`)
  - `def-to-poise: 1.5` (`+1.5 MaxPOISE` / 1 điểm `DEF`)

---

## 2. Đường cong Chỉ số & Tài nguyên theo 3 Mốc (`Human` + `TrackA_Naked`, `Calculated`)

| Mốc & Class | `Primary Stat` | `VIT / DEF / RES` | `CRIT%` | `MaxHP` | `MaxMP` | `MaxSTA` | `MaxPOISE` | `PhysEHP` (Human) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **Early (Lv 5)** — Vanguard | `STR 23.5` | `24.2 / 27.1 / 18.5` | `5.6%` | `392.2` | `122.0` | `128.0` | `126.7` | `462.9` |
| **Early (Lv 5)** — Arcanist | `INT 26.4` | `18.0 / 18.5 / 22.7` | `5.6%` | `266.0` | `204.0` | `118.0` | `69.3` | `298.9` |
| **Early (Lv 5)** — Ranger | `DEX 26.0` | `18.0 / 18.5 / 18.5` | `11.6%` | `266.0` | `122.0` | `151.9` | `69.3` | `298.9` |
| **Early (Lv 5)** — Warden | `WIS 25.3` | `23.5 / 18.5 / 27.1` | `5.6%` | `362.5` | `208.4` | `118.0` | `96.5` | `407.3` |
| **Late (Lv 50)** — Vanguard | `STR 124.3` | `127.7 / 138.2 / 111.2` | `10.2%` | `1,530.7` | `482.0` | `218.0` | `326.8` | `2,913.6` |
| **Late (Lv 50)** — Arcanist | `INT 134.4` | `108.0 / 111.2 / 125.4` | `10.2%` | `1,121.0` | `722.4` | `208.0` | `195.2` | `1,952.3` |
| **Late (Lv 50)** — Ranger | `DEX 132.2` | `108.0 / 111.2 / 111.2` | `16.2%` | `1,121.0` | `482.0` | `261.0` | `195.2` | `1,952.3` |
| **Late (Lv 50)** — Warden | `WIS 128.8` | `124.3 / 111.2 / 138.2` | `10.2%` | `1,421.1` | `726.3` | `208.0` | `249.5` | `2,474.6` |

---

## 3. Hồi phục Tài nguyên & Kinh tế Chi phí (`DEC-04`, `P5-06`)

### 3.1. Nhịp hồi phục Thụ động (Tương thích Option A 30s Dirty Flush)
- **Combat Tag:** `6.0s` sau khi gây hoặc nhận sát thương (hoặc thi triển kỹ năng chiến đấu).
- **Trong Giao tranh:**
  - `HP`: `0.0 / s` (chỉ hồi qua kỹ năng Warden / Guardian Bond).
  - `MP`: **`1.5 + 0.5% MaxMP / s`** (trễ **`2.5s`** sau khi tốn MP).
  - `STA`: **`8.0 + 2.5% MaxSTA / s`** (trễ **`1.2s`** sau Dodge / **`0.5s`** sau kỹ năng STA).
  - `POISE`: **`12% MaxPOISE / s`** (trễ `4.0s` sau khi trúng đòn; khi vỡ Poise tự hồi `100%` ngay sau `1.0s` Stagger).
- **Ngoài Giao tranh (OOC):** `HP 3.0%/s`, `MP 6.0%/s`, `STA 25 + 10%/s`, `POISE 25%/s`.
- **Vệ sinh Dirty-State (M2.1 Option A):** Vòng lặp regen tuyệt đối **không** gọi `ResourceManager.restore(...)` nếu `current >= max`, ngăn sinh hàng chờ `flushDirtyAsync()` giả cho người chơi đứng yên.

### 3.2. Công thức Chi phí Chống Spam Vô tận (`P5-06` + `#34`)
- **Kỹ năng `MP`:**
  $$\text{MPCost}(L) = \text{round}\left(\text{base} \times (1 + 0.030 \times (L - 1)) + 0.020 \times \max(0,\; \text{BaseClassMaxMP}(L) - 220)\right)$$
  *(Dùng **`BaseClassMaxMP` trước khi nhân Race** để không phạt thuế `+5% MaxMP` của `High Elf`, giúp High Elf luôn dư nhiều lượt cast hơn Human ở mọi mốc cấp.)*
- **Kỹ năng `STA`:** $\text{STACost}(L) = \text{round}(\text{base} \times (1 + 0.015 \times (L - 1)))$.
- **Dodge `STA`:** Cố định **`25.0 STA`** (`22.5` với `Umbrakin` Option B).
- **Kết quả Kiểm chứng Cạn kiệt (`T_OOM / T_OOS`, `Calculated`):**
  - Spam liên tục không dệt đòn đánh thường: **`STA` cạn sau `12.7s – 14.0s`** (cả Lv 5, Lv 25, Lv 50); **`MP` cạn sau `16.3s – 21.4s`** ở Mid/Late (`10.2s–12.0s` ở Early Lv 5). Không tồn tại vòng lặp tài nguyên vô tận (`100% PASS`).

---

## 4. Đường cong XP & Death Penalty (`CharacterManager`)

- **Death Penalty (`CONFIRMED` quy tắc):** Mất `10%` lượng XP đang giữ ở cấp hiện tại (`newXp = xp - round(xp * 0.10)`), **không tụt cấp** (`xp >= 0`).
- **XP Curve Đề xuất (`PENDING_OWNER`):** $\text{XpRequired}(L) = \text{round}(100 \times L^{1.65})$ (`Lv 1→2 = 100 XP`, `Lv 10→11 = 4,467`, `Lv 30→31 = 27,366`, `Lv 49→50 = 61,440`).
- **Tích hợp Persistence:** Thêm phương thức nguyên tử `applyDeathXpPenalty(UUID)` & `addXp(UUID, long)` trong `CharacterManager` (mutating trực tiếp entry trong `cache` trên worker và ghi qua `CharacterRepository.update`), giữ nguyên **100% SQLite Schema v2**.
