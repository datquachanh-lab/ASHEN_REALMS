> **[Tiến độ hiện tại · 16/12/2026 · SCALE-04B DX và DZ](SCALE_04B_PROGRESS.md)** · RELEASE HOLD. Phần dưới lưu kết quả lịch sử.

# ASHEN REALMS · M3-R4-SCALE-04B · Kiểm chứng kỹ năng Vanguard

**RELEASE HOLD** · Paper 1.21.4 build 232 · Java 21 · SQLite V4 · 15/12/2026

Nhánh `codex/scale-04b-review` kế thừa `04ac647`. Đây là mã nguồn và kết quả QA sandbox phục vụ review. Chưa triển khai production. [Ma trận 38 ca](review/scale-04b/MATRIX.md) · [Kết quả máy đọc](review/scale-04b/results.json) · [SHA-256 của đầu vào](review/scale-04b/inputs.json).

## CB · Shield Bash và phép gọi Vex

**CC-01 và CC-03 vẫn PARTIAL.** 31/38 ca đạt, 7 ca còn thiếu bằng chứng. Đã kiểm riêng hai phần của đường xử lý. Chưa đo trực tiếp người chơi nhận Resolve sau khi đánh Evoker.

- Offline đạt 17/17 ca tập trung và 1.070/1.070 ca hồi quy, giữ đủ 1.061 ca cũ. Kiểm đòn Bash đã ghi nhận qua CombatSkillBridge, xác nhận trễ chỉ thêm một tầng Resolve (+0,04 giảm Poise), không phát lại sát thương. Bỏ xác nhận trùng hoặc khi mất phiên. Kiểm riêng điều kiện hủy, hết hạn, đời quái và nguồn thứ hai.
- Paper 1.21.4 build 232, Java 21, SQLite V4. Một phiên localhost, không client. Công cụ QA gọi trực tiếp watchBash trên quái thật và đếm callback, không cấp Resolve cho người chơi. Hai tín hiệu cùng tick đại diện cho hai đòn. Không suy ra hai người đã đánh thật.

| Evoker | Bắt đầu | Phát phép | Còn choáng | Hủy | Vex | Callback |
|---|---:|---:|---|---|---:|---:|
| Đối chứng | 24 | 41 | Không | Không | 3 | 0 |
| Choáng 300 ms | 58 | 76 | Không | Không | 3 | 0 |
| Choáng 300 ms và hai tín hiệu | 93 | 110 | Không | Có | 0 | 1, nguồn đầu |

Chỉ xét SUMMON_VEX khi một mục tiêu AI tương ứng đang vận phép trên đúng quái, thế giới và generation. Kiểm lại cuối mỗi tick, giới hạn 20 tick. Khi phát phép, kiểm hủy lần cuối trong tick trước khi trao Resolve. Không áp dụng kết quả cho phép khác, TPS thấp kéo dài hoặc plugin bên thứ ba. Thử nghiệm tiếp theo cần một Shield Bash từ người chơi thật trong cửa sổ niệm và đo Resolve trước/sau.

JAR `DCFD4292260F67AFB48393169CDAD2A8F01D678520DCDC75D9624755C8C32C87`. Đã đối chiếu 443 class với hồi quy. Paper thoát mã 0. Tám bảng, bốn tệp playerdata và sáu stack RPG giữ nguyên. Lỗi lấy khóa Yggdrasil trong môi trường cô lập, không kiểm xác thực online. RELEASE HOLD.

## CA · Evoker trước và sau khi phát phép

**CC-01 và CC-03 vẫn PARTIAL.** Paper 1.21.4 build 232, JAR BZ không đổi. Một phiên localhost, ba Evoker AI thật lần lượt nhắm Iron Golem, không có client. [74 mẫu cuối tick](review/scale-04b/warmup.csv). Sự kiện phát phép được đo riêng tại MONITOR, ghép theo quái và tick. Không có chỉnh sửa gameplay trong CA.

| Mẫu | Bắt đầu | Phát phép | Bị hủy | Số Vex |
|---|---:|---:|---|---:|
| Đối chứng | 22 | 39 | Không | 3 |
| Choáng 1,2 giây | 56 | 74 | Có | 0 |
| Choáng 0,3 giây | 91 | 109 | Không | 3 |

