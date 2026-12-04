# 04 – ĐẶC TẢ THIẾT KẾ BẢY CHỦNG TỘC (`Human` đến `Seraphim`)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Trạng thái:** `CONSENSUS` / `CONDITIONAL_CONSENSUS` (Chữ ký đồng thuận của `race-designer` & toàn Hội đồng; chi tiết `races.yml` & các điểm `PENDING_OWNER` được ghi rõ)

---

## 1. Nguyên tắc Cân bằng Chủng tộc

1. **Không chủng tộc bắt buộc hay phế phẩm:** Toàn bộ 28 cặp Class × Race đạt `RPI` trong **`95.33 – 103.63`** trên Track A (Naked) và **`96.97 – 102.72`** trên Track B (M3 Est), trong đó **23/24 ô** có độ lệch `RPI <= 7.0%` (`Vanguard 3.90–4.69%`, `Warden 1.95–3.88%`, `Ranger 3.51–5.26%`, `Arcanist 4.18–6.38%` Mid/Late).
2. **Bảo toàn 100% Tên, Nội tại và Slot 6 Skill từ `MASTER_BLUEPRINT.md` (Phần II.6).**

---

## 2. Ma trận Tổng hợp 7 Chủng tộc (`DEC-07` & `P5-04`)

| Chủng tộc | Tầng quê hương | Nội tại (`CONFIRMED` + `PROPOSED` M2.2) | Kỹ năng Slot 6 (`CONFIRMED` Tên) | Thông số Slot 6 (`PROPOSED`) |
|---|---|---|---|---|
| **Human** | Floor 1 (`Valthera`) | `+3% DEF, +3% CRIT, +3% RES` (`races.yml` `TODO/CONFIRM`); không có điểm trừ. *(Tùy chọn Owner: `+1.5` flat `CRIT`)* | **`Human Resolve`** | `13/16/21 STA` (`12` base), `24s CD`, `0s` cast, `5.0s`: **`+8%` Outgoing DMG** (bucket cộng `D_out`). |
| **High Elf** | Floor 2 (`Sylvaris`) | `+5% Max MP`, **`-2% Max HP`** (`CONFIRMED` trong `races.yml`). | **`Elven Focus`** | `11/21/34 MP` (`10` base), **`22s CD` bắt đầu khi tiêu thụ hoặc hết `8s` chờ**: giảm **`-15%`** CD kỹ năng Class tiếp theo (Slot 7 Ult kẹp tối đa **`-4.0s`**; trần CDR tổng `35%`). |
| **Dwarf** | Floor 3 (`Khaz Drumm`) | `+5% DEF` (`CONFIRMED`); **`-3%` Tốc chạy nền** (`×0.97`, tách khỏi tốc độ Dodge, sàn `>= 40%`). | **`Mountain Stance`** | `16/20/26 STA` (`15` base), `25s CD`, `0s` cast, `4.0s`: **`-20%` Incoming DR** (nhân dồn, trần `65%/75%`); **bỏ miễn nhiễm Knockback** (giữ cho Vanguard). |
| **Drakari** | Floor 4 (`Drak'Thar`) | **`+4% DMG Lửa` (`FIRE`), `+3% DMG Băng nhận vào` (`FROST`)** (`PROPOSED` áp dụng tại `DamageCalculator`). | **`Dragon Roar`** | `16/20/26 STA` (`15` base), `24s CD`, `0.35s` windup (`-30%` self-slow): Nổ `5.0m`, `B=14.0, M=1.15`, `S = max(STR,INT,DEX,WIS)`, `FIRE`, `18` Poise cơ bản, `-25%` Slow `3.0s` *(không kích `Thermal Shatter`)*. **(Tùy chọn `OPT-02`: `B=11, M=1.05`)** |
| **Beastfolk** | Floor 5 (`Fenrir`) | `-2% DEF` (`CONFIRMED`), **`+4%` Tốc chạy nền** (`×1.04`, tách khỏi Dodge). | **`Predator Instinct`** | `15/19/24 STA` (`14` base), `25s CD`, `0s` cast, `6.0s`: **`+12.0` FLAT `CRIT`** (`ModifierOperation.FLAT`, kẹp `[0..100]`). |
| **Umbrakin** | Floor 6 (`Noctharis`) | **Khuyến nghị Chính (Option B – Zero-RNG):** `-10%` chi phí STA Dodge (`22.5` vs `25.0 STA`).<br>**Phương án Chủ dự án (Option A):** `+4%` Né tránh thụ động đòn trực tiếp không-True/không-Wipe.<br>**Bù trừ:** `-3%` Hồi máu chủ động nhận vào (trừ Khiên & regen ngoài giao tranh). | **`Veil of Shadow`** | `17/30/47 MP` (`15` base), `28s CD`, `0s` cast, `3.0s`: Tàng hình ngắn (`0` i-frames, **`0` sát thương ambush**), dấu vết bóng `0.3s`; **tự giải ngay** khi bắt đầu cast, đánh thường, `Dodge`, `Shadow Step`, `Hunter Trap`, hoặc trúng đòn; **không bao giờ reset Boss**. |
| **Seraphim** | Floor 7 (`Aurelion`) | `+4% RES` (`CONFIRMED`), **`-3%` CRIT DMG** (`1.50x → 1.47x`). | **`Celestial Blessing`** | `17/30/47 MP` (`15` base), **`30s CD`**, `0s` cast, `5.0s`: Khiên **`5% MaxHP + 0.70 × WIS`** (`cap 45% MaxHP`); **Solo:** `100%` bản thân; **M6 Party:** `100%` bản thân + **`50%` cho tối đa `2` đồng minh thấp %HP nhất** (`10m`), khóa **`15.0s Celestial Grace`** chống xoay 5 Seraphim. |

