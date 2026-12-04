# BÁO CÁO PHÊ DUYỆT CHỦ DỰ ÁN – MILESTONE 2.2
## ASHEN REALMS: THE ETERNAL TOWER (`OWNER_DECISION_REPORT.md`)

**Đơn vị lập:** Hội đồng Thiết kế Game Tự hành (7 Agents: Director, Combat, Class, Race, Skill, Balance, QA)  
**Ngày hoàn thành:** 2026-12-02  
**Phạm vi:** Thiết kế hoàn chỉnh Gameplay, Combat, Class, Race, Skill & Cân bằng cho **Milestone 2.2 – Combat & Skill Foundation**  
**Trạng thái Cuối cùng:** **`DESIGN READY WITH OPEN QUESTIONS`**  
*(Chế độ Design-Only: **0** dòng mã nguồn Java, YAML hiện tại, SQLite DB, JAR candidate M2.1 hay server live bị chỉnh sửa.)*

---

## 1. Tóm tắt Điều hành (Executive Summary)

Sau **7 giai đoạn làm việc độc lập và phản biện đa chiều** (Phases 0 → 7), Hội đồng đã:
- Kiểm toán toàn bộ baseline M2.1 (`110/110` tests, Schema v2, Option A, `CLAMP_CURRENT`) và phát hiện các điểm cần vá khi nối M2.2 (`StatConfig` tăng `CRIT` theo cấp lên `100%`, bẫy async `G1` trên `ashen-db-worker`, thiếu API cập nhật XP trong `CharacterManager`).
- Thiết kế hoàn chỉnh cơ chế **`DamageCalculator`**, **Soulslike Dodge (`0.40s` `CombatClock`)**, **`POISE` / Hyper-Armor / CC DR**, **4 Class** (`Vanguard`, `Arcanist`, `Ranger`, `Warden`), **7 Chủng tộc**, **4 đòn đánh Slot 1**, và **27 kỹ năng chủ động** (20 Class + 7 Racial) với đầy đủ **Solo Fallback trước M6**.
- Chạy mô hình toán học tái lập ([balance_model.py](../04_balance_analysis/balance_model.py), `Calculated`) trên toàn bộ **28 tổ hợp Class × Race × 3 mốc cấp (Early Lv 5 / Mid Lv 25 / Late Lv 50) × 2 dải trang bị**, phát hiện và hiệu chỉnh 6 lỗi cân bằng (`P5-01`–`P5-06`), đưa **13/13 tiêu chí Part VII** về trạng thái đạt chuẩn.
- Chốt **15/15 guardrail chống exploit** của QA (`0` lỗi `CRITICAL`/`HIGH` còn tồn tại).

---

## 2. Hướng Gameplay Đề xuất (Recommended Gameplay Direction)

1. **Nhịp chiến đấu Soulslike có trọng lượng:** Giảm tốc độ đánh thường Slot 1 xuống `0.90s–1.00s` (`P5-01`) để người chơi ưu tiên đọc chiêu, sử dụng `Dodge` (`F` / Double-`Shift`, `25 STA`, `1.10s` CD sàn, `0.40s` i-frames) và tung 4 kỹ năng Class + Racial + Ultimate có gió báo (`0.15s–0.90s`).
2. **Đa dạng 28 tổ hợp không có chủng tộc bắt buộc:** `RPI` của toàn bộ 28 cặp nằm trong **`95.33 – 103.63`**; `Seraphim` dẫn nhẹ Tank/Support (`101.9–103.0`), `Drakari` dẫn nhẹ DPS (`101.7–103.6`), `Human` dẫn Early Arcanist (`101.9`), không ai độc tôn.
3. **Battle-Cleric Warden Solo tốt:** Warden có Slot 1 scale `WIS` (`M=0.75`, hồi `+3 MP / 1.5s ICD`), `Purifying Wave` AoE Holy + Solo Vow trên `Guardian Bond` (`BossTTK 197.8–198.9s`), trong khi `SelfSustainRatio` bị giữ an toàn dưới **`0.502x`** (Track A) / **`0.613x`** (Track B).
4. **Kinh tế Tài nguyên Căng thẳng Hợp lý:** Không thể spam vô tận (`T_OOS 12.7–14.0s`, `T_OOM 16.3–21.4s` ở Mid/Late); `High Elf` được bảo vệ bằng công thức chi phí dùng `BaseClassMaxMP` pre-racial (`#34`).

