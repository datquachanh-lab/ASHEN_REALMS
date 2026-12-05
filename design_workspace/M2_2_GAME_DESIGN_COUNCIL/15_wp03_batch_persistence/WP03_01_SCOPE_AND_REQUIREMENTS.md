# WP03_01 · Phạm vi và Yêu cầu Chức năng

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Revision 1.0 · 06/12/2026 · Hồ sơ thiết kế**

**LOCKED** — M2.1 Baseline, WP-01 (SQLite Schema v2, Recovery v2 `ARCR`/`ARCS` & `ARCL`/`ARLS`, `WP01-OPEN-02`, `WP01-OPEN-03`, `WP01-Q3 A`, `WP01-T36`), WP-02 (`executeSync` package-private, Copy-on-Write, `SessionRegistry`, `StatManager` Option A), WP-04/05/06 (**640/640 PASS** trên `55` suites), quy tắc JAR **`WP05-S5-EX-01`**, mốc Git **`m2.2-complete` (`f4f4e12`)**, và `BASE-08 B`. **PENDING_OWNER** — `Q01`–`Q10`. **DEFERRED** — `M3` trang bị/độ bền thật, `M4` boss encounter, `M5` tầng/Sanctuary, `M6` PartyService thật, deploy live theo `BASE-08 B`. Tham chiếu kiểm toán: [WP03_00](WP03_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md).

---

## 1. Danh tính & Đồ thị Phụ thuộc

- **Danh tính gói việc (`WP01-OPEN-03`, `WP02-D1`):** **`WP-03 = CharacterRepository.updateBatch & Batch Persistence Flush`**.
- **Đồ thị phụ thuộc:**
  - Nền trực tiếp: `WP-01` (Database & Shutdown Hardening) → `WP-02` (Copy-on-Write & `SessionRegistry`) → tích hợp an toàn trên nền **`m2.2-complete` (`640/640 PASS`)**.
  - `WP-03` chỉ thay thế cơ chế ghi per-row `repository.update()` trong đường flush bằng batch SQLite có kiểm soát chunk, transaction và recovery v2; không thay đổi gameplay/HUD/combat (`WP-04/05/06`).

---

## 2. Năm Yêu cầu Chức năng (`WP03-FR-01` .. `WP03-FR-05`)

| Mã FR | Tên yêu cầu | Đặc tả chi tiết & Ràng buộc | Mã Q liên quan | Kịch bản QA |
|---|---|---|---|---|
| **`WP03-FR-01`** | **Chunked `CharacterRepository.updateBatch` & `int[]` Count Verification** | Bổ sung `updateBatch(Connection, List<CharacterData>, ...)` dùng `PreparedStatement.addBatch()` / `executeBatch()` theo kích thước chunk (`Q05`), xử lý nhất quán mốc `updated_at` (`Q07`), kiểm tra chặt mảng `int[]` kết quả (`updateCount == 0`, `Statement.SUCCESS_NO_INFO`, `Statement.EXECUTE_FAILED`) để không bỏ lọt missing row (`Q04`, `WP03-R02`), giữ **0** `Statement.setQueryTimeout()`. | `Q04`, `Q05`, `Q07` | `WP03-QA-01`, `WP03-QA-02` |
| **`WP03-FR-02`** | **Atomic Chunk Transaction, Rollback & `WP01-T36` Preservation** | Quản lý tường minh `connection.getAutoCommit()` (lưu trạng thái cũ trước `setAutoCommit(false)` và khôi phục chắc chắn trong `finally`), commit từng chunk, rollback sạch khi gặp `SQLException`/`BatchUpdateException` hoặc lỗi missing row, xử lý fallback theo lựa chọn Owner ở `Q03` (bảo toàn rõ ràng tác động tới `Wp01S4WiringTest.t36_a_partialRowsReplayOnlyC`), và trả về kết quả phân tách rõ số row đã commit với danh sách row thất bại cần đẩy sang recovery. | `Q03` | `WP03-QA-03`, `WP03-QA-04` |
| **`WP03-FR-03`** | **Shutdown Wiring (`CharacterManager.flushForShutdown`), Scope & Stale/Epoch Fence** | Chuyển đường ghi `CharacterManager.flushForShutdown()` (và periodic dirty-save nếu `Q01` chọn mở rộng) sang dùng `CharacterRepository.updateBatch`, xác định tập nhân vật cần xả (`Q02`), giữ nguyên hành vi write-through runtime và `unloadPlayer` (`findByUuid` → `update` đơn lẻ), cùng hàng rào chống stale snapshot / mất cờ `dirty` (`Q06`, `WP-04` Oracle `#6/#7`). | `Q01`, `Q02`, `Q06` | `WP03-QA-05`, `WP03-QA-06` |
| **`WP03-FR-04`** | **Recovery v2, Minimal Fail-Closed, Deferred Close & `ResourceRepository` Boundary** | Bảo đảm mọi row không commit được đều rơi an toàn vào `CharacterRecoveryLog` (giữ nguyên định dạng `ARCR`/`ARCS` `76B` & `ARCL`/`ARLS` v2), không mất dữ liệu khi `PluginShutdown` chạm ngân sách hoặc kích hoạt deferred close (`WP01-OPEN-02`), và giữ nguyên ranh giới `ResourceRepository.upsertBatch` theo `Q08`. | `Q08` | `WP03-QA-07`, `WP03-QA-08` |
| **`WP03-FR-05`** | **SQLite Quantitative Benchmark, Optional Headless Sandbox & `640 + N` Regression Gate** | Benchmark định lượng tái lập được trên SQLite tạm (`1`, `10`, `50`, `200` rows, so sánh per-row vs `updateBatch` về số transaction và tổng thời gian thực thi), kiểm chứng headless Paper 1.21.4 sandbox nếu `Q10` chọn, bảo toàn **640/640** baseline trên `55` suites và tuân thủ quy tắc JAR `WP05-S5-EX-01`. | `Q09`, `Q10` | `WP03-QA-09`, `WP03-QA-10` |

---

## 3. Phạm vi Loại trừ (`Out-of-Scope`)

- **Không nâng SQLite Schema v3:** Giữ nguyên `6` bảng Schema v2 (`schema_migrations`, `players`, `player_floors`, `character_resources`, `item_instances`, `auction_listings`).
- **Không đổi định dạng nhị phân Recovery v2:** Giữ nguyên `ARCR`/`ARCS` (`76B` state frame) và `ARCL`/`ARLS` (`sequence_no` không đổi khi compaction).
- **Không sửa logic gameplay M2.2 (`WP-04/05/06`):** Giữ nguyên `stats/*`, `combat/*`, `skills/*`, `hud/*`, `listeners/*`.
- **Không triển khai `M3–M6` và chưa deploy live (`BASE-08 B`):** Trang bị/độ bền `M3`, boss `M4`, tầng/Sanctuary `M5`, `PartyService` thật `M6` và đẩy JAR lên `server/plugins/` đều nằm ngoài `WP-03`.
