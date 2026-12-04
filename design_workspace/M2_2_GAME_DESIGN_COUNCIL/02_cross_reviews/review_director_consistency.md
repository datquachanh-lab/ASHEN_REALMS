# PHASE 2 – DIRECTOR CONSISTENCY & FEASIBILITY REVIEW
**Người lập:** Agent 00 – Game Design Director (`coordinator`)  
**Ngày:** 2026-12-02  
**Phạm vi:** Rà soát chéo toàn bộ 6 bản đề xuất Phase 1 (`01`–`06`) và các phản biện chuyên gia đã nộp (`review_combat_on_class.md`, `review_class_on_race.md`, `review_race_on_skill.md`, `review_skill_on_combat.md`, `review_balance_all_numerical.md`).

---

## 1. Kiểm tra Tuân thủ `MASTER_BLUEPRINT.md` & Baseline M2.1 (`CONFORMANCE CHECK`)

| Hạng mục | Kết quả | Chi tiết đối chiếu |
|---|---|---|
| Tên 4 Class & 20 Class Skills | **PASS** | Cả `02_class_design_proposal.md` và `04_skill_mechanics_proposal.md` giữ nguyên 100% tên Class, Primary Stats, 16 Normal Skills, 4 Ultimates. |
| Tên 7 Races & 7 Racial Skills | **PASS** | `03_race_design_proposal.md` và `04_skill_mechanics_proposal.md` giữ nguyên 7 tên chủng tộc, 7 passive lõi, 7 Slot-6 Racial Skills. |
| Hotbar Slots 1–7 | **PASS** | Thống nhất khung Slot 1 (Basic Attack Left-Click) + Slots 2–5 (Class Skills) + Slot 6 (Racial Skill) + Slot 7 (Ultimate) Right-Click. |
| Công thức nền & Tài nguyên M2.1 | **PASS** | Tôn trọng SQLite Schema v2, Option A 30s dirty flush, `CLAMP_CURRENT`, và tách biệt `org.bukkit` khỏi `database/` & `resources/`. |
| Phục hồi giới hạn `Unresolved / PENDING_OWNER` | **PASS** | Toàn bộ con số mới đều được đánh dấu `PROPOSED` / `PENDING_OWNER`, không có giả lập runtime bịa đặt. |

---

## 2. Xung đột Lớn Bắt buộc Đưa vào Phase 3 Structured Debate

### Tranh chấp 1 (`NUM-01` / `Skill-vs-Combat`): Đảo ngược sát thương Lv 50 giữa Slot 1 Weapon `B` (`01`) và Skill `B` tĩnh (`04`)
- **Hiện trạng xung đột:** `01` tăng Weapon `B` từ `12` (Lv 1) → `48` (Lv 50), trong khi `04` giữ `B` cố định ở `10–30`. Ở Lv 50, đòn đánh thường Slot 1 (`B=48`) gây sát thương gấp ~1.5x–3.0x kỹ năng (`Arcane Bolt` `16.2`, `Flame Burst` `28.0`, `Heavy Strike` `36.0`) — đồng thời Lv 5 `Arcanist BurstWithUlt` chạm `87.8%` EHP (vượt ngưỡng `G2 <= 85%`).
- **Yêu cầu Debate:** Phải thống nhất cơ chế **Weapon Tier / Level-Normalized Skill Scaling** (neo `B_skill` theo hệ số Weapon/Level `L(level)` hoặc công thức tương đương) trước Phase 4 `balance_model.py`.

### Tranh chấp 2 (`NUM-02` / `CR-01` / `Skill-vs-Combat`): Kinh tế Tài nguyên `MP`/`STA` Vô tận ở Lv 50 & Vòng lặp `Warden`
- **Hiện trạng xung đột:** Regen trong giao tranh của `01` (`14 + 4% MaxSTA/s`, `2 + 1.5% MaxMP/s`) + `wis-to-mp=5.0` + hồi phục trên đòn đánh (`+4 MP` Warden `02` / `+2 MP/STA` `04`) dẫn đến `T_OOS > 60s` và `T_OOM > 60s` (vi phạm `G3` của `05_balance_framework_proposal.md` đòi hỏi spam không weave phải cạn trong `12–22s`), chưa kể vòng lặp dương `MP` của `Warden`.
- **Yêu cầu Debate:** Giảm regen in-combat + trễ hồi hợp lý (khác biệt Dodge vs Skill nếu cần), chuẩn hóa chi phí dạng **Hybrid Flat + `%MaxResource`** (hoặc scale theo level) để Early/Mid/Late đều có áp lực chọn kỹ năng vs Slot 1 weave, và siết `Warden` về net-negative dưới spam liên tục.

### Tranh chấp 3 (`CR-02` / `NUM-07` / `QA`): Định nghĩa Cap DR (`65%/75%` vs `90%`), Shield Cap (`40%` vs `50%` vs `100%`), và `High Elf Elven Focus`
- **Hiện trạng xung đột:**
  - `01` đề xuất sàn `0.10` (`90%` DR tổng), `02` ghi `<= 75%` nhưng cho `Iron Wall (-45%) + Unbreakable (-40%)`, `04` & `03` dùng `65%` non-Ult / `75%` Ult buff DR.
  - Shield cap dao động giữa `40% MaxHP` (`02`), `50% MaxHP` (`01`, `03`, `04`), và ngoại lệ `100%` cho `Unbreakable` (`04`), trong khi `Arcane Shield` (`25 + 1.8*INT + 1.2*WIS`) tự chạm trần ở Lv 5/50 (`NUM-05`).
  - `High Elf Elven Focus` (`-15% CD`) trên Ultimate `50–60s` giảm tới `7.5–9s`, trong khi `class-designer`/`race-designer`/`balance-analyst` cảnh báo méo meta Ultimate và `0` opportunity cost với `Ranger` dùng `MP` thừa.
