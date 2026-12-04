# WP-05 · Kiểm toán thiết kế hệ kỹ năng và bộ kỹ năng M2.2b

**ASHEN REALMS: THE ETERNAL TOWER · 03/12/2026 · Kiểm toán trước WP05_01..06**

Có đủ **4 đòn Slot 1, 20 kỹ năng class, 7 kỹ năng chủng tộc và 4 nội tại class**. CSV có 93 dòng dữ liệu cho 31 ID, mỗi ID có mặt đúng một lần ở Lv5, Lv25 và Lv50. Bốn nội tại dùng sự kiện chiến đấu nên không có dòng CSV riêng. Chữ ký Owner đã khóa bảng class, nhưng bốn class trong cấu hình hiện hành đều chưa nhận modifier. Hai việc cần Owner phân xử đầu tiên là nguồn thông số dùng cho executor và đường áp dụng đòn PvE lên mob. Nếu chỉ nối executor vào đường damage hiện hành, các kỹ năng chính của WP-05 sẽ thiếu đích đánh trong Tower.

### Căn cứ và mức thẩm quyền

- `MASTER_BLUEPRINT.md` phần II, Final 01/03/04/05 xác định tên, vai trò, chủng tộc, bố trí hotbar. Final 05 tự ghi các con số là **PROPOSED / PENDING_OWNER**. CSV là kết quả tính theo profile tham chiếu. Mô hình, biên bản và trạng thái **CLOSED** ở Final 10 là bằng chứng về thiết kế và mô phỏng.
- Chữ ký có hiệu lực nằm ở [WP04_06 revision 1.5, §§1–2](../12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md). Các phương án cũ về Human, Umbrakin, Dragon Roar, HP nền, PvP mặc định và tier Lv5 đã được phân xử. Những dòng đó trong Final 12 hoặc UNRESOLVED_ISSUES phải đọc theo ngày và phạm vi chữ ký.
- [Báo cáo WP04-S5](../12_wp04_combat_foundation/WP04_S5_PACKAGING_REPORT.md) ghi nhận baseline 279/279 PASS. Đây là kiểm toán tĩnh. Mức độ hoàn thiện của một hook được xác định theo đường gọi đang có trong Java.

## 1. Quyết định ràng buộc WP-05

| Quyết định đã ký | Giá trị cần kế thừa | Ý nghĩa đối với kit |
|---|---|---|
| BASE-03 A | Human nhân 1,03 với DEF, CRIT, RES | Dùng snapshot stat đã resolve, tránh cộng CRIT lần hai. |
| BASE-04 A | Bảng DEC-03 của bốn class, Ranger +6 CRIT flat và 0% CRIT | Khớp hai map stat và resource trước khi so fixture. |
| OPT-02 A | Dragon Roar B=14, M=1,15 | Giữ cặp này khi chọn nguồn cho các skill còn lại. |
| OWN-01 B | Umbrakin Dodge 22,5 STA thay cho 25, không roll né ngẫu nhiên | S4 đã xử lý trong CombatLife.dodge. |
| OWN-02 A | Iron Wall **22 MP cơ sở**. DR buff nhân dồn, trần 65% thường / 75% Ult, sàn kết hợp 0,12, tổng khiên tối đa 45% MaxHP, timer đơn điệu, Dodge/Poise/CC V2 | 25/39/60 MP trong CSV là ba mức đã scale. Tỷ lệ cấp một lớp khiên và trần tổng khiên là hai tham số độc lập. |
| Oracle #1 B / #2 A | Lv1–4 B=10, Lv5 B=13. Shield Bash dùng **DEF cho sát thương HP** | Caller resolve B và S trước DamageCalculator. Poise có base riêng. |
| BASE-01 B / BASE-02 A / OPT-01 B | Combat lấy stats.yml, HP nền 150, CRIT tăng riêng | Không lấy HP 100 của config.yml legacy làm fixture. |
| BASE-05 A / BASE-06 A / oracle #8–11 | PvE mặc định, duel/arena có điều kiện. M3 giữ hook durability. HP/Poise mất bão hòa, STA/MP all-or-nothing, cùng deathId, bỏ nhịp trễ, i-frame 400 ms | Sát thương kỹ năng đi cùng policy/death flow. Scheduler trễ không cho phép dồn các pulse đã lỡ. |
| Oracle #4 B / #5 A | Khiên đỡ hết giảm Poise 50% đúng một lần, vỡ giữa đòn giữ base Poise trước hyper-armor. Cùng expiry dùng FIFO, cap cắt grant mới. HARD_CC/ROOT chung cửa sổ 12 s, 100/50/25%, miễn 3 s | Cần phân biệt Poise Break với Stun, grant nguồn nào với tổng shield trên người chơi. |

**Biên trách nhiệm.** WP-01 giữ schema v2, recovery v2, Minimal Fail-Closed và deferred close. WP-02 giữ copy-on-write CharacterData, epoch phiên, StatManager Option A, executeSync() package-private và 0 production callsites. Giữ 0 setQueryTimeout(), 0 updateBatch() trong phạm vi này. WP-03 sở hữu batch. WP-04 cung cấp combat clock, calculator, tài nguyên, CC, khiên, Dodge và tử trận. WP-05 sở hữu định nghĩa skill, input, thực thi, cooldown, passive, fallback solo. HUD và 20-heart bridge thuộc WP-06, trang bị/độ bền thật thuộc M3, party thật thuộc M6. Pure Java cho domain skill, executor và cooldown. Paper chỉ xử lý sự kiện, world, inventory, movement và hiệu ứng trên main thread.

## 2. Kiểm kê cấu hình

**classes.yml.** Danh sách primary đúng cả 4 class. Cả 8 map stat-modifiers/resource-modifiers hiện là `{}`. Bảng dưới là phần thiếu theo BASE-04 A, lấy từ [Final 03 §1](../06_final_specification/03_CLASS_DESIGN_SPECIFICATION.md). Phần trăm ở đây là modifier tương đối.

| Class | Stat flat | Stat % | Resource flat | Resource % |
|---|---|---|---|---|
| vanguard | STR +3, VIT +3, DEF +4 | STR +12, VIT +15, DEF +20 | HP +15, STA +10, POISE +15 | HP +10, POISE +20 |
| arcanist | INT +4, WIS +3, RES +2 | INT +20, WIS +15, RES +10 | MP +20 | HP −5, MP +20, POISE −10 |
| ranger | DEX +4, AGI +3, CRIT +6 | DEX +18, AGI +15, CRIT 0 | STA +15 | HP −5, STA +10, POISE −10 |
| warden | WIS +4, VIT +3, RES +4 | WIS +15, VIT +12, RES +20 | HP +10, MP +20, POISE +10 | HP +5, MP +15, POISE +10 |

**races.yml.** Đọc cùng [Final 04 §2](../06_final_specification/04_RACE_DESIGN_SPECIFICATION.md). Một dòng deferred-combat-notes chỉ mô tả hành vi. Stat và resource registry mới đọc các modifier có cấu trúc.

| ID thực tế | Hiện trạng | Phần dùng khi triển khai kit | Slot 6 |
|---|---|---|---|
| human | DEF/CRIT/RES đều 0,03, đúng BASE-03 A. Comment TODO/CONFIRM đã cũ | +8% outgoing nằm trong bucket cộng của buff | Human Resolve |
| high_elf | MP +5%, HP −2% | #34 tính phụ phí từ BaseClassMaxMP **trước** race. Dùng MaxMP cuối sẽ thu phí sai | Elven Focus |
| dwarf | DEF +5%, tốc độ mới ở ghi chú | Thiết kế ×0,97 cho chạy, tách tốc Dodge, sàn di chuyển 40%. Stance giảm damage, không cấp KB immunity | Mountain Stance |
| drakari | Map stat trống, ghi chú fire/frost | Fire gây +4%, Frost nhận +3%. Cần biết người đánh, người nhận và element. Roar dùng max(STR,INT,DEX,WIS), không kích Thermal Shatter | Dragon Roar |
| beastfolk | DEF −2%, tốc chạy +4% ở ghi chú | ×1,04 di chuyển và +12 CRIT flat tạm thời, kẹp 100. Đây là ID cho Thú nhân | Predator Instinct |
| umbrakin | Ghi chú +4% Dodge đã lỗi thời so với OWN-01 B. Java S4 dùng đúng 22,5 STA | −3% hồi máu chủ động nhận vào, loại shield và OOC regen. Veil không cấp i-frame, ambush hay reset boss | Veil of Shadow |
| seraphim | RES +4%, ghi chú −3% crit damage | delta crit multiplier −0,03 đưa 1,50 về 1,47. Caller hiện truyền delta 0. Grace áp theo mục tiêu | Celestial Blessing |

**stats.yml và cấu hình ngoài.** Tám stat nền 10, CRIT 5. HP/MP/STA/POISE 150/50/100/50. Mỗi cấp +2 và CRIT +0,10 điểm %. VIT→HP ×10, WIS→MP ×4, AGI→STA ×1, DEF→POISE ×1,5. CLAMP_CURRENT giữ current khi tăng max. Các giá trị khớp chữ ký. `src/main/resources/config.yml` nằm ở gốc resources và còn phục vụ progression legacy. Không có skills.yml hoặc combat.yml đóng gói trong src/main/resources. PaperCombat đọc combat.yml tùy chọn trong data folder của plugin. Final 11 đặt config/skills.yml vào M2.2b. Chưa có loader hay schema skill để coi các bảng là cấu hình runtime.

