# 02 – ĐẶC TẢ HỆ THỐNG CHIẾN ĐẤU & CÂN BẰNG (`DamageCalculator`, Dodge, Poise & CC)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Trạng thái:** `CONSENSUS` (`PROPOSED` / `PENDING_OWNER` cho mọi con số mới; đồng bộ 100% với `05_revised_design/01_combat_revised.md` và `balance_model.py` V2)

---

## 1. Công thức Sát thương Độc lập (`DamageCalculator`)

Mọi sát thương người chơi, quái vật và kỹ năng đều đi qua `DamageCalculator` thuần Java (không phụ thuộc Vanilla Armor, Sharpness/Protection enchants, hay Strength/Resistance potions):

$$\text{FinalDamage} = \max\left(1.0,\; B(L) \times (1 + S \times R) \times M \times C \times E_{\text{elem}} \times K_{\text{crit}} \times D_{\text{mod}}\right)$$

### 1.1. Các thành phần & Quy tắc Ánh xạ (`PROPOSED`)
| Ký hiệu | Định nghĩa & Công thức chính xác |
|---|---|
| **$B(L)$** | Sát thương nền theo cấp/tier:<br>- **Kỹ năng sát thương:** $B_{\text{skill}}(L) = \text{baseB} \times (1 + 0.050 \times (L - 1))$ (`1.00×` ở Lv 1 → `2.20×` ở Lv 25 → `3.45×` ở Lv 50).<br>- **Vũ khí Slot 1 (`P5-01`):** Không vũ khí = `6.0`; Tier 1 (Lv 1–8) = `10.0`; Tier 2 (Lv 9–16) = `13.0`; Tier 3 (Lv 17–30) = `18.0`; Tier 4 (Lv 31–45) = `24.0`; Tier 5 (Lv 46–50+) = `30.0` (kẹp theo cấp người chơi để chống buôn Netherite Lv 1). |
| **$S$** | Chỉ số scale theo loại đòn:<br>- Cận chiến vật lý: **`STR`** (`Shield Bash` HP vẫn dùng `DEF` theo `skill_balance_calculated.csv` V2 hoặc `STR` kèm `DEF` Poise). *Lưu ý:* Trong `balance_model.py` V2, `Shield Bash` scale `S = DEF` (`B=10, M=1.05`).<br>- Tầm xa vật lý (`Ranger`): **`DEX`**.<br>- Phép thuật (`Arcanist`): **`INT`**.<br>- Thánh thuật / Hồi phục (`Warden`): **`WIS`**.<br>- Thích ứng (`Drakari Dragon Roar`): **`max(STR, INT, DEX, WIS)`**. |
| **$R$** | Hệ số scale mặc định: **`0.025`** (`+2.5%` mỗi điểm chỉ số $S$; `S = 10` → `1.25×`, `S = 100` → `3.50×`). |
| **$M$** | Hệ số riêng từng kỹ năng / Slot 1 (xem `06_SKILL_BALANCE_TABLE.csv`). |
| **$C$** | Hệ số giảm trừ từ `DEF` (Vật lý) hoặc `RES` (Phép/Nguyên tố/Holy/Shadow):<br>$$C = \max\left(0.20,\; \frac{150.0}{150.0 + A_{\text{eff}}}\right)$$ Sát thương `TRUE` (và sát thương phản hồi 1-hop `REDIRECTED_BOND` chỉ chia pre-mitigation) dùng `C = 1.0` ở bước phát. Giáp cộng tối đa `80%` DR (`C >= 0.20`). |
| **$E_{\text{elem}}$** | Hệ số nguyên tố (6 nhãn: `PHYSICAL, ARCANE, FIRE, FROST, HOLY, SHADOW`):<br>$$E_{\text{elem}} = \max\left(0.25,\; (1 + \text{ElemDmgBonus}) \times (1 - \text{clamp}(\text{ElemRes}, -0.50, 0.60))\right)$$ Ví dụ `Drakari`: `+0.04` khi đánh `FIRE`, nhận thêm `+3%` sát thương từ `FROST` (`ElemRes = -0.03` → `×1.03`). |
| **$K_{\text{crit}}$** | Bốc thăm từ `clamp(CRIT / 100.0, 0.0, 1.0)`. Khi chí mạng:<br>$$K_{\text{crit}} = \text{clamp}(1.50 + \text{CritDmgBonus} + \text{RaceCritDmgMod},\; 1.10,\; 2.25)$$ (`Seraphim` mang `-0.03`, tức `1.47×`). Đòn Hồi phục/Khiên **không** chí mạng. |
| **$D_{\text{mod}}$** | Tích của **Bucket Outgoing Additive** ($1 + \sum \text{dmgBonus}$, ví dụ `Human Resolve +0.08`, `Exposed +0.15`) và **Incoming Buff-DR Multiplicative**:<br>- Buff giảm sát thương nhận vào nhân dồn với nhau (`Mountain Stance 0.80`, `Iron Wall 0.65`, `Unbreakable 0.65`, `Divine Sanctuary 0.80`) và **kẹp cứng**: tối đa **`65%` DR (`>= 0.35`)** nếu không có Ultimate, và **`75%` DR (`>= 0.25`)** khi có Ultimate.<br>- Trần kết hợp với giáp $C$: $\max(0.12,\; C \times D_{\text{in}}) \implies$ sát thương tối thiểu luôn `>= 12%` (`<= 88%` tổng DR trên mọi đòn đánh trực tiếp ngoài Parry `Counter Stance` và `0.40s` i-frames). |