Hai mẫu dùng MobCombatSink với yêu cầu ngắt, sát thương và Poise bằng 0, sau đó áp HARD_CC trực tiếp. Cả hai đều trả interrupted=false. Với mẫu ngắn, quái hết choáng từ tick 98, vẫn đang vận phép qua tick 108. BZ chỉ chặn phát phép khi còn choáng. Chưa có bằng chứng một Shield Bash thật hủy lần niệm trước khi hết choáng.

Trong ba mẫu, getSpell() còn SUMMON_VEX đến ít nhất sáu tick sau sự kiện. Tại sự kiện, EVOKER_SUMMON_SPELL vẫn nằm trong danh sách đang chạy nhưng shouldStayActive() đã false. PaperVanillaGoal.shouldStayActive gọi canContinueToUse của mục tiêu AI. Với phép này, hàm kiểm tra đích còn sống và attackWarmupDelay dương. Chỉ hỏi hàm này cho đúng EVOKER_SUMMON_SPELL. Cột shouldStayActive ghi false cả khi không có mục tiêu AI tương ứng, xem thêm runningSummonGoals.

Điều kiện đề xuất cho Resolve cần ghép một đòn Bash hợp lệ với một lần niệm còn chờ của đúng quái, chỉ công nhận một nguồn khi có bằng chứng phép bị ngắt. Không cấp tầng dựa vào hoạt ảnh, không ghi đè cờ casting bằng suy đoán. Chưa kiểm các phép khác. Bốn tệp playerdata, sáu stack RPG và tám bảng SQLite giữ nguyên. Paper thoát mã 0. RELEASE HOLD.

## BX–BZ · Chặn phép Evoker khi đang choáng

**PASS trong mẫu phát phép. CC-01 và CC-03 vẫn PARTIAL.** Trên Paper 1.21.4 build 232, Evoker đang chịu choáng của Core vẫn triệu hồi ba Vex. PaperSkills trước đây chỉ khóa di chuyển của quái. Bản sửa lắng nghe EntitySpellCastEvent trong thế giới quản lý và hủy phát phép khi đúng quái còn sống, cùng thế giới và đang choáng. Không dùng hoạt ảnh để suy ra ngắt niệm hoặc cấp Resolve.

[Đối chiếu bốn lượt niệm](review/scale-04b/spell.csv). Mỗi JAR chạy một lần, cùng SpellQA, mỗi phiên có một đối chứng và một lượt áp choáng. AI Evoker thật nhắm Iron Golem. Đối chứng bắt đầu ở tick 23 và triệu hồi ba Vex ở tick 40 cả trước và sau sửa. Ca thử bắt đầu tick 53. QA gọi MobCombatSink.apply với sát thương và Poise bằng 0, yêu cầu ngắt, rồi control HARD_CC 1,2 giây. Tick 71 vẫn còn choáng. BX không hủy, ba Vex. BZ hủy và không có Vex trong cửa sổ tới tick 73.

Cả hai lần interrupted=false. Không có client, không thi triển Shield Bash từ người chơi, chưa kiểm ngắt sớm khi choáng hết trước lúc phát phép hoặc cộng tầng Resolve. Không suy rộng sang toàn bộ AI.

54/54 tập trung, 1.061/1.061 hồi quy, giữ đủ 1.056 ca cũ. Chỉ PaperSkills.class đổi trong 439 lớp Core. Hai phiên thoát 0, sáu stack RPG, bốn tệp playerdata và tám bảng đối chiếu giữ nguyên. SQLite V4. RELEASE HOLD.

JAR BZ `1D8EB7C27AB8170C157DE13F4FA1D27883823CBE1DFD99454B1B1110399378CA`. Remap `0C45266D93547F4E060CBD99A0578AFBB4BDADF0982CC3AF4513744DE5519392`.

## BW · Vòng đời quái trên Paper

**PASS trong mẫu server, RELEASE HOLD.** Đóng gói offline từ b049f6d, không chạy lại test. Cả 439 lớp Core khớp hồi quy 1.056 ca. So với BP, chỉ NonPlayerCombatRegistry, PaperSkillScene và PaperSkillScene$1 đổi bytecode, kể cả khi đối chiếu hai JAR remap.

