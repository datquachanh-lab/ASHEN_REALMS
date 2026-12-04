# 12 – BÁO CÁO QUYẾT ĐỊNH DÀNH CHO CHỦ DỰ ÁN (OWNER DECISION SUMMARY)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Phiên bản chi tiết đầy đủ:** [OWNER_DECISION_REPORT.md](../07_owner_approval/OWNER_DECISION_REPORT.md)  
**Trạng thái Hoàn thành Hội đồng:** **`DESIGN READY WITH OPEN QUESTIONS`** *(Đã hoàn tất Phases 0–7, 28/28 tổ hợp đạt chuẩn cân bằng V2 và `15/15` QA guardrails được đóng kín; chờ Project Owner phê duyệt các tham số gameplay/vận hành để chuyển sang M2.2a).*

---

## Tóm tắt Các Quyết định Yêu cầu Chủ Dự án Phê duyệt

| Mã | Quyết định cần Chốt | Khuyến nghị của Hội đồng | Tùy chọn Thay thế (`Alternative`) | Ảnh hưởng nếu không chốt |
|---|---|---|---|---|
| **`BASE-01` / `BASE-02`** | Phê duyệt `stats.yml` (`+2.0/lv` 8 chỉ số, **`CRIT +0.10/lv`**, `vit-to-hp=10`, `wis-to-mp=4`, `agi-to-sta=1`, `def-to-poise=1.5`) & bỏ trùng lặp ở `config.yml` | **CHẤP THUẬN** — Ngăn bão hòa `100% CRIT` và giữ tỉ lệ EHP ổn định Lv 1–50. | Giữ `0.0` (chỉ số không tăng theo cấp/VIT/WIS). | Mất tiến trình chỉ số khi leo Tầng 1→7. |
| **`BASE-04`** | Phê duyệt bảng `classes.yml` (`DEC-03`: Ranger `CRIT` thuần flat `+6.0`, tỉ lệ HP/MP/Poise chống double-dip) | **CHẤP THUẬN** — Đặt Vanguard ở `150–155%` EHP, Warden ở `139–143%` MagEHP. | Giữ `{}` rỗng (4 Class chỉ khác tên). | Mất bản sắc chỉ số Class. |
| **`OWN-01`** | Cơ chế **`Umbrakin +4% Né tránh`**: `Option B` vs `Option A` | **Option B (Zero-RNG Soulslike): `-10%` STA tiêu hao khi Dodge (`22.5` vs `25.0 STA`)** | **Option A:** `+4.0%` Né tránh thụ động đòn trực tiếp (gây lệch `+1.35` RPI cho Tank). | Thiếu định nghĩa lập trình nội tại Umbrakin. |
| **`BASE-03`** | Nội tại **`Human +3% chỉ số phụ`** (`races.yml`) | **Giữ `DEF/CRIT/RES +3%`** — đã chứng minh đạt `#1` Early Arcanist (`101.9`) & `99.69–101.3 RPI`. | Đổi thành `+1.5` flat `CRIT`. | Cần đóng băng `races.yml`. |
| **`OWN-02`** | Bộ công thức Combat (`R=0.025`, `K=150`, `Crit=1.50x`), trần DR `65%/75%`, trần Shield `45%`, Dodge (`F`/Double-`Shift`, `25 STA`, `1.20s` CD), Slot 1 `0.90–1.00s` + 27 Skills (`V2`) | **CHẤP THUẬN** toàn bộ thông số `balance_model.py` V2 + 4 Class Passives in-memory. | Có thể chỉnh riêng `Iron Wall` sang `20 STA` (`MIN-01`) nhưng `22 MP` đã chứng minh tối ưu hơn. | Không thể khóa đặc tả `DamageCalculator` & `skills.yml`. |
| **`OPT-01`** | Nâng nền `base-resources.hp` từ `100.0` → **`150.0`** | **KHUYẾN NGHỊ NÂNG `150.0`** để giảm sốc burst 5s Lv 5 (`121% → ~93–103%` EHP). | Giữ `100.0` nguyên bản M1 (chấp nhận Glass-Cannon Lv 5 bắt buộc Dodge Ulti). | Chỉ ảnh hưởng giai đoạn Early Lv 1–8. |
| **`OPT-02`** | Giảm nhẹ `Drakari Dragon Roar` (`B=14, M=1.15` → **`B=11, M=1.05`**) | **TÙY CHỌN MỞ RỘNG** nếu muốn `24/24` ô `RPI <= 7%` (kể cả Early Arcanist `8.15% → <= 7%`). | Giữ `B=14, M=1.15` (Mid/Late đã `PASS <= 6.4%`). | Không chặn M2.2a. |
| **`BASE-05`** | Chính sách PvP trong Tháp (`pvp-enabled`) | **Mặc định `false` (PvE-only)** trên các tầng Tháp; mở PvP riêng qua `/duel` hoặc Arena. | Bật Open-world PvP (cần điều chỉnh riêng cho Arena). | Ảnh hưởng `CombatTargetFilter`. |
| **`BASE-06` / `BASE-07`** | Death Penalty (`100%` tài nguyên hồi sinh, XP curve `100*L^1.65`, M3 durability `NoOp`, M5 Sanctuary fallback) | **CHẤP THUẬN** phương án tách rời để M2.2 không bị kẹt chờ M3 & M5. | Bật trừ `5%` độ bền Vanilla (kẹp min `1`). | Cần cho `DeathPenaltyListener`. |
| **`BASE-08`** | Vận hành: Deploy JAR M2.1 (`A824B8CD...34DB3E`) lên `server/` live & khởi tạo Git | Khuyến nghị backup & deploy M2.1 + `git init` trước khi bắt đầu **M2.2a → M2.2b → M2.2c**. | Triển khai trực tiếp trên nhánh test trước. | Quản lý phiên bản code M2.2. |

*(Chi tiết phân tích từng quyết định, rủi ro, hướng dẫn lựa chọn và lộ trình thực thi đầy đủ xem tại [07_owner_approval/OWNER_DECISION_REPORT.md](../07_owner_approval/OWNER_DECISION_REPORT.md).)*
