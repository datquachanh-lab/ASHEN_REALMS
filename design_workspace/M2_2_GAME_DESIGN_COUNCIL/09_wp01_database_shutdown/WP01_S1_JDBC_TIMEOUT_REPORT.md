# WP01-S1 — Kết quả điều tra JDBC timeout ngày 02/12/2026

**NO-GO cho việc dùng `Statement.setQueryTimeout(1)` để giới hạn thời gian thực thi SQL trong WP01-S2.** SELECT thực hiện phép tính trong 4.326,099 ms và trả kết quả đúng. Khi tranh khóa ghi, cùng thiết lập này rút thời gian chờ từ 5.525,664 ms xuống 1.172,960 ms. S2 chờ Owner duyệt kết quả S1.

## Môi trường và phương pháp

Windows 11 Pro x64 build 26300, Eclipse Temurin JDK 21.0.13.1, Maven 3.10.2, `org.xerial:sqlite-jdbc:3.49.1.0` theo `pom.xml`. Lệnh thực thi là `mvn -q test`. Bốn phương thức JUnit 5 mở raw JDBC bằng `DriverManager.getConnection` trên các file trong `@TempDir` riêng của từng test. Lượt chạy đầu gặp lỗi đăng ký driver trong JVM dùng chung với bộ hồi quy. Fixture cuối kiểm tra đăng ký trước khi chạy và thu hồi driver do chính fixture đăng ký sau khi hoàn tất.

Bảng dùng thời gian của lệnh SQL đang khảo sát, lấy hiệu `System.nanoTime()` và đổi sang ms. Với SELECT trả thành công, khoảng đo bao gồm đọc giá trị aggregate và đóng ResultSet. Mỗi số là một quan sát trong lượt chạy đầy đủ cuối.

| Subcase | Kết quả | Thời gian SQL (ms) | Exception và thông báo | Quan sát |
|---|---|---:|---|---|
| T20-1 | **FAIL** | 4.326,099 | Không có exception | CTE cộng các số từ 1 đến 30.000.000, trả 450000015000000. Vượt ngưỡng 1.500 ms. |
| T21-1 | **PASS** | 1.171,908 | `org.sqlite.SQLiteException: [SQLITE_BUSY] The database file is locked (database is locked)` | Trong transaction, INSERT đầu ghi được 1 dòng vào main. INSERT thứ hai chờ khóa trên file đính kèm. Rollback thành công, main có 0 dòng cả trên connection gốc và qua một reader độc lập. Bảng đích của lệnh thứ hai có 0 dòng. |
| T22-1 | **PASS** | 1.171,779 | `org.sqlite.SQLiteException: [SQLITE_BUSY] The database file is locked (database is locked)` | Lặp lại T21 trong thư mục riêng. Trên chính connection vừa rollback, `isClosed() == false`, bật lại autoCommit, `SELECT 1` trả 1, ghi và đọc lại 42. **REUSABLE** sau lỗi tranh khóa này. |
| T25-1 | **PASS** | 1.172,960 | `org.sqlite.SQLiteException: [SQLITE_BUSY] The database file is locked (database is locked)` | A giữ `BEGIN IMMEDIATE` xuyên suốt hai lượt. B chạy cùng INSERT. Đối chứng chỉ có busy_timeout mất 5.525,664 ms với cùng exception. Khi đặt queryTimeout=1, thời gian chờ theo mức 1 giây, đạt ngưỡng ≤1.500 ms. |

T25 dùng hai connection độc lập trong cùng JVM trỏ tới một file. Cả hai đã xác minh `journal_mode=WAL`, `synchronous=NORMAL`, `foreign_keys=ON`, `busy_timeout=5000` trước khi đo. Sau lượt có query timeout, một Statement khác trên B đọc lại `PRAGMA busy_timeout` và nhận **3000**.

## Ý nghĩa đối với FINAL_PERSISTENCE

Bytecode của chính JAR 3.49.1.0 cho thấy `JDBC3Statement.withConnectionTimeout` lấy giá trị cũ từ `SQLiteConnection.getBusyTimeout()`, áp dụng `queryTimeout × 1000` qua `setBusyTimeout`, rồi khôi phục giá trị đã lưu cả khi có exception. Getter đọc cấu hình Java của driver. Điều này giải thích vì sao lệnh SQL `PRAGMA busy_timeout=5000` có hiệu lực trong lượt đối chứng nhưng sau lượt có query timeout lại đọc được 3000.

Trong phép đo tranh khóa, việc giảm thêm `busy_timeout` là không cần thiết để đạt mức chờ khoảng 1 giây. Nếu Owner muốn xem xét một chính sách riêng cho thời gian **chờ khóa**, cần quy định và xác minh giá trị busy timeout sau khi khôi phục. Để bảo đảm ngân sách shutdown cho cả SQL đang tính toán, cần đánh giá cơ chế hủy khác trước khi tích hợp. Kết luận REUSABLE chỉ áp dụng cho lỗi SQLITE_BUSY và rollback đã đo.

## Hồi quy và toàn vẹn

Surefire ghi nhận **125 test, 124 PASS, 1 FAIL, 0 errors, 0 skipped**. Toàn bộ 121 test cũ đạt (110 M2.1 và 11 WP-02). T20 là assertion duy nhất thất bại, nên Maven trả exit code 1. WP-01 đã chạy **4/97**, còn 93 subcase ở trạng thái `PROPOSED – NOT EXECUTED`.

Workspace không có Git repository. Thay cho Git diff, danh sách đường dẫn và SHA-256 của toàn bộ **54 file** dưới `src/main/` được đối chiếu trước và sau khi chạy, tất cả đều khớp. Ba SHA-256 sau lần chạy cũng khớp baseline M2.1.

| Artifact | SHA-256 |
|---|---|
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` |
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` |