- SHA-256 JAR `5398E7AE936C4CF48CD5552A0F3C7B814E8A662162418F718A8DCA1AA2EF8743`.
- SHA-256 remap `209736C71EAE8C8375C5F483F8D6F3359D92F7C53A8A0F0853412BAA1376AEDC`.

Paper 1.21.4 build 232 chạy một lần trên localhost, không client. MobQA tạo một Iron Golem đối chứng và 64 đợt bốn Iron Golem tắt AI. Công cụ gọi đường tra cứu mục tiêu thật, xóa thực thể bằng API Paper, đếm EntityRemoveEvent và kiểm registry ở cuối tick. Không gọi hàm xóa của Core thay listener.

[194 mẫu liên tiếp](review/scale-04b/mob_registry.csv) từ tick 21 đến 214. Sau mỗi đợt, quái đối chứng giữ nguyên định danh và snapshot. Các mục tiêu đã xóa không còn tra được. Tick 214 có 257 sự kiện xóa, generation cao nhất 257, số khóa tại mobs, observedHp, pools và lastGeneration đều bằng 0.

Paper thoát mã 0. Bốn tệp playerdata khớp hash, sáu stack RPG giữ nguyên. SQLite V4 qua integrity_check, tám bảng đối chiếu không đổi. Log có lỗi lấy khóa Yggdrasil trong môi trường cô lập. Chưa đo RAM, tải multiplayer, chiến đấu AI hoặc thao tác người chơi. Ma trận 31/38 PASS trong mẫu và 7 PARTIAL giữ nguyên.

## Lịch sử BV · Vòng đời UUID của quái trong chiến đấu

**OFFLINE PASS · Paper NOT_RUN · RELEASE HOLD.** Kiểm tập trung 46/46 và hồi quy 1.056/1.056, gồm toàn bộ 1.051 ca trước. Không đóng gói lại. Các kết quả Paper trước thuộc những JAR cũ.

Mỗi khi quái biến mất, NonPlayerCombatRegistry.despawn xóa trạng thái chiến đấu nhưng để lại UUID ở lastGeneration. Qua 50.000 lượt tạo rồi xóa quái, mỗi lúc chỉ có một quái, số khóa còn lại giảm từ 50.000 xuống 0 trong chế độ dành cho Paper. Đây là số khóa đo trên registry offline, không phải số byte heap hay bằng chứng tải 100 người.

PaperSkillScene dùng chung dãy số tăng cho tất cả quái trong vòng đời scene. Chế độ forGlobalSpawnSequence chỉ nhớ số cao nhất để từ chối đăng ký lùi hoặc trùng. Quái còn sống được đối chiếu với chính phiên bản của nó. Sự kiện cũ không thể trừ HP, ngắt kỹ năng hoặc xóa quái mới cùng UUID. Khi vượt giới hạn long, phép tăng dừng bằng lỗi thay vì quay vòng. Constructor mặc định vẫn giữ lịch sử theo UUID cho nguồn cấp số độc lập.

CC-01 và CC-03 vẫn PARTIAL. Có kiểm thử gắn cờ casting trong fixture nhưng chưa tìm thấy đường đặt cờ vận sức cho quái từ Paper. Không dùng dữ liệu mô phỏng để kết luận đã ngắt AI thật.

[Kiểm thử vòng đời quái](src/test/java/com/ashenrealms/rpg/combat/MobGenerationRetentionTest.java)

## BU · DMG-05 và đòn quét Vanilla

**PARTIAL.** Với Paper 1.21.4 build 232 và đích Iron Golem, một đòn chính bị hủy đến lúc `LivingEntity.actuallyHurt` kiểm tra sự kiện sẽ không tạo đòn quét tự nhiên từ cùng lần gọi `Player.attack`. Kết luận này chỉ áp dụng cho luồng đã kiểm.