## 3. Bốn nội tại và hành vi solo

| Class / nội tại (Final 03 §2, dòng 59/72/85/98) | Điều kiện và hiệu lực đề xuất | Dữ liệu executor cần |
|---|---|---|
| Vanguard · Unwavering Resolve | Đánh trúng, Parry với Counter Stance hoặc Bash ngắt cast. Tối đa 3 tầng trong 8 s. Mỗi tầng +4% Heavy Strike kế tiếp, giảm 4% Poise nhận | Kết quả hit/parry/interrupt, nguồn, epoch, tiêu stack đúng một lần |
| Arcanist · Arcane Resonance | Arcane Bolt đặt Mark 4 s. Flame Burst/Frost Nova kích nổ +35% B của Bolt, +4 MP hoặc +8 nếu mục tiêu Burn, ICD 2 s | Chủ Mark, snapshot B, trạng thái Burn trước khi áp hiệu ứng mới |
| Ranger · Deadeye Rhythm | Crit từ Slot 1/skill hồi 4 STA và trừ 0,5 s Shadow Step. ICD 2 s, tối đa trừ 3 s mỗi chu kỳ. Rapid Volley có 5 roll riêng | Hit thật và kết quả crit từng mũi, đồng hồ của đúng chu kỳ CD |
| Warden · Beacon of Grace | Healing Light/Sacred Shield/Purifying Wave tích +4% heal/shield, tối đa 3 tầng/8 s. Sacred Shield đỡ ≥1 hit rồi vỡ/hết hạn trả 4 MP, ICD 3 s | Chủ grant, đã absorb, lý do kết thúc, chặn hai lần refund |

**Trước M6**, khi dịch vụ party chưa có, resolver chọn bản thân cho hỗ trợ. Không chọn người qua đường. [Revised Skills §§4.4–5](../05_revised_design/04_skills_revised.md)

| Skill | Solo | Khi có ally hợp lệ ở M6 |
|---|---|---|
| Healing Light | 100% heal cho mình | Ally 16 m nhận 100%, self splash 25% |
| Sacred Shield | Self 100%, phản xung khi bị đánh cận chiến | Ally 16 m nhận khiên và +20% RES, self 50% theo Final 03 |
| Purifying Wave | Self heal nhỏ, giải tối đa 2 debuff được phép, miễn 1,5 s. Vẫn gây Holy AoE và đẩy địch | Áp phần hỗ trợ lên ally hợp lệ |
| Guardian Bond | Solitary Vow 8 s, +20% DEF/RES, 20% Poise DR, 1,5% MaxHP/s ×8. Revised còn thêm +20% Healing Light kế | 25% pre-mit một hop, 1 incoming bond, cấm vòng, ngắt ngoài 16 m hoặc Warden HP <20%. Revised thêm +15% DEF/RES |
| Divine Sanctuary | Giữ 6 pulse tự heal/DR/miễn KB và Holy damage/Slow lên địch, vùng không stack | Cấp phần hỗ trợ cho ally trong vùng |
| Celestial Blessing | 100% khiên self, bỏ solo bolster | 100% self + 50% cho tối đa 2 ally thấp %HP nhất trong 10 m, khóa Grace 15 s mỗi người theo bản P5-04 |

## 4. Ma trận 31 định nghĩa và 93 ca tham chiếu

Mỗi bộ ba ứng với Lv5/25/50. Giá, B, M và tham số riêng lấy từ SkillSpec. Khi ba số bằng nhau chỉ ghi một lần. CSV dùng Track A, class skill ghép Human; racial MP ghép Arcanist, racial STA ghép Vanguard. Damage là kỳ vọng trên địch Normal. Heal và shield theo profile solo. CD đòn thường trong CSV đã tính AGI. Thời gian theo giây, Poise trong CSV đã nhân số hit. B=0 của basic trong khai báo được thay bằng tier vũ khí. So hai CSV theo toàn bộ cột và thứ tự: 93/93 dòng trùng nhau.

### Bốn Slot 1

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Broadsword Cleave <br> `basic_vanguard` · 1 | NONE 0 → 0 | 1 / 0 / 0<br>AGI 0.95/0.89/0.84 | 0 → 13/18/30 | 0.72 × 1 · STR / PHYSICAL | 9/13.8/19.8 | 13.6/26.3/54.2 · 0 · 0 |
| Arcane Focus Bolt <br> `basic_arcanist` · 1 | NONE 0 → 0 | 0.95 / 0 / 0<br>AGI 0.91/0.84/0.8 | 0 → 13/18/30 | 0.65 × 1 · INT / ARCANE | 4.5/6.9/9.9 | 12.9/25.1/52 · 0 · 0 |
| Quick Arrow Shot <br> `basic_ranger` · 1 | NONE 0 → 0 | 0.9 / 0 / 0<br>AGI 0.85/0.79/0.75 | 0 → 13/18/30 | 0.8 × 1 · DEX / PHYSICAL | 5.6/8.6/12.3 | 16.2/31.8/67 · 0 · 0 |
| Radiant Strike <br> `basic_warden` · 1 | NONE 0 → 0 | 0.95 / 0 / 0<br>AGI 0.91/0.84/0.8 | 0 → 13/18/30 | 0.75 × 1 · WIS / HOLY | 5.6/8.6/12.3 | 14.6/28.1/58 · 0 · 0 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `basic_vanguard` | Nón cận chiến `3.2m / 70°` · `+ 0.40` quét tối đa 2 địch phụ | poise_base=8.0, aoe_targets=3, aoe_splash_ratio=0.4 | Roster 33, Revised Skills 100, model 285, CSV 2/33/64, RC 75 |
| `basic_arcanist` | Tia thẳng `12.0m / 0.4m` · Yếu hơn `Arcane Bolt` rõ rệt | poise_base=4.0 | Roster 34, Revised Skills 101, model 286, CSV 3/34/65, RC 76 |
| `basic_ranger` | Tia tên nhanh `22.0m / 0.3m` · Chuột trái, không tốn tên Vanilla | poise_base=5.0 | Roster 35, Revised Skills 102, model 287, CSV 4/35/66, RC 77 |
| `basic_warden` | Cận chiến thánh quang `3.5m` · **Hồi `+3.0 MP` khi trúng (`1.5s` ICD)** | poise_base=5.0 | Roster 36, Revised Skills 103, model 288, CSV 5/36/67, RC 78 |

### Vanguard

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Shield Bash <br> `shield_bash` · 2 | STA 18 → 19/24/31 | 7 / 0.15 / 1.2 | 10 → 12/22/34.5 | 1.05 × 1 · DEF / PHYSICAL | 39.2/60.2/86.4 | 19.4/50.3/98.4 · 0 · 0 |
| Heavy Strike <br> `heavy_strike` · 3 | STA 26 → 28/35/45 | 9 / 0.55 / 5 | 14 → 16.8/30.8/48.3 | 1.7 × 1 · STR / PHYSICAL | 33.6/51.6/74.1 | 41.6/106.1/206.1 · 0 · 0 |
| Iron Wall <br> `iron_wall` · 4 | MP 22 → 25/39/60 | 18 / 0 / 4.5 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Counter Stance <br> `counter_stance` · 5 | STA 18 → 19/24/31 | 12 / 0 / 1.5 | 13 → 15.6/28.6/44.85 | 1.55 × 1 · STR / PHYSICAL | 44.8/68.8/98.8 | 35.2/89.9/174.5 · 0 · 0 |
| Unbreakable <br> `unbreakable` · 7 | STA 40 → 42/54/69 | 55 / 0.25 / 6 | 20 → 24/44/69 | 1.6 × 1 · STR / PHYSICAL | 39.2/60.2/86.4 | 56/142.7/277.1 · 0 · 98/224.5/382.7 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `shield_bash` | Dash `4.5m` + Nón `2.5m` · `35` Poise (ưu tiên ngắt chiêu), `1.2s` Stun; mồi `Heavy Strike`. Counter: Dodge ngang lúc lao `0.15s`. | poise_base=35.0, aoe_targets=2, cc_type=STUN, cc_dur=1.2 | Roster 42, Revised Skills 109, model 291, CSV 6/37/68, RC 60,146, D02 27, D03 33 |
| `heavy_strike` | Nón `3.5m / 110°` (max 2) · `50%` Poise DR khi gồng; `+20%` vs Stun; `-15% DEF` `5s`. Counter: báo chiêu `0.55s` rất rõ. | poise_base=30.0, aoe_targets=2 | Roster 43, Revised Skills 110, model 292, CSV 7/38/69, RC 143, D01 10, D02 27, D03 34, D05 12 |
| `iron_wall` | Self + Taunt `6.0m` · `-35%` DR nhân dồn (cap `65%`), miễn Knockback, PvE Taunt. Counter: giữ cự ly / dùng DoT. | dr_buff=0.35 | Roster 44, Revised Skills 111, model 293, CSV 8/39/70, RC 210, DEC 10, D02 3,24,27,33, D03 10 |
| `counter_stance` | Window → PBAoE `3.5m` · Đỡ `75%` 1 hit trực tiếp (không DoT/Unblockable) → phản công `40` Poise + `1s` Stagger + `+7.5 STA`. | poise_base=40.0, aoe_targets=2, cc_type=STUN, cc_dur=1.0, dr_buff=0.25 | Roster 45, Revised Skills 112, model 294, CSV 9/40/71, RC 84, D02 27, D03 20,29 |
| `unbreakable` | Self + Shock `5.0m` · Shield `<=45% MaxHP`, `-35%` DR (cap `75%`), miễn CC/Poise Break. | poise_base=35.0, aoe_targets=3, dr_buff=0.35, is_ult=True, is_shield=True | Roster 46, Revised Skills 113, model 295, CSV 10/41/72, RC 43,129,143, DEC 11, D02 27, D03 10,11,23 |

