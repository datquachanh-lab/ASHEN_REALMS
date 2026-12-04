# 05 – BỘ ĐẶC TẢ HOÀN CHỈNH 31 KỸ NĂNG & ĐÒN ĐÁNH (`Slot 1` + 27 Kỹ năng Chủ động)
**Milestone:** 2.2 – Combat & Skill Foundation  
**Đồng bộ tuyệt đối với:** [06_SKILL_BALANCE_TABLE.csv](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/06_SKILL_BALANCE_TABLE.csv) (`93` dòng V2) & [04_skills_revised.md](../05_revised_design/04_skills_revised.md)  
**Trạng thái:** Tên kỹ năng giữ `CONFIRMED` theo `MASTER_BLUEPRINT.md`; toàn bộ thông số `Cost / CD / Cast / B / M / Range / VFX / SFX` là `PROPOSED` / `PENDING_OWNER`.

---

## 1. Kiến trúc Thực thi & Khóa An toàn Hotbar 1–7 (`SkillExecutor` & `CooldownManager`)

1. **Đánh thường Slot 1 (Chuột trái — `0` Cost):**
   - Nhịp cơ bản: `1.00s` (Vanguard), `0.95s` (Arcanist & Warden), `0.90s` (Ranger); giảm theo `AGI` nhưng **chặn cứng ở `0.60s` (`nextBasicAttackNano` trên `CombatClock`)** chống macro.
   - Bỏ hoàn toàn cơ chế giương cung chuột phải Vanilla cho Ranger; tất cả `basic_*` dùng tia RPG/nón cận chiến.
   - Chỉ `Warden` có hồi **`+3.0 MP` (`1.5s` ICD)** trên Slot 1; `Vanguard`, `Arcanist`, `Ranger` không hồi tài nguyên trên Slot 1.
   - **An toàn M2.1 (`CharacterResources.consume`):** `SkillExecutor` bỏ qua bước gọi `consume()` khi `cost <= 0.0`, tránh mã lỗi `INVALID_AMOUNT`.
2. **Bảo vệ Vật phẩm Hotbar (`G-01`, `G-14`):**
   - Trước khi `SkillManager.syncHotbar(Player)` gắn icon vào Slots 1–7, **sơ tán toàn bộ vật phẩm sẵn có** trong 7 ô đó vào túi đồ còn trống (hoặc rớt đất an toàn).
   - Khóa PDC `ashenrpg:protected` + `skill_icon` + `owner_uuid`: hủy `PlayerDropItemEvent`, `InventoryClickEvent` (`NUMBER_KEY`, `Shift-click`, `SWAP_OFFHAND`), `InventoryDragEvent`, `PrepareItemCraftEvent`, Bundle, Item Frame, Armor Stand, và lọc khỏi `PlayerDeathEvent#getDrops()`.
3. **Hiển thị Cooldown & Chống Relog (`Paper 1.21.4` + Schema v2):**
   - Gắn `UseCooldownComponent` (`setCooldownGroup(NamespacedKey)` theo `ashenrpg:skill_<id>`) để không trùng `Material` trên thanh kỹ năng.
   - GCD chung **`0.50s`** cho chiêu thường; **`0.25s` micro-GCD** (miễn trừ GCD chuẩn) cho chiêu phản xạ (`Counter Stance`, `Arcane Shield`, `Elven Focus`, `Veil of Shadow`).
   - `CooldownManager` dùng `System.nanoTime()` giữ cooldown còn hạn trong RAM qua `PlayerQuitEvent` (chống relog reset Ulti không cần Schema v3); khi chết giữ lại các cooldown `> 15.0s`.

---

## 2. Bảng Tổng hợp Toàn bộ 4 Đòn Slot 1 + 27 Kỹ năng (`Early Lv 5 / Mid Lv 25 / Late Lv 50`)

*(Cột `Cost`, `DMG (Thường)`, `Heal/Khiên` được liệt kê lần lượt ở **Lv 5 / Lv 25 / Lv 50** theo đúng `06_SKILL_BALANCE_TABLE.csv` `Calculated`; đơn vị `Cooldown / Cast / Dur` tính bằng giây `s`.)*

