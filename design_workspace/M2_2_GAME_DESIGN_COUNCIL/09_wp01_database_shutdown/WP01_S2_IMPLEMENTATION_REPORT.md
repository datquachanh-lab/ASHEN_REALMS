# WP01-S2 — Kết quả triển khai và hồi quy

Ngày 02-12-2026. **18/97 subcase WP-01 đã chạy và đạt. Đã đóng cổng hồi quy với 139/139 test PASS theo phán quyết Owner.** S3 chưa triển khai và đang chờ Owner duyệt. 63 subcase S3 và 16 subcase S4 vẫn là `PROPOSED – NOT EXECUTED`.

## Quyết định và hành vi đã kiểm chứng

Owner duyệt **WP01-Q3 Resolution = Option A**. T20 giờ là characterization test. Trên Xerial 3.49.1.0, CTE trả đúng 450000015000000 sau 4733.896 ms dù đặt query timeout một giây. Kết luận NO-GO của [phép đo S1 ban đầu](WP01_S1_JDBC_TIMEOUT_REPORT.md) vẫn áp dụng.

`DatabaseManager` mở SQLite với `SQLiteConfig.setBusyTimeout(5000)`. Khi worker đã dừng, coordinator giữ `connectionLock`, đặt timeout qua driver thành 2000 ms, thực hiện flush rồi trả về 5000 trong `finally`. T24 đo **2253.679 ms** từ lúc vào phép ghi tranh khóa đến khi bắt `SQLException` mã 5 (`SQLITE_BUSY`). Ngưỡng cho phép là 2500 ms. Trước khi đóng, cả `getBusyTimeout()` và `PRAGMA busy_timeout` đều trả **5000**. Giới hạn này áp dụng cho một lần chờ khóa ghi. Ngân sách ba giây cho cả pha vẫn là mục tiêu.

Một future điều phối được công bố ngay khi bắt đầu shutdown. Các caller đồng thời và lặp lại dùng chung kết quả. Khi worker sống quá thời hạn, coordinator bỏ qua callback, ghi `[DATA_RECOVERY_UNSAFE]` ở mức SEVERE và giữ cả hai khóa. Worker đóng sau khi công việc kết thúc. Nếu đóng thất bại, ownership được giữ tới khi JVM thoát. Lỗi unlink sau khi đã nhả OS lock và đóng channel cho phép instance tiếp theo mở lại DB. T06 và T27 chạy phần tiêm lỗi trong JVM con để Windows nhả handle sau khi kiểm chứng.

## Kết quả Maven

Lượt chốt sau Owner Arbitration chạy `mvn -q test`, exit code **0**. XML Surefire ghi nhận đủ **139/139 test PASS** và đủ năm phương thức được phân xử.

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline (110 M2.1 + 11 WP-02) | 121 | 121 | 0 | 0 | 0 |
| WP01-S1 | 4 | 4 | 0 | 0 | 0 |
| WP01-S2 | 14 | 14 | 0 | 0 | 0 |
| **Tổng** | **139** | **139** | **0** | **0** | **0** |

### Owner Arbitration cho năm test M2.1

Lượt trước phân xử có 134 PASS, 4 failures và 1 error. Owner phê duyệt cập nhật test harness theo `WP01-OPEN-02` và `F-01` Transition 3. Bốn test với worker còn sống kiểm tra ngay khi worker đang bị giữ bằng latch. Callback được gọi 0 lần, `workerTerminatedCleanly == false`, trạng thái `SHUTDOWN_INCOMPLETE`, kết nối còn mở và ownership còn được giữ. Sau khi thả latch, cả bốn xác nhận deferred close hoàn tất, trạng thái là `TERMINATED` và ownership đã nhả.

| Test | Quyết định và điều kiện được kiểm chứng | Kết quả |
|---|---|---|
| `ResourcePersistenceStabilityTest.d1WorkerTimeoutReportsFailureAndExportsRecoverySnapshot` | Giữ tên method để truy vết. Khi worker vượt hạn drain, file recovery không được tạo, callback flush được bỏ qua và dữ liệu vẫn dirty. | PASS |
| `ResourcePersistenceStabilityTest.d1InterruptedShutdownReportsFailureAndPreservesInterruptFlag` | Ngắt caller ở `DRAINING`. Caller trả về trong thời hạn, giữ cờ interrupt, kết quả ghi nhận interrupt, file recovery không xuất hiện. | PASS |
| `ResourcePersistenceStabilityTest.d1WorkerHoldingConnectionLockDoesNotBlockMainThreadIndefinitely` | Worker giữ kết nối xuyên suốt phép đo. Shutdown trả về trước 2 giây và không ghi file recovery. | PASS |
| `ResourcePostPatchSafetyTest.d1CharacterManagerShutdownHonorsShutdownLockTimeout` | Phần A tiếp tục xác nhận flush sạch nhận 123 ms. Ở phần B, worker còn sống nên callback nhận 0 lượt gọi, không có file character recovery và cache vẫn giữ nhân vật. | PASS |
| `ResourcePostPatchSafetyTest.d1FailedConnectionCloseRetainsOwnershipGuard` | Tiêm lỗi đóng connection trong JVM con. Shutdown báo lỗi, giữ ownership, lần gọi lại trả cùng đối tượng kết quả và manager thứ hai bị từ chối. Khi JVM con thoát, Windows nhả handle để JUnit dọn thư mục tạm. | PASS |