---

## 3. Thẩm định các Điểm Nhạy cảm Chủng tộc (`balance_model.py` V2)

1. **`Umbrakin` Option B vs Option A:** Thử nghiệm toán học (`BALANCE_MODEL_REPORT.md` §4.3) chứng minh **Option A (`+4%` Evade)** cộng `+1.31–1.35 RPI` bất công cho `Vanguard` Tank trong khi gần như vô ích (`-0.03` đến `+0.02`) cho `Ranger`. Do đó Hội đồng nhất trí đề xuất **Option B (`22.5 STA` Dodge, 0% RNG)** là thiết kế chính thống và trình Option A làm phương án thay thế `PENDING_OWNER`.
2. **`Human` `+3% DEF/CRIT/RES`:** Dù phép nhân `+3%` trên `CRIT 5.0` chỉ cho `+0.15%`, ưu thế **không có nhược điểm** + `Human Resolve (+8% DMG)` giúp Human **đứng hạng `#1` trên Early Arcanist (`101.92–102.46`) & giữ ổn định `98.5–101.9 RPI`** ở mọi giai đoạn. Giữ cấu hình `races.yml` hiện tại là cân bằng nhất.
3. **`Seraphim Celestial Blessing` sau `P5-04`:** Thu hẹp chia sẻ từ `75% × 4` xuống `50% × 2` (`5% MaxHP + 0.70*WIS`, `30s` CD) kéo độ lệch `RPI` Vanguard từ `13.1%` xuống **`4.00%–4.69%`** và `Warden` xuống **`1.95%–3.88%`**, chấm dứt tình trạng Seraphim độc tôn mà vẫn giữ vai trò che chở Party theo Blueprint.
4. **`Drakari` thích ứng 4 Class:** Dùng `S = max(STR, INT, DEX, WIS)` giúp `Drakari` phát huy đồng đều trên cả 4 Class (`#1` Ranger/Arcanist, `#2` Vanguard/Warden ở Lv 50) mà không gãy `G1` nếu dùng `OPT-02`.