### Arcanist

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Arcane Bolt <br> `arcane_bolt` · 2 | MP 10 → 11/21/34 | 2.5 / 0.2 / 4 | 12 → 14.4/26.4/41.4 | 1.35 × 1 · INT / ARCANE | 13.4/20.6/29.6 | 29.6/76.3/148.9 · 0 · 0 |
| Flame Burst <br> `flame_burst` · 3 | MP 20 → 22/38/59 | 8 / 0.45 / 3 | 16 → 19.2/35.2/55.2 | 1.75 × 1 · INT / FIRE | 20.2/31/44.5 | 61.1/157.3/306.3 · 0 · 0 |
| Frost Nova <br> `frost_nova` · 4 | MP 18 → 20/35/54 | 12 / 0.15 / 3 | 12 → 14.4/26.4/41.4 | 1.2 × 1 · INT / FROST | 22.4/34.4/49.4 | 26.3/67.8/132.4 · 0 · 0 |
| Arcane Shield <br> `arcane_shield` · 5 | MP 22 → 25/42/64 | 16 / 0 / 5 | 8 → 8.96/13.76/19.76 | 0.8 × 1 · INT / ARCANE | 11.2/17.2/24.7 | 0 · 0 · 50.2/121/209.6 |
| Meteor Fall <br> `meteor_fall` · 7 | MP 45 → 50/81/121 | 50 / 0.9 / 4 | 24 → 28.8/52.8/82.8 | 2.45 × 1 · INT / FIRE | 50.4/77.4/111.1 | 124.6/320.5/624.4 · 0 · 0 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `arcane_bolt` | Tia `22.0m / 0.45m` · Gắn `Arcane Mark` (`4s`) để `Flame Burst`/`Frost Nova` kích nổ `+35% B` + `+4/+8 MP`. | poise_base=12.0 | Roster 47, Revised Skills 114, model 298, CSV 11/42/73, D01 10, D02 17 |
| `flame_burst` | Vùng `16m / 3.5m` · `Burn 3s` (`20%` hit); `+20%` Thermal Shock vs `Chill` (`Frost Nova` only). Counter: né vòng báo `0.45s`. | poise_base=18.0, dot_ratio=0.2, aoe_targets=3 | Roster 48, Revised Skills 115, model 299, CSV 12/43/74 |
| `frost_nova` | Vòng quanh thân `5.0m` · `1.25s` Root + `3s` Chill (`-35%` Slow). Counter: chiêu tầm xa `> 5m`. | poise_base=20.0, aoe_targets=3, cc_type=ROOT, cc_dur=1.25, cc_slow_pct=0.35 | Roster 49, Revised Skills 116, model 300, CSV 13/44/75, RC 146, D04 26 |
| `arcane_shield` | Self + Nổ vỡ `3.0m` · Khiên ~`18–22% MaxHP` + `50%` Poise DR khi còn khiên. | poise_base=10.0, aoe_targets=2, is_shield=True | Roster 50, Revised Skills 117, model 301, CSV 14/45/76, RC 131,143, DEC 11, D03 11,24,34 |
| `meteor_fall` | Vùng `20m / 5.5m` · `0.9s` cast + `0.8s` rơi (`1.7s` báo trước), `45` Poise + `1s` Stun tâm `3m` + vùng cháy `4s`. | poise_base=45.0, aoe_targets=3, cc_type=STUN, cc_dur=1.0, is_ult=True | Roster 51, Revised Skills 118, model 302, CSV 15/46/77, DEC 8, D01 19 |

### Ranger

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Precise Shot <br> `precise_shot` · 2 | STA 18 → 19/24/31 | 6 / 0.5 / 0 | 15 → 18/33/51.75 | 1.85 × 1 · DEX / PHYSICAL | 28/43/61.7 | 58.2/150.7/298.1 · 0 · 0 |
| Rapid Volley <br> `rapid_volley` · 3 | STA 22 → 23/30/38 | 9 / 0.3 / 0 | 6.5 → 7.8/14.3/22.43 | 0.72 × 5 · DEX / PHYSICAL | 28/43/61.7 | 43.9/113.8/225.3 · 0 · 0 |
| Hunter Trap <br> `hunter_trap` · 4 | STA 18 → 19/24/31 | 14 / 0 / 4 | 10 → 12/22/34.5 | 1.1 × 1 · DEX / PHYSICAL | 22.4/34.4/49.4 | 20.6/53.5/105.9 · 0 · 0 |
| Shadow Step <br> `shadow_step` · 5 | STA 20 → 21/27/35 | 12 / 0 / 2 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Rain of Arrows <br> `rain_of_arrows` · 7 | STA 40 → 42/54/69 | 50 / 0.5 / 3.5 | 9.5 → 11.4/20.9/32.77 | 0.8 × 7 · DEX / PHYSICAL | 47/72.2/103.7 | 99.7/258.7/512.2 · 0 · 0 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `precise_shot` | Tia `28.0m / 0.35m` · `+25%` CRIT; `+20%` vs mục tiêu có `Trapped` (hoạt động trên Boss). Counter: ngắt lúc gồng `-25%` tốc. | poise_base=25.0, bonus_crit=25.0 | Roster 52, Revised Skills 119, model 305, CSV 16/47/78, RC 148, D02 16, D03 33 |
| `rapid_volley` | Nón 5 mũi `14m / 35°` · 5 mũi roll CRIT riêng (`Deadeye Rhythm` bị khóa `2.0s` ICD → tối đa 1 proc). Counter: giữ cự ly/lách. | poise_base=5.0, hits=5, aoe_targets=2 | Roster 53, Revised Skills 120, model 306, CSV 17/48/79, RC 113,137 |
| `hunter_trap` | Ném `8m / 1.8m` (max 1) · Nổ gắn `1.8s` Root + `4s` `Trapped/Exposed` (`+15%` CRIT DMG nhận vào). Counter: né vòng cảnh báo `0.6s` gài. | poise_base=20.0, cc_type=ROOT, cc_dur=1.8 | Roster 54, Revised Skills 121, model 307, CSV 18/49/80, RC 146,148, D04 23 |
| `shadow_step` | Tốc biến `7.0m` · **`0.0s` i-frames**, **`0.8s` khóa sau Dodge**, check LOS/dọc `<=1.5` block, `+15%` Speed `2s` *(0 burst)*. | mặc định | Roster 55, Revised Skills 122, model 308, CSV 19/50/81, RC 112,113, DEC 14, D04 23, D05 1,4,11,23,25,27,35 |
| `rain_of_arrows` | Vùng `22m / 5.5m` (7 đợt) · 7 đợt mỗi `0.5s`, `-25%` Slow trong vùng. Counter: lướt `Dodge` thoát vùng giảm `40%+` sát thương. | poise_base=6.0, hits=7, aoe_targets=3, cc_type=SLOW, cc_dur=3.5, cc_slow_pct=0.25, is_ult=True | Roster 56, Revised Skills 123, model 309, CSV 20/51/82, RC 137 |