- `actuallyHurt` đọc cờ hủy tại 11 và trả false tại 17–18. Hai nhánh `LivingEntity.hurtServer` tại 210 và 282 đều chuyển kết quả false ra ngoài. Iron Golem trả lại kết quả đó tại 38–40. `Entity.hurtOrSimulate` gọi hurtServer trên ServerLevel tại 24.
- `Player.attack` nhận kết quả tại 575–580. Nhánh false tại 582 chuyển tới 1580, bỏ qua 910–918, nơi Paper gắn ENTITY_SWEEP_ATTACK rồi xử lý đích phụ. Ba đích do Basic Vanguard chọn vẫn có thể nhận sát thương Core.
- Mẫu O lịch sử có bốn ENTITY_ATTACK bị hủy tại MONITOR, không có ENTITY_SWEEP_ATTACK. Mẫu dùng JAR G. Đây là quan sát cũ, không phải kết quả chạy lại trên BP.
- Giữ riêng ba phép đo gồm đòn chính do người chơi thực hiện, giữ chuột thật và phát sự kiện quét có kiểm soát để kiểm hủy trùng. Không ép Core bỏ chặn sát thương Vanilla để tạo sweep.

Chạy `python -B review/scale-04b/verify_sweep.py <đường-dẫn-JAR-runtime-Paper>` với javap JDK 21 để đối chiếu hash và các offset. Script chỉ kiểm các mốc bytecode, không thực thi Paper hoặc thay thế kiểm thử gameplay.

## BT · ADM-03 và CC-04 khi thay phiên

**OFFLINE PASS trong năm biến thể mới. Cả hai hàng vẫn PARTIAL trên Paper.** Kiểm tập trung 22/22, hồi quy 1.051/1.051. Giữ đủ 1.046 ca cũ theo lớp, tên và số lần xuất hiện trong Surefire, không bỏ qua ca nào. Chỉ thêm test. Bytecode 439 lớp Core giữ nguyên.

- ADM-03. Thoát ở 549 ms của Heavy Strike. Thay hẳn đối tượng tài nguyên trước hoặc sau khi hủy phiên và tiêu 37 STA để lộ lỗi hoàn nhầm. Phiên mới dùng Shield Bash. Qua hạn cũ, gọi commit, stagger, dodge và dọn phiên cũ. Không phát sinh hit, buff hoặc khiên trước khi đòn mới hoàn tất. Chỉ có một hit sau đó và thêm đúng 18 STA chi phí. Thứ tự thay trước là tình huống đối kháng tổng hợp.
- CC-04. Nguồn gây choáng rời rồi trở lại sau 1 ns, 600 ms hoặc 1 ns trước hạn 1,2 s. Mục tiêu giữ đúng thời gian còn lại, phiên mới của nguồn không bị choáng và hiệu ứng hết đúng hạn.
- Dùng đồng hồ điều khiển được, ResourceManager trong RAM và vòng đời Core. Không có đăng nhập mạng hay ghi SQLite trong năm ca này. PaperSkills.tick gọi bridge.advance để duyệt các token đang hoạt động. Khi thoát, clearSession hủy token. Chưa quan sát được callback cũ chạy sau đăng nhập trên Paper. Giữ nguyên tiêu chí của ma trận.

[Kiểm thử thay phiên](src/test/java/com/ashenrealms/rpg/skills/ReplacedResourceLifeTest.java)

## BS · ADM-02 đạt trong mẫu Paper

JAR BP `E8B4A0D21771466504F14C412B1EC67054F621C2233CA17229C2419A930083E2`, Paper 232, một client Java 1.21.4 localhost. Công cụ QA phát 28 PlayerInteractEvent qua PluginManager trên người chơi Vanguard đang kết nối sau READY, bảy ô mỗi nhóm. Đối chứng đúng tay trong vùng chiến đấu đã có ở BR. Trước khi chạy, sửa riêng tên accessor đọc hồi chiêu trong công cụ QA sau lỗi biên dịch.

| Tình huống | Phản hồi trên 7 ô |
|---|---|
| Tay phụ trống, nút đúng | DEFAULT, không tiêu tài nguyên, không vào hồi chiêu hoặc windup |
| Tay chính, đảo trái/phải | DENY với icon, không kích hoạt |
| Tay chính ngoài vùng quản lý tại The End | DENY với icon, không kích hoạt |
| Tay chính trong vùng quản lý có thẻ ashen.safe trên người dùng | DENY với icon, kỹ năng vẫn vào hồi chiêu. Golem giữ 500/500 HP cả bảy lần, không ghi nhận impact |

