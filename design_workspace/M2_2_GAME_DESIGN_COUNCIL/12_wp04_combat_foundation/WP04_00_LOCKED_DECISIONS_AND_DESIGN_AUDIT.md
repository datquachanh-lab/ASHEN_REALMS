# WP-04 · Quyết định đã khóa và kiểm toán thiết kế Combat Foundation

**Ngày đối chiếu 03/12/2026 · M2.2a · Bản kiểm kê 1.0**

**Phạm vi WP-04 đã được Owner duyệt. Trong 12 mã gameplay/vận hành, chưa tìm thấy mã nào có phê duyệt trọn vẹn của Owner trong hồ sơ đã kiểm.** Biên bản ngày 02/12 ghi `DESIGN READY WITH OPEN QUESTIONS`. Cả 8 ô ký ở §6 còn trống. Có ba nguồn đủ để lập kế hoạch: quy tắc game đã có trong Blueprint, sổ WP đã duyệt và đặc tả V2 do Hội đồng đồng thuận. Chỉ hai nguồn đầu xác lập những ràng buộc kế thừa bên dưới. Chưa tìm thấy plan riêng định nghĩa nội dung hay điều kiện mở `WP04-S1`. [Biên bản Owner §§3–6][owner] · [Sổ quyết định WP02 §1][reg] · [Tổng quan V2][overview]

## 1. Những gì đã có thể dùng làm ràng buộc

| Căn cứ | Trạng thái | Hệ quả cho WP-04 |
|---|---|---|
| `WP02-D1` và Work Package Register | **APPROVED** | WP-04 = M2.2a, phụ thuộc WP-02. WP-03 phụ thuộc WP-01. Register không đặt WP-03 làm tiền điều kiện của WP-04. [Register §1][scope] |
| Blueprint II.2–4 | **CONFIRMED**, quy tắc sản phẩm | Sát thương RPG độc lập với Vanilla, khung `B × (1 + S×R) × M × C`. Dodge riêng dùng STA, lướt theo hướng nhìn, có cooldown, i-frame **0,40 s**, có thao tác Shift/F. Tử trận mất **10% XP đang có trong cấp**, giữ cấp, giảm một phần độ bền, hồi sinh tại Sanctuary của **tầng hiện tại**. Chưa có cơ sở cho hình phạt tụt tầng. [Blueprint][blue] |
| `WP01-OPEN-02/03`, `WP01-Q3` Option A, recovery v2 | **APPROVED / triển khai** | Schema SQLite v2. Giữ `CharacterRecoveryLog` v2 (ARCR) và `AppliedRecoveryLedger` v2 (ARCL), header MAIN 41 B, state ARCS/ARLS 76 B, CRC/identity, sequence và sidecar riêng ARCR. Khi worker còn sống sau drain, vào `SHUTDOWN_INCOMPLETE`, giữ ownership đến deferred close. Main thread không flush SQLite hay đọc trạng thái mutable để export. Giữ cập nhật từng hàng, hoãn `updateBatch`. Dùng ngân sách SQLite busy timeout theo đặc tả, không gọi `setQueryTimeout()`. [WP-01 §§1, 4–5][wp1] · [Kết quả S3][s3] |
| `WP02-D2/D3/D4`, `WP02-OPEN-01`, join epoch | **APPROVED / triển khai** | `CharacterData` mutable với defensive copy và copy-on-write khi sửa snapshot đã publish. Kết quả của phiên cũ phải được nhận diện bằng epoch. StatManager Option A chạy listener trên caller thread, có thể là DB worker. Listener dùng Bukkit tự dispatch về main thread và kiểm tra phiên. `executeSync()` package-private, 0 production callsite. Một bridge chỉ phục vụ test. [Quyết định §1][reg] · [Triển khai WP-02][impl] |
| Mốc nghiệm thu trước WP-04 | **Đã có bằng chứng trong tài liệu** | 218/218 regression ở S5, gồm 110 M2.1 + 11 WP-02 + 97 WP-01. QA-03/08 đã PASS live trên Paper theo QA plan rev 1.4 ngày 03/12. Con số 110 trong feasibility là baseline lịch sử. Các kết quả này thuộc hạ tầng trước Combat Foundation. [S5/S6][s56] · [QA WP-02 §§2–4][qa] |

