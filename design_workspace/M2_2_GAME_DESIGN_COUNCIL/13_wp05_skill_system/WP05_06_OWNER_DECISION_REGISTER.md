# WP05_06 · Sổ quyết định và chữ ký Owner

**ASHEN REALMS: THE ETERNAL TOWER · M2.2b Skill System & Kits · Revision 1.6 · 03/12/2026**

Owner ký ngày 03/12/2026. Baseline WP04-S5: **279/279 PASS**.

## 1. Quyết định kế thừa · LOCKED

Nguồn thẩm quyền là Blueprint, WP-01, WP-02 và [WP04_06 revision 1.5](../12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md). Chữ ký WP-04 thuộc phạm vi WP-04. Quy tắc hotbar/kit áp theo tên và slot trong [báo cáo kiểm toán](WP05_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md); giá trị cần phân xử nằm ở mục 2.

| Nguồn hoặc mã | Phương án / căn cứ | Hợp đồng kế thừa | Trạng thái nguồn |
|---|---|---|---|
| WP02-D1 | Theo hồ sơ đã ký | WP-04 là M2.2a, nhận baseline WP-02. WP-03 phụ trách updateBatch, WP-05 phụ trách kit, WP-06 phụ trách HUD/bridge hiển thị và runtime. | APPROVED |
| Blueprint II.2–4 | Theo hồ sơ đã ký | Damage RPG độc lập Vanilla. Dodge tiêu STA, i-frame 0,40 s, có CD. Tử trận mất 10% XP đang giữ trong cấp, giữ cấp, Sanctuary tầng hiện tại và hook độ bền. | CONFIRMED |
| WP01-OPEN-02/03, WP01-Q3 Option A, recovery v2 | Theo hồ sơ đã ký | Minimal Fail-Closed, giữ ownership cho deferred close khi worker còn sống, update từng row, không setQueryTimeout(). Schema v2, ARCR/ARCS và ARCL/ARLS v2, CRC/identity/sequence giữ hợp đồng. | APPROVED |
| WP02-D3/D4, WP02-OPEN-01 và session hardening | Theo hồ sơ đã ký | CharacterData mutable + copy-on-write, stat listener caller-thread, Bukkit runTask + epoch/online, calculateSnapshotOnly cho offline. executeSync() package-private với 0 production callsites. | APPROVED / IMPLEMENTED |
| BASE-01 | B | StatConfig dùng config/stats.yml: 8 stat nền 10, CRIT 5, MP/STA/POISE 50/100/50, HP theo OPT-01. ProgressionRuleConfig tiếp tục đọc base-stats.* của config.yml cho caller legacy. | APPROVED |
| BASE-02 | A | Tăng 2/cấp cho 8 stat, CRIT riêng 0,10 điểm %/cấp. VIT→HP 10, WIS→MP 4, AGI→STA 1, DEF→POISE 1,5. Thiếu key CRIT luôn fallback 0 kể cả common>0. | APPROVED |
| BASE-03 | A | Human +3% DEF/CRIT/RES. S1 nhận stat đã resolve. | APPROVED |
| BASE-04 | A | Bảng DEC-03 cho 4 class, Ranger CRIT +6 flat, percent 0. Kit thuộc WP-05. | APPROVED |
| BASE-05 | A | Tower PvE mặc định, pvp-enabled false, chỉ PvP có điều kiện qua duel/arena ở S4. | APPROVED |
| BASE-06 | A | Hồi 100% HP/MP/STA/POISE, grace 3 s, durability M3 NoOp, Sanctuary tại current_floor, fallback world_nexus. | APPROVED |
| BASE-07 | A | round(100 × L^1.65), Lv30 = 27.368, Lv49 = 61.493. Cap 50, XP dư tại cap bằng 0. | APPROVED |
| BASE-08 | B | Giữ môi trường test. Deploy live và git init chờ quyền vận hành riêng. | APPROVED |
| OWN-01 | B | Umbrakin Zero-RNG, Dodge giảm 10% STA từ 25 xuống 22,5. | APPROVED |
| OWN-02 | A | Combat V2, DR 65%/75%, sàn kết hợp 0,12, shield cap 45% MaxHP, CombatClock dùng nanoTime, Dodge và Poise/CC V2, Iron Wall 22 MP. Phân bổ theo S1/S2/S4/WP-05. | APPROVED |
| OPT-01 | B | HP nền trong cấu hình combat đóng gói bằng 150. | APPROVED |
| OPT-02 | A | Dragon Roar B=14, M=1,15 cho WP-05. | APPROVED |
| Oracle #1 | B · S1 · tier Lv5 | Lv1–4 B=10, từ Lv5 sang tier B=13. Caller resolve B trước calculator. | APPROVED |
| Oracle #2 | A · S1 · Shield Bash | Dùng DEF cho sát thương HP. Caller resolve S. | APPROVED |
| Oracle #3 | A · S1 · biên Bukkit | Model growth thuần Java, giữ facade StatConfig.fromConfig. | APPROVED |
| Oracle #4 | B · S2 · Poise/absorb | Khiên phủ hết chỉ giảm Poise 50% một lần. Khiên vỡ giữa đòn lấy 100% Poise gốc trước hyper-armor. | APPROVED |
| Oracle #5 | A · S2 · CC/shield | Cửa sổ CC cố định 12 s từ lần đầu, reset sau 3 s miễn, CC bị từ chối không gia hạn. Cùng expiry dùng grant FIFO. Cắt grant mới ở cap 45%. | APPROVED |
| Oracle #6 | A · S3 · XP death | Trừ xp / 10L (chia nguyên), XP=15 còn 14. | APPROVED |
| Oracle #7 | A · S3 · đổi phiên | Operation đã nhận commit tuần tự trên DB worker. Chặn publish phiên cũ, đồng bộ unload, join mới refresh từ row đã commit. | APPROVED |
| Oracle #8 | A · S4 · overkill | ResourceManager.applyLossUpToCurrent xử lý HP/POISE bão hòa nguyên tử. STA/MP dùng consume all-or-nothing. | APPROVED |
| Oracle #9 | A · S4 · nguồn death | Adapter tối thiểu hợp nhất RPG lethal và PlayerDeathEvent qua cùng deathId/deathLock. | APPROVED |
| Oracle #10 | B · S4 · cause/world | Phạt PvE, môi trường, Wipe. Miễn duel, arena, safe zone. Thiếu world_nexus thì world spawn và WARNING. | APPROVED |
| Oracle #11 | B · S4 · timer trễ | Bỏ nhịp lỡ, tính hạn mới từ hiện tại. I-frame luôn 400 ms. | APPROVED |

