# 03 – ĐẶC TẢ THIẾT KẾ BỐN CLASS (`Vanguard`, `Arcanist`, `Ranger`, `Warden`)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Trạng thái:** `CONSENSUS` (`PROPOSED` / `PENDING_OWNER` đối với chỉ số `classes.yml`, Passives và thông số kỹ năng; tên Class, Primary Stats và 20 tên kỹ năng giữ nguyên `CONFIRMED` theo `MASTER_BLUEPRINT.md`)

---

## 1. Bảng `config/classes.yml` Đề xuất (`DEC-03` – Chống Double-Dip)

Sau kiểm định `balance_model.py` V2, bảng cộng/trừ dưới đây giữ nguyên `Vanguard/DPS PhysEHP` ở **`150.1%–154.9%`** (Active **`181.9%–187.7%`**) và `Warden/DPS MagEHP` ở **`139.2%–143.2%`** xuyên suốt Lv 5 → Lv 50, đồng thời giữ `Ranger CRIT` thuần **FLAT (`+6.0`, `percent: 0.0`)** để không khuếch đại nhầm `Predator Instinct`:

```yaml
# ĐỀ XUẤT CẬP NHẬT config/classes.yml (PENDING_OWNER — CHƯA GHI VÀO SRC/RESOURCES)
classes:
  vanguard:
    primary-stats: ["STR", "VIT", "DEF"]
    stat-modifiers:
      flat:    { str: 3.0, vit: 3.0, def: 4.0 }
      percent: { str: 0.12, vit: 0.15, def: 0.20 }
    resource-modifiers:
      flat:    { hp: 15.0, sta: 10.0, poise: 15.0 }
      percent: { hp: 0.10, poise: 0.20 }

  arcanist:
    primary-stats: ["INT", "WIS"]
    stat-modifiers:
      flat:    { int: 4.0, wis: 3.0, res: 2.0 }
      percent: { int: 0.20, wis: 0.15, res: 0.10 }
    resource-modifiers:
      flat:    { mp: 20.0 }
      percent: { hp: -0.05, mp: 0.20, poise: -0.10 }

  ranger:
    primary-stats: ["DEX", "AGI", "CRIT"]
    stat-modifiers:
      flat:    { dex: 4.0, agi: 3.0, crit: 6.0 }
      percent: { dex: 0.18, agi: 0.15, crit: 0.0 }
    resource-modifiers:
      flat:    { sta: 15.0 }
      percent: { hp: -0.05, sta: 0.10, poise: -0.10 }

  warden:
    primary-stats: ["WIS", "VIT", "RES"]
    stat-modifiers:
      flat:    { wis: 4.0, vit: 3.0, res: 4.0 }
      percent: { wis: 0.15, vit: 0.12, res: 0.20 }
    resource-modifiers:
      flat:    { hp: 10.0, mp: 20.0, poise: 10.0 }
      percent: { hp: 0.05, mp: 0.15, poise: 0.10 }
```

---

## 2. Đặc tả Chi tiết Từng Class (Track A Naked `Calculated` tại Lv 50 làm chuẩn)