Hai ràng buộc số học M2.1 cũng đi theo WP-04. Stat đã có thứ tự `clamp((base + Σflat) × max(0,1 + Σpercent))`, CRIT kẹp 0..100. Max resource dùng `baseResource + statScaling + Σflat` trước bước nhân percent. Tách CRIT thay đổi phần tăng trưởng theo cấp, còn modifier class/race đi theo thứ tự hiện hữu. [Baseline audit, bảng nền tảng][base]

## 2. Sổ 12 quyết định trình Owner

Mỗi dòng dẫn đến đúng **ô ký** của §6. Bản tóm tắt Phase 6 ghi “CHẤP THUẬN” trong cột **khuyến nghị của Hội đồng**. Sổ vấn đề mở cho phép tách các ID được gộp trong một ô. [Checklist §6][owner] · [Bảng đối chiếu từng ID][summary] · [Sổ vấn đề mở][issues]

| ID | Thành phần | Lựa chọn ghi trong hồ sơ | Trạng thái và tham chiếu |
|---|---|---|---|
| BASE-01 | Nền stat/resource | 8 stat nền 10, CRIT 5, HP/MP/STA/POISE 100/50/100/50. Chọn `config/stats.yml` làm nguồn chuẩn, deprecate hoặc gỡ block trùng trong `config.yml`. HP còn OPT-01. | PENDING_OWNER · ô 1 · Progression §1 |
| BASE-02 | CRIT split | 8 stat +2/cấp, CRIT +0,10 **điểm phần trăm**/cấp. VIT→HP 10, WIS→MP 4, AGI→STA 1, DEF→POISE 1,5. | PENDING_OWNER · ô 1 · DEC-01 |
| BASE-03 | Race dùng làm đầu vào stat | Human +3% DEF/CRIT/RES hoặc phương án +1,5 CRIT flat. | PENDING_OWNER · ô 5 · Race spec, DEC-07 |
| BASE-04 | Class dùng làm đầu vào stat | Bảng modifier 4 class ở Class spec §1. Ranger CRIT +6 flat, percent 0. Thay đổi bộ kit/config thuộc WP-05. | PENDING_OWNER · ô 3 · DEC-03 |
| BASE-05 | Lọc mục tiêu PvE/PvP | Tower mặc định PvE, chỉ mở PvP theo duel/arena, hoặc mở PvP tự do. Chưa có ma trận phạt XP theo chế độ. | PENDING_OWNER · ô 7 · DEC-09 |
| BASE-06 | Death, durability, spawn | Hồi 100% bốn tài nguyên, grace 3 s. M3 hook NoOp hoặc trừ 5% durability Vanilla, sàn 1. M5 tọa độ Sanctuary theo tầng, fallback Nexus. | PENDING_OWNER · ô 7 · Combat §3 |
| BASE-07 | XP và progression | Đề xuất `round(100 × L^1.65)` để lên cấp kế tiếp. Mốc mô hình 50. Lựa chọn cap 50 hay tiếp tục 50+ còn mở. | PENDING_OWNER · ô 7 · Progression §4, sổ vấn đề mở |
| BASE-08 | Phân kỳ và vận hành | Biên bản gộp M2.2a → b → c, deploy JAR M2.1 và `git init`. Register về sau xác nhận danh tính/phụ thuộc WP-04/05/06. Quyền đóng gói JAR ứng viên và chạy S6 trên server test có phạm vi riêng. | **Phân kỳ đã xác nhận qua WP02-D1**. Checklist vận hành riêng còn trống · ô 8 |
| OWN-01 | Dodge và Umbrakin | B giảm chi phí Dodge 10%, từ 25 xuống 22,5 STA, không bốc thăm né. A cho 4% né thụ động trên đòn trực tiếp đủ điều kiện, loại TRUE/Wipe. | PENDING_OWNER · ô 4 · DEC-07 |
| OWN-02 | Damage, clock, Dodge, CC, Poise, Shield và giao diện cho kits | Yêu cầu duyệt bộ số V2, caps, F/double-Shift, Slot 1 và 27 skills. Iron Wall 22 MP có ý kiến thiểu số 20 STA (`MIN-01`). Combat dùng phần nền ở WP-04, hành vi từng skill ở WP-05. | PENDING_OWNER · ô 6 · DEC-02/04/05/06/08/09 |
| OPT-01 | HP nền | Giữ 100 hoặc nâng 150 để giảm burst đầu game. Đây là HP nền **trước** VIT và modifier. | PENDING_OWNER · ô 2 · Balance §5.1 |
| OPT-02 | Dragon Roar | Giữ B/M = 14/1,15 hoặc giảm 11/1,05. Tác động ô Early Arcanist. Bảng Owner ghi rõ có thể quyết ở giai đoạn kit. | PENDING_OWNER · ô 5 · Balance §5.2 |

