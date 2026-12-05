# WP03_S2 · Báo cáo Triển khai & Nghiệm thu Shutdown Wiring `flushForShutdown`

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Chặng `WP03-S2` · 06/12/2026**

**Trạng thái:** **`WP03-S2 COMPLETE`** (`653/653 PASS` trên `57` suites; **`8/10` QA PASS**: `WP03-QA-01..08`).
**Ràng buộc:** Chưa chạy benchmark `WP03-S3`, chưa chạy `mvn clean package` (`WP03-S4`), chưa khởi động Paper, chưa deploy live (`BASE-08 B`) và chưa thao tác Git (`m2.2-complete` @ `f4f4e12`).

---

## 1. Tóm tắt Thay đổi `WP03-S2`

- **`CharacterRepository.java`** ([CharacterRepository.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java)):
  - Bổ sung `public Clock clock()` và overload tương thích ngược `updateBatch(Connection, List<CharacterData>, int chunkSize, BooleanSupplier shouldStop)` kiểm tra điều kiện dừng/ngân sách giữa các chunk trước khi mở chunk mới (`WP03-R05`); nếu dừng sớm, đẩy toàn bộ các dòng chưa xử lý vào `failures` với `Reason.SQL_ERROR`.
- **`CharacterManager.java`** ([CharacterManager.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/main/java/com/ashenrealms/rpg/character/CharacterManager.java)):
  - Nối `flushForShutdown()` trong pha `FINAL_PERSISTENCE` (sau khi `ashen-db-worker` đã drain xong) sang `repository.updateBatch(conn, snapshots, DEFAULT_BATCH_CHUNK_SIZE, ...)` (`Q01 A`, `Q02 A`, `Q05 A`, `Q06 A`).
  - Dùng chung `long now = repository.clock().millis()` (`Q07 A`) cho toàn bộ `snapshots` và truyền điều kiện kiểm tra ngân sách thời gian (`System.nanoTime() - deadlineNanos >= 0L`) + `Thread.currentThread().isInterrupted()` + hook test `setShutdownStopHookForTest`.
  - Khi `result.failures()` khác rỗng hoặc xảy ra ngoại lệ SQL/runtime, xuất `snapshots` sang `CharacterRecoveryLog` v2 (`76B` ARCS, CRC32) — giữ nguyên 100% ngữ nghĩa `Wp01S4WiringTest.t31/t36` (`AppliedRecoveryLedger` ghi nhận các dòng đã commit và chỉ replay dòng lỗi).
  - Giữ nguyên toàn bộ đột biến runtime write-through (`selectRace`, `selectClass`, `addXpAsync`, `applyDeathXpPenaltyAsync`, `unloadPlayer`) và giữ nguyên `ResourceRepository.upsertBatch` (`Q08 A`).

---

## 2. Kết quả Kiểm thử Maven (`mvn -q test`)

| Hạng mục | Suites | Tests | Nodes `<testcase>` | Failures | Errors | Skipped | Kết quả |
|---|---:|---:|---:|---:|---:|---:|---|
| Trước S2 (`WP-01..WP-06` + `WP03-S1`) | 56 | 648 | 648 | 0 | 0 | 0 | `PASS` |
| Suite mới `CharacterManagerBatchShutdownTest` (`WP03-QA-05..08`) | 1 | 5 | 5 | 0 | 0 | 0 | `PASS` |
| **Tổng cộng toàn repo** | **57** | **653** | **653** | **0** | **0** | **0** | **`PASS`** |

Chi tiết 5/5 test trong [CharacterManagerBatchShutdownTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/character/CharacterManagerBatchShutdownTest.java):
- `WP03-QA-05`: `qa05_flushForShutdownUsesUpdateBatchAcrossMultipleChunksAndPreservesUnloadPlayer` (`0.119s`)
- `WP03-QA-06`: `qa06_staleSessionAndDeathPenaltyIsolationBeforeShutdown` (`0.058s`)
- `WP03-QA-07`: `qa07_midChunkTriggerExportsOnlyFailedRowAndReplaysCleanly` (`0.602s`), `qa07_budgetCutoffExportsRemainingChunksWithoutDataLoss` (`0.718s`)
- `WP03-QA-08`: `qa08_workerTimeoutSkipsFinalPersistenceAndPreservesFailClosed` (`0.166s`)

---

## 3. Kiểm tra Tĩnh & Bất biến

| Kiểm tra | Phạm vi | Kết quả |
|---|---|---|
| `import org.bukkit.` | `database/*`, `character/recovery/*`, `resources/*`, `combat/*`, `skills/*`, `hud/*` + test S2 | `0` vi phạm |
| `import io.papermc.` | Như trên | `0` vi phạm |
| `Thread.sleep` | Như trên | `0` vi phạm |
| `System.currentTimeMillis` | Như trên | `0` vi phạm |
| `setQueryTimeout` | Như trên | `0` vi phạm |
| `DatabaseManager.executeSync` | Toàn bộ `src/main/java` | Giữ `package-private` (`0` prod callsites) |
| Đối chiếu manifest `post_wp03_s1_20261206_001952` | `64/64` test cũ, `pom.xml`, `ResourceRepository`, `DatabaseManager`, `PluginShutdown` | `100%` khớp SHA-256 (chỉ `CharacterRepository.java` & `CharacterManager.java` sửa) |

---

## 4. Danh mục Tệp Mã nguồn/Test & Bảo toàn 3 Artifact

| Tệp mới / sửa | Trạng thái | SHA-256 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java` | Sửa | `264A5EAAD72C3CE45992B2195F88CCBF48B6FC706D7C7CD25AD3B399B7F4AD68` |
| `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java` | Sửa | `21B6C3883E85F70141D9E8D7478B9D0ECC5DB94A399021EDE2757F0B2BE29EAE` |
| `src/test/java/com/ashenrealms/rpg/character/CharacterManagerBatchShutdownTest.java` | Mới | `499E26000B7CD6F925D2FF02ED717F4D21AB1CB03D0F6F410917D69CA7372193` |

**3/3 Artifact mốc `WP06-S5` khớp SHA-256 từng byte:**
- `target/AshenRPG.jar`: `943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`
- `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
- `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`