### 2.1. VANGUARD (`vanguard`) — Đấu sĩ Tiên phong / Chống chịu
- **Bản sắc & Vai trò (`CONFIRMED`):** Đứng tuyến đầu, giữ Poise cao, áp lực cận chiến và phá vỡ nhịp ra đòn của Boss (`ST DPS 72.2%–74.0%`, `BossTTK ~162.4–166.4s`, `PhysEHP 2,902` Lv 50 Human).
- **Chỉ số:** Chính: `STR, VIT, DEF`; Phụ: `AGI` (né đòn), `RES` (giảm sát thương phép).
- **Đánh thường Slot 1 (`Broadsword Cleave`):** `1.00s` cơ bản (`AGI` min `0.60s`), `S = STR`, `M = 0.72` mục tiêu chính (`+ 0.40` quét tối đa `2` mục tiêu phụ), `0` cost, **`0` hồi STA trên hit**.
- **Nội tại Class (`PROPOSED` in-memory): *Unwavering Resolve*** — Khi đánh trúng hoặc kích hoạt Parry bằng `Counter Stance` hoặc ngắt chiêu địch bằng `Shield Bash`, tích 1 tầng `Resolve` (tối đa `3` tầng, tồn tại `8s`), mỗi tầng tăng `+4%` sát thương cho lần `Heavy Strike` kế tiếp (tối đa `+12%`) và giảm `4%` sát thương Poise nhận vào.
- **Bộ 5 Kỹ năng (`CONFIRMED` tên):**
  1. `Shield Bash` (`19/24/31 STA`, `7s CD`): Lao ngắn + đập khiên (`S=DEF`, `B=10, M=1.05`), `35` Poise cơ bản (ưu tiên ngắt chiêu), `1.2s` Stun.
  2. `Heavy Strike` (`28/35/45 STA`, `9s CD`, `0.55s` windup + `50%` Poise DR): Chém vòng cung 2 mục tiêu (`S=STR`, `B=14, M=1.70`, `+20%` nếu địch Stun/Stagger), giảm `-15% DEF` `5s`.
  3. `Iron Wall` (`22 MP` base → `25/39/60 MP`, `18s CD`, `4.5s`): `-35%` incoming DR (nhân dồn, trần `65%`), miễn nhiễm Knockback, khiêu khích PvE `6m`. *(Ý kiến thiểu số `MIN-01` ghi nhận tùy chọn `20 STA +35% DEF/+20% RES`, nhưng `22 MP` đã chứng minh an toàn 100% ở Phase 4).*
  4. `Counter Stance` (`19/24/31 STA`, `12s CD`, `1.5s` window): Giảm `75%` đòn đánh trực tiếp đầu tiên (bỏ qua DoT/Unblockable) và phản công `3.5m` (`S=STR`, `B=13, M=1.55`, `40` Poise cơ bản + `1.0s` Stagger + hồi `7.5 STA`).
  5. `Ultimate: Unbreakable` (`42/54/69 STA`, `55s CD`, `6s`): Xung kích `5m` (`S=STR`, `B=20, M=1.60`) + Khiên hấp thụ (`kẹp <= 45% MaxHP`) + `-35%` DR (trần kết hợp Ult `75%`) + miễn nhiễm CC/Poise Break.
- **Khắc chế & Điểm yếu:** Kém cơ động tầm xa, hở sườn nếu bị giữ khoảng cách (`Ranger`/`Arcanist` kite) hoặc dụ `Counter Stance` bằng `Flame Burst` DoT/AoE.

### 2.2. ARCANIST (`arcanist`) — Pháp sư Diện rộng / Khống chế Nguyên tố
- **Bản sắc & Vai trò (`CONFIRMED`):** Làm chủ combo nguyên tố `Arcane` → `Frost` / `Fire`, kiểm soát không gian và bùng nổ diện rộng (`ST DPS 96.3%–100.8%`, `AoE3 DPS 143.7%–154.7%`, `PhysEHP 1,952` Lv 50 Human).
- **Chỉ số:** Chính: `INT, WIS`; Phụ: `AGI` (tối ưu né), `DEF`/`VIT` (tránh sốc chết).
- **Đánh thường Slot 1 (`Arcane Focus Bolt`):** `0.95s` cơ bản, tia phép `12m`, `S = INT`, `M = 0.65`, `0` cost, `0` hồi MP trực tiếp (chặt đứt loop spam).
- **Nội tại Class (`PROPOSED` in-memory): *Arcane Resonance*** — Đòn `Arcane Bolt` gắn dấu ấn `Arcane Mark` (`4.0s`). Khi `Flame Burst` hoặc `Frost Nova` đánh trúng mục tiêu có Mark, kích nổ gây thêm `35% B` sát thương và hồi **`+4 MP`** (hoặc `+8 MP` nếu nổ trên mục tiêu đang Burn, `2.0s` ICD).
- **Bộ 5 Kỹ năng (`CONFIRMED` tên):**
  1. `Arcane Bolt` (`11/21/34 MP`, `2.5s CD`, `0.2s` cast): Phóng tia `22m` (`S=INT`, `B=12, M=1.35`), luôn vượt trội Slot 1 để mồi combo.
  2. `Flame Burst` (`22/38/59 MP`, `8s CD`, `0.45s` cast): AoE `3.5m` tầm `16m` (`S=INT`, `B=16, M=1.75`, `FIRE`), gắn `Burn 3.0s`, tăng `+20%` Thermal Shock lên mục tiêu dính `Chill` của `Frost Nova` *(không kích hoạt bởi `Drakari Dragon Roar`)*.
  3. `Frost Nova` (`20/35/54 MP`, `12s CD`, `0.15s` cast): Vòng băng `5.0m` (`S=INT`, `B=12, M=1.20`, `FROST`), `1.25s` Root + `3.0s` Chill (`-35%` Slow).
  4. `Arcane Shield` (`25/42/64 MP`, `16s CD`, `5.0s`): Khiên `12 + 0.90*INT + 0.60*WIS` (đã chia đôi theo `DEC-05`, `~18–22% MaxHP`) + `50%` Poise DR khi còn khiên + nổ nhẹ `3.0m` khi vỡ.
  5. `Ultimate: Meteor Fall` (`50/81/121 MP`, `50s CD`, `0.9s` cast + `0.8s` fall): Thả thiên thạch `5.5m` (`S=INT`, **`B=24, M=2.45`**, `FIRE`), `45` Poise + `1.0s` Stun tâm `3m` + vùng lửa `4.0s`.