### 2.1. Slot 1 – Đòn Đánh Thường (`0` Cost, Chuột Trái, `Weapon B = 13 / 18 / 30` ở Lv 5/25/50)

| ID | Tên hiển thị | Class | Target & Range | Cadence gốc (Floor) | `M` (`S`, Elem) | Poise (`Lv5/25/50`) | Sát thương Mitigated (`Lv5/25/50`) | Ghi chú đặc biệt |
|---|---|---|---|---:|---|---:|---:|---|
| `basic_vanguard` | `Broadsword Cleave` | Vanguard | Nón cận chiến `3.2m / 70°` | `1.00s` (`0.60s`) | `0.72` (`STR`, `PHYSICAL`) | `9.0 / 13.8 / 21.0` | `13.6 / 26.3 / 54.2` | `+ 0.40` quét tối đa 2 địch phụ |
| `basic_arcanist` | `Arcane Focus Bolt` | Arcanist | Tia thẳng `12.0m / 0.4m` | `0.95s` (`0.60s`) | `0.65` (`INT`, `ARCANE`) | `4.5 / 6.9 / 10.5` | `12.9 / 25.1 / 52.0` | Yếu hơn `Arcane Bolt` rõ rệt |
| `basic_ranger` | `Quick Arrow Shot` | Ranger | Tia tên nhanh `22.0m / 0.3m` | `0.90s` (`0.60s`) | `0.80` (`DEX`, `PHYSICAL`) | `5.6 / 8.6 / 13.0` | `16.2 / 31.8 / 67.0` | Chuột trái, không tốn tên Vanilla |
| `basic_warden` | `Radiant Strike` | Warden | Cận chiến thánh quang `3.5m` | `0.95s` (`0.60s`) | `0.75` (`WIS`, `HOLY`) | `5.6 / 8.6 / 13.0` | `14.6 / 28.1 / 58.0` | **Hồi `+3.0 MP` khi trúng (`1.5s` ICD)** |

### 2.2. Hai mươi Kỹ năng Class (Slots 2–5 & Slot 7 Ultimate)

