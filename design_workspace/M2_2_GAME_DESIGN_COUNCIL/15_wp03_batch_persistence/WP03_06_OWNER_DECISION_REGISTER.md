# WP03_06 · Sổ Quyết định và Chữ ký Owner

**ASHEN REALMS · Milestone 2.2 · WP-03 · Revision 1.4 · 06/12/2026 · Chốt Gói `WP03-S4`**

**LOCKED** — các hợp đồng kế thừa và baseline `m2.2-complete` (`WP06-S5 COMPLETE`, **640/640 PASS** trên `55` suites). **APPROVED (`10/10`)** — Owner ký trọn gói thiết kế `Q01`–`Q10` ngày `06/12/2026`; **`WP03-S1..S4 COMPLETE`** (**655/655 PASS** trên `58` suites, **`10/10` QA PASS**, ứng viên JAR `target/AshenRPG.jar` = `F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40`, `14,975,908` bytes). **DEFERRED** — `M3`–`M6`, deploy live và Git push mới theo `BASE-08 B`. [Kiểm toán WP03_00](WP03_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md) · [Báo cáo S4](WP03_S4_PACKAGING_REPORT.md).

---

## 1. Hợp đồng Kế thừa · `LOCKED`

| Nguồn | Điều kiện nghiệm thu tiếp tục áp dụng |
|---|---|
| `WP-01` | SQLite Schema v2 (`6` bảng, không nâng v3); Recovery v2 (`ARCR`/`ARCS` `76B` frame, `ARCL`/`ARLS` giữ nguyên `sequence_no`); `WP01-OPEN-02` Minimal Fail-Closed & deferred close; `WP01-Q3 A` (**0** `Statement.setQueryTimeout()`, dùng `setBusyTimeout(2000)` trong `FINAL_PERSISTENCE`); `WP01-T36` recovery partial rows. |
| `WP-02` | `DatabaseManager.executeSync()` giữ `package-private` (`0` production callsites); `CharacterData` Copy-on-Write; `SessionKey`/`SessionRegistry` kiểm epoch; `StatManager` Option A; không chặn Main Thread chờ DB future. |
| `WP-04 / WP-05 / WP-06 COMPLETE` | Bảo toàn đủ **`640/640 PASS`** trên `55` suites (`218` pre-WP-04 + `61` WP-04 + `311` WP-05 + `50` WP-06) và `14/14` QA PASS. Pure-Java cho `database/*`, `character/recovery/*`, `resources/*`, `combat/*`, `skills/*`, `hud/*` (**0** Bukkit/Paper, **0** `Thread.sleep`, **0** `System.currentTimeMillis()`). |
| `WP05-S5-EX-01` & `m2.2-complete` | `0` class trong `target/AshenRPG.jar` được trùng `target/test-classes`; `*Test.class` chỉ gồm 3 nested seam interface `ResourceRecoveryLog$TruncateActionForTest.class`, `TryLockActionForTest.class`, `WriteActionForTest.class`. Mốc Git local khóa tại **`m2.2-complete` (`f4f4e12`)**. `BASE-08 B`: deploy live `DEFERRED`. |