---

## 3. Các Quyết định Số học Lớn Đã Hội đồng Đồng thuận (`CONSENSUS` — Chờ Owner Ký duyệt)

- **Công thức sát thương:** `Damage = max(1.0, B(L) * (1 + S * 0.025) * M * C * E_elem * K_crit * D_mod)` với `C = max(0.20, 150/(150 + A_eff))`, `CritMult = 1.50` (`Seraphim 1.47`), `B_skill(L) = baseB*(1+0.05*(L-1))`, `B_heal(L) = baseB*(1+0.03*(L-1))`, Weapon `B` `10/13/18/24/30`.
- **Trần bảo vệ chống bất tử:** Buff-DR nhân dồn tối đa **`65%` (Non-Ult) / `75%` (Ult)** với sàn tổng `>= 0.12`; Khiên Hấp Thụ tối đa **`45% MaxHP`** (không ngoại lệ); `Shadow Step` `0.0s` i-frames + `0.8s` khóa sau Dodge; `Elven Focus` `-15%` (Ult tối đa `-4.0s`, CDR tổng `<= 35%`, CD tính lúc dùng/hết `8s`).
- **`stats.yml` & `classes.yml`:** Tách `per-level-crit-growth = 0.10/lv` khỏi 8 chỉ số `+2.0/lv`; `vit-to-hp=10`, `wis-to-mp=4`, `agi-to-sta=1`, `def-to-poise=1.5`; `classes.yml` theo bảng `DEC-03` (`Ranger crit +6.0` thuần flat).

---

## 4. Phương án Thay thế & Các Vấn đề Chưa Chốt (`PENDING_OWNER`)

1. **`OWN-01` – Nội tại `+4% Né tránh` của `Umbrakin`:**
   - **Khuyến nghị Chính (Option B – Zero-RNG):** Giảm `-10%` chi phí `STA` khi Dodge (`22.5` vs `25.0 STA`). Thuần Soulslike, công bằng cho mọi Class (`BALANCE_MODEL_REPORT.md` §4.3).
   - **Phương án Thay thế (Option A):** `+4.0%` Né tránh thụ động với đòn trực tiếp không-True/không-Wipe (lưu ý làm Tank `Vanguard` lợi thêm `+1.35 RPI` so với `Ranger`).