## 2. Owner Sign-Off · 30/30 APPROVED

| Mã | Gate | Lựa chọn | Nội dung đã ký | Trạng thái |
|---|---|---|---|---|
| Q01 | S1 | [x] A | `config/skills.yml` version hóa cho số/target + behavior ID đăng ký trong Java, CSV là oracle tham chiếu; validate đủ 31 ID/slot/cap trước enable | APPROVED |
| Q02 | S1 | [x] A | bảng `P5-01` `10/13/18/24/30`, M basic `0.72/0.65/0.80/0.75`, biên tier cuối `Lv46` hiện hành, giữ oracle Lv5 `B=13` | APPROVED |
| Q03 | S1 | [x] A | Poise `0.030/cấp` → Lv50 `19.8/9.9/12.3/12.3` và quy ước làm tròn hiển thị | APPROVED |
| Q04 | S1 | [x] A | Ranger basic `22 m`, Vanguard cleave `M` phụ tuyệt đối `0.40` | APPROVED |
| Q05 | S1 | [x] A | `P5-06` hybrid MP/STA + `RoundingMode.HALF_EVEN` ties-to-even + `BaseClassMaxMP` pre-racial `#34` qua `ClassModifierRegistry` | APPROVED |
| Q06 | S2 | [x] A | `+7.5 STA`, `Stagger 1 s`, cờ chống kích lồng nhau | APPROVED |
| Q07 | S2 | [x] A | `Iron Wall 22 MP` cơ sở, `-35%` incoming DR nhân dồn cap `65%`, taunt PvE `6.0 m`, miễn KB solo; aura `-15%` để M6 | APPROVED |
| Q08 | S2 | [x] A | `Unwavering Resolve` 3 tầng / `8 s`, `+4%` Heavy Strike & `-4%` Poise nhận/tầng; basic hit trúng, Parry Counter Stance và Shield Bash ngắt cast đều tích tầng | APPROVED |
| Q09 | S2 | [x] A | `Arcane Mark` thuộc caster `4 s`, chụp trạng thái trước hit, `+35% B` Bolt, `+4/+8 MP` nếu Burn, ICD `2 s`; `Thermal Shock` tiêu `Chill` | APPROVED |
| Q10 | S2 | [x] A | `Deadeye Rhythm` proc trên crit thật basic/skill, ICD `2 s`, tối đa `-3 s`/chu kỳ; `Exposed` chỉ tăng `+15%` crit damage nhận, tách biệt `+20%` Precise Shot vs Trapped | APPROVED |
| Q11 | S2 | [x] A | `Beacon of Grace` `3×4%/8 s` + `Shield Rebuke` `+4 MP` ICD `3 s` cần đã đỡ `>= 1` hit; phản xung cận chiến solo Sacred Shield chốt `B=8, M=0.60, HOLY, radius=3.0m, ICD=1.5s` | APPROVED |
| Q12 | S2 | [x] A | `Arcane Shield` chỉ nổ pulse khi vỡ do damage, `B=8, M=0.80, ARCANE`, scaling `0.030/lv`, `10` Poise, max `2` target, không nổ khi replace/quit/death/expiry | APPROVED |
| Q13 | S2 | [x] A | `Guardian Bond` giữ bản Final: M6 `25%` 1-hop; solo `Solitary Vow 8 s` `+20% DEF/RES`, `+20%` Poise DR, `1.5% MaxHP/s × 8` | APPROVED |
| Q14 | S2 | [x] A | `Purifying Wave` đẩy lùi `1.5 m`, giải tối đa `2` debuff ưu tiên debuff cũ nhất FIFO, miễn nhiễm `1.5 s`, Boss theo CC policy WP-04 | APPROVED |
| Q15 | S2 | [x] A | `Celestial Blessing` nguyên gói `P5-04`: `5% MaxHP + 0.70*WIS`, CD `30 s`, cap `45%`, solo `100%` self; M6 `50%` × `2` ally thấp `%HP` nhất trong `10 m` tie-break UUID, lockout `15 s` per-target | APPROVED |
| Q16 | S1 | [x] A | `Elven Focus` `10 MP`, floor skill `1.5 s` / action `0.5 s`, commit nguyên tử slots 2–5/7, `-15%`, Ult tối đa `-4.0 s`, tổng CDR `<= 35%`, CD `22 s` từ consume hoặc expiry `8 s` | APPROVED |
| Q17 | S1 | [x] A | `4` micro-GCD `0.25 s` của Final 05 §1; phân loại bền qua death theo duration đã cấp `> 15 s` như S4; giữ mọi deadline còn hạn khi quit, RAM-only, prune khi hết hạn | APPROVED |
| Q18 | S2 | [x] A | `Veil of Shadow` lost-sight AI `1.5 s` với boss, không Slow, stealth `3.0 s`, trail `0.3 s`, `0` i-frame/ambush/boss reset | APPROVED |
| Q19 | S3 | [x] A | `CombatTarget` tách `PlayerTarget` / `NonPlayerTarget`, sort ổn định khoảng cách rồi EntityId trước cap, sink riêng Player & Mob/Boss, 1 owner hủy Vanilla damage | APPROVED |
| Q20 | S3 | [x] A | tách hitscan và projectile bay `28/42 m/s`, kiểm collision/LOS/policy/epoch tại impact và mỗi pulse ground AoE, rời world/quit hủy phase chờ, dedup `(castId, phase, ordinal, target)` | APPROVED |
| Q21 | S2 | [x] A | tách phase `DIRECT_AOE`, `GROUND_HIT`, `DOT` với cờ riêng từng pha; Burn `20%` damage phi-crit & Meteor ground là `DOT`; Rain 7 wave & Sanctuary 6 pulse là `GROUND_HIT` không stack vùng | APPROVED |
| Q22 | S2 | [x] A | windup token riêng, reserve RAM tại `start`, quyết toán 1 lần tại `commit` / `CANCELLED_DODGE` / `FIZZLED_STAGGER` / `INVALIDATED` | APPROVED |
| Q23 | S4 | [x] A | PDC skill index `1..6` UI `2–7`, cờ riêng weapon/tutorial blade index `0` UI `1`, utility `7..8` UI `8–9`; một dispatcher duy nhất cho phím `F` và sơ tán/drop đồ thật an toàn | APPROVED |
| Q24 | S2 | [x] B | giữ nguyên `Outcome` & `Absorption` của WP-04, bổ sung typed observer `HitReport`/grant events/`StaggerResult` phát 1 lần sau commit, compose `PaperCombat.Extensions` bảo toàn `durability`/`duel` | APPROVED |
| Q25 | S2 | [x] A | snapshot stat công theo epoch lúc cast, lấy thủ lúc impact; áp 7 modifier động chủng tộc; Paper tổng hợp tốc chạy 1 lần sàn `40%`, tách temp buff khỏi `CharacterData`, tuân `CLAMP_CURRENT` | APPROVED |
| Q26 | S2 | [x] A | pre-M6 luôn resolve `self`; xét fallback tại commit, tie-break UUID ổn định, tối đa 1 aura cùng nguồn/target | APPROVED |
| Q27 | S2 | [x] A | theo CC/Boss policy WP-04, khai hệ số trước cap, tách mark `Trapped`/`Exposed` và `true cast interrupt` khỏi Stun DR | APPROVED |
| Q28 | S4 | [x] A | chỉ click chuẩn dedup 1 tick, mỗi `SessionKey` một state, hủy tác vụ/sync icon qua `CombatMailbox` Main Thread; HUD/20-Heart Bridge giữ thuộc WP-06 | APPROVED |
| Q29 | S3 | [x] A | giữ vật lý Dodge S4 `1.10` / hop `+0.15 Y` trong `100 ms`, phát `lastDodgeNanos` khóa `Shadow Step` đúng `0.80 s`, điểm tới sai hủy trước charge | APPROVED |
| Q30 | S1 | [x] A | chốt `P5` theo từng component + fixture deterministic crit/non-crit bên cạnh tổng Track A CSV; giữ `DEF` cho `Shield Bash` và `14/1.15` cho `Dragon Roar` | APPROVED |

