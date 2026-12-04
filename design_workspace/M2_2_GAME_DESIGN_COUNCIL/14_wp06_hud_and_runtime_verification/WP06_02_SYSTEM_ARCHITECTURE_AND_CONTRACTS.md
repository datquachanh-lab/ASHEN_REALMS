# WP06_02 · Kiến trúc và hợp đồng tích hợp

**ASHEN REALMS · M2.2c · Revision 1.0 · 03/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **PENDING_OWNER** — Q01–Q22 chưa ký. **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm trong [sổ quyết định](WP06_06_OWNER_DECISION_REGISTER.md). [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 1. Chiều phụ thuộc và quyền ghi

```text
resources / combat / skills   →   view giá trị bất biến   →   hud (lõi Java)
       ↑ giao diện đọc                            formatter / math / throttle
       └──────── listeners (adapter Paper, chủ sở hữu publisher và lifecycle)
                                    ↓
                      ActionBar / attribute / cooldown / BossBar
```

Tên lớp HUD bên dưới là **đề xuất**, chưa có trong mã. Package `com.ashenrealms.rpg.hud` chỉ nhận giá trị Java. Adapter ở `com.ashenrealms.rpg.listeners`; domain không phụ thuộc adapter. Lõi formatter, math, snapshot và các package skills/combat/database/character/recovery giữ 0 import Bukkit/Paper, 0 Thread.sleep, 0 System.currentTimeMillis(). Dùng clock đơn điệu được truyền vào, không lấy wall clock hoặc suy deadline từ số tick.

## 2. HudPlayerSnapshot và hợp đồng đọc · Q14

Khóa gồm UUID, SessionKey(epoch), lifeGeneration và world UUID. Một coordinator trên main thread gắn mốc lấy mẫu **sau** mailbox.drain → life.tick → bridge.advance của cùng chu kỳ. Hai timer PaperCombat/PaperSkills hiện độc lập. Khi tích hợp cần điểm gọi hậu cập nhật tường minh, không suy thứ tự từ lúc đăng ký timer. Chụp timestamp monotonic một lần. Kiểm lại đời ngay trước publish. Snapshot giữ số, enum, ID và deadline/remaining bất biến; không giữ Player, World, Token, layer hay manager.

| Chủ dữ liệu | Dữ liệu xuất / API thật | Hợp đồng mới |
|---|---|---|
| ResourceManager / CharacterResources | getSnapshot(UUID) đọc active entry, gọi synchronized snapshot(), trả Optional<ResourceSnapshot> với hai map đã copy. ResourceSnapshot.getCurrent/getMax(ResourceType) trả double. | Lấy đúng một lần cho cả hai projection. Snapshot rỗng → bỏ publish. Không ghép getter rời, rounded getter hay đọc DB. Monitor copy ngắn, release trước khi đọc owner khác hoặc gọi Bukkit. |
| CombatLife / ShieldManager / PoiseManager / CcDrTracker | Cờ alive, tagged, grace, immuneFrame, staggered; dodge deadline thuộc life. shieldTotal/totalShield có thể expire và phát notice; pollStaggerEndedRefill có thể tiêu lượt refill. DR immunity khác stagger immunity; slow khác root/stun. | Peek theo SessionKey, thời điểm mẫu: phase, shield còn hiệu lực, trạng thái/TTL riêng của dodge, tag, grace, i-frame, CC và stagger. Tính phần còn lại từ deadline thật; không acquire session, grant, absorb, notify hoặc refill. |
| CastArbiter / CastCooldowns / CooldownManager | windup(key) trả Token, deadline private; remaining(UUID,id) có thể tạo Windows; core.remaining/focusReady gọi advance. Slot 1 còn có basic cadence và tutorial CD. | View bao gồm binding server slot 1–7, CD riêng, GCD/micro, penalty, Focus ready/CD, tiến độ windup theo đúng đời. Chỉ xuất trường Owner duyệt. Đọc không gọi start/commit, tạo Windows, bắt đầu CD Focus hoặc thay đổi core. |
| SkillExecutor / PassiveEngine / ActiveEffectRegistry | stacks(Cast,name) là nội bộ; strongest/value có thể quét, xóa entry. Resolve/Grace là stack; Vow, Veil, Iron Wall, Unbreakable, Counter có vòng đời nguồn. | Ảnh chụp sau advance chỉ đọc số stack/buff còn hiệu lực và TTL. Quyền dọn effect ở executor. Không tái hiện logic passive trong formatter. |
| NonPlayerCombatRegistry / MobEntityHealth / PaperSkillScene | snapshot(target) hiện gọi pool(), có thể advance break và refill poise. scene.target(...) có thể đăng ký mob và đồng bộ lại HP. | Nếu Q16 A, dùng dữ liệu snapshot do gameplay đã lấy cho mob tracked, hoặc bổ sung pure peek theo entityId/world/generation; HUD không gọi pool/scene.target để dò. MobEntityHealth tiếp tục sở hữu đồng bộ HP mob. Despawn/world mismatch → bỏ bar. |

ResourceManager hiện chỉ có registerListener(ResourceChangeListener). S1 bổ sung **unregisterListener(listener) hoặc một API đăng ký mới trả AutoCloseable**, giữ nguyên chữ ký cũ. Detach hai lần an toàn; callback đã lấy trước detach vẫn qua kiểm open và đời. Q14 B cho phép polling các trường tối thiểu, vẫn yêu cầu handle tháo đối xứng cho mọi đường đăng ký. StatManager tiếp tục Option A, dùng calculateSnapshotOnly khi tra offline; không gắn HUD cho truy vấn offline.

**Lock ordering DAG.** Mutation resource → nhả monitor entry/resources → callback chỉ ghi UUID/dirty hoặc post vào CombatMailbox → nhả monitor mailbox → drain trên main thread → copy snapshot và nhả lock → peek domain → formatter → Paper. Không có cạnh ngược từ listener về DB/ResourceManager khi còn giữ lock. Không chờ future trên main thread. Thay đổi đến trong lúc render đánh dấu lần đọc tiếp. Đây là một snapshot resource nhất quán và view combat cùng lượt main-thread, không phải giao dịch xuyên DB/worker.

## 3. Toán và cầu nối sinh tử · Q07–Q13

`VanillaHealthMath(hp, maxHp, shield, lifeAlive, ready) → VanillaHealthView(targetHealth, targetAbsorption, shouldApply)`. Policy sàn và cách biểu diễn shield là đầu vào cấu hình đã ký. targetHealth là điểm **normalized** 0..20; targetAbsorption có thể vắng khi Q09 B. Với snapshot thiếu, tham số không hữu hạn, maxHp ≤0, shield âm, đời chưa ready/đã chết hoặc hp ≤0: trả shouldApply=false, target không sử dụng. Không diễn giải lỗi thành lệnh setHealth(0).

- Với hp > 0, lấy `20 × clamp(hp / maxHp, 0, 1)`, kẹp tiếp vào [sàn,20]. Final 02 quy định sàn 0,5. Q07 B đổi lên 1,0 cần ký ngoại lệ. Làm tròn chỉ ở nhãn hiển thị. 20 điểm là 10 tim đầy.
- Q09 A chiếu shield thành `20 × clamp(shield / maxHp, 0, 0.45)` trên cùng snapshot. MaxHP đổi giữa hai lượt đọc: tính lại tử/mẫu và giới hạn hiển thị, không sửa pool shield để vẽ. Q09 B hiện shield ở HUD, áp chính sách cô lập absorption trong miền RPG. Cả hai không bao giờ debit pool từ tim vàng khi RPG đã absorb hit.
- Q08 A lưu giá trị gốc, áp thang effective 20 và health scale theo quyết định. Q08 B giữ effective max, chuyển normalized sang raw `normalized/20 × effectiveMax`, scale client 20; kiểm effectiveMax hữu hạn dương, khớp biên setter. Chỉ ghi khi đích đổi. Quản lý riêng ownership của scale, attribute/modifier và absorption; không xóa modifier của plugin khác, không khôi phục HP trước combat làm hồi máu.
- Q10 A chặn regain/resurrection Vanilla trong world quản lý. Q10 B tra whitelist reason/nguồn, hủy phần Vanilla rồi chuyển heal được phép về RPG đúng một lần; Totem và Gapple không được ghi đè authoritative HP/shield. Ngoài world/đời đã nhận quản lý giữ policy đã ký Q11. Có guard chống tái nhập và dọn guard cả khi setter lỗi.
- CombatDamageListener giữ ownership/cancelVanilla. DeathClaims.claim / DeathPenaltyListener.lethal sở hữu deathId, XP và setHealth(0). Bridge nhả quyền tại crossed-zero, pending, dead, quit; kiểm lại ready/alive trước **mỗi lệnh ghi** nếu dispatch có thể tái nhập. Không dùng một snapshot HP dương từ trước death. Không tự teleport/refill. Chỉ apply lại sau settle/recover hợp lệ và đổi đời.

## 4. ActionBar, feedback và vòng đời

**Q01–Q06.** ActionBarFormatter tạo HudRenderedKey từ dữ liệu nhìn thấy: current/max, shield, nhãn theo locale, trạng thái ưu tiên, bucket TTL/giây của CD và overlay. HudThrottlePolicy gộp dirty theo đời/tick. Nếu key không đổi và chưa tới hạn refresh thì 0 Component, 0 send. TTL hữu hạn có thể gửi lại key cũ để HUD không mờ. Alert có priority, TTL và owner; khi hết hạn lấy lại snapshot hiện hành. Nếu Q06 B, hook phối hợp writer khác; không cam kết kiểm soát plugin ngoài không tham gia. Giới hạn glyph/chiều dài và ngưỡng packet/latency do Owner chốt Q02/Q21. Ghi counter enqueue, render, Component, send/skip, TTL resend và health writes.

**Q15–Q17.** Nếu Q15 A, PaperHotbar gắn UseCooldownComponent với cooldownGroup riêng `NamespacedKey("ashenrpg", skillId)`; đọc binding đã xác thực của server. Final 05 minh họa prefix `skill_`: ghi rõ quy ước ID thực của key khi duyệt Q15, dùng nhất quán lúc gắn và phát overlay. Commit, Dodge-cancel mini-CD 1,5 s, Stagger-fizzle 2,0 s, relog/respawn đều đọc deadline còn lại. Thời gian client quy ra tick chỉ để hiển thị; charge/cast vẫn do CombatClock. Q15 B cần ghi rõ hoãn so với Final 05. Nếu Q16 A, chỉ hiển thị bar khi recipient/target/life/generation còn đúng; nếu B chỉ kiểm mob sink. Nếu Q17 A, phát hit/crit/shield-break tối thiểu trên main thread cho viewer phù hợp (≤25 hạt nhỏ, ≤40/Ult); nếu B giữ hiệu ứng TRAIL đã có.

| Chuyển trạng thái | Thứ tự và quyền sở hữu |
|---|---|
| Enable | SQLite → recovery/restore → validate catalog → PaperCombat → PaperSkills → đăng ký HUD; rollback handle từng phần nếu setup lỗi, chỉ mở admission cuối cùng. |
| Join/0 HP | PlayerConnectionListener hiện gọi skillLoaded trước aliveJoin. Giữ bridgeReady=false cho tới khi aliveJoin hoàn tất nhánh cần teleport Sanctuary/restore; kiểm enabled, epoch, generation/world, online, race/readiness và HP mới. Teleport lỗi hoặc snapshot vắng: không publish. |
| MaxHP/đổi world | Sau syncMaxResources theo CLAMP_CURRENT đọc một snapshot. Khi đổi world đóng đời cũ, tháo view/khôi phục thứ bridge sở hữu rồi admission theo Q11 cho đời mới. |
| Death/respawn | Ngưng ghi dương ngay khi life không alive. Sau PlayerPostRespawnEvent lấy đời mới; nếu XP settle còn pending, đợi alive và resource hợp lệ trước khi mở. Giữ nguyên cooldown theo hợp đồng S5. |
| Quit/disable | Loại dirty/overlay, gỡ bar và phần hiển thị sở hữu, bỏ tham chiếu. Disable đóng admission, hủy timer, tháo listener/handle, bỏ callback cũ → skills.close → combat.close → PluginShutdown.stop. |

## 5. Topology sandbox · Q18–Q22

Dự kiến `.runtime_sandbox/wp06_<timestamp>/` có working directory, config, plugins, world, DB, log và cổng **loopback riêng khác 25567**. Q18 A sao template vật lý sạch đã tắt, Q18 B dựng Paper 1.21.4/seed mới. Chỉ dùng fixture DB riêng đã được phép; không mở DB gốc để chạy hoặc sao nóng. Loại lock, stale WAL/cache, .paper-remapped; nếu fixture SQLite chưa sạch phải chuẩn bị snapshot nhất quán trước, không vứt WAL chứa dữ liệu cần dùng. So canonical path, reparse points/symlink/junction ở mọi ancestor và file identity/hardlink của file ghi được; phát hiện alias thì dừng trước boot. Kiểm tra cả đường dẫn DB/config đã resolve trong sandbox.

server mẫu dùng world=world và 127.0.0.1:25567. Sandbox phải nhận diện world combat, safe Nexus, Floor 1 và provider thử nghiệm arena/duel bằng probe dương/âm. Ghi hash runtime build, JDK/Paper/config fixture, hai lần boot/stop, join/quit và số liệu trên mỗi viewer. S3/S4 cần JAR **có mã WP-06** trong sandbox. Cần thống nhất cách cung cấp bản thử có provenance trước S3 (ví dụ bản staging độc lập đã được phép); thiếu bản thử thì giữ gate chờ. Không dùng JAR S5 của WP-05 để chứng minh HUD mới hoặc tiêu lượt clean package cuối. S5 phải liên kết bản đóng gói cuối với build đã chạy qua S3/S4 bằng đối chiếu class/resource, ghi nhận và xác minh lại nếu khác biệt chức năng.