2. **`OPT-01` – Máu nền Lv 1 (`base-resources.hp`):** Giữ `100.0` (nguyên gốc M1) hay nâng lên **`150.0`** để giảm sốc burst Lv 5 (`B5Ult 121% → ~93–103%`)?
3. **`OPT-02` – `Drakari Dragon Roar` (`B=14, M=1.15` vs `B=11, M=1.05`):** Giữ `14/1.15` (`Drakari` Early Arcanist `RPI 8.15%`, Mid/Late `<= 6.4%`) hay tinh chỉnh xuống `11/1.05` để đạt `24/24` ô `<= 7%`?
4. **`BASE-03` – `Human +3% chỉ số phụ`:** Giữ `DEF/CRIT/RES +3%` (đã cân bằng tốt `99.6–101.9 RPI`) hay đổi sang `+1.5` flat `CRIT`?
5. **`BASE-05` – Chính sách PvP:** Tắt Open-world PvP trong Tháp (`pvp-enabled: false`, chỉ `/duel` hoặc Arena) hay bật PvP tự do?
6. **`BASE-06` & `BASE-07` – Phụ thuộc M3/M5 & XP Curve:** Duyệt `100%` tài nguyên hồi sinh + `3s` grace, `NoOp` độ bền trang bị chờ M3, spawn `combat.yml`/`world_nexus` chờ M5, và XP curve `100 * L^1.65`?
7. **`MIN-01` (Ý kiến thiểu số):** Đa số đặt `Vanguard Iron Wall` trên `22 MP` (`High Elf` hạng #6/#7 nên không OP); `@combat-designer` / `@skill-designer` bảo lưu tùy chọn đổi về `20 STA` nếu muốn Vanguard thuần 100% Stamina.

---

## 5. Đánh giá Rủi ro & Lộ trình Triển khai Đề xuất

- **Rủi ro kỹ thuật lớn nhất khi viết code (`M2.2`):** Bẫy luồng `G1` (`StatManager` chạy trên `ashen-db-worker`) và sai lệch giữa giá trị tính toán `Calculated` (trên hình nhân đứng yên) với cảm giác PvE thực chiến trên Paper `1.21.4`.
- **Thứ tự Triển khai Đề xuất:**
  1. Chủ dự án phê duyệt bảng quyết định Mục 6 bên dưới (và quyết định có deploy Candidate JAR M2.1 lên live + `git init` trước hay không).
  2. **M2.2a – Combat Foundation:** `StatConfig` CRIT split + `DamageCalculator` + `CombatClock` + `DodgeListener` + `Poise/CC/Shield` + `DeathPenaltyListener` + `CharacterManager` XP API.
  3. **M2.2b – Skill System:** `config/skills.yml` + `classes.yml` + `races.yml` + Hotbar 1–7 + 27 Skills + 4 Passives + Solo Fallbacks.
  4. **M2.2c – Integration & Paper Runtime:** ActionBar HUD + Normalized 20 Hearts (sửa `G1`) + 10 QA security tests + kiểm thử thực tế trên `test_runtime_server`.

---

## 6. Danh mục Yêu cầu Chủ Dự án Phê duyệt Chính thức (Sign-Off Checklist)

Vui lòng xác nhận lựa chọn của bạn cho 8 mục sau để mở khóa triển khai **M2.2a**:
- [ ] **1. `BASE-01` / `BASE-02`:** Phê duyệt `stats.yml` (`+2.0/lv`, `CRIT +0.10/lv`, `10/4/1/1.5`) và bỏ trùng lặp `config.yml`.
- [ ] **2. `OPT-01`:** `base-resources.hp` giữ **`100.0`** hay nâng **`150.0`** *(Khuyến nghị: `150.0`)*.
- [ ] **3. `BASE-04`:** Phê duyệt bảng `classes.yml` (`DEC-03`).
- [ ] **4. `OWN-01`:** Chọn **`Option B` (`22.5 STA` Dodge, Zero-RNG)** hay **`Option A` (`+4%` Passive Evade)** cho `Umbrakin`.
- [ ] **5. `BASE-03` & `OPT-02`:** Giữ `Human DEF/CRIT/RES +3%` (`[Có/Không]`) và giữ `Dragon Roar 14/1.15` hay giảm `11/1.05`.
- [ ] **6. `OWN-02`:** Phê duyệt bộ công thức Combat, Caps (`65%/75%` DR, `45%` Shield), Dodge (`F` + Double-`Shift`), `Iron Wall 22 MP` và 27 Skills V2.
- [ ] **7. `BASE-05` / `BASE-06` / `BASE-07`:** Phê duyệt `pvp-enabled: false` mặc định, Death Penalty M3/M5 hooks, hồi `100%` lúc respawn, XP curve `100*L^1.65`.
- [ ] **8. `BASE-08`:** Phê duyệt deploy M2.1 Candidate (`A824B8CD...34DB3E`), `git init`, và chia lộ trình **M2.2a → M2.2b → M2.2c**.