---

## 2. Cơ chế Soulslike Dodge & Đồng hồ Đơn điệu `CombatClock`

1. **Đồng hồ đơn nhất (`CombatClock`):** Tất cả cooldown, GCD, i-frames, cast windup, thời gian trạng thái, CC DR, và Combat Tag (`6.0s`) dùng `System.nanoTime()` để miễn nhiễm tụt TPS server và nhảy giờ NTP.
2. **Thông số `DodgeListener` (`DEC-08`):**
   - **Phím kích hoạt:** **`F`** (hủy `PlayerSwapHandItemsEvent` trên Hotbar 1–7) là chính; **Nhấn đúp `Shift` trong `300ms`** là phụ (giữ nguyên giữ `Shift` để ngồi/bám mép khối).
   - **Chi phí & Cooldown:** Cố định **`25.0 STA`** (`22.5 STA` cho `Umbrakin` Option B). Base CD **`1.20s`**, giảm theo `AGI` nhưng **chặn sàn cứng ở `1.10s`**.
   - **Thời gian bất tử (i-frames):** **`0.40s` (`400ms`)** (`CONFIRMED` theo Blueprint). Bỏ qua `noDamageTicks` Vanilla cho các đòn đánh RPG riêng biệt.
   - **Khóa tung chiêu & Phạt hủy chiêu:** Trong suốt **`0.40s`** sau khi Dodge, khóa tung mọi kỹ năng (`post-Dodge cast lock`). Hủy chiêu đang gió (`Dodge-Cancel`) tốn `0` mana/stamina kỹ năng và không ăn full CD, **nhưng lập tức xóa Hyper-Armor gió và gắn `1.50s` mini-CD** lên kỹ năng vừa hủy.
   - **Vật lý & Ngoại lệ (`XZ`-only):** Lướt ngang (`velocity ~1.10–1.15`, chỉ nhích `0.15` Y khi đang chạm đất hoặc `coyote <= 0.10s`, bảo toàn `fallDistance`). i-frames **không** né được sát thương `FALL`, `VOID`, `DROWNING`, `SUFFOCATION`, `REDIRECTED_BOND`, hay Boss Wipe.

---

## 3. Hồi phục, Cầu nối Vanilla HP, `POISE`, CC, DoT & Death Penalty

