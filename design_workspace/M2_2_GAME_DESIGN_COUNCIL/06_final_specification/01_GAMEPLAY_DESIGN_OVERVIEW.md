# 01 – TỔNG QUAN THIẾT KẾ GAMEPLAY (MILESTONE 2.2)
**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Giai đoạn:** Milestone 2.2 – Combat & Skill Foundation  
**Phiên bản thiết kế:** V2 Tuned Consensus (Hội đồng Thiết kế Game Tự hành — Phases 0–7)  
**Trạng thái:** `PROPOSED` — Chờ Project Owner phê duyệt (`DESIGN READY WITH OPEN QUESTIONS`)

> **Tuyên bố trung thực phương pháp:** Tài liệu này là **đặc tả thiết kế tổng hợp (Design-Only)** trên nền tảng **M2.1 Frozen Baseline** (`MILESTONE_2_1_BASELINE_FREEZE.md`, `110/110` tests, Schema v2). Toàn bộ số liệu DPS/EHP/HPS/TTK được gán nhãn **`Calculated`** đều xuất phát từ tập lệnh phân tích xác định thuần Java/Python [balance_model.py](../04_balance_analysis/balance_model.py); **chưa có thực thi runtime hay mô phỏng trực tiếp trên Paper 1.21.4 cho các cơ chế M2.2**.

---

## 1. Tầm nhìn & Trụ cột Trải nghiệm M2.2 (Soulslike MMORPG trên Paper 1.21.4)

Dựa trên [MASTER_BLUEPRINT.md](../../../MASTER_BLUEPRINT.md) (Phần I–II, VIII), Milestone 2.2 xây dựng hệ thống chiến đấu RPG độc lập hoàn toàn với sát thương Vanilla của Minecraft, xoay quanh **4 trụ cột**:

1. **Chiến đấu Soulslike có nhịp độ (Deliberate Pacing):** Mỗi đòn đánh thường Slot 1 (`0.90s–1.00s`), gió báo chiêu (`0.15s–0.90s`), cơ chế **Dodge `0.40s` i-frames**, và hệ thống **`POISE` / Ngắt chiêu** tạo trọng lượng cho từng quyết định ra đòn hay né đòn.
2. **Định danh rõ rệt cho 4 Class × 7 Chủng tộc (28 Tổ hợp Khả thi):** Không có chủng tộc bắt buộc hay phế phẩm (`RPI` của 28 tổ hợp tập trung trong khoảng **`95.33 – 103.63`**). Class quyết định lối chơi lõi; Chủng tộc bổ sung hương vị chiến thuật qua nội tại và kỹ năng Slot 6.
3. **Kinh tế Tài nguyên & Chống Khai thác Lỗi (Anti-Exploit by Design):** Quản lý đồng thời **`HP`**, **`MP`**, **`STA`** (dùng chung cho Dodge và kỹ năng vật lý), và **`POISE`** theo chuẩn M2.1 **Option A (`CLAMP_CURRENT`, dirty flush mỗi `30s`)** — loại bỏ vòng lặp hồi mana vô tận, chuỗi miễn nhiễm sát thương (`65%/75%` Buff-DR cap), hay tích khiên vượt trần (`45% MaxHP`).
4. **Sẵn sàng Cho Solo & Party Tương Lai (Pre-M3/M5/M6):** Mọi kỹ năng hỗ trợ nhóm (`Warden`, `Seraphim`) và cơ chế phạt tử trận (`Death Penalty -10% XP`) đều có fallback hoàn chỉnh cho PvE Solo ở M2.2 mà vẫn mở hook sạch cho Trang bị M3, Sanctuary/Tầng M5, và Party M6.

---

## 2. Cấu trúc Hệ thống & Phân chia Phạm vi M2.2

| Thành phần | Mô tả tóm tắt | Trạng thái |
|---|---|---|
| **Nền tảng M2.1 (Kế thừa nguyên vẹn)** | 9 chỉ số (`STR, INT, VIT, AGI, DEX, WIS, DEF, CRIT, RES`), 4 tài nguyên (`HP, MP, STA, POISE`), SQLite Schema v2, Option A dirty flush, `ResourceRecoveryLog` + OS `FileLock`. | `CONFIRMED` (`FROZEN`) |
| **Chỉnh sửa Nền tảng tối thiểu (`StatConfig` & `CharacterManager`)** | Tách `per-level-crit-growth` (`0.10/lv`) khỏi tăng trưởng 8 chỉ số còn lại (`+2.0/lv`); thêm API cập nhật XP nguyên tử cho Death Penalty `-10% XP`; đọc stat transient cho tra cứu offline và đẩy listener HUD về Main Thread (`G1`). | `PROPOSED` / `PENDING_OWNER` |
| **Hệ thống Chiến đấu (`DamageCalculator` & `DodgeListener`)** | Công thức `Damage = B(L) × (1 + S × R) × M × C × E_elem × K_crit × D_mod`, 6 nguyên tố, `C` hyperbolic (`K=150`), Dodge `F` / Double-`Shift` (`0.40s` `CombatClock`), 1-hop `Guardian Bond`, CC DR hợp nhất, Poise Hyper-Armor (`%` DR). | `PROPOSED` |
| **Hệ thống Kỹ năng & Hotbar 1–7 (`combat/`)** | Slot 1 vũ khí chính chuột trái (`0` cost), Slots 2–5 kỹ năng Class, Slot 6 kỹ năng Chủng tộc, Slot 7 Ultimate chuột phải (`CooldownManager` lưu RAM qua relog). | `PROPOSED` |
| **Phân kỳ Triển khai Đề xuất** | Chia 3 chặng: **M2.2a** (Combat Foundation + Dodge + Death Penalty) → **M2.2b** (Skill System + Hotbar 1–7 + 27 Skills) → **M2.2c** (HUD ActionBar + Lifecycle + Verification). | `PROPOSED` / `PENDING_OWNER` |