**WP05-R01 · APPROVED.** Giữ định danh StatFoundationTest.yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues. Thay riêng assertion VANGUARD.isEmpty() bằng kiểm tra modifier DEC-03 từ YAML đóng gói. Giữ STR=10, High Elf, fallback và blueprintDefaults().

## 3. Chữ ký theo chặng

- [x] Owner ký trọn gói thiết kế WP05-S1..S4, 03/12/2026. Phạm vi nghiệm thu hiện tại đến hết WP05-S5 theo WP05-S5-EX-01.
- [x] WP05-S1 COMPLETE · 279/279 baseline + 15/15 test mới PASS. [Báo cáo S1](WP05_S1_IMPLEMENTATION_REPORT.md).
- [x] WP05-S2 COMPLETE · đủ 17 mã ở cột S2 (Q06–Q15, Q18, Q21, Q22, Q24–Q27). Hồi quy đạt 294 + 206 = 500 PASS. [Báo cáo S2](WP05_S2_IMPLEMENTATION_REPORT.md).
- [x] WP05-S3 COMPLETE · Q19 A, Q20 A, Q29 A và seam Q24 B. Kiểm chứng thêm CC/Boss theo Q27 A và modifier theo Q25 A. Maven 500 + 35 = 535 PASS. [Báo cáo S3](WP05_S3_IMPLEMENTATION_REPORT.md).
- [x] **WP05-S4 COMPLETE** · Q23 A, Q28 A, Q29 A. Maven 535 + 55 = 590 PASS, 16/16 QA tự động PASS. [Báo cáo S4](WP05_S4_IMPLEMENTATION_REPORT.md)
- [x] WP05-S5 COMPLETE · 279/279 baseline + 311/311 WP-05 = 590/590 PASS. Owner nghiệm thu `target/AshenRPG.jar` (14915409 bytes, SHA-256 `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`) theo WP05-S5-EX-01. Đã dùng 1/1 lượt đóng gói.
- BASE-08 B: deploy live và Git tiếp tục hoãn.