## 3. Hợp đồng kỹ thuật theo thành phần

Các thông số dưới đây ghi nhận **đồng thuận V2** trong hồ sơ Council. Chỉ những mục được dẫn về Blueprint hoặc register ở §1 mới có bằng chứng xác nhận độc lập với gói OWN-02.

| Thành phần WP-04 | Hành vi mà đặc tả V2 mô tả |
|---|---|
| StatConfig | 8 stat STR, INT, VIT, AGI, DEX, WIS, DEF, RES dùng growth chung. CRIT riêng, clamp 0..100. Từ nền 5, Lv50 cho 9,9 trước modifier. Key đầy đủ `scaling.per-level-crit-growth`, fallback 0 nếu thiếu. [Progression §1][prog] · [Combat revised §1][rev] |
| DamageCalculator | Lõi thuần Java. Với hit đủ điều kiện, `damage = max(1, B(L) × (1 + S×0.025) × M × E × Kcrit × Dout × max(0.12, C×Din))`. `Bskill = baseB × (1 + 0.05×(L−1))`. `Aeff = max(0, A×(1−penPct)−penFlat)`, `C=max(0.20,150/(150+Aeff))`. DEF cho vật lý, RES cho phép, TRUE dùng C=1. Melee STR, ranged DEX, phép INT, holy/heal WIS. Đòn bị lọc hoặc né cho 0 trước khi áp sàn 1. [Combat §§1–2][combat] · [Revised §§2.1–2.3][rev] |
| Crit, nguyên tố, mitigation | Xác suất `clamp(CRIT/100,0,1)`. Crit thường 1,50×, Seraphim 1,47×, clamp multiplier 1,10..2,25. Heal/shield không crit, DoT mặc định không crit. `E=max(0.25,(1+bonus)×(1−clamp(res,−0.50,0.60)))`. Bonus outgoing cộng, buff DR incoming nhân, trần 65% thường hoặc 75% có Ultimate, sàn kết hợp giáp/buff 12%. [Combat §1.1][combat] |
| Thứ tự hit, shield, poise | Revised §2.3 có thứ tự rõ: lọc mục tiêu → i-frame → passive evade nếu chọn A → parry → Bond chia raw 75/25, 1 hop → tính damage trên từng người nhận → trừ shield sắp hết hạn trước → trừ HP còn lại → Poise/CC/DoT/tag → route death và cập nhật hiển thị. Hit được shield hấp thụ hết vẫn gây 50% Poise trước các giảm trừ áp dụng. Không nâng phần HP còn lại lên 1 sau khi khiên đã chặn hết. Các số cho skill cụ thể là đầu vào WP-05. [Revised §2.3 và §4][rev] |
| CombatClock và DodgeListener | Đồng hồ đơn điệu có thể thay trong test, production dùng `System.nanoTime()`. So deadline tại sự kiện, timer cho CD/GCD, windup, ICD, i-frame, CC, buff và tag 6 s. Tick có thể kích xử lý, không dùng 8 tick để đo 400 ms tại TPS thấp. F trên hotbar 1–7 hoặc double-Shift trong 300 ms. CD `max(1.10,1.20×(1−0.18×AGI/(AGI+180)))` giây. Cast lock 0,40 s. Hủy windup bỏ hyper-armor, mini-CD skill 1,5 s, chi phí Dodge vẫn áp dụng. Lướt XZ, giữ fallDistance, hop Y 0,15 khi grounded/coyote ≤0,10 s. Loại FALL/VOID/DROWNING/SUFFOCATION/WIPE/Bond. DoT đã gắn tiếp tục tick. [Revised §3][rev] · [Debate 05 §2][deb5] |
| PoiseManager và CC DR | Poise damage scale `basePoise×(1+0.03×(L−1))`. Giảm damage Poise tạm qua hyper-armor, giữ maxPoise ổn định với CLAMP_CURRENT. Consume tối đa current. Vỡ Poise khi về 0, Stagger player/mob/boss 1/1,5/2 s. Ngắt gồng mất 50% chi phí, fizzle CD 2 s. Hết Stagger hồi 100% MaxPoise và miễn Stagger 2,5 s. Boss break nhận thêm 15% damage. HARD_CC và ROOT chung cửa sổ 12 s, thời lượng 100% → 50% → 25% → miễn 3 s. Slow lấy mạnh nhất, trần 50% thường/30% boss. Boss quy đổi hard CC/root/knockback thành Poise damage. [Combat §3][combat] · [Revised §4.3][rev] |
| ShieldManager / Shield Pool | Spec gọi đây là pool RAM theo UUID. Trần tổng 45% MaxHP, kể cả Ultimate. Cùng nguồn refresh bằng max(remaining,new), khác nguồn cộng đến trần. Trừ lớp hết hạn sớm nhất, dọn khi quit/death. Heal/shield scale nền 0,030/cấp. `ShieldManager` là tên thành phần trong yêu cầu kiểm kê, chữ ký Java chưa được đóng băng. [Revised §4.1][rev] |
| CharacterManager / DeathPenaltyListener | Dùng deathLock theo UUID, xử lý một lần kể cả lethal đồng thời và relog ở màn hình chết. V2 đề xuất hồi đầy tài nguyên khi respawn hoặc alive-join có HP ≤0, xóa debuff/shield, grace 3 s hủy khi tấn công, giữ CD >15 s qua chết. Spawn theo tầng, hook M3/M5. XP, quy tắc floor, tình huống PvP/môi trường và ranh WP-06 xem §5. [Revised §5.3][rev] · [Progression §4][prog] |

