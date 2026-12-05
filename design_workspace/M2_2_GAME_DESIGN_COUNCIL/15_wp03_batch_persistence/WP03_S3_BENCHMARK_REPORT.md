# WP03_S3 · Báo cáo Benchmark Định lượng SQLite & Kiểm chứng Vòng đời

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2 · WP-03 · Chặng `WP03-S3` · 06/12/2026**

**Trạng thái:** **`WP03-S3 COMPLETE`** (`655/655 PASS` trên `58` suites; **`10/10` QA PASS**: `WP03-QA-01..10`).
**Ràng buộc:** Chưa chạy `mvn clean package` (`WP03-S4` chờ quyền đóng gói riêng), chưa khởi động Paper (`Q10 B`), chưa deploy live (`BASE-08 B`) và chưa thao tác Git (`m2.2-complete` @ `f4f4e12`).

---

## 1. Môi trường Đo (`WP03-QA-09`, `Q09 A`)

- **Hệ điều hành & JVM:** `Microsoft Windows 11 Pro` · `openjdk version "21.0.13.1" 2026-11-17 LTS`
- **Cơ sở dữ liệu:** SQLite temp file qua `DatabaseManager` (`@TempDir`, Schema v2, `journal_mode = WAL`, `synchronous = NORMAL`, `busy_timeout = 2000`)
- **Phương pháp:** `1` lượt warm-up (`N = 20`) trên DB tách biệt; sau đó đo `5` vòng lặp độc lập tại mỗi mốc `N = 1, 10, 50, 200` cho **Per-row** (`autoCommit = true`, gọi `CharacterRepository.update()`) và **Batch WP-03** (`CharacterRepository.updateBatch(..., 50)`), đo bằng `System.nanoTime()` và đếm số transaction thực tế qua `Connection` proxy.

---

## 2. Kết quả Benchmark Định lượng (`1 / 10 / 50 / 200` rows — `mvn -q test`)

| Mốc `N` (rows) | Tx Per-row | Tx `updateBatch(50)` | Per-row `ms` (min / med / max) | Batch `ms` (min / med / max) | Cải thiện (median) |
|---:|---:|---:|---|---|---:|
| **1** | 1 | 1 | `3.503 / 4.826 / 15.665` | `3.251 / 3.473 / 5.498` | **`1.39x`** |
| **10** | 10 | 1 | `3.996 / 4.450 / 5.553` | `3.352 / 4.831 / 5.767` | **`0.92x`** *(WAL commit overhead ~4ms chi phối ở lô nhỏ)* |
| **50** | 50 | 1 | `5.997 / 7.432 / 8.141` | `4.390 / 5.098 / 5.382` | **`1.46x`** (`50x` ít transaction hơn) |
| **200** | 200 | 4 | `10.819 / 11.968 / 17.222` | `4.494 / 5.302 / 5.969` | **`2.26x`** (`50x` ít transaction hơn) |

- **Khớp dữ liệu:** `100%` dòng đọc lại từ SQLite sau cả 2 chế độ khớp chính xác toàn bộ cột cập nhật.

---

## 3. Vòng đời `PluginShutdown` & Toàn vẹn SQLite (`WP03-QA-10`, `Q10 B`)

- Suite [CharacterBatchBenchmarkAndLifecycleTest.java](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/src/test/java/com/ashenrealms/rpg/database/CharacterBatchBenchmarkAndLifecycleTest.java) (`qa10_pluginShutdownLifecycleAndSqliteIntegrityAcrossRestart`):
  - Khởi tạo `DatabaseManager` + `CharacterManager` + `ResourceManager`, nạp `60` nhân vật (`> 50` -> `2` chunks), thực hiện `selectRace`/`setTutorialCompleted`/`selectClass`/`addXpAsync` và `unloadPlayer` trên `5` nhân vật, gọi `PluginShutdown.stop(...)` -> `isClean() == true`, `0` exception.
  - Mở lại SQLite DB: `PRAGMA integrity_check` trả về **`ok`**, `60/60` nhân vật lưu đúng, `0` frame `ARCS` tồn đọng trong `character_recovery.log`.
  - Chạy restart sạch lần 2 -> `PluginShutdown.stop(...)` trả `isClean() == true` và `PRAGMA integrity_check` tiếp tục trả **`ok`**.

---

## 4. Tiền kiểm `WP05-S5-EX-01`, Static Scan & Maven (`655/655 PASS`)

| Kiểm tra | Kết quả |
|---|---|
| `mvn -q test` toàn repo | **`58` suites = `655/655 PASS`** (`653` trước S3 + `2` test S3 `qa09`/`qa10`, `0` fail, `0` error, `0` skip) |
| Giao `target/classes` vs `target/test-classes` | **`0`** đường dẫn trùng |
| Entry `*Test.class` trong `target/classes` | Đúng **3** ngoại lệ `WP05-S5-EX-01`: `ResourceRecoveryLog$TruncateActionForTest.class`, `TryLockActionForTest.class`, `WriteActionForTest.class` (**0** `*Test.class` mới từ `setShutdownStopHookForTest`) |
| Static scan (`import org.bukkit.`, `io.papermc.`, `Thread.sleep`, `System.currentTimeMillis`, `setQueryTimeout`) | **`0`** vi phạm |
| Đối chiếu `213/213` tệp nguồn/test/`pom.xml` với `post_wp03_s2_20261206_002747` | **`0`** sai lệch |
| SHA-256 test mới `CharacterBatchBenchmarkAndLifecycleTest.java` | `BE6D5B2D52ADB5048A9E29B5803164280441EEA219F977A992EC064B2CA2C280` |

**3/3 Artifact mốc `WP06-S5` khớp SHA-256 từng byte:**
- `target/AshenRPG.jar`: `943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`
- `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
- `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`