### Warden

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Healing Light <br> `healing_light` · 2 | MP 18 → 20/35/54 | 7.5 / 0.4 / 0 | 18 → 20.16/30.96/44.46 | 1.4 × 1 · WIS / HOLY | 0 | 0 · 46.1/120.6/262.7 · 0 |
| Sacred Shield <br> `sacred_shield` · 3 | MP 22 → 25/42/63 | 10 / 0 / 5 | 22 → 24.64/37.84/54.34 | 1.3 × 1 · WIS / HOLY | 0 | 0 · 0 · 52.3/136.9/298.1 |
| Purifying Wave <br> `purifying_wave` · 4 | MP 22 → 25/42/63 | 12 / 0 / 1.5 | 16 → 19.2/35.2/55.2 | 1.45 × 1 · WIS / HOLY | 28/43/61.7 | 41.7/106.3/206.4 · 8.8/23/50 · 0 |
| Guardian Bond <br> `guardian_bond` · 5 | MP 24 → 27/45/68 | 20 / 0 / 8 | 0 → 0 | 0 × 1 · WIS / HOLY | 0 | 0 · 43.5/99.9/170.5 · 0 |
| Divine Sanctuary <br> `divine_sanctuary` · 7 | MP 50 → 56/90/133 | 60 / 0.5 / 6 | 12 → 14.4/26.4/41.4 | 0.85 × 6 · WIS / HOLY | 0 | 110/280.5/544.4 · 76.8/201/437.8 · 0 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `healing_light` | Tia đồng minh `16m` / Solo · Solo hồi `100%`; Party `+25%` splash bản thân; tích `Grace`. Counter: ngắt cast `0.4s` hoặc dồn damage. | is_heal=True, party_scale=True | Roster 57, Revised Skills 124, model 312, CSV 21/52/83, DEC 10, D02 18 |
| `sacred_shield` | Tia `16m` / Solo · Khiên `<=45% MaxHP` + `+20% RES`; vỡ trả **`+4 MP` (`Shield Rebuke`)**. Solo thêm phản xung cận chiến. | is_shield=True, party_scale=True | Roster 58, Revised Skills 125, model 313, CSV 22/53/84 |
| `purifying_wave` | Quanh thân `6.0m` · Giải `2` debuff, đẩy lùi `1.5m`, gây AoE `HOLY` (`#32`), hồi phụ nhẹ (`B=8, M=0.60`). | poise_base=25.0, aoe_targets=3, cc_type=CLEANSE, cc_dur=1.5, is_heal=True, party_scale=True | Roster 59, Revised Skills 126, model 314, CSV 23/54/85, RC 149 |
| `guardian_bond` | Dây `16m` / Solo Vow · Party: chia `25%` pre-mit `REDIRECTED_BOND` (1-hop); Solo: `+20% DEF/RES`, `+20%` Poise DR, `1.5% HP/s`. | is_heal=True, party_scale=True | Roster 60, Revised Skills 127, model 315, CSV 24/55/86, RC 85, DEC 11, D03 1,12,27 |
| `divine_sanctuary` | Vùng `10m / 6.5m` (6s) · Không cộng dồn vùng; đồng minh `-20%` DR & KB Immune; địch dính DoT + `-20%` Slow. Counter: đẩy ra ngoài `6.5m`. | aoe_targets=3, hits=6, cc_type=SLOW, cc_dur=6.0, cc_slow_pct=0.2, dr_buff=0.2, is_ult=True, is_heal=True, party_scale=True | Roster 61, Revised Skills 128, model 316, CSV 25/56/87, RC 126, DEC 11, D03 21,26, D05 13 |

### Bảy racial Slot 6

| ID / slot | Cost gốc → theo cấp | CD gốc / cast / dur | B gốc → theo cấp | M × số hit · stat / element | Poise theo cấp | DMG · heal · shield theo cấp |
|---|---|---|---|---|---|---|
| Human Resolve <br> `human_resolve` · 6 | STA 12 → 13/16/21 | 24 / 0 / 5 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Elven Focus <br> `elven_focus` · 6 | MP 10 → 11/21/34 | 22 / 0 / 8 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Mountain Stance <br> `mountain_stance` · 6 | STA 15 → 16/20/26 | 25 / 0 / 4 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Dragon Roar <br> `dragon_roar` · 6 | STA 15 → 16/20/26 | 24 / 0.35 / 3 | 14 → 16.8/30.8/48.3 | 1.15 × 1 · ADAPTIVE / FIRE | 20.2/31/44.5 | 29.3/74.6/144.8 · 0 · 0 |
| Predator Instinct <br> `predator_instinct` · 6 | STA 14 → 15/19/24 | 25 / 0 / 6 | 0 → 0 | 0 × 1 · NONE / NONE | 0 | 0 · 0 · 0 |
| Veil of Shadow <br> `veil_of_shadow` · 6 | MP 15 → 17/30/47 | 28 / 0 / 3 | 0 → 0 | 0 × 1 · NONE / SHADOW | 0 | 0 · 0 · 0 |
| Celestial Blessing <br> `celestial_blessing` · 6 | MP 15 → 17/30/47 | 30 / 0 / 5 | 0 → 0 | 0 × 1 · WIS / HOLY | 0 | 0 · 0 · 30.2/81.4/145.4 |

| ID | Hình học và hiệu ứng trong roster | Trường riêng trong model | Dẫn chứng theo dòng |
|---|---|---|---|
| `human_resolve` | Self (`Buff`) · `+8%` sát thương gây ra (`D_out` cộng dồn). | mặc định | Roster 67, Revised Skills 136, model 319, CSV 26/57/88, RC 64, D04 11,29 |
| `elven_focus` | Self (`Buff`) · `-15%` CD chiêu Class kế tiếp (Ult tối đa **`-4.0s`**, CDR tổng **`<= 35%`**). CD bắt đầu **khi dùng hoặc hết `8s`**. | mặc định | Roster 68, Revised Skills 137, model 320, CSV 27/58/89, RC 112,115, DEC 14, D05 1,13,28 |
| `mountain_stance` | Self (`Buff`) · `-20%` DR nhận vào (nhân dồn, cap `65%/75%`). **Không có miễn Knockback**. | dr_buff=0.2 | Roster 69, Revised Skills 138, model 321, CSV 28/59/90, DEC 13, D03 10,21 |
| `dragon_roar` | PBAoE `5.0m` (`S = max(4 stats)`, `FIRE`) · `B=14, M=1.15`, `18` Poise, `-25%` Slow `3s` (không kích `Thermal Shatter`). *(Tùy chọn `OPT-02`: `11/1.05`)* | poise_base=18.0, aoe_targets=3, cc_type=SLOW, cc_dur=3.0, cc_slow_pct=0.25 | Roster 70, Revised Skills 139, model 322, CSV 29/60/91, RC 60, DEC 13, D04 12,25 |
| `predator_instinct` | Self (`Buff`) · `+12.0` FLAT `CRIT` (`ModifierOperation.FLAT`), kẹp `[0..100]`. | mặc định | Roster 71, Revised Skills 140, model 323, CSV 30/61/92, D01 12 |
| `veil_of_shadow` | Self (`SHADOW`) · Tàng hình `3.0s`, dấu vết `0.3s`, **`0` Ambush**, **`0` Boss Reset**; phá ngay khi cast/đánh/Dodge/`Shadow Step`/trúng đòn. | cc_type=SLOW, cc_dur=1.5 | Roster 72, Revised Skills 141, model 324, CSV 31/62/93, DEC 13, D04 1,11,20 |
| `celestial_blessing` | Aura `10m` (`WIS`, `HOLY`) · `5% MaxHP + 0.70*WIS` (cap `45%`); Solo `100%` self; Party `100%` self + `50%` × `2` đồng minh thấp %HP nhất, lockout `15s Celestial Grace`. | is_shield=True, party_scale=True | Roster 73, Revised Skills 142, model 325, CSV 32/63/94, RC 131,184, DEC 11, D03 11,25 |

RC = 01_combat_revised, DEC = COUNCIL_DECISION_LOG, D01..06 = số biên bản. Cột dẫn chứng bổ sung dòng nhắc trực tiếp ID/tên; §§5–7 đối chiếu cả quy tắc áp dụng chung. Mặc định trong SkillSpec là 1 hit, 1 target, 0 Poise và không CC. Các bảng giữ số gốc để Owner thấy điểm lệch.

## 5. Điểm nối đang có sau WP04-S4