**Lưu ý khi khóa phạm vi race.** Blueprint ghi Umbrakin “+4% Né tránh”. Chọn OWN-01 B chuyển lợi ích đó thành tiết kiệm STA và cần Owner xác nhận diễn giải. Phase 0 còn đánh dấu một số hook chưa triển khai (Drakari Fire/Frost, Seraphim crit damage) là `PROPOSED`, còn revised §2.1 gọi chúng là `CONFIRMED`. Owner có thể xác nhận hiệu ứng sản phẩm và giao WP-04 nhận modifier qua đầu vào, hoặc giao việc nối modifier race cho WP-05. Sự tồn tại của mô tả race chưa xác lập rằng calculator đang chạy các hook này. [Blueprint, phần Umbrakin][blue] · [Baseline audit, bảng race][base] · [Revised §2][rev]

## 4. Ranh giới gói và mã hiện hành

| Gói | Trách nhiệm và điểm bàn giao |
|---|---|
| WP-01 | Sở hữu shutdown, recovery và quyền sở hữu SQLite, API ghi bền của character/resource. Combat gửi thay đổi qua manager, không ghi theo hit hoặc tick. |
| WP-02 | Sở hữu thread contract, copy-on-write, session epoch và giới hạn sync DB. WP-04 dùng các hợp đồng đã nghiệm thu. |
| WP-03 | Tối ưu shutdown flush qua `CharacterRepository.updateBatch`. WP-04 dùng đường per-row hiện tại. |
| WP-04 / M2.2a | CRIT split, calculator, clock, Dodge, Poise/CC/Shield, XP API và death listener. Feasibility xếp cô lập damage Vanilla ở đây. Sự kiện chết thật và cổng nối sang HP bridge cần hợp đồng ở §5. |
| WP-05 / M2.2b | Hotbar/PDC 1–7, skills.yml, class/race kits, 4 Slot 1, 20 class + 7 racial skills, 4 passives, SkillManager/Executor/CooldownManager, fallback solo. Dùng clock và hợp đồng hit của WP-04. |
| WP-06 / M2.2c | HUD ActionBar, normalized Vanilla hearts, liên kết lifecycle và kiểm chứng Paper combat nhiều người. Các cổng WP-01/02 đã hoàn tất chỉ xác nhận hạ tầng. |

Nguồn phân công theo WP và các phụ thuộc: [WP02 scope §1][scope] · [Feasibility §3][tech].