DENY ở đây chặn sử dụng vật phẩm Vanilla. Việc Core nhận kỹ năng được kiểm riêng qua chi phí, hồi chiêu và hiệu ứng. Trong vùng an toàn, STA 120 → 6, MP 90 → 68, quan sát Iron Wall, Counter, Human Resolve và khiên 136,961 của Unbreakable. Sáu stack RPG và vị trí giữ nguyên sau khi thoát. SQLite V4 qua integrity_check, generation, trang bị và ledger không đổi. Paper và client thử thoát mã 0.

Giới hạn gồm sự kiện do QA phát, không có bằng chứng click chuột hay phản hồi Vanilla qua mạng, chưa thử tay phụ cầm đồ, chưa thử world_nexus. Không suy rộng sang các lớp khác. RELEASE HOLD.

## BR · ADM-06 đạt trong mẫu Paper cùng phiên

Giữ JAR BP. Công cụ QA sửa tên ô thứ tư từ Purifying Wave sang Iron Wall và kiểm danh sách với bảy icon Vanguard đã lưu. Sửa tên accessor cooldown trong công cụ trước khi chạy. Một client 1.21.4, một lần vào Paper localhost, cùng nhân vật và phiên tới cuối. Đo bằng API Paper và PaperSkills.input trên người chơi đang kết nối. Không đo thao tác chuột hay hình ảnh client.

- 588 mẫu cuối tick liên tục từ 181 đến 768. Mỗi mẫu kiểm 36 ô, bốn giáp, tay phụ, con trỏ, 27 ô Ender, số vật phẩm và vật rơi. Sau khi sẵn sàng túi đầy 221 tick. Con trỏ giữ đúng vật phẩm 25 tick. Đóng túi trả đúng vị trí, quan sát 10 tick. Giải phóng một ô thì chỉ một icon xuất hiện trong 25 tick. Chuyển thêm sáu vật phẩm vào kho thì đủ bảy icon, giữ nguyên qua toàn bộ lượt dùng kỹ năng.
- Từng kỹ năng có cooldown dương sau kích hoạt. Bốn đòn trúng cùng golem có bốn mã cast khác nhau. Số HP giảm làm tròn ba chữ số. Golem tắt AI, không đo phản đòn hay hành vi AI trong ca này.

| Kỹ năng | Chi phí | Quan sát sau khi dùng |
|---|---|---|
| Basic Vanguard | 0 | Đích mất 30,002 HP |
| Shield Bash | 18 STA | Mất 25,675 HP, choáng |
| Heavy Strike | 26 STA | Mất 43,409 HP, giảm DEF 15% |
| Iron Wall | 22 MP | Có wall và wall-kb |
| Counter Stance | 18 STA | Có counter |
| Human Resolve | 12 STA | Có human |
| Unbreakable | 40 STA | Mất 60,610 HP, khiên 136,961 và miễn CC, Poise |

SQLite sau thoát khớp STA 120 → 6, MP 90 → 68. Sáu stack RPG nguyên trạng gồm hai kiếm và bốn giáp, không đổi instance, revision, trang bị hoặc ledger. Đủ 34 cuốc gỗ thử theo mức hao riêng, 27 trong túi và 7 trong kho. Không có vật rơi trong các mẫu và dữ liệu world sau dừng. Client thử mới và Paper thoát 0. RELEASE HOLD.

## Lịch sử BP–BQ · ADM-06 · Trả đồ khi đóng túi và phục hồi một ô

**PARTIAL.** BP đóng gói từ 6f52811. 439 lớp Core khớp bản hồi quy 1.046 ca. JAR SHA-256 `E8B4A0D21771466504F14C412B1EC67054F621C2233CA17229C2419A930083E2`. Paper 1.21.4 build 232, một client localhost, Vanguard A đời 1. Công cụ QA dùng API Paper tạo 34 cuốc gỗ có độ hao mòn khác nhau trên bản sao. Hai kiếm và bốn món giáp hiện hữu được đối chiếu theo ItemStack gốc.

