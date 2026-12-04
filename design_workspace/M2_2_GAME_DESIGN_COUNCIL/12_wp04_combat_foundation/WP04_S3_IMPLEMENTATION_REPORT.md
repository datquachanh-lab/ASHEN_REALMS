# WP04-S3 · Progression nhân vật và XP

**03/12/2026 · Hoàn tất S3 · 262/262 PASS**

`addXpAsync` và `applyDeathXpPenaltyAsync` đã chạy trên SQLite tạm qua `CharacterManager`. QA-11 đạt PASS. QA-12 đạt phần SQLite, epoch và callback trên DB worker. Phần listener và scheduler Bukkit thuộc S4. [Ma trận QA và toàn bộ định danh test](WP04_05_TEST_AND_QA_PLAN.md) · [Sổ quyết định Rev 1.3](WP04_06_OWNER_DECISION_REGISTER.md)

## 1. Quy tắc XP và kết quả API

| Trường hợp | Hành vi |
|---|---|
| Gain hợp lệ | Đọc row mới nhất trên worker. Từ cấp 1 đến 49, mỗi lần lên cấp tiêu `round(100 × L^1.65)` XP. Ngưỡng ở cấp 1, 2, 30, 49 lần lượt là 100, 314, 27.368, 61.493. |
| Gain ở biên | Gain âm trả `INVALID_AMOUNT`. Gain 0 giữ snapshot. Kiểm tràn trước phép cộng. Khi đạt cấp 50, XP dư bằng 0. Với row legacy đã trên cấp 50, gain dương giữ cấp cũ và dọn XP dư sau khi qua kiểm tràn. |
| Death penalty | Trừ `xp / 10L` bằng chia nguyên. XP 15 còn 14. Khi số trừ bằng 0, deathId vẫn được ghi nhận trong RAM và SQLite giữ nguyên row. Khóa nhận diện là cặp UUID/deathId. |
| Kết quả | `XpResult` chứa trạng thái, level/XP trước và sau, số cấp tăng, delta, epoch, deathId, committed và publishedToCache. Delta của gain tính XP được nhận sau khi loại phần bỏ ở cap, trước khi chi XP lên cấp. Death có delta âm. |
| Lỗi | Row thiếu trả `NOT_FOUND`. SQLite từ chối bằng constraint/trigger trả `PERSISTENCE_FAILED`, cho phép thử lại deathId. Lỗi ghi có kết quả chưa xác định trả `RECONCILIATION_REQUIRED` và giữ claim để tránh phạt lần hai. Giá trị before/after ở trạng thái này chỉ phản ánh snapshot đã đọc. |

Mỗi lần ghi tạo bản sao độc lập và dùng `CharacterRepository.update(conn, copy)` cho một row. Các trường ngoài level, XP và updated_at được giữ nguyên. Khóa khử trùng lặp tồn tại trong bộ nhớ của tiến trình game. Khởi động JVM mới nằm ngoài cam kết khử trùng lặp của S3.

## 2. Thứ tự commit, đổi phiên và tính lại stat

1. Listener và manager dùng chung `SessionRegistry`. Nguồn cấp token tăng đơn điệu, kiểm tràn và chỉ end đúng UUID/epoch. Kiểm admission, đưa việc vào hàng đợi, đổi phiên và compare-and-publish dùng cùng monitor. Monitor được nhả trước khi chờ I/O.
2. Worker đọc row, tính thay đổi và ghi SQLite. Sau commit, worker kiểm epoch và thay cache trong cùng miền đồng bộ. Nếu epoch cũ đã kết thúc, kết quả là `STALE_SESSION_COMMITTED` với `publishedToCache=false`.
3. Unload thực thi trên cùng hàng đợi. Khi vẫn offline và còn entry cần flush, unload đọc row mới nhất. Nếu đã reconnect, unload cũ bỏ qua phiên mới. Worker xếp tác vụ đọc lại row cho epoch thay thế và kiểm lại token trước khi publish.
4. Sau khi publish một lần lên cấp, worker gọi `StatManager.recalculate(copy, epoch)` sau khi nhả khóa JDBC và monitor phiên. Nếu epoch hết hiệu lực trong lúc recalculate, việc dọn stat chỉ nhắm epoch cũ. Tra cứu offline vẫn dùng `calculateSnapshotOnly`. Test dispatcher giả giữ token đến lúc thi hành và chặn thao tác UI sau quit/reconnect.

## 3. Bằng chứng kiểm thử