| Lớp đang tồn tại | Điểm tích hợp quan sát được |
|---|---|
| [StatConfig](../../../src/main/java/com/ashenrealms/rpg/stats/StatConfig.java) | `fromConfig` đọc một growth, `baseStatsForLevel(int)` lặp tất cả StatType. Nhánh trả sớm khi growth chung = 0 sẽ bỏ qua trường hợp chỉ CRIT có growth nếu giữ nguyên sau split. Có constructor hiện hữu và mặc định cần giữ tương thích. |
| [StatManager](../../../src/main/java/com/ashenrealms/rpg/stats/StatManager.java) | `recalculate(data, sessionEpoch)` publish cache và gọi listener trên caller thread. `calculateSnapshotOnly(CharacterData)` đã tính offline không publish cache hay notify. Tên `calculateTransient` trong feasibility/QA là tên đề xuất cũ. |
| [CharacterManager](../../../src/main/java/com/ashenrealms/rpg/character/CharacterManager.java) | `getCached(UUID)` trả bản sao. `adminSetLevel` đọc DB, ghi qua worker, publish sau thành công. Dùng `setTutorialCompleted` làm mẫu copy-on-write. Chưa thấy `addXp` hoặc API death penalty. `adminSetLevel` kẹp 1..1000 cho thao tác admin. |
| [CharacterData](../../../src/main/java/com/ashenrealms/rpg/character/CharacterData.java) | Có `copy()`, XP kiểu long, `setXp` kẹp ≥0, level/floor tối thiểu 1. Đây là các ràng buộc dữ liệu. Chúng không tự triển khai đường cong XP hoặc giao dịch death. |
| [ResourceManager](../../../src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java) | `getCurrent/getMax`, `consume/restore`, `flushDirtyAsync`, `unloadAndSaveAsync` đang tồn tại. Underlying consume có thể trả `INSUFFICIENT_RESOURCE` nếu lượng trừ vượt current. Đọc kết quả trước khi phát hiệu ứng/dẫn đến death. Giữ Option A, dirty flush 30 s, tránh restore khi đã đầy. [CharacterResources.consume](../../../src/main/java/com/ashenrealms/rpg/resources/CharacterResources.java) |
| [AshenRPG](../../../src/main/java/com/ashenrealms/rpg/AshenRPG.java) | Nạp `config/stats.yml`, mở CharacterManager/recovery và restore resource trước khi đăng ký listener, command, timer. Shutdown qua `PluginShutdown.stop`. Lifecycle WP-04 phải tôn trọng thứ tự này và không để callback của phiên cũ sửa trạng thái sau quit/stop. |

## 5. Câu hỏi cho Owner và tác động tới WP04-S1

**Quyết định về bước đầu.** Chưa tìm thấy tài liệu gán S1 cho một class cụ thể. Owner có thể giới hạn S1 ở CRIT split tương thích ngược, chọn lõi tính toán thuần Java làm S1, hoặc duyệt chung toàn M2.2a. Bảng ghi rõ vấn đề nào ảnh hưởng từng lựa chọn. Các việc thuộc WP-05/06 có thể chốt ở gói đó nếu S1 giữ được giao diện tương thích.