- **Yêu cầu Debate:** Chốt duy nhất một chuẩn **Multiplicative Buff-DR Cap + Shield Pool Cap + `Elven Focus` CDR cap/trigger**.

### Tranh chấp 4 (`Combat #1` / `Balance R-06` / `Class`): `Umbrakin` `+4% Né Tránh` (RNG Passive vs Active Dodge Zero-RNG) & `Veil of Shadow`
- **Hiện trạng xung đột:** `03` & `01` ưu tiên `+4% Passive Evasion` (khớp sát chữ Blueprint), nhưng `class-designer` và `balance-analyst` chỉ ra độ lệch với Soulslike skill-based Dodge và ưu thế thiên lệch cho Tank (`Vanguard/Warden`). Đồng thời `04` tự thêm `+15% Ambush Bonus DMG` vào `Veil of Shadow` (bị `race-designer` bác bỏ vì chèn ép `Human Resolve` và cộng dồn với `Shadow Step +25%`).
- **Yêu cầu Debate:** Giải quyết Option A vs Option B (hoặc phương án lai sạch) và luật break stealth / No Boss Reset cho `Veil of Shadow`.

### Tranh chấp 5 (`CR-05` / `CR-06` / `R-01` / `R-02`): `StatConfig` CRIT Fix, `classes.yml` Double-Dip, `Human +3%`, và `CLAMP_CURRENT` Poise
- **Hiện trạng xung đột:**
  - Cả `01`, `05`, `06` xác nhận `StatConfig.baseStatsForLevel` cần tách `per-level-crit-growth` (`0.10/lv`) khỏi 8 chỉ số còn lại (`2.0/lv`) để tránh `100% CRIT` ở Lv 49–50.
  - `02`'s `classes.yml` flats + percents cộng dồn với `vit-to-hp=10` đẩy Lv 1–5 Vanguard PhysEHP lên `1.87x–2.01x` (`> G4 1.50–1.65x`), và Ranger `crit: +15%` khuếch đại nhầm `Predator Instinct +12`.
  - `+25/+30 Temporary Poise` (`02`) thất bại vì `CLAMP_CURRENT` chỉ tăng `maxPoise` mà không tăng `currentPoise`; `01` đề xuất thay bằng **Hyper-Armor Poise DR**.
  - `Human` `def/crit/res +3%`: `CRIT 5.0 * 1.03 = 5.15` bị `05` đánh giá quá yếu trên phần `CRIT`; cần chốt giữ đúng `races.yml` (`PENDING_OWNER`) hay đề xuất giải pháp kèm tùy chọn cho Owner.

### Tranh chấp 6 (`Skill-vs-Combat` / `CR-03` / `CR-04` / `QA`): Điều khiển Slot 1, `Dodge` (`F`/Double-`Shift`), `Shadow Step`, CC Chains & Khởi động/Chết M2.2
- **Hiện trạng xung đột:**
  - **Ranger Slot 1:** `01` dùng draw Vanilla chuột phải, mâu thuẫn Blueprint (`Slot 1 = Left-Click`); `04` thống nhất cả 4 Class dùng Left-Click tốc độ theo `AGI`.
  - **Cast Lockout & Cancel:** `01` khóa `0.25s` sau Dodge (hở `0.15s` cast trong i-frames); `04` yêu cầu khóa trọn `0.40s` (hoặc hủy i-frames còn dư khi cast).
  - **`Shadow Step` i-frames & `Deadeye Rhythm`:** `04` (`0.25s` phase) + `02` (`0.5s` lockout từ lúc bắt đầu Dodge + giảm CD `-1s` mỗi crit) có thể nối chuỗi `0.65s` i-frames trong `0.75s` (`CR-04`).
  - **`Drakari Dragon Roar` & `Seraphim Celestial Blessing`:** Bắt buộc thống nhất `S = max(STR, INT, DEX, WIS)` (`03`/`02`/`05`, bác bỏ `max(STR, INT)` của `04`), bỏ `1.25x` Solo Bolster (`04`), thêm `15s` `Celestial Grace` lockout chống 5-Seraphim chain, và bổ sung `DamageFlag.REDIRECTED_BOND` + pre-mitigation split cho `Guardian Bond`.
  - **`Shield Bash` scaling (`DEF` vs `STR`) & `Warden` Slot 1 (`WIS`):** Cần thống nhất 1 chuẩn duy nhất.
  - **4 Class Passives & `G1` Thread-Safety:** Cần xác nhận xem 4 Class Passives có vào phạm vi M2.2b (in-memory, zero Schema v2) hay tách optional, và khẳng định mọi HUD / `StatChangeListener` phải chạy trên Paper Main Thread (khắc phục `G1`).

---

## 3. Hành động Tiếp theo của Director
Ngay khi `qa-exploit-analyst` hoàn tất `review_qa_combos_and_exploits.md`, Director sẽ mở **Phase 3 – Structured Debate** trên shared board cho 6 tranh chấp trên (tối đa 3 vòng mỗi vấn đề).