---

## 3. Khung Giao diện Điều khiển (Hotbar Slots 1–7 & Dodge)

| Slot | Chức năng (`CONFIRMED` Blueprint) | Thao tác Điều khiển (`PROPOSED`) | Ghi chú Bảo vệ |
|---|---|---|---|
| **Slot 1** | Vũ khí chính (`Broadsword`, `Arcane Focus`, `Quick Bow`, `Radiant Mace`) | **Chuột trái** (tấn công định nhịp theo `AGI`, `0` cost, không dùng cơ chế giương cung Vanilla) | Đánh dấu PDC `ashenrpg:protected`; không dùng làm nút phép |
| **Slots 2–5** | 4 Kỹ năng Class (`Skill 1–4`) | **Chuột phải** (`PlayerInteractEvent` & `PlayerInteractEntityEvent`) | Khóa vứt, kéo, chế tạo, Bundle, Item Frame, giữ qua Death |
| **Slot 6** | Kỹ năng Chủng tộc (`Racial Skill`) | **Chuột phải** | Mở khóa ngay sau khi chọn Race (trước khi chọn Class) |
| **Slot 7** | Kỹ năng Tối thượng (`Ultimate`) | **Chuột phải** | Hiển thị hồi chiêu riêng theo `UseCooldownComponent` 1.21.4 |
| **Né tránh (`Dodge`)** | Lướt nhanh + **`0.40s` i-frames** (`CONFIRMED`) | **Phím `F`** (chính — hủy đổi tay phụ) hoặc **Nhấn đúp `Shift` (`300ms`)** (phụ) | Giữ nguyên `Shift` giữ nút để ngồi/xây dựng bình thường |

---

## 4. Tóm tắt Bản đồ Tài liệu Đặc tả Cuối (Bộ 12 Hồ sơ)

1. `01_GAMEPLAY_DESIGN_OVERVIEW.md` *(Tài liệu này)* — Tầm nhìn, trụ cột, điều khiển.
2. [02_COMBAT_BALANCE_SPECIFICATION.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/02_COMBAT_BALANCE_SPECIFICATION.md) — Đặc tả công thức chiến đấu, Dodge, Poise, CC, DoT, Death Penalty.
3. [03_CLASS_DESIGN_SPECIFICATION.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/03_CLASS_DESIGN_SPECIFICATION.md) — Đặc tả 4 Class, bảng `classes.yml`, nội tại & rotation.
4. [04_RACE_DESIGN_SPECIFICATION.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/04_RACE_DESIGN_SPECIFICATION.md) — Đặc tả 7 Chủng tộc, `Umbrakin` Option B/A, `Seraphim` party share.
5. [05_COMPLETE_SKILL_ROSTER.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/05_COMPLETE_SKILL_ROSTER.md) — Bộ đặc tả đầy đủ 4 kiểu đánh Slot 1 + 27 kỹ năng (20 Class + 7 Race).
6. [06_SKILL_BALANCE_TABLE.csv](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/06_SKILL_BALANCE_TABLE.csv) — Bảng dữ liệu cân bằng 93 dòng tính trực tiếp từ `balance_model.py` V2.
7. [07_CLASS_RACE_SYNERGY_MATRIX.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/07_CLASS_RACE_SYNERGY_MATRIX.md) — Ma trận phân tích toàn bộ 28 tổ hợp Class × Race.
8. [08_PROGRESSION_AND_RESOURCE_MODEL.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/08_PROGRESSION_AND_RESOURCE_MODEL.md) — Đường cong Lv 1–50, `stats.yml`, tái tạo tài nguyên, kinh tế chi phí.
9. [09_BALANCE_ANALYSIS_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/09_BALANCE_ANALYSIS_REPORT.md) — Báo cáo cân bằng định lượng V1→V2, kiểm định 13 tiêu chí Part VII.
10. [10_QA_EXPLOIT_REVIEW.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/10_QA_EXPLOIT_REVIEW.md) — Kiểm định đối kháng QA, đóng `15/15` guardrail `G-01`–`G-15`.
11. [11_TECHNICAL_FEASIBILITY_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/11_TECHNICAL_FEASIBILITY_REPORT.md) — Tính khả thi Paper 1.21.4, Schema v2, Option A, sửa `G1`, kế hoạch M2.2a/b/c.
12. [12_OWNER_DECISION_REPORT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/12_OWNER_DECISION_REPORT.md) — Báo cáo tổng hợp quyết định dành cho Project Owner.