| Vấn đề, bằng chứng | Tác động và phương án để Owner chọn |
|---|---|
| **Config cũ và HP nền.** V2 yêu cầu fallback CRIT 0 khi thiếu key. Config M2.1 đóng gói có growth chung 0, nhưng file cũ tùy chỉnh với growth chung >0 hiện tăng cả CRIT. §1 Progression đề nghị bỏ block `base-stats` trùng. [Progression §1][prog] · [Baseline audit][base] | Nếu S1 là stat, ký BASE-01/02 và OPT-01 hoặc tách việc bật trị số sang sau. Chọn fallback 0 như V2 hay có chuyển đổi giá trị cho cấu hình tùy chỉnh. Chọn deprecate trước hoặc gỡ block sau khi xác nhận caller legacy. Fixture cần phân biệt Lv1/Lv50, thiếu key, chỉ CRIT có growth và CRIT clamp. |
| **Tier vũ khí Lv5.** DEC-02 cũ có 12/17/24/32/40, P5-01 đã chỉnh xuống 10/13/18/24/30. Bất nhất còn lại ngay trong V2: Combat §1.1 cho Lv1–8 tier 1, Lv9–16 tier 2. Revised §2.2 cho Lv1–4 và Lv5–16. Model/CSV tại Lv5 dùng B=13. [DEC-02][dec] · [Combat][combat] · [Revised][rev] · [CSV][csv] | Nếu S1 có calculator/tier lookup, chọn chính thức ngưỡng **5 hay 9**, xác định B tối đa ở Lv4/5/8/9. Nếu S1 nhận B đã tính sẵn, chuyển tra tier cho lớp cung cấp dữ liệu. Các số trước P5 chỉ dùng truy nguồn. |
| **Stat của Shield Bash.** Final §1.1 còn ghi DEF hoặc STR cho damage HP, DEF cho Poise. Model V2 khai báo `shield_bash` DEF, B=10/M=1,05. [Combat][combat] · [Model V2][model] | Chọn mapping DEF duy nhất hoặc tách scale HP/Poise. S1 calculator tổng quát có thể nhận S đã resolve. Fixture cụ thể chờ lựa chọn. |
| **Overkill và thứ tự khiên.** V2 đã định thứ tự ở §3 trên. Bước HP gọi `consume(remainingDamage)` nhưng API thực từ chối giá trị lớn hơn current. Toàn bộ hit bị hấp thụ vẫn cần kết quả Poise. Arcane Shield vừa có quy tắc chung giảm 50% khi hấp thụ hết, vừa ghi 50% hyper-armor khi khiên giữ/hấp thụ hit. [Revised §§2.3, 4.3][rev] · [Debate 03 §2][deb3] | Trước khi nối HP: chọn clamp sát thương thực trả về với cờ lethal hoặc API trừ bão hòa trong RAM, tránh đòn chí mạng bị từ chối. Chọn hai hiệu ứng Poise nhân dồn (còn 25%) hay chỉ áp một lần (còn 50%), cả trường hợp khiên vỡ giữa đòn. Không cần chặn S1 chỉ làm config. |
| **Clock, CC và giới hạn shield.** V2 đã phân xử tick vs nanoTime. Tên class quản lý pool, hợp đồng tick trễ của DoT/regen, xử lý lớp shield cùng hạn và mốc reset bucket CC 12 s sau miễn 3 s cần thống nhất nếu đưa vào API/test. [Debate 05][deb5] · [Revised §§3–4][rev] | Nếu S1 gồm clock/manager: chọn chỉ so deadline ở event hay chạy bù các nhịp định kỳ bị lỡ, chọn cửa sổ CC cố định hay trượt và cách xử lý hit đúng biên. Chốt trật tự ổn định khi shield cùng hạn hoặc quy định chúng tương đương nếu không ảnh hưởng kết quả. Hai phương án đều phải giữ i-frame đúng 400 ms. |
| **Chính sách PvP và môi trường.** BASE-05 chọn PvE mặc định/duel hoặc PvP mở. Revised §4.2 đề xuất fall 3% MaxHP/block vượt 3, lava 8%/s FIRE, drowning 5%/s TRUE, void lethal. Miễn i-frame và việc trừ XP là hai quyết định khác nhau. Chưa có bảng death penalty theo cause cho duel/arena, môi trường, Wipe. [Revised §§3.2, 4.2, 5.3][rev] · [Owner §4][owner] | Trước listener: chọn cùng quy tắc trừ XP cho mọi death hợp lệ, hay ma trận PvE/duel/environment có ngoại lệ. Xác nhận nguồn lethal riêng với safe zone/pre-race và hành vi suffocation/lava. S1 thuần Java có thể để adapter cung cấp cause. |
| **XP rounding, API và cap.** Revised §5.3 dùng `floor(xp×0.10)` và minh họa `applyDeathXpPenaltyAsync(UUID,0.10)`. Final 08 §4 dùng `round`, `applyDeathXpPenalty(UUID)` và `addXp(UUID,long)`. XP=15 mất 1 hoặc 2. Chính spec 08 ghi Lv30/Lv49 cần 27.366/61.440 XP, trong khi làm tròn công thức cho **27.368/61.493**. [Revised §5.3][rev] · [Progression §4][prog] | Nếu S1 gồm XP, chọn rounding, chọn công thức hoặc bảng làm chuẩn, cap 50 hay 50+, xử lý XP dư qua nhiều cấp/tại cap. Chọn API cố định 10% hoặc rate có kiểm soát, trả future cho kết quả. Ghi rõ ngữ nghĩa khi player quit/rejoin, SQLite lỗi. Giữ nguyên level/floor trong giao dịch phạt. |
| **Ghi cache sau WP-02.** Final 08/11 mô tả mutate trực tiếp entry đang cache. WP02-D3 yêu cầu copy-on-write. `getCached()` trả copy. `calculateTransient` đã có hành vi tương đương với tên khác. [Feasibility §§1–2][tech] · [WP02-D3/D4][reg] | Đây là lệch tài liệu đã có hướng phân xử từ Owner. Với XP, xử lý trên worker bằng bản sao hoặc bản DB độc lập, persist qua update rồi publish nếu còn đúng phiên. Dùng `calculateSnapshotOnly` cho snapshot offline. Owner chỉ cần chọn hợp đồng XP và phạm vi S1, không cần mở lại thread contract. |
| **Trước WP-06, ai phát death?** Blueprint yêu cầu hồi sinh ở Sanctuary tầng hiện tại. WP-04 sở hữu death listener và cô lập Vanilla, còn cầu RPG HP ↔ vanilla hearts ở WP-06. Revised §2.3 đặt HUD và death routing chung bước 10. Còn thiếu trigger/version giao tiếp để tránh phạt hai lần khi RPG HP về 0 và Paper phát death cùng lúc. [Blueprint II.4][blue] · [Feasibility §3][tech] · [Revised §§2.3, 5.3][rev] | Chọn lõi death có thể gọi độc lập và hoãn nối HP thật, hoặc duyệt adapter tối thiểu một nguồn lethal ở WP-04. Chốt khi nhả deathLock, xử lý disconnect/0 HP, respawn theo **current floor** khi thiếu world/config (Nexus hay world spawn), hooks M3/M5 và ngoại lệ duel. Chưa có quy tắc giảm `current_floor` hay xóa `player_floors`. |
| **Nguồn số của kits, phạm vi tương lai.** DEC-04 V1 dùng STA growth 0,008, V2 dùng 0,015. Celestial Blessing đi từ 6% MaxHP + 0,8 WIS (DEC-05) xuống 5% + 0,70 WIS trong revised. Elven Focus ở Debate 05 là 12 MP và sàn CD skill 1,5 s, revised §3 dùng 10 MP và sàn 0,50 s. [Decision log][dec] · [Debate 05][deb5] · [Revised §§3–5][rev] | Chọn V2 làm bộ dữ liệu kit hoặc phê duyệt ngoại lệ từng skill khi mở WP-05. Với WP-04 chỉ cần chốt giao diện nhận modifier/CD, đơn vị và trần chung. OPT-02, MIN-01, full hotbar và HUD không phải điều kiện riêng để viết một S1 chỉ tách CRIT. |

