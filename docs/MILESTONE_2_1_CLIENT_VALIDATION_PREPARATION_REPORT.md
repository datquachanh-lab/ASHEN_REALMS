# MILESTONE 2.1 – CLIENT VALIDATION PREPARATION REPORT

**Dự án:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.1 – Stat Foundation + Resource Foundation (SQLite Schema v2, Option A)  
**Ngày:** 2026-12-02  

---

## 1. Preflight

| Hạng mục | Kết quả | Chi tiết |
|---|---|---|
| Paper 1.21.4 | **PASS** | `test_runtime_server/paper-1.21.4.jar` (`1.21.4-232-12d8fe0`) |
| JDK 21 | **PASS** | `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot\bin\java.exe` (`21.0.13.1`) |
| Plugin JAR SHA-256 | **PASS** | `test_runtime_server/plugins/AshenRPG.jar` = `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` |
| Database schema | **PASS** | `v2` (`PRAGMA integrity_check = ok`) |
| Port `25566` | **PASS** | Độc lập, không xung đột với live server |
| Live server (`server/`) | **UNTOUCHED** | `server/plugins/AshenRPG.jar` = `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |

---

## 2. Database Snapshot & Backup

- **Test DB:** `c:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\ashen_realms.db`
  - **File size:** `61,440 bytes`
  - **SHA-256 (pre-client):** `ECE6A54551FF11C3A9236E9D04E5DADC04C8CBF2DB27CD9EAF0D33D7043930C1`
  - **Schema version:** `2`
  - **`PRAGMA integrity_check`:** `ok`
  - **Row counts trước test:** `players = 0`, `character_resources = 0`
- **Backup DB:** `c:\Users\Admin\Desktop\ASHEN_REALMS\backups\test_runtime_pre_client\ashen_realms.db`
  - **SHA-256:** `ECE6A54551FF11C3A9236E9D04E5DADC04C8CBF2DB27CD9EAF0D33D7043930C1` (`BACKUP_MATCH = True`)

---

## 3. Server Status

- **Trạng thái:** **`RUNNING`** (daemon task `task-1356`, PID `25212`)
- **Bind Address:** `127.0.0.1:25566` (`online-mode=false`, chỉ chấp nhận local loopback)
- **Plugin Enable Log:**
  - `SQLite database ready at C:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\ashen_realms.db (schema v2).`
  - `Stat & Resource Foundation initialized (policy: CLAMP_CURRENT, dirty-save-interval: 30s).`
  - `AshenRPG v1.0.0-SNAPSHOT enabled successfully.`
  - `Done (11.705s)!` — **0** lỗi/exception.

---

## 4. Client Connection Instructions

1. Mở **Minecraft Java Edition 1.21.4**.
2. Chọn **Multiplayer → Direct Connection** (hoặc Add Server).
3. Nhập địa chỉ: **`127.0.0.1:25566`** *(lưu ý dùng cổng `25566`, KHÔNG phải `25565`)*.
4. Vì `online-mode=false` trên server test, bạn có thể dùng hai tên người chơi khác nhau (ví dụ `TestPlayerA` và `TestPlayerB`) để tạo 2 UUID tách biệt cho **TEST E**.

---

## 5. TEST D Checklist – Resource Restore (1 Client)

| Bước | Thao tác người dùng | Xác minh |
|---|---|---|
| 1. Login & Chọn Race | Kết nối `127.0.0.1:25566` bằng Client A, chọn Race trong GUI | Chạy `/ashen profile` ghi lại UUID và HP/MP/STA/Poise ban đầu (Baseline) |
| 2. Thay đổi resource | Thực hiện thao tác gameplay bình thường (hoặc `/ashen admin resource <player> consume <hp\|mp\|sta\|poise> <amount>` nếu đã cấp OP) | Chạy `/ashen profile` (và dùng `/ashen admin resource ... restore ...` để kiểm tra phục hồi theo thiết kế) |
| 3. Logout | Ngắt kết nối (Disconnect) | Báo lại để kiểm tra log save & DB |
| 4. Reconnect | Đăng nhập lại bằng đúng Client A | Chạy `/ashen profile` đối chiếu đúng giá trị trước logout (không hồi đầy tự động) |
| 5. Restart server | Yêu cầu restart server test | Server `stop` sạch và khởi động lại |
| 6. Login sau restart | Đăng nhập lại bằng Client A | Chạy `/ashen profile` đối chiếu đúng giá trị sau restart |

---

## 6. TEST E Checklist – Multi-player Isolation (2 Clients)

| Bước | Thao tác người dùng | Xác minh |
|---|---|---|
| 1. Hai client login | Kết nối đồng thời **Client A** và **Client B** (2 tên/UUID khác nhau) | Mỗi người chọn Race, chạy `/ashen profile` ghi lại UUID & resource riêng |
| 2. Thay đổi độc lập | A và B tiêu hao/hồi các loại resource với giá trị khác nhau | Chạy `/ashen profile` trên cả hai: giá trị của A và B tách biệt hoàn toàn |
| 3. Logout A, giữ B online | A thoát server trong khi B vẫn online và tiếp tục thao tác | A đăng nhập lại; kiểm tra A và B không bị ghi đè/nhiễm chéo dữ liệu |
| 4. Hoạt động gần đồng thời | A và B thao tác resource gần cùng thời điểm | Đối chiếu `/ashen profile` của cả hai |
| 5. Restart & kiểm chứng | Yêu cầu restart server test, sau đó A và B cùng đăng nhập lại | Đối chiếu resource của từng UUID khớp snapshot trước restart |

---

## 7. Log Locations

- **Test Server Live Console / Log:** `c:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\logs\latest.log`
- **Daemon Task Output:** `C:\Users\Admin\.gemini\antigravity\brain\8082e17d-6028-4fd8-9cbb-30475ad1fd88\.system_generated\tasks\task-1356.log`
- **Test DB:** `c:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\ashen_realms.db`
- **Recovery Log (nếu phát sinh):** `c:\Users\Admin\Desktop\ASHEN_REALMS\test_runtime_server\plugins\AshenRPG\resource_recovery.log`

---

## 8. Known Limitations

- Server test hiện ở trạng thái sạch (`players = 0`, `character_resources = 0`); chưa có dữ liệu nhân vật cho tới khi client đăng nhập và chọn Race.
- TEST E bắt buộc phải có **2 client với 2 UUID khác nhau** cùng kết nối.
- Không tự ý deploy lên `server/` live; Milestone 2.1 chưa được đóng.

---

## Final Decision

### **`READY FOR USER CLIENT VALIDATION`**
