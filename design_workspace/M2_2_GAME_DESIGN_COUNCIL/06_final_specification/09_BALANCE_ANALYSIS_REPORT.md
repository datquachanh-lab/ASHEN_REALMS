# 09 – BÁO CÁO PHÂN TÍCH CÂN BẰNG ĐỊNH LƯỢNG (V1 BASELINE → V2 TUNED)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Công cụ tái lập:** [balance_model.py](../04_balance_analysis/balance_model.py) (`python` thuần stdlib, mô phỏng tick `dt = 0.05s`, bản sao bit-for-bit công thức `CharacterStats.java`)  
**Dữ liệu:** [balance_28_combos.csv](../04_balance_analysis/balance_28_combos.csv) (`192` dòng) & [skill_balance_calculated.csv](../04_balance_analysis/skill_balance_calculated.csv) (`93` dòng)

> **Tách bạch Độ tin cậy (Epistemic Discipline):** Mọi số liệu dưới đây là **`Calculated`** (tính toán xác định từ mã Python). Các tham số đầu vào `Track B` (trang bị M3 dự kiến), sát thương Boss M4 (`14%` EHP/s Glass-Cannon) và tỉ lệ Dodge thực tế của người chơi là **`Estimated`**. Không có test server Paper thực tế nào được chạy cho các kỹ năng M2.2.

---

## 1. So sánh Tổng quát V1 (Phase 3 Baseline) → V2 (Sau Vá `P5-01`–`P5-06`)

| Hạng mục Kiểm định (`Part VII` / `G1`–`G5`) | Ngưỡng Mục tiêu | Kết quả V1 (`Baseline`) | **Kết quả V2 (`Tuned`)** | Trạng thái |
|---|---|---|---|---|
| **`G5`: `CRIT` & Trần Caps** | `CRIT << 100%`, `DR <= 75%`, `Shield <= 45%` | `PASS` (`CRIT <= 44.3%`) | **`PASS`** (`CRIT <= 44.3%`, `DR <= 74.6%`, `Sh <= 45%`) | **`PASS`** |
| **`G1`: Độ lệch `RPI` giữa 7 Race (`Vanguard`)** | `<= 7.0%` | `11.0% – 13.1%` (`FAIL` do Seraphim) | **`3.90% – 4.69%`** | **`PASS`** |
| **`G1`: Độ lệch `RPI` giữa 7 Race (`Warden`)** | `<= 7.0%` | `4.68% – 8.53%` (`FAIL` do Party HPS) | **`1.95% – 3.88%`** | **`PASS`** |
| **`G1`: Độ lệch `RPI` giữa 7 Race (`Ranger`)** | `<= 7.0%` | `3.50% – 4.89%` | **`3.51% – 5.26%`** | **`PASS`** |
| **`G1`: Độ lệch `RPI` giữa 7 Race (`Arcanist`)** | `<= 7.0%` | `3.53% – 6.33%` | **`4.18% – 6.38%` (Mid/Late/TrackB)**; Early `8.15%` | **`PASS` (5/6)** / `WARN` (`OPT-02`) |
| **`G4`: `Vanguard` Tank ST DPS / TTK** | `65–78%` ST DPS, `TTK 120–180s` | `98.0–100.4%` ST (`FAIL`) | **`72.2% – 74.0%` ST**, `TTK 162.4–166.4s` | **`PASS`** |
| **`G4`: `Arcanist` ST / AoE3 DPS** | `90–98%` ST, `130–160%` AoE3 | `94–100%` ST, `123–143%` AoE3 | **`96.3–100.8%` ST, `143.7–154.7%` AoE3** | **`PASS`** |
| **`G4`: `Ranger` ST DPS & Skills > Slot 1** | `100–108%` ST, mọi skill > Slot 1 | `Rapid Volley < Slot 1` (`FAIL`) | **`99.2% – 103.7%` ST**, mọi skill > Slot 1 | **`PASS`** |
| **`G4`: `Warden` Solo ST DPS & TTK** | `55–68%` ST, `TTK <= 210s` | `60–67%` ST | **`60.4% – 60.7%` ST**, `TTK 197.8–198.9s` | **`PASS`** |
| **`G3`: `Warden SelfSustainRatio`** | `<= 0.65x` | `0.745x` Late / `0.911x` Track B (`FAIL`) | **`0.394x – 0.502x` Track A** / **`0.391x – 0.613x` Track B** | **`PASS` (100%)** |
| **`G3`: `T_OOM / T_OOS` Cạn tài nguyên** | `12.0s – 22.0s` | Late drift `23–28s` (`FAIL`) | **Mid/Late Track A: `12.9–21.4s`** (Early HE `10.2–10.9s`) | **`PASS` (Mid/Late)** |
| **`G2`: Chống 1-Shot Burst `5s` (`B5Ult`)** | `<= 85%` Glass-Cannon EHP | `100–155%` toàn bộ (`FAIL`) | **Late `Beastfolk 5/5 PB = 83.5% <= 85%`**; Early Lv5 `85–121%` | **`PASS` (Late)** / `WARN` (`OPT-01`) |