| Đường nối trong Java | Hành vi đang có | Phần thiếu cho WP-05 |
|---|---|---|
| `CombatDamageListener.pipeline(): CombatHits`, `PaperCombat.hits(): CombatHits`, `CombatHits.hit(SessionKey target, SessionKey attacker, Cause cause, Policy policy, boolean alreadyCancelled, Attack hit, double fallDistance): Outcome` | Outcome chỉ có UNTOUCHED/BLOCKED/APPLIED. Attack mang type, Power, Critical, roll, basePoise, level, hyperArmor, casting, CcInput. Adapter chuyển sự kiện phù hợp trên Player vào pipeline | Cần kết quả hit/crit theo target, loại boss/mob, và phân biệt các pha skill. Nhánh victim là LivingEntity khác Player hiện kiểm tra an toàn rồi trả về. Không thể dùng SessionKey của Player giả cho quái. |
| `CombatHits.Hooks.consumeParry(SessionKey): boolean` → `PaperCombat.Extensions.parry(SessionKey): boolean` | Sau policy/i-frame, DIRECT/PROJECTILE đủ điều kiện nhân 0,25 cho một lần parry do hook tiêu | Thiếu attacker, cast ID, xác nhận Riposte, hoàn STA, cờ loại phản công lồng nhau. |
| `Hooks.bondRecipient(SessionKey): SessionKey` → `Extensions.bond(SessionKey): SessionKey` | DIRECT/PROJECTILE tách 75/25 trước armor; người bảo hộ nhận Cause.BOND, dùng giáp/khiên/HP riêng, không Poise hoặc chia lần hai | Cần chọn ally, tạo/thu hồi dây, chống chu kỳ, kiểm tra 16 m và HP 20%, Solitary Vow và scope session. |
| `Hooks.armor(SessionKey): DamageInput.Armor`, `Hooks.fireElement(SessionKey): DamageInput.Element`, `Extensions.fireElement(SessionKey): DamageInput.Element` | CombatHits.apply chỉ dùng fireElement cho LAVA. DamageInput hiện nhận hai danh sách modifier trống và flags false. CombatDamageListener truyền critical delta 0 cho đòn thường | Truyền element/source/target cho Fire/Frost, crit Seraphim, DEX pen đúng đòn, outgoing buffs, incoming DR, Ultimate, Poise và loại mục tiêu. Giữ DamageCalculator duy nhất. |
| `CombatLife.keepCooldown(SessionKey,String,long): void`, `coolingDown(SessionKey,String): boolean`, `periodDue(SessionKey,String,long): boolean` | keepCooldown chỉ ghi duration **>15 s**, theo UUID, yêu cầu phiên hiện tại khi truy vấn. tick dọn hạn. periodDue nằm trong state phiên | Chưa có kho cho mọi CD, deadline còn lại, giảm CD/ICD/GCD theo loại, hoặc Focus snapshot. Short CD phải phân biệt quit với death. |
| `CombatLife.dodge(SessionKey,boolean,double): boolean`, `castLocked(SessionKey): boolean`, `lockCast(SessionKey,long): void`, `pressShift(SessionKey): boolean` | S4 chặn Dodge khi state.cast active. Dodge thành công tự đặt i-frame và cast lock 400 ms; không trả thời điểm lần Dodge cuối | Không dùng lockCast mù cho mọi windup. Executor cần cast token, hủy windup, strip hyper-armor, mini-CD 1,5 s và cửa sổ riêng 0,8 s cho Shadow Step. |
| `PoiseManager.onPoiseApplied(SessionKey,AppliedLoss,long): StaggerResult`, `StaggerResult.castInterrupted(): boolean` | Record có durationNanos, vulnerabilityBonus, fizzleCostFraction, fizzleCooldownNanos. CombatHits.apply gọi rồi bỏ kết quả. CombatLife.applyControl áp CcDrTracker | Thiếu callback hủy đúng cast / trả trạng thái fizzle, chặn đúp giữa Dodge, Stagger và commit. TargetKind hiện truyền PLAYER ở đường này. |
| `CombatHits.Cause.DOT`, `CombatClock.monotonicNanos()` | DOT không qua i-frame/parry trực tiếp, không gây Poise. Respawn grace vẫn chặn DOT. CombatDamageListener ánh xạ POISON/WITHER/FIRE_TICK của Paper | Không có registry DoT/zone, snapshot attacker, pulse, cleanse/tag nguồn, hay dedup projectile với sự kiện vanilla. |
| `CombatLife.grantShield(SessionKey,ShieldGrant): double`, `ShieldManager.absorb(SessionKey,double,long): Absorption` | Kết quả absorbed/remaining/brokeAnyLayer. Có cap, thứ tự drain, clearSession | Shield Rebuke, Arcane Shield pulse và Poise DR theo nguồn cần biết grant nào đã đỡ đòn, hết hạn/vỡ/thay thế; tổng shield hiện tại chưa đủ. |
| `Hooks.lethal(SessionKey,boolean): void` → `DeathPenaltyListener.lethal(SessionKey,boolean)`; `CombatLife.recover(SessionKey,Runnable): boolean`; `Extensions.durability(SessionKey): void`; `duel(Player,Player): boolean`, `safe(Player): boolean`, `arena(Player): boolean` | DeathClaims và life.claim/settle hợp nhất lethal với PlayerDeathEvent. durability mặc định rỗng, duel mặc định false. Policy có kiểm tra world/safe/arena | Dọn state skill khi death/respawn; giữ một deathId. Duel thật và durability thật là extension khác. setExtensions(Extensions) thay trọn object nên phải bảo toàn các hook khi ghép kit. |
| `DodgeListener.swap(PlayerSwapHandItemsEvent)`, `sneak(PlayerToggleSneakEvent)`, `CombatLife.swapSlot(int): boolean` | F được listener hủy để Dodge với người đủ điều kiện có held index 0..6, listener bỏ qua event đã cancel. Double-Shift là đường thứ hai | Một lần F chỉ kích 1 Dodge. Nếu listener khóa inventory hủy trước thì Dodge mất sự kiện. 8–9 vẫn là ô utility. |
| `PaperCombat.life()/dispatch(Runnable)/joined(SessionKey)/aliveJoin(Player,SessionKey)/quit(SessionKey)/close()` | CombatMailbox chuyển tác vụ về owner thread. SessionKey(UUID,sessionEpoch), SessionRegistry.isCurrent(UUID,long). AshenRPG khởi tạo sau recovery và có luồng shutdown. CharacterManager/CharacterData giữ dữ liệu theo phiên | Chụp dữ liệu cần thiết, kiểm epoch trước khi publish, tra Player/isOnline trên main thread. Dọn trap, mark, zone, buff, icon và callback cũ khi quit/disable. Tránh giữ Player trong domain hoặc đưa trạng thái skill vào recovery. |

**Stat và resource.** StatManager Option A gọi listener trên thread caller. Đọc snapshot đúng session, dùng calculateSnapshotOnly cho offline; cập nhật Bukkit qua main thread. ClassModifierRegistry/RaceModifierRegistry giữ vai trò resolve số nền. ResourceManager/CharacterResources sở hữu consume, restore, max và dirty state. Bỏ consume khi cost bằng 0, chặn restore khi đã đầy. HP/POISE qua applyLossUpToCurrent, MP/STA all-or-nothing. Tách modifier tạm khỏi CharacterData lưu bền. CLAMP_CURRENT không cấp hồi máu qua thay đổi maximum.

## 6. Input, chống khai thác và thời gian

- **G-01.** UI 1 (index 0) đòn thường nhấp trái. UI 2–5/6/7 (index 1..6) lần lượt class/race/Ult, nhấp phải tay chính. Trước có race chặn combat. Sau chọn race nhưng chưa có class dùng tutorial blade, mở race và khóa 2–5/7. Chặn giương cung vanilla, đòn vanilla/đập block bằng icon; hai sự kiện click cùng thao tác cần dedup một tick. Quyền cast tra CharacterData + slot, PDC chỉ đánh dấu vật phẩm.
- Sơ tán đồ thật khỏi 1–7 trước sync. PDC gồm `ashenrpg:protected` và `skill_icon` BYTE 1, `skill_id` STRING, `hotbar_slot` INT, `owner_uuid` STRING (cùng namespace). Chặn drop, drag, shift-click, number-key, offhand, đổi sang chest, hopper, craft, bundle, armor stand và item frame. Lọc death drops, sync lại sau respawn/join/chọn class. Cooldown group theo skill; đồng hồ server quyết định. ActionBar/20-heart bridge thuộc WP-06.
- **G-06.** Focus ready 8 s, class 2–5/Ult 7 commit thành công mới tiêu. Snapshot mức giảm vào CD vừa tạo. −15%, phần giảm Ult tối đa 4 s, CDR tổng nhân dồn ≤35%. Slot 1, Dodge, kích hoạt Focus, cast hụt/hủy không tiêu. Hết 8 s chưa dùng thì bắt đầu CD Focus 22 s từ expiry; nếu dùng thì tính từ commit. Không sửa hồi tố deadline của những skill khác.
- **G-08.** Shadow Step tối đa 7 m, kiểm LOS, bounding box, world/arena, cao độ ≤1,5 block, +15% speed 2 s. 0 s i-frame, cấm trong 0,8 s sau Dodge kể cả khi i-frame Dodge đã hết ở 0,4 s. Veil vỡ khi cast-start, Slot 1, đặt trap, Dodge, blink hoặc trúng đòn, trail 0,3 s, không reset boss.
- **G-09.** Một lần cấp MP theo hit/ICD hoặc grant đủ điều kiện, Bond một hop, Celestial Grace per-target. **G-11.** Sàn cadence Slot 1 0,60 s. Khoảng đánh = max(0,60; base/(1 + 0,45×AGI/(AGI+150))). RPG B kẹp theo level, đòn thường không scale như B skill. Damage tăng 0,050/cấp, heal/shield và Poise 0,030/cấp. RNG crit theo hit đủ điều kiện; CSV ghi expected value. Chi tiết từng skill ở §4.
- DoT thông thường tick 1 s, snapshot offensive khi gắn, dùng defense hiện tại mỗi tick, không crit mặc định, không Poise, refresh duration trừ skill có max-stacks. Burn FIRE, Bleed xuyên 50% DEF, Poison SHADOW. Ground AoE có telegraph, kiểm người còn trong vùng từng pulse. Projectile cần xác định va chạm và quyền gây hit trên main thread; không gửi Bukkit Object sang domain. Meteor phân biệt impact và ground; Volley roll từng mũi, Rain có 7 wave mỗi 0,5 s. Hiệu ứng thị giác không tạo thêm hit.
- Dodge hủy windup thành công xóa hyper-armor, chi phí skill 0, CD thường 0, mini-CD skill 1,5 s; vẫn trả STA cho Dodge. Poise Break khi đang cast gây Stagger 1 s, fizzle 50% chi phí + 2 s CD. Clock đơn điệu, bỏ nhịp lỡ theo oracle #11. Tại biên commit/quit/death chỉ xử lý một kết quả.

## 7. Ba mươi điểm cần đưa vào WP05_06

Đếm theo **30 câu hỏi quyết định**, mỗi dòng có một mã kiểm toán. Một dòng có thể chứa nhiều giá trị phải ký cùng ngữ cảnh. Hai phương án dưới đây là đề xuất để Owner lựa chọn hoặc sửa. Chưa có chữ ký WP-05 cho các phương án. Những mốc đã ký ở §1 tiếp tục ràng buộc cả hai phương án.