- **Khắc chế & Điểm yếu:** Bể máu và Poise thấp nhất; thời gian gió `Meteor Fall` dài (`1.7s` tổng) dễ bị đối thủ Dodge thoát hoặc áp sát ngắt chiêu.

### 2.3. RANGER (`ranger`) — Xạ thủ Cơ động / Đơn mục tiêu & Chí mạng
- **Bản sắc & Vai trò (`CONFIRMED`):** Đánh đơn mục tiêu chính xác (`ST DPS 99.2%–103.7%`, `BossTTK ~118.7s`), kiểm soát cự ly bằng `Hunter Trap` & `Shadow Step`, tận dụng `CRIT` phẳng (`+6.0%` + đồ/Race).
- **Chỉ số:** Chính: `DEX, AGI, CRIT`; Phụ: `VIT` (chịu đòn), `STR` (không ưu tiên).
- **Đánh thường Slot 1 (`Quick Arrow Shot`):** `0.90s` cơ bản, bắn tên RPG **Chuột trái** (`22m`, không cần giữ chuột phải, không tốn tên Vanilla), `S = DEX`, `M = 0.80`, `0` cost, `0` hồi STA cơ bản.
- **Nội tại Class (`PROPOSED` in-memory): *Deadeye Rhythm*** — Khi gây Chí mạng bằng kỹ năng hoặc Slot 1 (giới hạn **`2.0s` ICD theo `CombatClock`** để `Rapid Volley` 5 mũi chỉ kích tối đa 1 lần), hồi **`+4.0 STA`** và giảm **`-0.5s` cooldown `Shadow Step`** (tối đa `-3.0s` mỗi chu kỳ hồi chiêu).
- **Bộ 5 Kỹ năng (`CONFIRMED` tên):**
  1. `Precise Shot` (`19/24/31 STA`, `6s CD`, `0.5s` draw): Tên xuyên tốc độ cao `28m` (`S=DEX`, `B=15, M=1.85`), `+25%` tỉ lệ CRIT, **`+20%` sát thương lên mục tiêu mang dấu ấn `Trapped`** (kể cả Boss miễn nhiễm Root!).
  2. `Rapid Volley` (`23/30/38 STA`, `9s CD`, `0.3s` channel): Nón `14m / 35°` bắn 5 mũi (`S=DEX`, **`5 × B=6.5, M=0.72`** per `P5-03`), mỗi mũi roll CRIT độc lập.
  3. `Hunter Trap` (`19/24/31 STA`, `14s CD`, `0.6s` gài, tối đa `1` bẫy): Ném `8m`, nổ `1.8m` (`S=DEX`, `B=10, M=1.10`), `1.8s` Root + `4.0s` `Trapped/Exposed` (`+15%` CRIT DMG nhận vào).
  4. `Shadow Step` (`21/27/35 STA`, `12s CD`): Tốc biến định hướng an toàn tối đa **`7.0m`** (`<= 1.5` block dọc, check LOS/hitbox), **`0.0s` i-frames**, **`0.80s` khóa sau Dodge**, **`+15%` tốc chạy trong `2.0s`** *(đã bỏ `+25%` next-hit dmg theo `DEC-08`)*.
  5. `Ultimate: Rain of Arrows` (`42/54/69 STA`, `50s CD`, `0.5s` cast + `3.5s` zone): Vùng tên `5.5m` tầm `22m` (`S=DEX`, **`7 × B=9.5, M=0.80`** per `P5-03`), làm chậm `-25%`.
