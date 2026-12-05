# WP06_06 · Sổ quyết định và chữ ký Owner

**ASHEN REALMS · M2.2c · Revision 1.4 · 05/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **APPROVED** — Owner ký đủ Q01–Q22 (03/12/2026), `[x] WP06-S3 · quyền sandbox` (04/12/2026), chốt `WP06-S4` (05/12/2026) và `[x] WP06-S5 · quyền đóng gói riêng` (05/12/2026). **`WP06-S1..S5 COMPLETE`** (`640/640 PASS`, `14/14` QA `PASS`, ứng viên `target/AshenRPG.jar` `SHA-256: 943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`). **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm ở mục 1. [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 1. Hợp đồng kế thừa · LOCKED

| Nguồn | Điều kiện nghiệm thu tiếp tục áp dụng |
|---|---|
| MASTER_BLUEPRINT phần II, WP02-D1, Final 02 §3 | RPG HP là nguồn chân lý; M2.2c tiếp nhận HUD/bridge/runtime. Final ghi sàn HP dương 0,5 trên thang 20. Đổi sàn cần chữ ký ngoại lệ Q07. |
| WP-01 | SQLite Schema v2; CharacterRecoveryLog/AppliedRecoveryLedger v2, CRC/identity/sequence; WP01-OPEN-02 Minimal Fail-Closed và deferred close; WP01-OPEN-03 ghi per-row, 0 updateBatch; WP01-Q3 A, 0 setQueryTimeout(). |
| WP-02 | DatabaseManager.executeSync() package-private, 0 production callsite; CharacterData Copy-on-Write; SessionKey và SessionRegistry kiểm epoch; StatManager Option A, offline calculateSnapshotOnly; CombatMailbox nhận callback và drain main thread. |
| WP04_06 Rev 1.5 | CombatClock đơn điệu, Poise/Shield/CC, Dodge, DeathClaims và cơ chế XP/respawn được giữ nguyên. Bridge chỉ sở hữu hiển thị. WP04-S5 đã đóng với 279/279. |
| WP05_06 Rev 1.6 | Q23 A bảo vệ slot 1–7, PDC/utility và sơ tán đồ. Q28 A click dedup, main thread, khóa theo session/life. Q29 A giữ Dodge/Shadow Step, LOS, chênh cao ≤1,50 và hook arena: trong arena cần xác nhận đích, veto chặn. |
| WP05-S5 COMPLETE | 590/590 PASS = 218 pre-WP04 + 61 WP04 + 311 WP05; giữ đủ từng (classname,name). Skills/combat/database/character-recovery và mọi formatter/math/view mới thuần Java: 0 import Bukkit/Paper, 0 Thread.sleep, 0 System.currentTimeMillis(). |
| BASE-08 B | Live deploy và Git DEFERRED. Sandbox riêng cần quyền, S5 packaging cần quyền riêng. WP-03 batch, M3 gear/durability, M4 boss encounter, M5 tầng/Sanctuary và M6 PartyService thật đều DEFERRED. |

**WP05-S5-EX-01 · LOCKED.** Từ WP-06, 0 class trong JAR được trùng đường dẫn với bất kỳ class biên dịch từ src/test trong target/test-classes. Ngoại lệ chỉ áp dụng cho mẫu tên của đúng ba entry production kế thừa, không miễn kiểm class-origin:

- `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TruncateActionForTest.class`
- `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TryLockActionForTest.class`
- `com/ashenrealms/rpg/resources/ResourceRecoveryLog$WriteActionForTest.class`

| Artifact | SHA-256 mốc WP05-S5 COMPLETE |
|---|---|
| server/plugins/AshenRPG.jar | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| target/AshenRPG.jar | `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D` |
| test_runtime_server/plugins/AshenRPG/ashen_realms.db | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Hash là giá trị đã ký từ hồ sơ S5. Cả ba được bảo vệ trong thiết kế và S3/S4. Chỉ lượt S5 được cấp quyền riêng mới thay JAR target bằng ứng viên WP-06. Live JAR và DB nguồn vẫn được bảo vệ.

## 2. Lựa chọn của Owner · APPROVED

Owner duyệt trọn gói thiết kế S1–S4 ngày 03/12/2026. Dấu [x] ghi lựa chọn được ký. Quyền thực thi được ghi riêng ở mục 3.

| Mã | Gate | Quyết định | Option A | Option B | Tác động kỹ thuật / đặc tả | Trạng thái |
|---|---|---|---|---|---|---|
| Q01 | S1 | Layout tài nguyên | [ ] Một dòng HP (+Shield), MP, STA, POISE theo Revised §4.2, luôn có current/max. | [x] Giữ bốn trường nhưng rút gọn nhãn; chỉ hiện shield khi dương. | Chiều dài bản tin, thứ tự field và golden test thay đổi. | APPROVED |
| Q02 | S1 | Ngôn ngữ/ký hiệu | [ ] Tiếng Việt và icon, có fallback chữ cho font thiếu glyph. | [x] Nhãn ASCII HP/MP/STA/POISE thống nhất; thông báo chi tiết theo locale. | Quy định fallback font, độ dài tối đa và dữ liệu locale. | APPROVED |
| Q03 | S1 | Trạng thái ưu tiên | [x] Hiện Stagger/CC trước, tiếp đến tag/grace rồi i-frame nếu còn chỗ. | [ ] Dòng cơ bản cố định, thay phần cuối bằng một thông báo có thời hạn theo ưu tiên. | Xác định priority, quy tắc khi nhiều CC cùng có hiệu lực và TTL. | APPROVED |
| Q04 | S1 | CD/Focus/stack/windup | [x] Hiện thêm skill đang cầm, Focus và stack passive liên quan. | [ ] Chỉ hiện khi kích hoạt/thay đổi; chi tiết đủ slot qua view phụ nếu được duyệt. | Quyết định phạm vi view cooldown/passive và lượng cập nhật khi countdown. | APPROVED |
| Q05 | S1 | Nhịp cập nhật | [x] Poll 4 ticks (200 ms), dirty-check, gộp burst và nhắc lại sau 1,5 s. | [ ] Event-driven gộp mỗi tick, poll chậm cho deadline/refresh. Owner chốt TTL và trần gửi. | 4–5 tick xuất phát từ Revised, cần ký interval, TTL và trần gửi cho policy đã chọn. | APPROVED |
| Q06 | S2 | Quyền ghi ActionBar | [x] Một publisher của AshenRPG có priority/TTL giữa HUD và alert. | [ ] Cho kênh ngoài quyền ưu tiên bằng hook tạm nhường, sau đó khôi phục HUD. | Cần phân xử owner của kênh; B cần hợp đồng nhường kênh cho plugin có phối hợp. | APPROVED |
| Q07 | S1 | HP dương cực nhỏ | [x] Dùng double, clamp 0,5..20 theo Final 02, chỉ làm tròn chữ. | [ ] Đổi sàn lên 1,0 theo ngoại lệ DEC-09; cần test lại tim khi HP nhỏ. | B khác công thức Final 02/DEC-09, cần ghi ngoại lệ và oracle HP cực nhỏ. | APPROVED |
| Q08 | S2 | MAX_HEALTH và scale | [x] Dùng thang effective 20 và scale 20 theo Revised, chụp và hoàn trả cấu hình thuộc quyền bridge. | [ ] Giữ attribute do nền tảng sở hữu; dùng tỉ lệ trên effective max và scale client 20. Cần duyệt khác biệt về giá trị raw setHealth. | B thay raw health và phụ thuộc effective max; kiểm cả số tim client và hoàn trả scale. | APPROVED |
| Q09 | S1 | Shield và absorption | [x] Mirror tỉ lệ ra tim vàng trong world quản lý, kiểm soát Golden Apple, không cho consumption Vanilla trừ shield RPG lần hai. | [ ] Chỉ hiện shield trên ActionBar; vô hiệu absorption Vanilla trong miền RPG. Ghi nhận khác biệt với Revised. | B hoãn tim vàng so với Revised; cả hai phải cô lập absorption/Gapple. | APPROVED |
| Q10 | S2 | EntityRegainHealthEvent và resurrection | [x] Chặn mọi regain Vanilla và Totem trong miền RPG, heal hợp lệ đi qua ResourceManager. | [ ] Phân loại reason/nguồn có whitelist, chuyển heal cho phép sang RPG đúng một lần; vẫn chặn food/potion/totem override. | B cần danh sách reason/nguồn và guard chống heal lặp; Totem đi đường resurrection riêng. | APPROVED |
| Q11 | S2 | Kích hoạt bridge theo world/nhân vật | [x] Chỉ khi ready và trong world RPG; rời world thì hoàn trả phần hiển thị đã sở hữu. | [ ] Bao gồm thêm vùng ngoài chiến đấu được cấu hình, có chính sách vào/ra riêng, vẫn loại đời chưa sẵn sàng. | Ảnh hưởng pre-race, safe world và phục hồi cấu hình khi rời miền. | APPROVED |
| Q12 | S2 | MaxHP đổi và coalesce | [x] Chụp lại sau syncMax của cùng phiên, flush tim ngay cuối transaction gameplay, HUD theo nhịp riêng. | [ ] Gộp mọi max/current-change của một tick, flush cuối tick khi còn sống, giới hạn độ trễ phải được nghiệm thu. | Đổi thời điểm chụp/flush sau CLAMP_CURRENT; không được ghi dương sau lethal. | APPROVED |
| Q13 | S2 | Death/respawn/0 HP join | [x] Gắn tín hiệu explicit sau settle/recover/teleport cho bridge; gate theo generation. | [ ] Pull tại pump sau khi life, readiness và HP hợp lệ; không cấp thêm quyền gọi lethal/XP cho HUD. | B cần xác định điều kiện readiness sau restore/settle thay callback tường minh. | APPROVED |
| Q14 | S1 | Getter thiếu và observer resource | [x] View domain bất biến sau advance, đăng ký dirty observer có handle tháo được. | [ ] Snapshot tối thiểu theo nhịp trên main thread, chỉ thêm getter trường thực sự được chọn; không expose manager có quyền mutate. | Ảnh hưởng số field, observer và allocations; cả hai giữ API register hiện hành và có detach. | APPROVED |
| Q15 | S2 | Visual cooldown theo slot | [x] Hoàn thiện UseCooldownComponent theo skill group, đối chiếu commit/refund/death/relog trên client. | [ ] Hoãn overlay item sang chặng giao diện sau; hiển thị CD dạng chữ, ký rõ ngoại lệ Final 05. | B cần ký hoãn yêu cầu visual item cooldown của Final 05; A kiểm group thực trên hai icon cùng material. | APPROVED |
| Q16 | S2 | BossBar/mob HP/cast | [ ] Target-only thanh HP/poise/cast khi có nguồn dữ liệu thật, gỡ khi mất target/world. | [x] WP-06 chỉ xác minh entity sink và feedback tối thiểu; BossBar/encounter sang M4, điều hướng tầng sang M5. | A cần target identity và cleanup viewer; B chuyển boss UX sang M4. | APPROVED |
| Q17 | S2 | Damage indicator và VFX/SFX | [ ] Feedback tối thiểu theo hit/crit/shield break, chỉ gửi viewer phù hợp, tôn trọng cap hạt. | [x] Giữ TRAIL hiện có; hoãn indicator/audio và polish theo từng kit sang M4/M5. | A bổ sung viewer filter và particle budget; B giữ feedback hiện có và hoãn polish. | APPROVED |
| Q18 | S3 | Sandbox Paper | [x] Bản sao vật lý template đã tắt, fixture DB độc lập và hash trước/sau. | [ ] Sandbox dựng sạch từ Paper cùng version, seed nhân vật/gear/region riêng, giữ nguồn test bất biến. | A cần kiểm bản sao/độ nhất quán; B cần fixture độc lập tái lập được. | APPROVED |
| Q19 | S4 | Phần tự động so với thao tác thật | [ ] Tự động boot/console/stop/restart; hai người thực hiện cả bốn nhóm live. | [x] Tự động thêm kích hoạt fixture/thu telemetry; hai client thật vẫn thực hiện và xác nhận các thao tác, hình ảnh và PvP. | Automation thay khối lượng thao tác chuẩn bị; hai client thật vẫn là điều kiện nghiệm thu. | APPROVED |
| Q20 | S3 | Restart/reload | [x] Chốt bằng stop/restart sạch, callback stale và lock/recovery; hot reload để ngoài gate. | [ ] Thêm ca disable/enable có kiểm soát trên sandbox; owner nêu riêng mức hỗ trợ reload trước khi chạy. | B mở thêm vòng đời enable lại, cần oracle không nhân listener hoặc lock. | APPROVED |
| Q21 | S3 | Mức tải và packet budget | [x] Chốt giới hạn send/player/giây, idle allocations và độ trễ từ snapshot tới client trên hai người. | [ ] Ngoài các ngưỡng trên, yêu cầu thêm tải mô phỏng party 5 để nghiệm thu mật độ VFX, MSPT và peak sends. | Chốt giá trị send/player/s, idle allocations, latency và cách lấy mẫu; B thêm MSPT khi tải. | APPROVED |
| Q22 | S4 | Hồ sơ đóng gate | [ ] XML 590+N, SHA của JAR, ZIP/class-origin, hai log boot/stop và video hai client có mốc đối chiếu. | [x] Cùng các oracle đó, dùng chuỗi ảnh timestamp + telemetry ghép theo UUID đời/cast/death thay video; thiếu ca giữ PARTIAL. | Quyết định định dạng lưu bằng chứng/đối chiếu timeline của hai UUID và build. | APPROVED |

## 3. Chữ ký và quyền thực thi

| Mục ký | Phạm vi ký | Owner / ngày |
|---|---|---|
| [x] WP06-S1 | 8 quyết định Q01–Q05, Q07, Q09, Q14 | Owner · 03/12/2026 |
| [x] WP06-S2 | 9 quyết định Q06, Q08, Q10–Q13, Q15–Q17 | Owner · 03/12/2026 |
| [x] WP06-S3 · thiết kế | 3 quyết định Q18, Q20, Q21 | Owner · 03/12/2026 |
| [x] WP06-S3 · quyền sandbox | Dựng và chạy Paper 1.21.4 cô lập tại `.runtime_sandbox/wp06_20261204_124541`, cổng `127.0.0.1:25568`, staging JAR `.runtime_sandbox/staging_20261204_124439/AshenRPG-wp06-s3-staging.jar` (`SHA-256: 0EEE735949AEF8D267C420B7FB749A60178787AF3187DC6011F6139DF4B286B1`) | Owner · 04/12/2026 |
| [x] WP06-S4 | 2 quyết định Q19, Q22 cho kế hoạch nghiệm thu bốn nhóm với hai client thật | Owner · 03/12/2026 |
| [x] Ký trọn gói thiết kế S1–S4 | 22/22 APPROVED. Mở thực thi WP06-S1. | Owner · 03/12/2026 |
| [x] WP06-S5 · quyền đóng gói riêng | 01/01 lượt `mvn clean package` ngày `05/12/2026` → `target/AshenRPG.jar` (`14,968,870` bytes, `SHA-256: 943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`) | Owner · 05/12/2026 |

**Deploy live / Git = DEFERRED (BASE-08 B).** Owner mở thực thi WP06-S1. Quyền chạy sandbox S3 chờ sau S2; quyền đóng gói S5 chờ sau S4.

- **Trạng thái thực thi `WP06-S1` (04/12/2026):** **`WP06-S1 COMPLETE`** (`590 + 39 = 629 PASS`, `0 failures, 0 errors, 0 skipped`, `0` vi phạm static boundary, `3/3` protected artifacts khớp SHA-256). Xem chi tiết tại [WP06_S1_IMPLEMENTATION_REPORT.md](WP06_S1_IMPLEMENTATION_REPORT.md).
- **Trạng thái thực thi `WP06-S2` (04/12/2026):** **`WP06-S2 COMPLETE`** (`629 + 8 = 637 PASS`, `0 failures, 0 errors, 0 skipped`, `10/14` kịch bản `WP06-QA-01..10` đạt `PASS`, `0` vi phạm static boundary, `3/3` protected artifacts khớp SHA-256). Xem chi tiết tại [WP06_S2_IMPLEMENTATION_REPORT.md](WP06_S2_IMPLEMENTATION_REPORT.md).
- **Trạng thái thực thi `WP06-S3` (04/12/2026):** **`WP06-S3 COMPLETE`** (`637 + 3 = 640 PASS`, `2` vòng headless Paper 1.21.4 sạch `exit code 0`, telemetry `SIMULATED` đạt ngưỡng `Q21 A`, `WP06-QA-11 PASS`, `WP06-QA-12 PARTIAL` chờ S4 đo kết nối thật, `3/3` protected artifacts khớp SHA-256). Xem chi tiết tại [WP06_S3_RUNTIME_REPORT.md](WP06_S3_RUNTIME_REPORT.md).
- **Trạng thái thực thi `WP06-S4` (05/12/2026):** **`WP06-S4 COMPLETE`** (Owner xác nhận live test `PASS` & miễn trừ ảnh chụp ngày `05/12/2026`; vá triệt để NPE `PaperHotbar.syncCooldowns`, log cuối `s4_server_20261205_231900.log` đạt **`0` Exception/Error**, **`640/640 PASS`**, **`14/14` QA `PASS`**, `3/3` protected artifacts khớp SHA-256). Xem chi tiết tại [WP06_S4_LIVE_VERIFICATION_REPORT.md](WP06_S4_LIVE_VERIFICATION_REPORT.md).
- **Trạng thái thực thi `WP06-S5` (05/12/2026):** **`WP06-S5 COMPLETE`** (`1/1` lượt `mvn clean package`, `exit code 0`, **`640/640 PASS`**, `0` class từ `target/test-classes`, `546/546` ZIP CRC OK, `target/AshenRPG.jar` `14,968,870` bytes `SHA-256: 943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`, `server/plugins/AshenRPG.jar` & DB test bất biến, `BASE-08 B` deploy live & Git tiếp tục DEFERRED). Xem chi tiết tại [WP06_S5_PACKAGING_REPORT.md](WP06_S5_PACKAGING_REPORT.md).

### Chi tiết định lượng đi kèm chữ ký · 03/12/2026

- Q01 B / Q02 B / Q03 A / Q04 A: bốn pool current/max, nhãn ASCII/English, shield dương hiển thị cạnh HP. Thứ tự STAGGER, STUN, ROOT, SLOW, COMBAT, GRACE, IFRAME. Hiển thị cast/CD, Focus, stack và buff liên quan.
- Q05 A: poll 4 tick (200 ms), gộp burst, TTL nhắc 1,5 s. Q06 A: một publisher quản lý priority/TTL. Q07 A: sàn 0,5, trần 20. Q08 A: effective max và scale 20. Q09 A: mirror absorption tối đa 9 trên cùng mẫu số.
- Q10–Q14 A: chặn regain/resurrection Vanilla trong miền RPG; heal qua ResourceManager. Chỉ mở khi world và đời ready. Sau syncMax theo CLAMP_CURRENT, flush tim cuối transaction còn sống. Tín hiệu sau settle/recover/teleport, verify epoch và generation. Snapshot không side-effect và tháo listener đối xứng.
- Q15 A: group `NamespacedKey("ashenrpg", "skill_" + skillId)`; đồng bộ commit, cancel 1,5 s, fizzle 2,0 s, death/relog. Q16 B và Q17 B: chỉ mob sink/feedback tối thiểu, giữ TRAIL; BossBar/encounter sang M4, điều hướng tầng sang M5, audio/indicator/polish hoãn M4/M5.
- Q18 A: bản sao vật lý của template đã dừng, DB độc lập, không alias/symlink/junction/hardlink, cổng loopback khác 25567, hash trước/sau. Q19 B: tự động boot/console/fixture/telemetry, hai client thật xác nhận bốn nhóm. Q20 A: stop/restart sạch, lock/recovery và callback stale; hot reload ngoài cổng.
- Q21 A: hai client, burst ≤5 send/player/s, idle ≤1 send/player/s, 0 Component thừa khi key không đổi, p95 latency ≤50 ms. Q22 B: XML 590+N, SHA JAR, ZIP/class-origin theo WP05-S5-EX-01, hai log boot/stop và chuỗi ảnh timestamp + telemetry ghép UUID đời/cast/death. Thiếu ca giữ PARTIAL.