| Mã · chủ đề | Bằng chứng chênh lệch hoặc khoảng trống · tác động WP05-S1 | Option A | Option B |
|---|---|---|---|
| Q01 · **Nguồn chuẩn và skills.yml** | Final 05 mở thông số, Final 11 M2.2b yêu cầu config/skills.yml, CSV chỉ có 3 profile. Không có loader. S1 cần hợp đồng định nghĩa, validation và hành vi nếu thiếu ID. | YAML version hóa cho số/target, behavior ID đã đăng ký trong Java, CSV là oracle. | Catalog Java có version làm chuẩn, file ngoài chỉ override danh sách trường cho phép. Hai cách đều validate 31 ID, slot và cap trước enable. |
| Q02 · **B và cadence đòn thường** | DEC-02/DEBATE_01 ghi tier 12/17/24/32/40. P5-01 và S4 dùng 10/13/18/24/30. Final 02 ghi Lv9 mới B13 (đã bị oracle #1 bác). Revised Combat §2.2/S4 chuyển tier cuối ở Lv46, Revised Skills §1.2 ở Lv45. DEBATE_02 ghi M 1/0,75/1/0,80 (V/A/R/W), P5-01 là 0,72/0,65/0,80/0,75. S1 cần fixture Lv44–46 và M. | Phê chuẩn bảng P5-01, biên Lv46 hiện hành. | Phê chuẩn bảng P5-01 với Lv45 cho tầng cuối, nêu riêng thay đổi S4. Cả hai giữ oracle Lv5. |
| Q03 · **Poise Slot 1** | Final 05 §2.1 Lv50 ghi 21/10,5/13/13. CSV/SkillSpec và Revised Skills §3.1 ghi 19,8/9,9/12,3/12,3. S1 cần giá trị nội bộ và hiển thị. | Giữ công thức 0,030/cấp và quy ước làm tròn khi xuất bảng. | Giữ bốn giá trị roster với quy tắc tier riêng do Owner cung cấp; tách khỏi Poise dùng chung. |
| Q04 · **Range/cleave Slot 1** | Ranger 20 m ở Revised Combat §2.2, 22 m ở Final 03/05. Vanguard model mô tả 0,40 vừa như M phụ vừa như aoe_splash_ratio của hit M=0,72. S1 cần hình học và power mỗi nhánh. | 22 m và M phụ tuyệt đối 0,40. | 20 m và splash bằng 40% đòn chính; Owner có thể chọn độc lập từng trường. |
| Q05 · **Chi phí hybrid và phép làm tròn** | DEC-04/DEBATE_02 STA +0,008/cấp, MP chỉ theo level. P5-06/Final 08 thêm MP 0,020×max(0,BaseClassMaxMP−220), STA +0,015/cấp. Python round hòa về số chẵn; Java Math.round số dương làm tròn nửa lên. S1 cần giá biên và snapshot trước race. | Dùng P5-06 và round ties-to-even, dựng pre-racial profile với registry class. | Chọn bảng chi phí khác có version và oracle riêng ở điểm .5; giữ High Elf không chịu phụ phí trên bonus race. |
| Q06 · **Parry/Riposte** | Final 03/05 ghi +7,5 STA và Stagger 1 s. Revised Skills §4.1/model ghi +9 và Stun HARD_CC 1 s. S4 chỉ trả boolean parry. S1 phải phân biệt Poise break với CC có DR. | +7,5 và Stagger, định nghĩa quy tắc chống kích lại khi phản công. | +9 và Stun qua CcDrTracker, phát một sự kiện parry đã tiêu để trả STA và phát Riposte. |
| Q07 · **Iron Wall** | 22 MP cơ sở đã ký. Final 03/05 và model mô tả 35% DR. Revised Skills §4.1 ghi +35% DEF/+20% RES là đại diện 35% trong model; Revised Class §2.3 thêm aura M6 −15% trong 4,5 m. S1 cần loại modifier và fallback. | Giảm incoming 35% trong một bucket, taunt PvE và miễn KB solo; giữ aura cho M6. | Dùng tăng stat như Revised, ký oracle EHP; xác định aura M6 độc lập và tránh áp cả stat lẫn DR hai lần. |
| Q08 · **Resolve** | Final 03 dòng 59 có 3 tầng, tối đa +12%, 4% Poise DR/tầng. Revised Class §2.2 có 5 tầng, +1 Bash/+2 Iron Wall, Counter, Ult, tối đa +20% nhân, mất khi vỡ Poise. S1 cần event và toán tử. Model dòng 838–889 dùng max 5. | Dùng trigger và 3 tầng của Final, ghi rõ basic hit có đủ điều kiện hay không. | Dùng 5 tầng Revised và tiêu toàn bộ khi Heavy Strike, xác nhận bỏ hay giữ Poise DR. |
| Q09 · **Arcane Resonance và Thermal Shatter** | Final 03 dòng 72/Final 05 dùng +35% B, +4/+8 MP nếu Burn, ICD 2 s. Revised Class §3.2 dùng Frost +20% M, Fire +15% M và +4 MP, Thermal Shatter tiêu Chill. S1 phải tách thứ tự Mark/Burn/Chill, nguồn và bucket. Model dòng 891–905 thực hiện nhánh M này dù ghi chú SkillSpec mô tả +35% Bolt. | Mark thuộc caster, chụp trạng thái trước hit, dùng cơ chế Final và chốt tiêu Chill. | Dùng biến thể M của Revised, +4 MP và tiêu Chill khi shatter. |
| Q10 · **Deadeye Rhythm và Exposed** | Final 03 ghi crit skill/Slot 1. Revised Combat §3.3 ghi crit/trapped hit. Final 02 §1 lấy Exposed +0,15 làm ví dụ outgoing trong khi Trap Final 05 ghi +15% crit damage taken. S1 cần event crit thật và bucket. Model dòng 943–951 có giảm CD khi skill proc, dòng 974–977 chỉ cộng STA kỳ vọng cho Slot 1. | Proc crit cả basic/skill, Exposed chỉ tăng crit damage, +20% Precise riêng. | Cho phép trapped hit theo Revised, định nghĩa bucket Exposed và fixture thường/crit; giữ ICD 2 s và trần −3 s. |
| Q11 · **Beacon và phản xung Sacred Shield** | Final 03 có Grace 3×4%/8 s và Shield Rebuke cần đã đỡ hit, Revised Class §5.2 chỉ đặc tả Rebuke. Revised Skills §4.4 viết full absorb/expire. Final 03/05 còn xung melee solo chưa có B/M hoặc ICD. S1 cần lịch sử grant. | Giữ Grace + Rebuke có hit, duyệt power/ICD của pulse trước khi đưa vào kit. | Chỉ bật Rebuke có hit trong đợt này; hoãn pulse/Grace có ghi rõ điều kiện nghiệm thu. |
| Q12 · **Arcane Shield** | Final 03/05 chỉ nói nổ khi vỡ. Revised Skills §§3.2/4.2 nổ khi vỡ hoặc hết hạn (B8, M0,80, growth 0,030). CSV damage=0 vì model loại SHIELD. S1 cần phân biệt barrier với pulse. Trong rotation, model dòng 852 tạo as_pulse dạng MAGICAL theo scaling damage 0,050 và hệ số kỳ vọng 0,5, khác scaling 0,030 ở Revised §3.2. | Chỉ trigger khi vỡ do damage, có một fixture pulse riêng. | Cho cả expiry tự nhiên, tách replace/quit/death khỏi expiry để tránh nổ đúp. |
| Q13 · **Guardian Bond** | Revised Skills §4.4 có +20% Healing Light kế tiếp ở Solo Vow, +15% DEF/RES khi party. Final 03/05 và model không mô tả đủ hai bonus. S1 cần lifetime và người hưởng. | Giữ bản Final, chỉ split/pre-M6 Vow như bảng chính. | Bổ sung hai bonus Revised và chốt recipient/thời điểm tiêu. Hai cách giữ một hop và auto-break. |
| Q14 · **Purifying Wave** | Final 03/05 KB 1,5 m; Revised Skills §4.4 1,2 block. Nhiều hơn hai debuff không có thứ tự chọn. S1 cần độ dời và selector. | 1,5 m, ưu tiên debuff cũ nhất có thể giải. | 1,2 block và bảng ưu tiên loại debuff có tie-break ổn định; Boss theo CC policy. |
| Q15 · **Celestial Blessing** | DEBATE_03 §2/DEC-05 6% caster MaxHP +0,80 WIS, 28 s, tới 5 ally. Final 04 §3 ghi giai đoạn 75%×4; P5-04/Final 05/CSV hiện dùng 5% +0,70 WIS, 30 s, 50%×2. Từng có 12%+0,5 WIS và solo ×1,25 trước khi trim. S1 cần công thức, số ally và khóa khi target trùng. | Phê chuẩn nguyên gói P5-04, self 100%, khóa từng người 15 s, HP% bằng nhau có tie-break. | Chỉ rõ gói lịch sử muốn dùng và oracle 5-Seraphim, giữ anti-chain và không thêm party vào M2.2. |
| Q16 · **Elven Focus** | DEC-08/DEBATE_05 12 MP, P5-06/#34 10 MP. Revised Combat §3.3 floor skill 0,50 s, Revised Skills §1.5 floor skill 1,5 s, action 0,5 s. S1 cần thứ tự snapshot, consume/expiry và làm tròn deadline. Model dòng 809–825 áp floor 1,5 và tiêu khi chọn skill, trước cast_rem; mô phỏng không chứng minh cast bị ngắt giữ được Focus. | 10 MP, floor skill 1,5 s/action 0,5 s; commit nguyên tử. | 12 MP hoặc floor skill 0,5 s theo bảng riêng đã ký; giữ −15%, Ult −4 s tối đa, ≤35% và CD bắt đầu ở consume/expiry. |
| Q17 · **GCD và short CD** | Final 05 §1 nêu 4 micro 0,25 s. Revised Skills §1.5 thêm Human Resolve, Mountain Stance, Predator Instinct. Revised Class §4.3 còn gắn Shadow Step. S4 giữ long CD >15 s theo duration lúc đăng ký. S1 cần whitelist và fixture cooldown còn 1 s trước death. | Dùng 4 micro của Final, phân loại death theo duration đã cấp như S4, giữ mọi deadline khi quit. | Duyệt whitelist mở rộng theo ID; định nghĩa rõ phân loại theo base/effective/remaining, giữ mốc >15 s và RAM-only. |
| Q18 · **Veil of Shadow** | SkillSpec có cc_type=SLOW, cc_dur=1,5 nhưng không có tỷ lệ. DEBATE_04 §2 mô tả 1,5 s lost-sight trên boss. Final 04/05 chỉ ghi stealth, phá veil và 0 boss reset. S1 cần effect discriminator. | Dùng lost-sight AI với boss, không tạo gameplay Slow. | Cho Slow riêng nếu Owner cấp tỷ lệ/mục tiêu; vẫn cấm i-frame/ambush/reset. |
| Q19 · **Đòn PvE và chọn target** | Final 11 yêu cầu kit PvE, CombatDamageListener.damage để hit mob hợp lệ về vanilla, CombatHits dùng session resource/TargetKind.PLAYER. S1 cần giao diện target, NPC/safe/duel, boss và thứ tự cap khi đông địch. | Domain nhận snapshot target bất biến từ adapter raycast, sort theo khoảng cách và ID, sink riêng player/mob. | World adapter trả danh sách hit đã resolve, domain xác minh flags và cap, adapter mob commit HP/Poise. Cả hai cần một chủ sở hữu cho vanilla cancel. |
| Q20 · **Projectile và ground AoE** | Final 05 mô tả tia, Revised Skills §4 có projectile 28/42 m/s, Meteor 0,9+0,8 s, Rain 0,5+0,5 s và từng wave. Sim Volley 4/5 ở mid trong rotation, CSV là đủ hits. S1 cần xác định impact/time/LOS và phân biệt telegraph với sát thương thật. | Tách hitscan và projectile bay theo từng skill, kiểm collision/policy tại impact và lại khi pulse. | Raycast tại deadline mô phỏng flight, kiểm LOS và epoch lúc impact. Chốt khi rời world/owner quit, không double-hit cùng event/cast. |
| Q21 · **DoT, pulse và crit** | Revised Combat §4 nói DoT không crit mặc định, snapshot công/thủ live. Model.compute_skill_damage dùng expected crit cho damage MAGICAL nhiều hits, gồm Holy pulses của Sanctuary, còn Meteor ground tính riêng non-crit. Rain có Poise mỗi wave trong khi Cause.DOT bỏ Poise. S1 cần loại damage cho mỗi pha. | Định danh DIRECT_AOE, GROUND_HIT, DOT riêng, spec từng pha về Dodge/crit/Poise/Parry. | Mỗi phase khai flags rõ trong definition và validate tổ hợp hợp lệ; Owner chỉ định Sanctuary/Rain/Burn (20% hit phi crit hay hit thật) và chống stack. |
| Q22 · **Giao dịch cast/cancel** | Revised Skills §§1.3/1.5 yêu cầu Dodge-cancel và Stagger fizzle. CombatLife.dodge từ chối khi cast lock active; CombatHits bỏ StaggerResult. S1 cần oracle khi Dodge, commit, thiếu MP và quit xảy ra cùng nhịp. | Giữ windup token riêng, reserve giá ở start và quyết toán đúng một lần ở commit/cancel. | Kiểm tra giá lúc start, charge tại commit qua owner-thread arbiter; chốt thiếu MP khi fizzle, thời điểm GCD và thứ tự event. |
| Q23 · **PDC/UI và F** | Revised Skills §1.4 ghi hotbar_slot INT 1..6 dù bảo vệ UI 1..7; Final 10 G-01 nói icon 2–7. DodgeListener.swap chỉ bắt eligible ở index 0..6, ignoreCancelled=true. S1 cần mapping tutorial blade, xử lý F và full bag. | Quy định PDC skill cho index 1..6, cờ khác cho weapon index 0. Một dispatcher xử lý F và evacuation/drop an toàn. | Version hóa PDC 0..6 cho mọi vật bảo vệ; guard tôn trọng Dodge đã xử lý, stash đồ tràn có một chủ sở hữu. Cả hai giữ utility 8–9. |
| Q24 · **Thay thế grant và hook combat** | ShieldManager chỉ trả brokeAnyLayer. CombatHits.Hooks hiện không trả crit/poise result cho passive; PaperCombat.setExtensions thay cả bộ. S1 cần hợp đồng để tránh mất durability/duel hoặc proc hai lần. | Trả kết quả hit có danh sách grant event, cast/impact ID rồi phát cho passive một lần. | Giữ Outcome hiện tại, bổ sung observer typed tại điểm absorb/parry/interrupt; compose với extensions hiện hữu. |
| Q25 · **Thuộc tính race và buff tạm** | Final 04 §2/Revised Combat §3.3 yêu cầu run speed, elemental, heal received và crit delta. S4 mới có hook fireElement(target) cho LAVA, critical delta 0. S1 cần source/target modifiers và thứ tự áp với CLAMP_CURRENT. | Snapshot theo epoch ở cast cho chỉ số công, lấy thủ lúc impact; Paper áp speed tổng một lần. | Resolver modifier theo sự kiện/nguồn buff, với bảng trường snapshot/live. Duyệt ×0,97 Dwarf, ×1,04 Beastfolk, −3% active heal và crit 1,47. |
| Q26 · **Dữ liệu party và giới hạn solo** | Revised Combat phần M6 nhắc nearest eligible allies pre-M6; Revised Skills §5 chỉ self trước M6. Thiếu xử lý ally biến mất khi windup, hòa HP%, vùng Sanctuary chồng. S1 cần hợp đồng selector và giới hạn M6. | Pre-M6 luôn trả self; xét fallback lại tại commit, tie-break ổn định, mỗi target chỉ nhận một aura. | Khóa target từ start; nếu mất target thì hủy theo policy, solo vẫn tự dùng. Chốt quy tắc ưu tiên vùng và grant thay thế. |
| Q27 · **Hành vi CC/boss khi áp kit** | Revised Class §4.3 ghi trap chuyển −30% Slow + Poise trên boss, Revised Skills §4.3 giữ Exposed/Poise. Rain §4.3 ghi ‘Boss 50%’ trong khi §1.5 đặt trần slow boss 30%. Shield Bash ngắt cast mob dù Stun DR miễn. S1 cần rule theo từng nguồn CC. | Dùng policy WP-04 và khai hệ số hiệu lực từng skill trước cap; giữ mark và true cast interrupt tách stun. | Chỉ áp hiệu ứng boss đã có kiểu domain, trình thêm bảng conversion/interrupt theo từng kit. Hai cách đều giữ trần đã khóa. |
| Q28 · **Tương thích UI, sync và đời phiên** | Final 11/DEBATE_06 mô tả HUD/main-thread, Revised Skills §1.2 còn để quickcast tùy chọn. Chỉ số stat có thể trả về sau khi người chơi đổi phiên. S1 cần chốt input và cleanup, tránh sở hữu HUD WP-06. | Chỉ click chuẩn, mỗi epoch một state, hủy tác vụ và sync icon bằng main-thread mailbox. | Giữ cùng baseline, phác API quickcast/visual cooldown dùng sau như tùy chọn; dọn state theo lifecycle, HUD vẫn WP-06. |
| Q29 · **Dodge vật lý và thời điểm blink** | Revised Combat §3 ghi vận tốc 1,15 và coyote 0,25 s; S4 motion dùng 1,10, hop trong 100 ms. Shadow Step cần 0,8 s nhưng S4 chỉ lộ cast lock 400 ms. S1 cần mốc bắt đầu và điều kiện fail blink. | Giữ Dodge như S4, phát timestamp khi Dodge thành công, 0,8 s tính từ đó; điểm tới sai thì hủy trước charge. | Giữ cùng vật lý S4, phát deadline riêng cho blink trong state; chốt clamp điểm tới hợp lệ hay reject trước commit. |
| Q30 · **Công thức B/M đa pha và mục tiêu tham chiếu** | DEBATE_01 §2 ghi Meteor cũ 30/2,85 → 24/2,45. P5-02/03 xác định Bash 10/1,05, Heavy 14/1,70, Riposte 13/1,55, Volley 5×6,5/0,72, Rain 7×9,5/0,80. Ở CSV Poise nhiều hit đã nhân hits, B vẫn per-hit; bảng không biểu diễn phòng thủ mỗi tick, proc theo hit hay stagger. S1 cần oracle độc lập từng pha. | Chốt P5 theo từng component và fixture deterministic crit/không crit bên cạnh tổng Track A. | Phiên bản hóa bảng component khác cho skill còn đề xuất, duyệt lại cả fixture theo tier; giữ DEF cho Bash và 14/1,15 cho Roar. |

## 8. Nguồn đối chiếu và phạm vi xác minh

- **Blueprint** — [MASTER_BLUEPRINT.md](../../../MASTER_BLUEPRINT.md)
- **Đặc tả cuối** — [01_GAMEPLAY_DESIGN_OVERVIEW.md](../06_final_specification/01_GAMEPLAY_DESIGN_OVERVIEW.md) · [02_COMBAT_BALANCE_SPECIFICATION.md](../06_final_specification/02_COMBAT_BALANCE_SPECIFICATION.md) · [03_CLASS_DESIGN_SPECIFICATION.md](../06_final_specification/03_CLASS_DESIGN_SPECIFICATION.md) · [04_RACE_DESIGN_SPECIFICATION.md](../06_final_specification/04_RACE_DESIGN_SPECIFICATION.md) · [05_COMPLETE_SKILL_ROSTER.md](../06_final_specification/05_COMPLETE_SKILL_ROSTER.md) · [06_SKILL_BALANCE_TABLE.csv](../06_final_specification/06_SKILL_BALANCE_TABLE.csv) · [07_CLASS_RACE_SYNERGY_MATRIX.md](../06_final_specification/07_CLASS_RACE_SYNERGY_MATRIX.md) · [08_PROGRESSION_AND_RESOURCE_MODEL.md](../06_final_specification/08_PROGRESSION_AND_RESOURCE_MODEL.md) · [09_BALANCE_ANALYSIS_REPORT.md](../06_final_specification/09_BALANCE_ANALYSIS_REPORT.md) · [10_QA_EXPLOIT_REVIEW.md](../06_final_specification/10_QA_EXPLOIT_REVIEW.md) · [11_TECHNICAL_FEASIBILITY_REPORT.md](../06_final_specification/11_TECHNICAL_FEASIBILITY_REPORT.md) · [12_OWNER_DECISION_REPORT.md](../06_final_specification/12_OWNER_DECISION_REPORT.md)
- **Revised** — [01_combat_revised.md](../05_revised_design/01_combat_revised.md) · [02_class_revised.md](../05_revised_design/02_class_revised.md) · [03_race_revised.md](../05_revised_design/03_race_revised.md) · [04_skills_revised.md](../05_revised_design/04_skills_revised.md) · [05_balance_verification.md](../05_revised_design/05_balance_verification.md) · [06_qa_final_adversarial_signoff.md](../05_revised_design/06_qa_final_adversarial_signoff.md)
- **Tranh luận và quyết định** — [DEBATE_01_scaling_and_classes.md](../03_debate_records/DEBATE_01_scaling_and_classes.md) · [DEBATE_02_resource_economy_and_slot1.md](../03_debate_records/DEBATE_02_resource_economy_and_slot1.md) · [DEBATE_03_caps_shields_bond_and_cc.md](../03_debate_records/DEBATE_03_caps_shields_bond_and_cc.md) · [DEBATE_04_racial_mechanics_and_synergies.md](../03_debate_records/DEBATE_04_racial_mechanics_and_synergies.md) · [DEBATE_05_dodge_clock_and_mobility.md](../03_debate_records/DEBATE_05_dodge_clock_and_mobility.md) · [DEBATE_06_m21_guards_and_hooks.md](../03_debate_records/DEBATE_06_m21_guards_and_hooks.md) · [COUNCIL_DECISION_LOG.md](../COUNCIL_DECISION_LOG.md) · [UNRESOLVED_ISSUES.md](../UNRESOLVED_ISSUES.md)
- **Mô hình** — [BALANCE_MODEL_REPORT.md](../04_balance_analysis/BALANCE_MODEL_REPORT.md) · [balance_model.py](../04_balance_analysis/balance_model.py) · [skill_balance_calculated.csv](../04_balance_analysis/skill_balance_calculated.csv)
- **WP-04** — [WP04_02_SYSTEM_ARCHITECTURE_AND_CONTRACTS.md](../12_wp04_combat_foundation/WP04_02_SYSTEM_ARCHITECTURE_AND_CONTRACTS.md) · [WP04_06_OWNER_DECISION_REGISTER.md](../12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md) · [WP04_S4_IMPLEMENTATION_REPORT.md](../12_wp04_combat_foundation/WP04_S4_IMPLEMENTATION_REPORT.md) · [WP04_S5_PACKAGING_REPORT.md](../12_wp04_combat_foundation/WP04_S5_PACKAGING_REPORT.md)
- **Java / combat** — [CombatClock.java](../../../src/main/java/com/ashenrealms/rpg/combat/CombatClock.java) · [CombatHits.java](../../../src/main/java/com/ashenrealms/rpg/combat/CombatHits.java) · [CombatLife.java](../../../src/main/java/com/ashenrealms/rpg/combat/CombatLife.java) · [CombatMailbox.java](../../../src/main/java/com/ashenrealms/rpg/combat/CombatMailbox.java) · [DeathClaims.java](../../../src/main/java/com/ashenrealms/rpg/combat/DeathClaims.java) · [ShieldManager.java](../../../src/main/java/com/ashenrealms/rpg/combat/ShieldManager.java) · [PoiseManager.java](../../../src/main/java/com/ashenrealms/rpg/combat/PoiseManager.java) · [CcDrTracker.java](../../../src/main/java/com/ashenrealms/rpg/combat/CcDrTracker.java) · [SessionKey.java](../../../src/main/java/com/ashenrealms/rpg/combat/SessionKey.java) · [Absorption.java](../../../src/main/java/com/ashenrealms/rpg/combat/Absorption.java) · [StaggerResult.java](../../../src/main/java/com/ashenrealms/rpg/combat/StaggerResult.java)
- **Java / stats** — [DamageCalculator.java](../../../src/main/java/com/ashenrealms/rpg/stats/DamageCalculator.java) · [DamageInput.java](../../../src/main/java/com/ashenrealms/rpg/stats/DamageInput.java) · [StatConfig.java](../../../src/main/java/com/ashenrealms/rpg/stats/StatConfig.java) · [StatManager.java](../../../src/main/java/com/ashenrealms/rpg/stats/StatManager.java) · [ClassModifierRegistry.java](../../../src/main/java/com/ashenrealms/rpg/stats/ClassModifierRegistry.java) · [RaceModifierRegistry.java](../../../src/main/java/com/ashenrealms/rpg/stats/RaceModifierRegistry.java)
- **Java / resources** — [ResourceManager.java](../../../src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java) · [CharacterResources.java](../../../src/main/java/com/ashenrealms/rpg/resources/CharacterResources.java)
- **Java / character** — [CharacterManager.java](../../../src/main/java/com/ashenrealms/rpg/character/CharacterManager.java) · [CharacterData.java](../../../src/main/java/com/ashenrealms/rpg/character/CharacterData.java) · [SessionRegistry.java](../../../src/main/java/com/ashenrealms/rpg/character/SessionRegistry.java)
- **Java / listeners** — [CombatDamageListener.java](../../../src/main/java/com/ashenrealms/rpg/listeners/CombatDamageListener.java) · [DodgeListener.java](../../../src/main/java/com/ashenrealms/rpg/listeners/DodgeListener.java) · [DeathPenaltyListener.java](../../../src/main/java/com/ashenrealms/rpg/listeners/DeathPenaltyListener.java) · [PaperCombat.java](../../../src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java) · [PlayerConnectionListener.java](../../../src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java)
- **Java / rpg** — [AshenRPG.java](../../../src/main/java/com/ashenrealms/rpg/AshenRPG.java)
- **Cấu hình** — [stats.yml](../../../src/main/resources/config/stats.yml) · [classes.yml](../../../src/main/resources/config/classes.yml) · [races.yml](../../../src/main/resources/config/races.yml) · [config.yml](../../../src/main/resources/config.yml)

### Baseline được bảo vệ

| Đối tượng | SHA-256 ghi nhận tại WP04-S5 |
|---|---|
| server/plugins/AshenRPG.jar | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| target/AshenRPG.jar | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| test_runtime_server/plugins/AshenRPG/ashen_realms.db | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Lần kiểm toán này chỉ tạo báo cáo WP05_00. Số thay đổi do kiểm toán ở source/test/YAML/pom/schema/DB là **0**. Cả **3/3 artifact** được giữ nguyên trong phạm vi thao tác. SHA-256 trên là bằng chứng của S5; kiểm toán không đọc lại các artifact để băm. Không chạy Git, Maven, test, model cân bằng, Paper hay deploy. Chưa mở WP05-S1.