| Class | Slot | Skill ID & Tên (`CONFIRMED`) | Loại & Cost (`Lv5/25/50`) | CD / Cast / Dur | Target & Range | `baseB × M` (`Hits`, `S`, `Elem`) | DMG Mitigated (`Lv5/25/50`) | Heal/Khiên (`Lv5/25/50`) | Hiệu ứng, Combo & Counterplay chính |
|---|---|---|---|---:|---|---|---:|---:|---|
| **Vanguard** | 2 | `shield_bash` (`Shield Bash`) | `STA 19/24/31` | `7.0s / 0.15s / 1.2s` | Dash `4.5m` + Nón `2.5m` | `10 × 1.05` (`1`, `DEF`, `PHYSICAL`) | `19.4 / 50.3 / 98.4` | `0` | `35` Poise (ưu tiên ngắt chiêu), `1.2s` Stun; mồi `Heavy Strike`. Counter: Dodge ngang lúc lao `0.15s`. |
| **Vanguard** | 3 | `heavy_strike` (`Heavy Strike`) | `STA 28/35/45` | `9.0s / 0.55s / 5.0s` | Nón `3.5m / 110°` (max 2) | `14 × 1.70` (`1`, `STR`, `PHYSICAL`) | `41.6 / 106.1 / 206.1` | `0` | `50%` Poise DR khi gồng; `+20%` vs Stun; `-15% DEF` `5s`. Counter: báo chiêu `0.55s` rất rõ. |
| **Vanguard** | 4 | `iron_wall` (`Iron Wall`) | `MP 25/39/60` | `18.0s / 0s / 4.5s` | Self + Taunt `6.0m` | `0` (`Buff`) | `0` | `0` | `-35%` DR nhân dồn (cap `65%`), miễn Knockback, PvE Taunt. Counter: giữ cự ly / dùng DoT. |
| **Vanguard** | 5 | `counter_stance` (`Counter Stance`) | `STA 19/24/31` | `12.0s / 0s / 1.5s` | Window → PBAoE `3.5m` | `13 × 1.55` (`1`, `STR`, `PHYSICAL`) | `35.2 / 89.9 / 174.5` | `0` | Đỡ `75%` 1 hit trực tiếp (không DoT/Unblockable) → phản công `40` Poise + `1s` Stagger + `+7.5 STA`. |
| **Vanguard** | 7 | `unbreakable` (`Unbreakable`) | `STA 42/54/69` | `55.0s / 0.25s / 6.0s` | Self + Shock `5.0m` | `20 × 1.60` (`1`, `STR`, `PHYSICAL`) | `56.0 / 142.7 / 277.1` | Sh: `98.0 / 224.5 / 382.7` | Shield `<=45% MaxHP`, `-35%` DR (cap `75%`), miễn CC/Poise Break. |
| **Arcanist** | 2 | `arcane_bolt` (`Arcane Bolt`) | `MP 11/21/34` | `2.5s / 0.20s / 4.0s` | Tia `22.0m / 0.45m` | `12 × 1.35` (`1`, `INT`, `ARCANE`) | `29.6 / 76.3 / 148.9` | `0` | Gắn `Arcane Mark` (`4s`) để `Flame Burst`/`Frost Nova` kích nổ `+35% B` + `+4/+8 MP`. |
| **Arcanist** | 3 | `flame_burst` (`Flame Burst`) | `MP 22/38/59` | `8.0s / 0.45s / 3.0s` | Vùng `16m / 3.5m` | `16 × 1.75` (`1`, `INT`, `FIRE`) | `61.1 / 157.3 / 306.3` | `0` | `Burn 3s` (`20%` hit); `+20%` Thermal Shock vs `Chill` (`Frost Nova` only). Counter: né vòng báo `0.45s`. |
| **Arcanist** | 4 | `frost_nova` (`Frost Nova`) | `MP 20/35/54` | `12.0s / 0.15s / 3.0s` | Vòng quanh thân `5.0m` | `12 × 1.20` (`1`, `INT`, `FROST`) | `26.3 / 67.8 / 132.4` | `0` | `1.25s` Root + `3s` Chill (`-35%` Slow). Counter: chiêu tầm xa `> 5m`. |
| **Arcanist** | 5 | `arcane_shield` (`Arcane Shield`) | `MP 25/42/64` | `16.0s / 0s / 5.0s` | Self + Nổ vỡ `3.0m` | `B=12+0.9*INT+0.6*WIS` | `0` (nổ vỡ nhỏ) | Sh: `50.2 / 121.0 / 209.6` | Khiên ~`18–22% MaxHP` + `50%` Poise DR khi còn khiên. |
| **Arcanist** | 7 | `meteor_fall` (`Meteor Fall`) | `MP 50/81/121` | `50.0s / 0.90s / 4.0s` | Vùng `20m / 5.5m` | **`24 × 2.45`** (`1`, `INT`, `FIRE`) | `124.6 / 320.5 / 624.4` | `0` | `0.9s` cast + `0.8s` rơi (`1.7s` báo trước), `45` Poise + `1s` Stun tâm `3m` + vùng cháy `4s`. |
| **Ranger** | 2 | `precise_shot` (`Precise Shot`) | `STA 19/24/31` | `6.0s / 0.50s / 0s` | Tia `28.0m / 0.35m` | `15 × 1.85` (`1`, `DEX`, `PHYSICAL`) | `58.2 / 150.7 / 298.1` | `0` | `+25%` CRIT; `+20%` vs mục tiêu có `Trapped` (hoạt động trên Boss). Counter: ngắt lúc gồng `-25%` tốc. |
| **Ranger** | 3 | `rapid_volley` (`Rapid Volley`) | `STA 23/30/38` | `9.0s / 0.30s / 0s` | Nón 5 mũi `14m / 35°` | **`6.5 × 0.72`** (`5`, `DEX`, `PHYSICAL`) | `43.9 / 113.8 / 225.3` | `0` | 5 mũi roll CRIT riêng (`Deadeye Rhythm` bị khóa `2.0s` ICD → tối đa 1 proc). Counter: giữ cự ly/lách. |
| **Ranger** | 4 | `hunter_trap` (`Hunter Trap`) | `STA 19/24/31` | `14.0s / 0s / 4.0s` | Ném `8m / 1.8m` (max 1) | `10 × 1.10` (`1`, `DEX`, `PHYSICAL`) | `20.6 / 53.5 / 105.9` | `0` | Nổ gắn `1.8s` Root + `4s` `Trapped/Exposed` (`+15%` CRIT DMG nhận vào). Counter: né vòng cảnh báo `0.6s` gài. |
| **Ranger** | 5 | `shadow_step` (`Shadow Step`) | `STA 21/27/35` | `12.0s / 0s / 2.0s` | Tốc biến `7.0m` | `0` (`Buff`) | `0` | `0` | **`0.0s` i-frames**, **`0.8s` khóa sau Dodge**, check LOS/dọc `<=1.5` block, `+15%` Speed `2s` *(0 burst)*. |
| **Ranger** | 7 | `rain_of_arrows` (`Rain of Arrows`) | `STA 42/54/69` | `50.0s / 0.50s / 3.5s` | Vùng `22m / 5.5m` (7 đợt) | **`9.5 × 0.80`** (`7`, `DEX`, `PHYSICAL`) | `99.7 / 258.7 / 512.2` | `0` | 7 đợt mỗi `0.5s`, `-25%` Slow trong vùng. Counter: lướt `Dodge` thoát vùng giảm `40%+` sát thương. |
| **Warden** | 2 | `healing_light` (`Healing Light`) | `MP 20/35/54` | **`7.5s / 0.40s / 0s`** | Tia đồng minh `16m` / Solo | `18 × 1.40` (`1`, `WIS`, `HOLY`) | `0` | H: `46.1 / 120.6 / 262.7` | Solo hồi `100%`; Party `+25%` splash bản thân; tích `Grace`. Counter: ngắt cast `0.4s` hoặc dồn damage. |
| **Warden** | 3 | `sacred_shield` (`Sacred Shield`) | `MP 25/42/63` | `10.0s / 0s / 5.0s` | Tia `16m` / Solo | `22 × 1.30` (`1`, `WIS`, `HOLY`) | `0` | Sh: `52.3 / 136.9 / 298.1` | Khiên `<=45% MaxHP` + `+20% RES`; vỡ trả **`+4 MP` (`Shield Rebuke`)**. Solo thêm phản xung cận chiến. |
| **Warden** | 4 | `purifying_wave` (`Purifying Wave`) | `MP 25/42/63` | **`12.0s / 0s / 1.5s`** | Quanh thân `6.0m` | **`16 × 1.45`** (`1`, `WIS`, `HOLY`) | `41.7 / 106.3 / 206.4` | H: `8.8 / 23.0 / 50.0` | Giải `2` debuff, đẩy lùi `1.5m`, gây AoE `HOLY` (`#32`), hồi phụ nhẹ (`B=8, M=0.60`). |
| **Warden** | 5 | `guardian_bond` (`Guardian Bond`) | `MP 27/45/68` | `20.0s / 0s / 8.0s` | Dây `16m` / Solo Vow | `Buff / Hot` (`WIS`, `HOLY`) | `0` | H(Solo): `43.5 / 99.9 / 170.5` | Party: chia `25%` pre-mit `REDIRECTED_BOND` (1-hop); Solo: `+20% DEF/RES`, `+20%` Poise DR, `1.5% HP/s`. |
| **Warden** | 7 | `divine_sanctuary` (`Divine Sanctuary`) | `MP 56/90/133` | `60.0s / 0.50s / 6.0s` | Vùng `10m / 6.5m` (6s) | **`12 × 0.85`** DoT / `10 × 0.70` Heal | `110.0 / 280.5 / 544.4` | H: `76.8 / 201.0 / 437.8` | Không cộng dồn vùng; đồng minh `-20%` DR & KB Immune; địch dính DoT + `-20%` Slow. Counter: đẩy ra ngoài `6.5m`. |