- 293 mẫu cuối tick liên tục, gồm 12 mẫu chờ, 221 mẫu sau khi sẵn sàng với túi đầy, 25 mẫu giữ vật từ ô chỉ số 35 trên con trỏ, 10 mẫu sau khi đóng túi và 25 mẫu chỉ giải phóng một ô. Đã đo 36 ô, giáp, tay phụ, con trỏ, kho Ender và vật rơi. Trong khi cầm đồ không xuất hiện icon. Đóng túi bằng API trả đúng món về ô cũ. Khi chuyển món đó vào kho, đúng một icon xuất hiện, vật thật ở ô 0 chuyển vào ô 35.
- Khi giải phóng thêm sáu ô, công cụ kiểm định dừng với lỗi icon, trước khi kích hoạt kỹ năng. Danh sách kỳ vọng đã dùng purifying_wave ở ô thứ tư thay vì iron_wall của Vanguard. Log cũ không ghi tên icon thực tại điểm dừng nên chưa kết luận nguyên nhân duy nhất. Chưa nghiệm thu phục hồi bảy ô hoặc hiệu ứng trên bản này.
- Sau thoát có đúng 34 cuốc theo từng mức hao, 7 trong kho Ender, 27 trong túi. Sáu stack RPG khớp bản vào, không vật rơi, SQLite V4 không đổi giao dịch hoặc quyền sở hữu. Server và client mới thoát 0. Hai cửa sổ cũ giữ nguyên. Không dùng kết quả API thay bằng chứng click thật. RELEASE HOLD.

## Lịch sử BO · ADM-06 · Chừa chỗ trả đồ trên con trỏ

Khi túi đầy, việc nhấc vật phẩm lên con trỏ tạo một ô trống tạm thời. Trước sửa, thanh kỹ năng có thể dùng ô này hoặc đặt icon vào chính ô vừa nhấc. Nếu người chơi đóng túi mà vật phẩm không còn chỗ ghép hoặc trả lại, Paper có đường thả đồ xuống đất.

- Paper 1.21.4 build 232, kiểm tra bytecode. AbstractContainerMenu.removed gọi dropOrPlaceInInventory tại 28. Với người chơi còn kết nối, nhánh 80 gọi Inventory.placeItemBackInInventory. Trong overload hai tham số, sau khi tìm chỗ ghép và ô trống không thành công, offset 34 gọi Player.drop.
- PaperHotbar đọc con trỏ sau khi dọn icon do Core sinh. SkillHotbar.sync trả false khi còn cầm đồ để PaperSkills.refresh chưa ghi nhận hoàn thành. Không thay đổi thao tác Vanilla khi đóng túi hoặc ngắt kết nối.
- Trước sửa 3/3 ca mới thất bại. Sau sửa 42/42 tập trung, 1.046/1.046 hồi quy ngoại tuyến, không bỏ qua ca nào. Kiểm cả 36 vị trí trong 220 lượt gọi mỗi vị trí, một ô thực sự trống rồi đủ chỗ trong cùng mô hình túi. Giữ nguyên 36 vật phẩm theo định danh đối tượng qua túi và kho thử.
- ADM-06 PARTIAL. Mô hình túi dùng vật phẩm không ghép chồng. Chưa chạy JAR mới trên Paper. Cần đo con trỏ thật, 36 ô, giáp, tay phụ, vật rơi và cả bảy kỹ năng trong cùng phiên. Không suy từ kiểm thử mô hình sang kết quả Paper. RELEASE HOLD.

[Ba ca con trỏ](src/test/java/com/ashenrealms/rpg/listeners/CursorCapacityTest.java)

## Lịch sử BK–BM · Đồng bộ hạn STUN và Purifying Wave

- [8 ca mới](src/test/java/com/ashenrealms/rpg/skills/StunBoundaryTest.java). Trước sửa 3/4 ca đầu thất bại. Sau sửa 18/18 tập trung, 1.043/1.043 hồi quy trên mã chia sẻ, 0 lỗi và 0 bỏ qua. Tiếp tục loại fixture DB riêng.
- CombatSkillBridge ghi dấu theo hạn được chấp nhận trước callback. Khi giải trừ FIFO, CombatLife và CcDrTracker tính lại khóa, giữ nguyên lịch sử giảm thời lượng, root và khống chế độc lập. Kiểm thêm việc tràn đồng hồ nanosecond.
- Paper BM hai client. Tick 359 sau A thoát còn 953,5977 ms, tick 362 còn 835,264 ms. Tick 370 B đã dùng 22 MP và được miễn khống chế. Dấu, bộ đếm và số liệu HUD cùng về 0 trước hạn, khóa né được gỡ. Khớp ở cả 8 mẫu. Deadline tính từ thời gian còn lại. Hai client và Paper thoát mã 0, sáu stack RPG giữ nguyên.
- JAR BL thử cục bộ, 439 lớp trùng hồi quy. SHA-256 `061E72F4F792C70F81CF9240DF4EEE6C2AAD920564108BAF745B83A7F4428BA4`.
- CC-04 vẫn PARTIAL. Chưa đo đăng nhập lại trong hạn, nguồn chết, Heavy Strike, thao tác di chuyển thực hoặc HUD trực tiếp. Không suy từ tám mẫu thành bằng chứng mọi thời điểm.

