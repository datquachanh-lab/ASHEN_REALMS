# WP03_04 · Lộ trình Triển khai

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Revision 1.0 · 06/12/2026 · Hồ sơ thiết kế**

**LOCKED** — `m2.2-complete` (`f4f4e12`, **640/640 PASS**), Schema v2, Recovery v2, `WP05-S5-EX-01`, `BASE-08 B`. **PENDING_OWNER** — `Q01`–`Q10`. [Kiểm toán WP03_00](WP03_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md) · [Sổ quyết định WP03_06](WP03_06_OWNER_DECISION_REGISTER.md).

---

## Chuỗi thực hiện

`WP03-S1 → WP03-S2 → WP03-S3 → WP03-S4`. Tất cả các chặng hiện ở trạng thái **`PLANNED / NOT EXECUTED`**. Chữ ký thiết kế, quyền sandbox (nếu `Q10` chọn chạy Paper) và quyền đóng gói riêng được ghi trong [WP03_06](WP03_06_OWNER_DECISION_REGISTER.md).

| Chặng | Trạng thái | Điều kiện vào (Owner Gate) | Exit Criteria & Bằng chứng Bàn giao |
|---|---|---|---|
| **`WP03-S1`** · `CharacterRepository.updateBatch` & Transaction/Fallback Core | `PLANNED / NOT EXECUTED` | Ký `Q03`, `Q04`, `Q05`, `Q07`, `Q08` (`5` mã). Baseline `640/640` nguyên vẹn. | Triển khai `updateBatch`, `BatchUpdateResult`, chia chunk (`Q05`), kiểm tra mảng `int[]` (`Q04`), rollback/fallback theo `Q03`, khôi phục `autoCommit` chắc chắn trong `finally`, giữ **0** `setQueryTimeout()` & **0** import Bukkit/Paper. Đạt **`WP03-QA-01..04`**, lập `WP03_S1_IMPLEMENTATION_REPORT.md` và backup `post_wp03_s1`. |
| **`WP03-S2`** · Shutdown Wiring (`CharacterManager.flushForShutdown`) & Recovery v2 Integration | `PLANNED / NOT EXECUTED` | `WP03-S1` đạt; ký `Q01`, `Q02`, `Q06` (`3` mã). | Nối `updateBatch` vào `CharacterManager.flushForShutdown()` (và periodic dirty-save nếu `Q01 B`), giữ nguyên write-through & `unloadPlayer`, kiểm chứng tương thích 100% `Wp01S4WiringTest` (gồm `t36_a_partialRowsReplayOnlyC`), Minimal Fail-Closed, deferred close (`WP01-OPEN-02`) và **`WP03-QA-05..08`**. Bảo toàn **640/640** baseline, lập `WP03_S2_IMPLEMENTATION_REPORT.md` và backup `post_wp03_s2`. |
| **`WP03-S3`** · SQLite Quantitative Benchmark & Optional Headless Sandbox | `PLANNED / NOT EXECUTED` | `WP03-S2` đạt; ký `Q09`, `Q10` (`2` mã) *(cần thêm quyền sandbox riêng nếu `Q10 = Option A`)*. | Chạy benchmark tái lập trên `@TempDir` SQLite DB ở các mốc `1`, `10`, `50`, `200` dirty characters, so sánh số transaction và thời gian thực thi giữa per-row vs `updateBatch` (**`WP03-QA-09`**). Nếu `Q10 = Option A`, chạy 1 vòng headless Paper 1.21.4 trên sandbox cô lập (`0` chạm `server/` & `test_runtime_server/`, **`WP03-QA-10`**). Lập `WP03_S3_BENCHMARK_REPORT.md` và backup `post_wp03_s3`. |
| **`WP03-S4`** · Full Regression & Packaging Gate | `PLANNED / NOT EXECUTED` | `WP03-S1..S3` đạt và **có quyền đóng gói riêng** (`[x] WP03-S4 · quyền đóng gói riêng`). | Chụp `pre_gate_inventory.json` (`640 + N` test IDs). Chạy đúng **`01/01` lượt `mvn clean package`**: exit code `0`, `BUILD SUCCESS`, multiset XML khớp **640/640 baseline + N/N WP-03 PASS**, `100%` ZIP CRC, **0** class trùng `target/test-classes` theo `WP05-S5-EX-01`. Bảo toàn `server/plugins/AshenRPG.jar` (`00762C3F...`) và `test_runtime_server/plugins/AshenRPG/ashen_realms.db` (`B83CB63A...`). Lập `WP03_S4_PACKAGING_REPORT.md` và backup `post_wp03_s4`. |

---

## Điều kiện Dừng Cổng (`WP03-S4`)

Mọi sai lệch ở multiset Surefire XML, ZIP CRC, quy tắc `WP05-S5-EX-01`, static scan (Bukkit/Paper/`Thread.sleep`/`setQueryTimeout`/`executeSync`) hoặc hash bảo vệ giữ cổng đóng ngay (**`WP03-S4 GATE FAILED`**) — không chạy lại `mvn clean package` khi chưa có phân xử của Owner. Deploy live theo `BASE-08 B` tiếp tục `DEFERRED`.
