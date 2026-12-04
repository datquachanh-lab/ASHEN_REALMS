# WP06_05 · Kế hoạch kiểm thử và nghiệm thu

**ASHEN REALMS · M2.2c · Revision 1.0 · 03/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **PENDING_OWNER** — Q01–Q22 chưa ký. **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm trong [sổ quyết định](WP06_06_OWNER_DECISION_REGISTER.md). [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 1. Ma trận 14 kịch bản

Tất cả ở trạng thái **NOT EXECUTED** đối với WP-06. Mỗi dòng có một FR chính. Dùng clock điều khiển được, spy đếm mutation/notify/packet, marker main thread và hai life cùng UUID khi kiểm callback. Không dùng sleep để tạo timing trong lõi. Oracle có Qxx chỉ được cố định sau chữ ký tương ứng.

| Kịch bản | FR chính | Chặng | Thiết lập và thao tác | Oracle để đạt | Trạng thái |
|---|---|---|---|---|---|
| WP06-QA-01 | WP06-FR-01 | S1 → S2 | Trước/trùng/sau expiry đọc view hai lần ở cùng now; shield, Focus, buff, mob chưa track, poise đến hạn refill. | Snapshot bằng nhau, một resource read/lượt, 0 expire/notify/refill/đăng ký mob/tạo Windows. Sau advance của gameplay mới thấy state mới. | NOT EXECUTED |
| WP06-QA-02 | WP06-FR-01 | S1 → S2 | Callback resource/stat từ worker, double-detach, đổi generation cùng epoch, reconnect đổi epoch, disable khi mailbox còn việc. | 0 đọc Bukkit trên worker, 0 publish đời cũ, số listener về mốc đầu. Snapshot thiếu không sinh death. | NOT EXECUTED |
| WP06-QA-03 | WP06-FR-02 | S1 → S2 | Snapshot đủ/thiếu effect, glyph/ASCII, shield=0/dương, Stagger+tag+Focus đồng thời. | Golden text/key theo Q01–Q04; priority, fallback, giới hạn dòng và ổn định thứ tự; giữ bốn resource. | NOT EXECUTED |
| WP06-QA-04 | WP06-FR-02 | S1 → S2 | Burst loss/heal/max cùng tick, rồi idle đến ngay trước/đúng TTL; thay giá trị raw không đổi chuỗi. | Một quyết định gửi sau coalesce; 0 Component/send khi key không đổi trước TTL, nhắc lại khi đến hạn Q05; alert hết hạn trả đúng HUD mới. | NOT EXECUTED |
| WP06-QA-05 | WP06-FR-03 | S1 → S2 | HP cực nhỏ, 1/2 max, đầy, vượt max, 0/âm, max=0, NaN/∞, snapshot thiếu. | 1/2 → 10, đầy → 20, nhánh sống ≥sàn Q07; hp≤0 hoặc invalid trả skip, 0 lần gọi setter ở ca skip. | NOT EXECUTED |
| WP06-QA-06 | WP06-FR-03 | S1 → S2 | Shield 0, 45/100, vượt cap, max giảm/tăng sau CLAMP_CURRENT; cả hai policy hiển thị. | Q09 A: 45/100 → 9, cap cùng mẫu số; Q09 B: không mirror; không đổi pool, không ghép hp cũ/max mới. | NOT EXECUTED |
| WP06-QA-07 | WP06-FR-04 | S2 | Cho publisher nhận alert khi HUD đang giữ TTL, đổi managed → unmanaged, lặp update khi raw health không đổi. | Theo Q06/Q08/Q11–12: 1 writer, chỉ main thread, bỏ stale write; phục hồi cấu hình sở hữu, không xóa foreign modifier, 0 setHealth lặp vô ích. | NOT EXECUTED |
| WP06-QA-08 | WP06-FR-04 | S2 | Regain, Totem, Gapple, shield break, hai lethal cùng tick; disconnect ở death screen, aliveJoin HP=0 và post-respawn. | Một loss/heal RPG theo Q10, duy nhất death route ghi 0 và tối đa một penalty; không ghi dương trong pending. Bridge chỉ mở sau restore/settle đúng đời. | NOT EXECUTED |
| WP06-QA-09 | WP06-FR-05 | S2 | Hai icon chung material, commit/cancel 1,5 s/fizzle 2,0 s, respawn/relog; mob tracked/unknown và hai viewer. | Q15 A: group đúng slot và deadline, B: không phát overlay. Q16/Q17: chỉ viewer/target hợp lệ, không spawn state để vẽ, ≤25/40 hạt nếu bật. | NOT EXECUTED |
| WP06-QA-10 | WP06-FR-05 | S2 | Enable lỗi từng phần, quit/world/death/disable khi còn timer, callback và bar; đóng hai lần. | Dọn handle/dirty/bar/attribute sở hữu; HUD đóng trước skills, combat, PluginShutdown; sau close 0 mutation; restart không nhân listener. | NOT EXECUTED |
| WP06-QA-11 | WP06-FR-06 | S3 | Kiểm alias bằng fixture riêng, path DB, hai probe world và provider; sandbox hợp lệ boot/console/stop/restart. | Từ chối alias trước boot; hai lần enable/stop sạch, recovery/OS lock sạch, 3 hash S5 khớp, probe dương thật. Log và fixture có ID build. | NOT EXECUTED |
| WP06-QA-12 | WP06-FR-06 | S3 | Đối chiếu 10 nhóm unit bên dưới; đo idle, burst, TTL, latency và tải Q21 trên bản staging đã định danh. | XML và mapping đủ; đếm send/player/s, Component allocations, health/attribute writes, trễ từ dirty tới send và MSPT nếu Q21 B. So budget đã ký; còn thiếu tải thật ghi phạm vi cần xác nhận ở S4. | NOT EXECUTED |
| WP06-QA-13 | WP06-FR-07 | S4 | Hai client thật chạy nhóm 1 và 2, gồm cùng-material, full bag, LOS/va chạm và mob hai fixture. | Cả hai nhóm đạt từng oracle dưới đây, log/ảnh khớp session, build, world, target/generation; không kết luận từ một client. | NOT EXECUTED |
| WP06-QA-14 | WP06-FR-07 | S4 | Cùng hai client chạy nhóm 3 và 4 qua death/rejoin, safe zone, duel/PvP và fallback solo. | Đúng HP/shield/XP/recipient; từng nhánh allow/deny có chứng cứ, không friendly fire trái policy, không HUD từ đời cũ. | NOT EXECUTED |

**Cách đo ở S3.** Ghi cửa sổ đo, số viewer hoạt động, số key thay đổi, số lần tạo Component, lời gọi send/setter, TTL resend, p95 latency và nguồn số đo allocations. Với headless không có player nhận, send/player/s thực tế không xác định. Dùng fixture viewer có bộ đếm để đo yêu cầu gửi và allocation của pipeline; đánh nhãn SIMULATED. Nếu Q21 yêu cầu packet thực đến client, S3 chỉ đóng phần headless và bàn giao phần đó cho S4 đo lại trên kết nối thật. Không lấy 0 packet lúc server trống làm bằng chứng đạt budget.

## 2. Đối chiếu 10 nhóm Final 10 §3 với baseline

Đã tra source test và XML Surefire sẵn có (590 cặp phân biệt). Các method dưới đây là bằng chứng baseline đã có; tên method tham số hóa đại diện nhiều testcase XML. Khi chạy S5 phải so **đầy đủ tên node**. Cột cuối phân biệt logic đã phủ và phần mới cần chứng minh.

| Nhóm | Test hiện có (ClassName.methodName) | Độ phủ và phần dành cho WP-06 |
|---|---|---|
| CRIT clamp | `Wp04DamageCalculatorTest.strictCritThresholdAndChanceMultiplierClamps` | Biên ngưỡng và cap đã phủ. Không thêm test công thức; nếu Q17 A kiểm phản hồi crit đúng hit. |
| Clock lag | `Wp04CombatClockTest.deadlinesSurviveWrapAndDelayedObservation`, `Wp04CombatClockTest.iframeExpiresAt400MillisecondsAtEitherTickRate` | Đã phủ cơ chế deadline; bổ sung TTL, bucket thời gian, gộp dirty khi tick muộn, không phát bù hàng loạt. |
| Buff-DR 65/75% | `ClassKitsTest.defensiveLayersRespectBothSignedCaps` | Đã phủ hai cap. Không tính lại DR trong HUD; fixture view chỉ kiểm ghi nhãn effect theo Q04. |
| Shield 45% | `Wp04ShieldTest.refreshExtendsExpiryAndOnlyGrantIncrementUsesCapacity`, `Wp04ShieldTest.allOperationsDropExpiredLayersAtExactDeadline` | Đã phủ pool/cap/expiry. Thêm peek không expire, 45/100 → 9, MaxHP đổi và double-consume ở adapter. |
| Guardian Bond cycle | `SoloKitsTest.bondIsOneHopRejectsCyclesAndBreaksAtEitherBoundary`, `Wp04CombatBridgeTest.bondSplitsBeforeRecipientArmorAndCannotReenter` | Đã phủ 1-hop/cycle. Kế thừa; hai client kiểm self/stranger, không thêm PartyService. |
| Elven Focus | `SkillCoreTest.focusConsumesOnceOnlyOnSuccessfulClassCommit`, `SkillCoreTest.expiryPrecedesCommitAtBoundaryAndStartsOnlyOneDeadline` | Đã phủ consume/expiry. Thêm oracle xem ready/CD nhiều lần không advance, overlay theo deadline thật nếu được duyệt. |
| Resource/Poise ở 0 | `Wp04CombatBridgeTest.saturatedLossHasOneLethalEdgeAndPreservesSkillCosts`, `Wp04PoiseTest.breakDurationVulnerabilityInterruptRefillAndImmunityEdges` | Đã phủ loss/zero crossing và refill. Thêm HP epsilon/invalid, không đọc lẻ, 0 refill do nhìn mob/player. |
| G1/offline cache | `Wp04CombatLifecycleTest.realStatObserverQueuesWorkerAndValidatesEnabledEpochAndOnlineOnMain`, `AshenCommandTest.adminInfoForOfflinePlayerDoesNotPopulateStatCache` | Đã phủ worker/epoch và lookup offline. Thêm worker resource + detach, kiểm generation/world trước mọi write HUD. |
| deathLock | `Wp04CombatLifecycleTest.duplicateLethalPaperDeathAndAliveRejoinChargeExactlyOnce` | Đã phủ 1 penalty. Thêm trace nhường quyền khi pending, 0 HP join trước/sau restore, hai client chứng minh death screen/respawn. |
| PDC hotbar | `SkillHotbarAdapterTest.evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss`, `SkillHotbarAdapterTest.typedPdcRejectsCopiedOwnerWrongSlotMissingWeaponFlagAndOldIssuance` | Đã phủ sơ tán/PDC giả. Thêm hai cooldown group khi Q15 A; full bag và đường chuyển đồ kiểm lại trên client. |

## 3. Bằng chứng bốn nhóm trên hai client Minecraft thật

Trước mỗi nhóm: hai UUID khác nhau, cùng Paper/build sandbox đã qua S3, ghi world, epoch/generation, mốc giờ, fixture, policy/provider. Lưu log server và ảnh/video từ **cả hai** theo Q22; liên kết thao tác với cast/hit/death ID nếu có. Kết quả dương và test đối chứng âm phải xuất hiện trong cùng bộ bằng chứng.

| Nhóm / QA | Thao tác và đối chứng | Bằng chứng tối thiểu cho PASS |
|---|---|---|
| 1 · Hotbar/PDC · QA-13 | Đầy 36 ô khi chọn class, lặp sync; Q/Ctrl+Q, F/offhand, number-key/chest/hopper, drag, craft, bundle, frame/stand, death drops; utility 8–9 và icon cùng material. | Trước/sau theo owner/type/metadata/count kể cả drop; 0 mất/nhân stack hoặc icon lọt khỏi guard, Dodge đúng một intent; CD riêng nếu bật. |
| 2 · Movement/geometry/mob · QA-13 | F và double-Shift, pitch ±90°, ngã 25 block, thang/nước. Blink vào tường/song sắt, ledge, 1,50/1,51 block, arena allow/veto; ray bị chặn/thoáng. So mob có/thiếu ashenrpg:max_poise, despawn/rebind. | Hai góc nhìn, STA/CD trước/sau, vị trí và fallDistance. Đích sai 0 charge/CD. HP entity và MobEntityHealth khớp, 1 impact/1 debit; poise tùy PDC hoặc fallback đã triển khai. |
| 3 · Isolation và death · QA-14 | Sharpness/Protection, Strength, food/beacon/potion, Totem/Gapple, fire tick trước hit, shield vỡ, MaxHP đổi; quit khi chết rồi aliveJoin. | So HP RPG/raw, ActionBar/tim vàng, XP/level/deathId trước/sau; 0 hồi Vanilla trùng, 1 claim/penalty, không dương trước restore; ghi evidence cả khi shield chỉ ở HUD. |
| 4 · Policy và lifecycle · QA-14 | Nexus safe và Floor 1 managed; hai client kiểm PvE mặc định, duel/PvP allow/deny, NPC, AoE và sáu solo fallback (Healing Light, Sacred Shield, Purifying Wave, Guardian Bond, Divine Sanctuary, Celestial Blessing). World change/rejoin cùng UUID. | Ghi provider và nhánh chấp nhận/từ chối. Self đúng hiệu ứng, stranger không nhận nhầm; không HUD/loss của đời cũ. Sanctuary không stack. Party thật vẫn DEFERRED. |

Thiếu client/provider hoặc có nhánh chưa quan sát: PARTIAL nếu đã chạy một phần, NOT EXECUTED nếu chưa chạy. Lỗi quan sát được: FAIL. Boot sạch, log headless hay 590 unit PASS không tự đóng bất kỳ nhóm live nào.

## 4. Cổng WP06-S5

Chụp inventory trước clean, gồm đủ 590 baseline và N test mới đã xác định theo từng chặng. Sau một lượt đóng gói được Owner cấp quyền, tổng thuộc tính testsuite và node testcase phải khớp; so multiset (classname,name), 0 thiếu/thêm/trùng/đổi tên, 0 failures/errors/skipped. Kiểm CRC, descriptor đã filtering, config và class WP-06 theo các nhánh được duyệt; giao tên entry trong JAR với toàn bộ target/test-classes phải rỗng. Chỉ ba seam production ghi đầy đủ trong WP06_06 được ngoại lệ tên theo WP05-S5-EX-01. Giữ log, XML, SHA, size, manifest đọc lại và liên kết tới bằng chứng hai client đúng build. Đối chiếu hash mốc live JAR và DB test. Trạng thái hiện tại của cổng: **NOT EXECUTED**.