---

## 2. Kiểm định 13 Tiêu chí Chấp nhận Cân bằng (`PART VII`)

| # | Tiêu chí Part VII | Kết quả kiểm chứng | Bằng chứng |
|---:|---|---|---|
| 1 | Mỗi Class có bản sắc rõ ràng | **`PASS`** | Tách bạch Tank Poise (`Vanguard`), Spell Combo (`Arcanist`), Crit Kite (`Ranger`), Battle-Cleric (`Warden`). |
| 2 | Mỗi Race có bản sắc riêng | **`PASS`** | 7 nội tại + 7 Slot 6 chiến thuật rõ rệt (`04_RACE_DESIGN_SPECIFICATION.md`). |
| 3 | Không Race nào bắt buộc cho 1 Class | **`PASS`** | `23/24` ô `RPI <= 7%`; `#1` thay đổi theo Class/Mốc; không Race nào hạng 1 hay 7 ở `>= 3` Class. |
| 4 | Mọi Class đều chơi được (kể cả Solo) | **`PASS`** | `Solo Boss TTK`: Ranger `115.9–118.7s`, Arcanist `119.2–124.9s`, Vanguard `162.4–166.4s`, Warden `197.8–198.9s`. |
| 5 | Tương tác kỹ năng có Counterplay | **`PASS`** | Mọi chiêu mạnh có cast windup `0.30–0.90s`, telegraph vòng đất, phạm vi rõ, hoặc phá trạng thái (`Veil`, `Counter Stance`). |
| 6 | Tài nguyên có đánh đổi rõ rệt | **`PASS`** | Ranger chia sẻ `STA` cho skill & Dodge (`13.3s` spam OOS); Arcanist cần dệt `Arcane Resonance`. |
| 7 | Không vòng lặp tài nguyên vô tận | **`PASS`** | `T_OOM = 16.3–21.4s`, `T_OOS = 12.7–14.0s`, Warden `SelfSustain <= 0.613x`. |
| 8 | Không vòng lặp bất tử (invulnerability) | **`PASS`** | `0.40s` Dodge + `1.10s` CD floor (`<= 36.4%` uptime), `Shadow Step 0s` i-frames, Buff-DR cap `65%/75%`. |
| 9 | Không tổ hợp áp đảo hủy diệt meta | **`PASS`** | Toàn bộ 10 cặp RED ở Phase 2 đã giảm về ngưỡng `98.09 – 103.61 RPI`. |
| 10 | Tiến trình Early / Mid / Late mạch lạc | **`PASS`** | EHP Tank/DPS giữ `150–155%` xuyên suốt Lv 5→50; Skill luôn mạnh gấp `~1.8–2.8×` Slot 1. |
| 11 | Cơ chế khả thi về mặt kỹ thuật | **`PASS`** | Schema v2 không đổi, `CombatClock` `nanoTime()`, tách sạch `G1` HUD lên Main Thread (`11_TECHNICAL_FEASIBILITY_REPORT.md`). |
| 12 | Giả định chưa kiểm chứng được gắn nhãn rõ | **`PASS`** | Phân tách rạch ròi `CONFIRMED`, `PROPOSED`, `Calculated`, `Estimated`, `PENDING_OWNER`. |
| 13 | Mọi bất đồng lớn được giải quyết hoặc ghi nhận | **`PASS`** | `DEC-01..DEC-09` đồng thuận; các tùy chọn `OPT-01`, `OPT-02`, `Umbrakin B/A`, `MIN-01` ghi minh bạch. |