| Suite theo định danh Surefire | Chạy | PASS | Failure | Error | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline + WP04-S1 + WP04-S2 | 246 | 246 | 0 | 0 | 0 |
| S3 · `Wp04XpProgressionTest` | 8 | 8 | 0 | 0 | 0 |
| S3 · `Wp04XpConcurrencyTest` | 8 | 8 | 0 | 0 | 0 |
| **Tổng** | **262** | **262** | **0** | **0** | **0** |

Lệnh `mvn -q test` thoát mã **0**. Đã đối chiếu từng cặp `(classname, name)` với toàn bộ 246 định danh chụp trước S3. Với bốn ca gain/penalty × trước ghi/sau commit trước publish, latch giữ worker để một kết nối JDBC độc lập đọc row thật. Trigger đếm được đúng một lần thay đổi XP/level trong mỗi ca. Các ca riêng kiểm chứng hai gain liên tiếp, unload khi offline, tác vụ refresh khi phiên thay thế còn snapshot cũ, và callback stat trên `ashen-db-worker`. Fixture dùng SQLite trong `@TempDir`.

## 4. Kiểm tra tĩnh và toàn vẹn

- Cả ba lớp domain/epoch mới và ba file test mới có 0 import Bukkit/Paper, 0 `Thread.sleep`.
- Toàn bộ production có đúng một khai báo package-private `DatabaseManager.executeSync`, 0 callsite, 0 lời gọi `setQueryTimeout` và 0 `updateBatch`. Thân `setTutorialCompleted` khớp mốc S2.
- Trong 126 file ở manifest S2, 121 file ngoài danh sách được phép chỉnh sửa khớp SHA-256, gồm 79 file production/resource đã khóa, toàn bộ 34 file test cũ, `pom.xml` và 7 tài liệu WP-04. [Manifest S2](../../../.backups/post_wp04_s2_20261203_014027/sha256.csv)

| Artifact được bảo vệ | SHA-256 trước và sau |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## 5. Danh mục thay đổi và bàn giao

| File | Thay đổi | SHA-256 sau S3 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Sửa | `63E1F84AB3969FE2846BADF85A51AE68B9FE53CE9F6172414042B422A726729C` |
| `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Sửa | `DC1CA416778DE05A75011408C9150A36CB87FB61732DADC6497099C1FF0BF3C3` |
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Sửa | `0B1E639B6E6E9A645F8F35EA15A35E06E9AF52E6F2123A153C98C4EE8BD31A2D` |
| `src/main/java/com/ashenrealms/rpg/character/SessionRegistry.java` | Thêm | `FCC8A1FC799AC65F2B5B4FD8182A253D5732401A6E126AB11B74DE195023C14B` |
| `src/main/java/com/ashenrealms/rpg/character/XpProgression.java` | Thêm | `F24F3CE5B8BF474B3A5E7517567433FACBAFBBA2C8228E89C33A589994EC95D9` |
| `src/main/java/com/ashenrealms/rpg/character/XpResult.java` | Thêm | `D2065B5B2A643C32CD2E00183F055FC2644D1BB6745429FD946B7651D22CD7AE` |
| `src/test/java/com/ashenrealms/rpg/character/Wp04XpFixture.java` | Thêm | `480E5FEFCBE3D5B248A960E59DDEC55D0EC8A70D860FE5241F9116452ABE6AB8` |
| `src/test/java/com/ashenrealms/rpg/character/Wp04XpConcurrencyTest.java` | Thêm | `266ADF04B318754796CD4FB2CAAEE973EBFC4D9CB09307A5EA79FCE8A8DC7B64` |
| `src/test/java/com/ashenrealms/rpg/character/Wp04XpProgressionTest.java` | Thêm | `7F95D0B8B3CC3A8DAD7F8A80D9F74BA59C159BCE682E3DDDB23422D96E123ED3` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_05_TEST_AND_QA_PLAN.md` | Sửa | `57377FE18F617F128D63EC62C777660561F35C5837F81118EB1E375EB6892FA9` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md` | Sửa | `936FC746ECCB8EE26630A586EA3A3D433F5903081D61881168C5E0B7E23138F6` |

Báo cáo này là tài liệu mới. Hash của chính báo cáo nằm trong manifest backup. Bản sao chứa `src/main/`, `src/test/`, `pom.xml` và toàn bộ thư mục thiết kế WP-04. Manifest dùng đường dẫn tương đối từ gốc dự án. [Manifest sau S3](../../../.backups/post_wp04_s3_20261203_053326/sha256.csv)

WP04-S4 sẵn sàng để Owner mở. QA-07/08/13/14 giữ `NOT EXECUTED`. WP04-S5 chờ quyền đóng gói riêng. Lượt S3 chỉ chạy test Maven, chưa chạy Paper hay deploy.