### Bổ sung áp dụng Q29 A · 03/12/2026

Owner duyệt hook kiểm tra tọa độ đích cho Shadow Step và mặc định thận trọng. Trong arena, provider phải xác nhận đích hợp lệ. Provider có thể phủ quyết cả khi xuất phát từ ngoài arena. Điểm đến phải cùng world, qua LOS, kiểm va chạm và ngưỡng chênh cao tuyệt đối 1,50 block. Từ chối trước khi trừ STA hoặc bắt đầu CD.

### Kết quả ban đầu của cổng S5 · 03/12/2026

Maven exit 0. Hồi quy đạt 279/279 baseline và 311/311 WP-05. Ứng viên `target/AshenRPG.jar` có 14915409 bytes, SHA-256 `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`. Ba tên interface production trong JAR khớp mẫu cấm `*Test.class`. Ở Revision 1.5, cổng chờ Owner phân xử. BASE-08 B còn hiệu lực. [Báo cáo và chứng cứ](WP05_S5_PACKAGING_REPORT.md)

### WP05-S5-EX-01 · APPROVED · Phương án 1 · 03/12/2026

Owner duyệt đúng ba nested production seam interface của nền WP-01 trong `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java`.

| Entry được duyệt | Dòng khai báo | So byte với WP04-S5 |
|---|---:|---|
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TruncateActionForTest.class` | 50 | Khớp |
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TryLockActionForTest.class` | 55 | Khớp |
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$WriteActionForTest.class` | 45 | Khớp |

Từ WP-06, đối chiếu tất cả đường dẫn class trong JAR với class biên dịch từ `src/test` trong `target/test-classes`. Số class trùng bắt buộc bằng 0. Với seam interface thuộc `src/main` khớp mẫu tên cần kiểm tra, chỉ chấp thuận đường dẫn đầy đủ có trong danh sách ngoại lệ đã ký. Quyết định này chỉ duyệt ba entry trên. JAR hiện tại có 0 class từ test. BASE-08 B tiếp tục hiệu lực. Chưa deploy live/test, khởi động Paper hay thao tác Git.