Ví dụ cụ thể cho BASE-01: `ProgressionRuleConfig.fromConfig` hiện vẫn đọc `base-stats.*` ở config chính, trong khi `AshenRPG` cấp `config/stats.yml` cho StatManager. Xóa block cũ ngay có thể làm người dùng cấu hình tùy chỉnh quay về các fallback của đường legacy. Hai lựa chọn S1 là di chuyển caller trước khi gỡ block hoặc deprecate block trong một giai đoạn tương thích. [ProgressionRuleConfig.java](../../../src/main/java/com/ashenrealms/rpg/character/ProgressionRuleConfig.java)

## 6. Danh mục nguồn và phiên bản

| Hồ sơ đã đối chiếu | Phiên bản / ngày ghi trong hồ sơ | Giá trị sử dụng |
|---|---|---|
| [MASTER_BLUEPRINT.md][blue], [DEVELOPMENT_ROADMAP.md][road], [MILESTONE_2_2_HANDOVER_NOTES.md][handover], [PROJECT_BASELINE_AUDIT.md][base] | Blueprint, roadmap và handover M2.1 → M2.2, audit Phase 0. Dùng tên milestone/phase khi tài liệu không ghi số revision. | Quy tắc sản phẩm, source và phạm vi trước hardening |
| [COUNCIL_DECISION_LOG.md][dec], [UNRESOLVED_ISSUES.md][issues], [COUNCIL_PROGRESS.md][progress], [DEBATE_01..06][debates] | Phase 3, sổ tiến độ cập nhật 02/12/2026. Debate 01 scaling/classes, 02 resource, 03 caps/CC, 04 race, 05 clock/dodge, 06 guards/hooks. | Phân biệt DEC đã thống nhất nội bộ, đề xuất thiểu số và câu hỏi Owner |
| [BALANCE_MODEL_REPORT.md][bal], [balance_model.py][model], [06_SKILL_BALANCE_TABLE.csv][csv], [01_combat_revised.md][rev] | Phase 4 V2 và Phase 5 Revised, chỉnh P5-01..06. Không ghi ngày ký riêng trong các bản combat này. | Tham số dùng để mô hình hóa, thứ tự xử lý và khác biệt so với DEC cũ. Đọc model/CSV tĩnh. |
| [Bộ 06_final_specification][finals] | 01 Gameplay Design Overview ghi V2 Tuned Consensus. 02 Combat, 03 Class, 04 Race, 05 Skill Roster, 06 CSV, 07 Synergy, 08 Progression, 09 Balance, 10 QA, 11 Feasibility, 12 Owner Summary cùng thuộc lần tổng hợp Phase 6. Không có số revision/ngày ký độc lập cho từng spec combat/XP/feasibility. | 02 §§1–3, 08 §§1–4, 10 G-01..15 và 11 §§1–3 là nguồn kỹ thuật chính. 12 dẫn đến bản trình Owner. |
| [07_owner_approval/OWNER_DECISION_REPORT.md][owner] | Hoàn thành 02/12/2026, không ghi số revision, trạng thái **DESIGN READY WITH OPEN QUESTIONS** | §§3–6 là căn cứ phân loại cả 12 mã. |
| [WP02 discovery][discovery], [WP02_01][scope], [WP02_06][reg], [WP02_07][designreview], [WP02_08][impl], [WP02_05][qa] | Discovery 02/12. Scope rev 1.1, Owner register rev 1.3 ngày 02/12, implementation theo design baseline 1.2 ngày 02/12. QA plan rev 1.4 ngày 03/12. | Register bổ sung bằng chứng phân công mà discovery ban đầu còn thiếu. QA plan sau S6 cập nhật trạng thái live. |
| [WP01 specification][wp1], [S3][s3], [S4][s4], [S5/S6][s56], [WP01 test plan][wp1plan] | Spec đề ngày 02/12, ghi các architecture revision REV-06..14. Các báo cáo S3–S6 ghi kết quả theo chặng. | Quyết định shutdown/replay hiện hành và số hồi quy được báo cáo. |

