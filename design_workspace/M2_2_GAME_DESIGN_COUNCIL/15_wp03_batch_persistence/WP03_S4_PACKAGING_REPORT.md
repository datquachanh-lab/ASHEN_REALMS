# WP03_S4 · Báo cáo Cổng Hồi quy & Đóng gói `WP-03`

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Chặng `WP03-S4` · 06/12/2026**

**Trạng thái:** **`WP03-S4 COMPLETE`** (**655/655 PASS** trên `58` suites · **`10/10` QA PASS** · `1/1` lượt `mvn clean package`).
**Phạm vi bàn giao:** Ứng viên JAR `WP-03` tại `target/AshenRPG.jar`; giữ nguyên `BASE-08 B` (chưa deploy lên `server/plugins/` hay `test_runtime_server/`, chưa khởi động Paper, chưa thao tác Git `m2.2-complete` @ `f4f4e12`) và `DEFERRED` cho `M3–M6`.

---

## 1. Môi trường & Thực thi Cổng (`1/1` lượt)

- **Hệ điều hành & JVM:** `Microsoft Windows 11 Pro` · `openjdk version "21.0.13.1" 2026-11-17 LTS`
- **Lệnh thực thi:** `mvn clean package` (`01/01` lượt duy nhất được Owner cấp quyền)
- **Kết quả:** `BUILD SUCCESS` · `exit code = 0` · Thời gian Maven: `55.158 s` (tổng wrapper: `56.72 s`)
- **Log & Inventory:** `.backups/post_wp03_s4_20261206_004250/` (`environment.txt`, `pre_gate_inventory.json`, `mvn_clean_package.log`, `build_exit_code.txt`, `post_gate_verification.json`)

---

## 2. Bảng Hồi quy Surefire (`655/655 PASS` · `58` Suites)

| Nhóm kiểm thử | Suites | Tests | Nodes `<testcase>` | Failures | Errors | Skipped | Multiset vs `pre_gate_inventory` |
|---|---:|---:|---:|---:|---:|---:|---|
| Pre-WP-04 baseline | — | 218 | 218 | 0 | 0 | 0 | Khớp 100% |
| WP-04 (Combat / Stats / XP) | — | 61 | 61 | 0 | 0 | 0 | Khớp 100% |
| WP-05 (Skills / Passives / Kits) | — | 311 | 311 | 0 | 0 | 0 | Khớp 100% |
| WP-06 (HUD / Integration) | — | 50 | 50 | 0 | 0 | 0 | Khớp 100% |
| **WP03-S1** (`CharacterRepositoryUpdateBatchTest`) | 1 | 8 | 8 | 0 | 0 | 0 | Khớp 100% |
| **WP03-S2** (`CharacterManagerBatchShutdownTest`) | 1 | 5 | 5 | 0 | 0 | 0 | Khớp 100% |
| **WP03-S3** (`CharacterBatchBenchmarkAndLifecycleTest`) | 1 | 2 | 2 | 0 | 0 | 0 | Khớp 100% |
| **Tổng cộng toàn cổng `WP03-S4`** | **58** | **655** | **655** | **0** | **0** | **0** | **`0` thiếu / `0` thêm / `0` trùng / `0` đổi tên** |

---

## 3. Kiểm định JAR Ứng viên `target/AshenRPG.jar`

| Tiêu chí kiểm định | Giá trị đo được | Kết quả |
|---|---|---|
| **SHA-256 mới (`WP03-S4`)** | `F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40` | `PASS` |
| **SHA-256 trước `clean` (`WP06-S5`)** | `943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA` | Đã ghi nhận |
| **Dung lượng (bytes)** | `14,975,908` bytes | `PASS` |
| **Tổng entry / Entry phân biệt** | `549` / `549` | `PASS` |
| **Kiểm tra ZIP CRC toàn bộ entry** | `0` lỗi CRC trên `549/549` entry | `PASS` |
| **Descriptor & Config** | `plugin.yml` hiện diện; `config/{stats,classes,races,skills}.yml` khớp `src/main/resources/` từng byte | `PASS` |
| **Class trọng yếu `WP-03` & core** | Đủ `BatchFailure`, `BatchFailure$Reason`, `BatchUpdateResult`, `CharacterRepository`, `CharacterManager`, `DatabaseManager`, `AshenRPG`, `PluginShutdown` | `PASS` |
| **Giao `target/AshenRPG.jar` vs `target/test-classes`** | **`0`** đường dẫn class trùng | `PASS` |
| **Ngoại lệ `*Test.class` (`WP05-S5-EX-01`)** | Đúng `3` interface kế thừa: `ResourceRecoveryLog$TruncateActionForTest.class`, `TryLockActionForTest.class`, `WriteActionForTest.class` | `PASS` |

---

## 4. Bất biến Hệ thống, Static Scan & Phạm vi Bàn giao

| Hạng mục kiểm tra | Kết quả |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` (khớp từng byte trước & sau) |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` (khớp từng byte trước & sau) |
| Đóng băng `214/214` tệp (`147` `src/main/`, `66` `src/test/`, `1` `pom.xml`) | `0` thay đổi so với `pre_gate_inventory.json` & `post_wp03_s3` |
| Static scan (`import org.bukkit.`, `io.papermc.`, `Thread.sleep`, `System.currentTimeMillis`, `setQueryTimeout`) | `0` vi phạm |
| `DatabaseManager.executeSync()` | Giữ `package-private` (`0` prod callsites) |
| Phạm vi bàn giao | Chốt `WP-03`; `BASE-08 B` (`deploy live` & `Git push`) và `M3–M6` giữ nguyên trạng thái `DEFERRED` chờ lệnh riêng của Owner |