| Artifact mốc `WP06-S5 COMPLETE` | SHA-256 đã khóa | Trạng thái bảo vệ |
|---|---|---|
| `target/AshenRPG.jar` | `943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA` | Chỉ thay bằng ứng viên `WP-03` ở lượt đóng gói `WP03-S4` được cấp quyền riêng. |
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | Bảo vệ tuyệt đối (`BASE-08 B`). |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` | Bảo vệ tuyệt đối (`0` chạy benchmark trên DB thật). |

---

## 2. Lựa chọn của Owner · `APPROVED` (`10/10` — `Q01`–`Q10`, ký ngày `06/12/2026`)

| Mã | Gate | Quyết định | Option A | Option B | Tác động kỹ thuật / đặc tả | Trạng thái |
|---|---|---|---|---|---|---|
| **`Q01`** | `S2` | Phạm vi gọi `CharacterRepository.updateBatch` | `[x]` Chỉ dùng cho `CharacterManager.flushForShutdown()` (`FINAL_PERSISTENCE`), giữ runtime write-through. | `[ ]` Dùng cho cả shutdown flush lẫn periodic dirty-save timer cho `CharacterData`. | A ít rủi ro race `WP03-R04`; B đòi hỏi thêm dirty tracking & revision fence trên `CharacterManager`. | `APPROVED (Option A)` |
| **`Q02`** | `S2` | Tập nhân vật flush lúc shutdown | `[x]` Flush toàn bộ `cache.values()` theo `updateBatch` (giống tập hợp hiện tại). | `[ ]` Chỉ flush các nhân vật được đánh dấu dirty (bỏ qua nếu không thay đổi). | A giữ nguyên hành vi `updated_at` shutdown hiện hành; B giảm I/O shutdown xuống `0` khi không có dirty. | `APPROVED (Option A)` |
| **`Q03`** | `S1` | Chính sách Transaction & Failure Fallback | `[ ]` 1 transaction nguyên tử / chunk; nếu lỗi rollback trọn chunk và export cả chunk sang `CharacterRecoveryLog`. | `[x]` Rollback chunk rồi fallback per-row `update()` để cứu row hợp lệ, chỉ export row lỗi sang `CharacterRecoveryLog`. | **Lưu ý đặc biệt:** `Wp01S4WiringTest.t36_a_partialRowsReplayOnlyC` hiện kiểm chứng `A, B` commit còn `C` vào recovery; B bảo toàn nguyên vẹn `WP01-T36`, A cần phân xử cập nhật kỳ vọng test. | `APPROVED (Option B)` |
| **`Q04`** | `S1` | Xử lý `updateCount == 0` trong `executeBatch` | `[x]` Coi `count == 0` là missing row (`SQLException`), rollback chunk & chuyển recovery (khớp `flushForShutdown` hiện nay). | `[ ]` Hỗ trợ cờ `skipMissing` bỏ qua row đã xóa (ví dụ `adminReset`) và trả về số row thực sự cập nhật. | Quyết định hợp đồng `BatchUpdateResult` và kiểm tra mảng `int[]`. | `APPROVED (Option A)` |
| **`Q05`** | `S1` | Kích thước Chunk (`batchSize`) | `[x]` Cố định hằng số an toàn trong mã nguồn (`DEFAULT_BATCH_CHUNK_SIZE = 50` rows/chunk). | `[ ]` Cấu hình hóa qua `config.yml` (clamp an toàn `[1..500]`, mặc định `50`). | Giới hạn thời gian giữ khóa WAL và tương thích `FINAL_BUSY_MS = 2000 ms`. | `APPROVED (Option A)` |
| **`Q06`** | `S2` | Bảo vệ Stale Snapshot & Epoch | `[x]` Giữ toàn bộ đột biến runtime write-through trên `ashen-db-worker`; `updateBatch` chỉ chạy ở `FINAL_PERSISTENCE` sau drain. | `[ ]` Bổ sung monotonic `dirtyRevision` + kiểm tra `SessionRegistry` để chỉ clear `dirty` khi revision khớp (bắt buộc nếu `Q01 = B`). | Đóng rủi ro `WP03-R04` (`Oracle #6/#7`). | `APPROVED (Option A)` |
| **`Q07`** | `S1` | Nhãn thời gian `updated_at` trong `updateBatch` | `[x]` Dùng 1 mốc `now` chung qua `Clock` inject được cho lượt `updateBatch` / `flushForShutdown` (khớp hành vi hiện tại & `verifyMatchingSnapshot`). | `[ ]` Giữ `updated_at` riêng của từng lần đột biến gần nhất trên mỗi `CharacterData`. | Ảnh hưởng trực tiếp canonical payload `CRC32` của `CharacterRecoveryLog` v2. | `APPROVED (Option A)` |
| **`Q08`** | `S1` | Ranh giới đối với `ResourceRepository.upsertBatch` | `[x]` Giữ nguyên `ResourceRepository.upsertBatch` hiện có (chỉ triển khai `CharacterRepository.updateBatch`). | `[ ]` Đồng bộ cùng chuẩn chunking & kiểm tra `int[]` count cho `ResourceRepository.upsertBatch`. | Xác định phạm vi tệp sửa trong `database/`. | `APPROVED (Option A)` |
| **`Q09`** | `S3` | Tiêu chí Benchmark SQLite (`WP-03`) | `[x]` Chạy benchmark tự động trên `@TempDir` SQLite DB (`1`, `10`, `50`, `200` rows), so sánh per-row vs `updateBatch` + `640/640`. | `[ ]` Chỉ chạy unit/integration test chức năng (`640/640`), không bắt buộc báo cáo benchmark định lượng. | A cung cấp số liệu đo trực tiếp trên SQLite WAL. | `APPROVED (Option A)` |
| **`Q10`** | `S3` | Mức kiểm chứng cuối cho `WP-03` | `[ ]` Pure-Java JUnit 5 + temp SQLite DB + 1 vòng headless Paper 1.21.4 trên sandbox cô lập. | `[x]` Chỉ Pure-Java JUnit 5 + temp SQLite DB (`mvn clean package`, `0` mở Paper sandbox). | A cần cấp thêm quyền sandbox Paper ở `WP03-S3`. | `APPROVED (Option B)` |

---

## 3. Chữ ký và Quyền Thực thi

| Mục ký | Phạm vi ký | Owner / Ngày |
|---|---|---|
| `[x] WP03-S1` | `5` quyết định `Q03`, `Q04`, `Q05`, `Q07`, `Q08` | `Owner · 06/12/2026 — COMPLETE (648/648 PASS)` |
| `[x] WP03-S2` | `3` quyết định `Q01`, `Q02`, `Q06` | `Owner · 06/12/2026 — COMPLETE (653/653 PASS, 8/10 QA)` |
| `[x] WP03-S3` | `2` quyết định `Q09`, `Q10` | `Owner · 06/12/2026 — COMPLETE (655/655 PASS, 10/10 QA)` |
| `[ ] WP03-S3 · quyền sandbox` | Dựng và chạy 1 vòng headless Paper 1.21.4 cô lập (nếu `Q10 = Option A`) | `N/A (Q10 = Option B)` |
| `[x] Ký trọn gói thiết kế S1–S3` | `10/10` quyết định `APPROVED` (đã hoàn tất **`WP03-S1..S3`**) | `Owner · 06/12/2026` |
| `[x] WP03-S4 · quyền đóng gói riêng` | `01/01` lượt `mvn clean package` (`target/AshenRPG.jar` = `F2DC310AFD45A89B...`, `14,975,908` bytes) | `Owner · 06/12/2026 — COMPLETE (655/655 PASS)` |

**Deploy live = `DEFERRED (BASE-08 B)`.** Đã hoàn tất trọn gói **`WP03-S1..S4`**; chưa deploy live và chưa thao tác Git (`m2.2-complete` @ `f4f4e12`).