- **Khắc chế & Điểm yếu:** Cùng pool `STA` cho cả chiêu và `Dodge` (`T_OOS ~13.3s` khi spam); nếu tiêu sạch `STA` liên tiếp sẽ mất khả năng né đòn; giáp/máu mỏng (`1,952 PhysEHP`).

### 2.4. WARDEN (`warden`) — Bảo hộ / Hồi phục Chiến trường
- **Bản sắc & Vai trò (`CONFIRMED`):** Battle-Cleric tuyến cận-trung; **không bao giờ thành healbot AFK hay bất lực khi Solo** (`Solo ST DPS 60.4%–60.7%`, `Solo Boss TTK 197.8–198.9s <= 210s`, `MagEHP 2,726` Lv 50 Human, `SelfSustainRatio 0.394–0.502x`).
- **Chỉ số:** Chính: `WIS, VIT, RES`; Phụ: `DEF` (cân bằng giáp vật lý), `AGI`.
- **Đánh thường Slot 1 (`Radiant Strike`):** `0.95s` cơ bản, đánh cận chiến thánh quang `3.5m`, `S = WIS`, **`M = 0.75`** (`HOLY`, `#32` guardrail), **`0` cost**, **hồi `+3.0 MP` khi trúng đích (`1.5s` ICD)** — duy nhất Class có hồi tài nguyên trên Slot 1 để duy trì chiến đấu lâu dài mà vẫn buộc áp sát.
- **Nội tại Class (`PROPOSED` in-memory): *Beacon of Grace*** — Tung `Healing Light`, `Sacred Shield`, hoặc `Purifying Wave` tích tầng `Grace` (`+4%` hiệu quả Heal/Shield, tối đa `3` tầng = `+12%`, `8s`); khi `Sacred Shield` vỡ hoặc hết hạn sau khi đỡ ít nhất 1 hit (`Shield Rebuke`, `3s` ICD), hồi **`+4.0 MP`**.
- **Bộ 5 Kỹ năng (`CONFIRMED` tên, kèm Fallback Solo M2.2 rõ ràng):**
  1. `Healing Light` (`20/35/54 MP`, **`7.5s` CD**, `0.4s` cast): Hồi mục tiêu (`16m`) hoặc **`100%` bản thân khi Solo** (`S=WIS`, `B=18, M=1.40`, scale `0.030/lv`).
  2. `Sacred Shield` (`25/42/63 MP`, `10s CD`, `5.0s`): Tạo khiên (`S=WIS`, `B=22, M=1.30`, cap `<= 45% MaxHP`) + `+20% RES` cho đồng minh (`16m`) + `50%` cho bản thân (Solo: `100%` bản thân + xung phản công nhẹ khi bị đánh cận chiến).
  3. `Purifying Wave` (`25/42/63 MP`, **`12s` CD**): Xung `6.0m` giải tối đa `2` debuff (Burn/Bleed/Slow/Chill), đẩy lùi `1.5m`, gây sát thương `HOLY` (`S=WIS`, **`B=16, M=1.45`**) và hồi nhẹ bản thân/đồng minh (`B=8, M=0.60`).
  4. `Guardian Bond` (`27/45/68 MP`, `20s CD`, `8.0s`): **M6 Party:** Chia trước giảm trừ **`25%`** sát thương đồng minh qua Warden với cờ **`REDIRECTED_BOND` 1-hop** (không lặp vòng, tự ngắt `>16m` hoặc `Warden HP < 20%`). **M2.2 Solo Fallback:** Lời thề đơn độc `+20% DEF/RES`, `+20%` Poise DR, **`1.5% MaxHP/s`** regen (`P5-05`).
  5. `Ultimate: Divine Sanctuary` (`56/90/133 MP`, `60s CD`, `0.5s` cast, `6.0s`, `6.5m` rad): Vùng thánh địa **không cộng dồn nhiều vùng**: hồi mỗi giây (`B=10, M=0.70`) + `-20%` DR + miễn nhiễm Knockback cho phe ta; đồng thời đốt sát thương `HOLY` (`S=WIS`, **`6 × B=12, M=0.85`** per `#32`) + `-20%` Slow cho địch.
- **Khắc chế & Điểm yếu:** DPS đơn mục tiêu và cơ động thấp nhất trong 4 Class; đẩy văng khỏi vòng `6.5m` `Divine Sanctuary` sẽ cắt đứt ngay hào quang buff/hồi máu.