- **Công thức Hồi máu & Khiên (`P5-05`):**
  $$\text{Heal hoặc Shield} = B_{\text{heal}}(L) \times (1 + S \times R) \times M,\quad B_{\text{heal}}(L) = \text{baseB} \times (1 + 0.030 \times (L - 1))$$
  *(Không bị `DEF`/`RES` giảm; `Umbrakin` chịu `-3%` trên lượng hồi máu chủ động nhận vào, không ảnh hưởng Khiên hay regen ngoài giao tranh.)*
- **Trần Khiên Thống nhất (`DEC-05`):** Tổng giá trị toàn bộ lớp Khiên Hấp Thụ trên 1 người chơi (chỉ giữ trong RAM, ưu tiên trừ khiên sắp hết hạn trước) bị kẹp ở **`45% MaxHP`** — **không có ngoại lệ `100%` cho `Unbreakable`**.
- **Cầu nối Vanilla HP ↔ RPG HP (`DEC-09`):** RPG `HP` là nguồn chân lý duy nhất. Hiển thị tim Vanilla được quy chuẩn liên tục về `clamp(RPG_HP / MaxHP * 20.0, 0.5, 20.0)` khi `RPG_HP > 0` trên Paper Main Thread, đồng bộ ActionBar HUD (`HP | MP | STA | POISE`) và chặn hồi máu từ thức ăn/Potion/Totem Vanilla.
- **`POISE` & Ngắt chiêu (`CLAMP_CURRENT`-safe):**
  - Sát thương Poise kỹ năng tăng theo $1 + 0.030 \times (L - 1)$.
  - Không dùng modifier tăng tạm `maxPoise` (vì `CLAMP_CURRENT` không tự tăng `currentPoise`); thay bằng **Hyper-Armor `% Poise DR`** (`50%` trong lúc gồng `Heavy Strike` hoặc khi đang có `Arcane Shield`). Khi trừ Poise dùng `consume(uuid, POISE, Math.min(poiseDmg, currentPoise))`.
  - Khi `POISE == 0`: Ngắt chiêu đang gồng (`1.0s` Stagger, mất `50%` chi phí chiêu, `2.0s` fizzle CD), ngay sau Stagger **hồi đầy `100% MaxPOISE`** + **`2.5s` miễn nhiễm Stagger** (`Boss` khi vỡ Poise choáng `2.0s` và nhận `+15%` sát thương).
- **CC Diminishing Returns & DoT (`DEC-06`):**
  - Gộp **`HARD_CC + ROOT`** vào một nhóm DR `12.0s`: `100% → 50% → 25% → Miễn nhiễm 3.0s`. Làm chậm (`Slow`) không cộng dồn (chỉ lấy hiệu ứng mạnh nhất, tối đa `-50%` thường / `-30%` lên Boss, sàn tốc chạy `>= 40%`). Boss miễn nhiễm Hard CC/Root/Knockback và tự quy đổi thành sát thương Poise (nhưng vẫn dính `Exposed`, `Chill`, `Sunder`).
  - DoT (`Burn`, `Bleed` xuyên `50% DEF`, `Poison`) tick mỗi `1.0s`, lấy snapshot chỉ số lúc thi triển, `0` sát thương Poise, không kích hoạt Parry hay né tránh.
- **Death Penalty (`DEC-09`):**
  - Thực thi dưới `deathLock` theo UUID: trừ **`10%` XP cấp hiện tại** (không tụt cấp, thêm phương thức nguyên tử `applyDeathXpPenalty` trong `CharacterManager` dùng `CharacterRepository.update` của Schema v2).
  - Giữ các cooldown `> 15.0s` khi chết; hồi sinh (và khi login lại nếu SQLite còn `current_hp <= 0`) đặt tài nguyên về **`100%` HP/MP/STA/POISE**, xóa hiệu ứng bất lợi và cấp **`3.0s` Respawn Grace**.
  - Hook tách rời: **M3 Durability** mặc định `NoOp` (hoặc toggle `5%` Vanilla kẹp min `1`); **M5 Sanctuary** đọc tọa độ từ `combat.yml` với fallback về `world_nexus`.