## Ánh xạ subcase đã chạy

| Subcase | ClassName.methodName | Kết quả |
|---|---|---|
| T01-1 | `Wp01S2DatabaseManagerShutdownTest.t01CleanShutdownAndReopen` | PASS |
| T02-1 | `Wp01S2DatabaseManagerShutdownTest.t02DrainTenRejectEleventh` | PASS |
| T03-1 | `Wp01S2DatabaseManagerShutdownTest.t03LiveWorkerOwnsDeferredClose` | PASS |
| T04-1 | `Wp01S2DatabaseManagerShutdownTest.t04InterruptedShutdownRetainsOwnership` | PASS |
| T06-1 | `Wp01S2DatabaseManagerShutdownTest.t06CoordinatorCloseFailsClosed` | PASS |
| T07-1 | `Wp01S2DatabaseManagerShutdownTest.t07FlushFailureStillCloses` | PASS |
| T08-1 | `Wp01S2DatabaseManagerShutdownTest.t08ConcurrentSubmissionDuringShutdown` | PASS |
| T20-1 | `Wp01S1JdbcQueryTimeoutInvestigationTest.t20CpuBoundSelectCompletesDespiteQueryTimeout` | PASS |
| T21-1 | `Wp01S1JdbcQueryTimeoutInvestigationTest.t21TransactionRollback` | PASS |
| T22-1 | `Wp01S1JdbcQueryTimeoutInvestigationTest.t22SameConnectionAfterRollback` | PASS |
| T23-1 | `Wp01S2DatabaseManagerShutdownTest.t23WorkerBusyReleasesConnectionLock` | PASS |
| T24-1 | `Wp01S2DatabaseManagerShutdownTest.t24ScopedBusyTimeoutDuringFinalPersistence` | PASS |
| T25-1 | `Wp01S1JdbcQueryTimeoutInvestigationTest.t25WriterLockTimeoutPrecedence` | PASS |
| T26-1 | `Wp01S2DatabaseManagerShutdownTest.t26BurstAtSubmissionBoundary` | PASS |
| T27-1 | `Wp01S2DatabaseManagerShutdownTest.t27DeferredCloseFailsClosed` | PASS |
| T32-1 | `Wp01S2DatabaseManagerShutdownTest.t32SingleFlightAcrossConcurrentAndRepeatedCalls` | PASS |
| T33-1 | `Wp01S2DatabaseManagerShutdownTest.t33InterruptWaitsForCooperativeWorker` | PASS |
| T35-1 | `Wp01S2DatabaseManagerShutdownTest.t35UnlinkFailureAllowsReopen` | PASS |

## Bản sao trước khi triển khai S2

Thư mục backup ngoài Maven nằm tại `C:\Users\Admin\Desktop\ASHEN_REALMS\.backups\pre_wp01_s2_20261202_222759`. File `sha256.csv` liệt kê từng đường dẫn gốc và SHA-256 trước sửa. Đã đọc lại các bản sao và đối chiếu từng digest.

| Nội dung | Bản sao trong thư mục backup |
|---|---|
| Toàn bộ 54 file của `src/main/`, gồm resources | `main/` |
| Toàn bộ năm tài liệu WP-01 trước S2 | `09_wp01_database_shutdown/` |
| Test S1 trước khi đổi tiêu chí T20 | `Wp01S1JdbcQueryTimeoutInvestigationTest.java` |

Trong bước triển khai S2 trước phân xử, ở `src/main/` chỉ `DatabaseManager.java` đổi SHA-256. `executeSync()` vẫn package-private và có 0 production callsites. Package database có 0 Bukkit imports. Production có 0 lời gọi `setQueryTimeout()`. Schema, YAML, repository, recovery wiring và các JAR triển khai đều giữ nguyên. Đã chạy lifecycle Maven đến `test`.

## SHA-256 của artifact được bảo vệ

Cả ba giá trị trước và sau khớp baseline M2.1 ghi ở báo cáo S1.

| Artifact | SHA-256 trước và sau |
|---|---|
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` |
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` |

## Mốc backup sau WP01-S2

Đã đối chiếu tập đường dẫn và SHA-256 của 54/54 file production trước và sau phân xử. SHA-256 của `DatabaseManager.java` là `41EFB1CB63BDD713A55C1894C07C4D43FAEC7B97DCBB6296C46E5DD33313C251`. Cả ba artifact khớp bảng trên và baseline M2.1.

Bản sao `.backups/post_wp01_s2_20261202_224744/` lưu toàn bộ `src/main/`, `src/test/`, `pom.xml`, thư mục tài liệu WP-01 và ba artifact được bảo vệ theo đường dẫn tương đối từ gốc dự án. Danh mục `sha256.csv` ghi hash của từng file đã sao chép. S3 và S4 chưa triển khai.