## Tiến độ và phạm vi

- 04A đã được Owner nghiệm thu sandbox có ngoại lệ. Nhánh nâng cấp thất bại có commit chỉ đạt offline. Kiểm thử Paper tự nhiên đã nâng cấp thành công.
- 04B đã có bằng chứng khôi phục nâng cấp, HP, quyền sở hữu, xử lý chết và phục hồi trang bị trong các mẫu riêng. Không suy ra an toàn mọi điểm crash hoặc giao đúng một lần. Không có xác nhận tải 100 người hay xác thực online.
- Trong ma trận kỹ năng có **31 PASS trong mẫu và 7 PARTIAL** tổng hợp qua nhiều phiên. Không phải 38 ca đều chạy trên JAR mới. Giữ nguyên các ngoại lệ của 04A và các giới hạn của từng hàng.
- Vanilla-first, Resource Pack tùy chọn. Không tích hợp Split01 hay BetterModel Player Disguise.

## Lịch sử BH–BI

Xem [ActiveEffectRegistry](src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java) và [StunOwnerTest](src/test/java/com/ashenrealms/rpg/skills/StunOwnerTest.java). Mốc 4545fd7.

Khi Vanguard A thoát sau Shield Bash, B vẫn online. Trước sửa, dấu STUN mất ngay nhưng bộ đếm của B còn 962 ms. Bản sửa giữ dấu STUN đã trúng theo phiên đích người chơi và giữ nguyên hạn. Khóa nguồn phân biệt các dấu đồng thời. Không giữ DOT, callback hay buff khác. Mục tiêu rời phiên vẫn dọn dấu. Không đổi công thức, schema hoặc dữ liệu lịch sử.

| Bằng chứng | Kết quả |
|---|---|
| Offline trước và sau sửa | 2/6 → 6/6. Hồi quy riêng 1.036/1.036 |
| Mã tại 4545fd7 | 1.035/1.035, 0 lỗi, 0 bỏ qua. Loại FixtureYTest cùng DB và inventory riêng. 439 lớp Core khớp |
| Paper BI hai client loopback | Sau A thoát, tick 384 và 394 cả stunned và immobilized còn true. Tick 419 cả hai false. Sáu stack RPG nguyên vẹn. Hai client và server thoát 0 |
| JAR BH thử cục bộ | SHA-256 `75429FBF065DB82DE4B257E966562380774FD9E90CB877DC90882C37A63A6C28` |

CC-04 còn **PARTIAL**. Chưa chứng minh reconnect trong hạn, thao tác di chuyển thực, nguồn chết hoặc đồng bộ tuyệt đối ở biên chênh khoảng 2 ms. Cần kiểm việc giải trừ với bộ đếm đích, nhiều nguồn và hành vi Heavy Strike. Thử nghiệm Paper gọi API kỹ năng trên máy chủ, không dùng bằng chứng này để chứng nhận input mạng. Không chia sẻ DB, playerdata, tài khoản, log thô hoặc JAR.

## Cách kiểm tra

Trên checkout sạch với JDK 21, Maven và cache dependency có sẵn, chạy `mvn -o -B test`. Dùng thư mục sạch cho từng lượt vì fixture kiểm tra không được tạo trùng. Đối chiếu `review/scale-04b/results.json`. Các hash theo byte Git, checkout Windows có thể đổi xuống dòng. Tài liệu cũ trong nhánh là lịch sử tại thời điểm lập.

Khi giao ChatGPT rà soát, chọn đúng nhánh này và đọc báo cáo cùng ma trận trước. Ưu tiên kiểm đường gọi clearSession, thời hạn và cách xóa hiệu ứng khi đổi phiên. Đánh giá độc lập các hàng PARTIAL, không gộp kết quả offline với Paper.