Thư mục Council hiện có tài liệu baseline, đề xuất, cross-review, debate, model, revised spec và sign-off, sau đó là các bộ WP-01/WP-02. Tại thời điểm kiểm kê chưa có thư mục WP-04 chuyên biệt hay bản plan có mã `WP04-S1`. Báo cáo này mở thư mục tài liệu WP-04 để lưu kết quả audit. Việc xác nhận các lựa chọn còn trống thuộc Owner.

[owner]: ../07_owner_approval/OWNER_DECISION_REPORT.md
[reg]: ../11_wp02_pre_m22_hardening/WP02_06_OWNER_DECISION_REGISTER.md
[scope]: ../11_wp02_pre_m22_hardening/WP02_01_SCOPE_AND_REQUIREMENTS.md
[impl]: ../11_wp02_pre_m22_hardening/WP02_08_IMPLEMENTATION_REPORT.md
[qa]: ../11_wp02_pre_m22_hardening/WP02_05_TEST_AND_QA_PLAN.md
[designreview]: ../11_wp02_pre_m22_hardening/WP02_07_FINAL_DESIGN_REVIEW.md
[wp1]: ../09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_SPECIFICATION.md
[s3]: ../09_wp01_database_shutdown/WP01_S3_IMPLEMENTATION_REPORT.md
[s4]: ../09_wp01_database_shutdown/WP01_S4_IMPLEMENTATION_REPORT.md
[s56]: ../09_wp01_database_shutdown/WP01_S5_S6_RUNTIME_VERIFICATION_REPORT.md
[wp1plan]: ../09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_TEST_PLAN.md
[overview]: ../06_final_specification/01_GAMEPLAY_DESIGN_OVERVIEW.md
[summary]: ../06_final_specification/12_OWNER_DECISION_REPORT.md
[issues]: ../UNRESOLVED_ISSUES.md
[blue]: ../../../MASTER_BLUEPRINT.md
[road]: ../../../docs/DEVELOPMENT_ROADMAP.md
[handover]: ../../../docs/MILESTONE_2_2_HANDOVER_NOTES.md
[base]: ../00_project_baseline/PROJECT_BASELINE_AUDIT.md
[prog]: ../06_final_specification/08_PROGRESSION_AND_RESOURCE_MODEL.md
[rev]: ../05_revised_design/01_combat_revised.md
[combat]: ../06_final_specification/02_COMBAT_BALANCE_SPECIFICATION.md
[tech]: ../06_final_specification/11_TECHNICAL_FEASIBILITY_REPORT.md
[csv]: ../06_final_specification/06_SKILL_BALANCE_TABLE.csv
[dec]: ../COUNCIL_DECISION_LOG.md
[model]: ../04_balance_analysis/balance_model.py
[deb3]: ../03_debate_records/DEBATE_03_caps_shields_bond_and_cc.md
[deb5]: ../03_debate_records/DEBATE_05_dodge_clock_and_mobility.md
[debates]: ../03_debate_records/
[bal]: ../04_balance_analysis/BALANCE_MODEL_REPORT.md
[progress]: ../COUNCIL_PROGRESS.md
[finals]: ../06_final_specification/
[discovery]: ../10_wp02_discovery/WP02_DISCOVERY_BLOCKER_RESOLUTION.md
