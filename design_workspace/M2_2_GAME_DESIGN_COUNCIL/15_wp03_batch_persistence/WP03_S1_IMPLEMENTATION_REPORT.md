# WP03_S1 · Báo cáo Triển khai & Nghiệm thu Core `updateBatch`

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Chặng `WP03-S1` · 06/12/2026**

**Trạng thái:** **`WP03-S1 COMPLETE`** (`648/648 PASS` trên `56` suites; `WP03-QA-01..04 PASS`).
**Ràng buộc:** Chưa sửa `CharacterManager.java` (`WP03-S2`), chưa chạy benchmark `WP03-S3`, chưa chạy `mvn clean package` (`WP03-S4`), chưa khởi động Paper, chưa deploy live (`BASE-08 B`) và chưa thao tác Git (`m2.2-complete` @ `f4f4e12`).

---

## 1. Tóm tắt API & Kiến trúc `WP03-S1`

- **`BatchFailure`** ([BatchFailure.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/BatchFailure.java)): Java `record` bất biến `(CharacterData snapshot, Reason reason, SQLException error)` với `enum Reason { MISSING_ROW, SQL_ERROR }`.
- **`BatchUpdateResult`** ([BatchUpdateResult.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/BatchUpdateResult.java)): Java `record` bất biến `(int committedCount, List<CharacterData> committedSnapshots, List<BatchFailure> failures)` với defensive `List.copyOf(...)`.
- **`CharacterRepository.updateBatch`** ([CharacterRepository.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java)):
  - Hằng số `DEFAULT_BATCH_CHUNK_SIZE = 50` (`Q05 A`).
  - Inject `Clock` qua `CharacterRepository(Clock)` (mặc định `Clock.systemUTC()`), dùng 1 giá trị `nowMillis = clock.millis()` chung cho toàn lượt `updateBatch` (`Q07 A`, **0** `System.currentTimeMillis()`).
  - Overload `updateBatch(Connection, List<CharacterData>)` và `updateBatch(Connection, List<CharacterData>, int chunkSize)` (validate `chunkSize >= 1`).
  - Mỗi chunk chạy trong explicit transaction (`autoCommit = false`), bind 11 tham số `UPDATE_PLAYER` qua helper dùng chung `bindUpdateParameters`, gọi `executeBatch()` (**0** `setQueryTimeout()`), duyệt toàn bộ `int[]`:
    - `count > 0` hoặc `Statement.SUCCESS_NO_INFO` -> hợp lệ.
    - `count == 0` (`Q04 A`) hoặc `Statement.EXECUTE_FAILED` -> rollback chunk sạch (`addSuppressed` nếu `rollback()` lỗi) và fallback per-row (`autoCommit = true`, `updateWithUpdatedAt`) để cứu row hợp lệ, xuất row lỗi/missing vào `failures` (`Q03 B`, bảo toàn `WP01-T36`).
  - Khôi phục `connection.setAutoCommit(prevAutoCommit)` trong `finally` ở mọi đường thực thi (`WP03-R03`).
  - Giữ nguyên 100% `update(Connection, CharacterData)` và `ResourceRepository.upsertBatch` (`Q08 A`).

---

## 2. Kết quả Kiểm thử Maven (`mvn -q test`)

| Hạng mục | Suites | Tests | Nodes `<testcase>` | Failures | Errors | Skipped | Kết quả |
|---|---:|---:|---:|---:|---:|---:|---|
| Baseline hiện có (`WP-01..WP-06`) | 55 | 640 | 640 | 0 | 0 | 0 | `PASS` |
| Suite mới `CharacterRepositoryUpdateBatchTest` (`WP03-QA-01..04`) | 1 | 8 | 8 | 0 | 0 | 0 | `PASS` |
| **Tổng cộng toàn repo** | **56** | **648** | **648** | **0** | **0** | **0** | **`PASS`** |

Chi tiết 8/8 test trong [CharacterRepositoryUpdateBatchTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/database/CharacterRepositoryUpdateBatchTest.java):
- `WP03-QA-01`: `qa01_chunkBoundariesAndColumnFidelity` (`0.261s`), `qa01_invalidChunkSizeThrows` (`0.029s`)
- `WP03-QA-02`: `qa02_missingRowTriggersFallbackAndReturnsMissingRowFailure` (`0.037s`), `qa02_statementSuccessNoInfoAcceptedAndExecuteFailedTriggersFallback` (`0.019s`)
- `WP03-QA-03`: `qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitTrue` (`0.034s`), `qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitFalse` (`0.032s`)
- `WP03-QA-04`: `qa04_wp01T36PartialSalvageSemantics` (`0.027s`), `qa04_allRowsMissingReturnsZeroCommittedWithoutThrowing` (`0.027s`)

---

## 3. Kiểm tra Tĩnh & Bất biến

| Kiểm tra | Phạm vi | Kết quả |
|---|---|---|
| `import org.bukkit.` | `database/*`, `character/recovery/*`, `resources/*`, `combat/*`, `skills/*`, `hud/*` + test S1 | `0` vi phạm |
| `import io.papermc.` | Như trên | `0` vi phạm |
| `Thread.sleep` | Như trên | `0` vi phạm |
| `System.currentTimeMillis` | Như trên | `0` vi phạm |
| `setQueryTimeout` | Như trên | `0` vi phạm |
| `DatabaseManager.executeSync` | Toàn bộ `src/main/java` | Giữ `package-private` (`0` prod callsites) |
| Đối chiếu manifest `post_wp06_s5_20261205_235053` | `63/63` test cũ, `pom.xml`, `*.yml`, `ResourceRepository`, `CharacterManager`, `144/145` `src/main/` | `100%` khớp SHA-256 (chỉ `CharacterRepository.java` thay đổi) |

---

## 4. Danh mục Tệp Mã nguồn/Test & Bảo toàn 3 Artifact

| Tệp mới / sửa | Trạng thái | SHA-256 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/database/BatchFailure.java` | Mới | `837DB62D05718E6136AF0D3F61C78BB2A4D2718DAE256330C0B559D88B4ACD86` |
| `src/main/java/com/ashenrealms/rpg/database/BatchUpdateResult.java` | Mới | `A706D57FF4C843F72FAA1C0856365D00E5BB9ADB95ADBF879D3AC458E6B35D59` |
| `src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java` | Sửa | `2482E28E923B9769637CB482EF458B70A6787C87110D91B38F8FC802D70E359F` |
| `src/test/java/com/ashenrealms/rpg/database/CharacterRepositoryUpdateBatchTest.java` | Mới | `0C7268E65A3E73A16D9734097A75C3E59F53EA9809869477D0F4781FE0F3B220` |

**3/3 Artifact mốc `WP06-S5` khớp SHA-256 từng byte:**
- `target/AshenRPG.jar`: `943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`
- `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
- `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`