### 2.3. Bảy Kỹ năng Chủng tộc (Slot 6)

| Race | Skill ID & Tên (`CONFIRMED`) | Cost (`Lv5/25/50`) | CD / Cast / Dur | Target & Scaling | DMG / Khiên (`Lv5/25/50`) | Hiệu ứng & Quy tắc An toàn |
|---|---|---:|---:|---|---:|---|
| **Human** | `human_resolve` (`Human Resolve`) | `STA 13/16/21` | `24.0s / 0s / 5.0s` | Self (`Buff`) | `0` | `+8%` sát thương gây ra (`D_out` cộng dồn). |
| **High Elf** | `elven_focus` (`Elven Focus`) | `MP 11/21/34` (`10` base) | `22.0s / 0s / 8.0s` | Self (`Buff`) | `0` | `-15%` CD chiêu Class kế tiếp (Ult tối đa **`-4.0s`**, CDR tổng **`<= 35%`**). CD bắt đầu **khi dùng hoặc hết `8s`**. |
| **Dwarf** | `mountain_stance` (`Mountain Stance`) | `STA 16/20/26` | `25.0s / 0s / 4.0s` | Self (`Buff`) | `0` | `-20%` DR nhận vào (nhân dồn, cap `65%/75%`). **Không có miễn Knockback**. |
| **Drakari** | `dragon_roar` (`Dragon Roar`) | `STA 16/20/26` | `24.0s / 0.35s / 3.0s` | PBAoE `5.0m` (`S = max(4 stats)`, `FIRE`) | `29.3 / 74.6 / 144.8` | `B=14, M=1.15`, `18` Poise, `-25%` Slow `3s` (không kích `Thermal Shatter`). *(Tùy chọn `OPT-02`: `11/1.05`)* |
| **Beastfolk** | `predator_instinct` (`Predator Instinct`) | `STA 15/19/24` | `25.0s / 0s / 6.0s` | Self (`Buff`) | `0` | `+12.0` FLAT `CRIT` (`ModifierOperation.FLAT`), kẹp `[0..100]`. |
| **Umbrakin** | `veil_of_shadow` (`Veil of Shadow`) | `MP 17/30/47` | `28.0s / 0s / 3.0s` | Self (`SHADOW`) | `0` | Tàng hình `3.0s`, dấu vết `0.3s`, **`0` Ambush**, **`0` Boss Reset**; phá ngay khi cast/đánh/Dodge/`Shadow Step`/trúng đòn. |
| **Seraphim** | `celestial_blessing` (`Celestial Blessing`) | `MP 17/30/47` | `30.0s / 0s / 5.0s` | Aura `10m` (`WIS`, `HOLY`) | Sh: `30.2 / 81.4 / 145.4` | `5% MaxHP + 0.70*WIS` (cap `45%`); Solo `100%` self; Party `100%` self + `50%` × `2` đồng minh thấp %HP nhất, lockout `15s Celestial Grace`. |

---

## 3. Hướng dẫn VFX & SFX Chuẩn Paper 1.21.4 (Thẩm mỹ & Hiệu năng)

- Mọi Particle (`Particle.SWEEP_ATTACK`, `Particle.END_ROD`, `Particle.FLAME`, `Particle.SNOWFLAKE`, `Particle.WITCH`, `Particle.TOTEM_OF_UNDYING` giới hạn hạt) và Sound (`Sound.ITEM_SHIELD_BLOCK`, `Sound.BLOCK_BELL_USE`, `Sound.ENTITY_ENDER_DRAGON_GROWL` nhỏ âm lượng, `Sound.ENTITY_BLAZE_SHOOT`, v.v.) **chỉ phát trên Main Thread** và giới hạn mật độ hạt (`<= 25` hạt/vòng tròn nhỏ, `<= 40` hạt/Ultimate) để giữ 20 TPS ổn định trong Party 5 người.
- Các kỹ năng vùng (`Meteor Fall`, `Rain of Arrows`, `Divine Sanctuary`, `Flame Burst`, `Hunter Trap`) bắt buộc có **vòng tròn báo hiệu (telegraph ring) dưới mặt đất** giúp người chơi và đối thủ phản ứng né `Dodge` đúng chuẩn Soulslike.
