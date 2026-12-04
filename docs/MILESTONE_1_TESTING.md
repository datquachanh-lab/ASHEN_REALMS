# MILESTONE 1 – TÀI LIỆU NGHIỆM THU CHÍNH THỨC TRÊN PAPER 1.21.4

Tài liệu này là cơ sở kiểm thử chính thức cho plugin **AshenRPG (`1.0.0-SNAPSHOT`)** trên **Paper 1.21.4 Build #232** với **Minecraft Java Edition Client `1.21.4`**.

---

## 1. Cấu hình & tài nguyên chuẩn cho máy kiểm thử

- **Giới hạn RAM bắt buộc:** `-Xms1G -Xmx2G` *(không dùng 6 GB vì RAM trống hệ thống ~2.55–2.77 GB khi Paper chạy)*.
- **Cấu hình mạng (`server/server.properties`):**
  ```properties
  server-ip=127.0.0.1
  server-port=25565
  online-mode=true
  ```
- **Địa chỉ kết nối Minecraft Client:** `localhost:25565` (phiên bản `1.21.4`).
- **Lệnh khởi chạy bằng Eclipse Temurin JDK 21:**
  ```powershell
  cd C:\Users\Admin\Desktop\ASHEN_REALMS\server
  & "C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot\bin\java.exe" -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui
  ```
- **Lệnh dừng server an toàn:** gõ `stop` trong console server.

---

## 2. Lộ trình nghiệm thu 5 giai đoạn (16 Test Cases)

### Giai đoạn 1 – Tạo nhân vật (TEST 01 – TEST 06)

#### TEST 01: Plugin khởi động thành công
- Kiểm tra console / `server\logs\latest.log`:
  - `AshenRPG v1.0.0-SNAPSHOT - Starting`
  - `SQLite database ready at ...\plugins\AshenRPG\ashen_realms.db (schema v1).`
  - `AshenRPG v1.0.0-SNAPSHOT enabled successfully.`
  - Không có exception / lỗi plugin.

#### TEST 02: Người chơi mới đăng nhập và mở Race Selection GUI
- Dùng Minecraft Client `1.21.4` kết nối tới `localhost:25565` bằng tài khoản chưa từng tạo nhân vật.
- Sau ~0.5 giây (10 ticks), GUI **`AshenRPG - Chọn Chủng Tộc`** tự động mở.
- Xác minh hiển thị đủ **7 chủng tộc** (`Human`, `High Elf`, `Dwarf`, `Drakari`, `Beastfolk`, `Umbrakin`, `Seraphim`) đúng tên, icon, quê hương, nội tại và kỹ năng chủng tộc.

#### TEST 03: Người chơi chọn Race hợp lệ
- Left-click hoặc Right-click chọn 1 trong 7 chủng tộc.
- GUI tự đóng, chat báo lưu thành công kèm tầng quê hương.
- Gõ `/ashen race` lần nữa → bị từ chối với thông báo đã chọn Chủng tộc trước đó.

#### TEST 04: Chặn chọn Class khi chưa hoàn thành hướng dẫn Tầng 1
- Ngay sau TEST 03 (khi `tutorial_completed = 0`), gõ `/ashen class`:
  - Hệ thống phải **chặn** mở GUI Class và báo: `Bạn phải hoàn thành hướng dẫn tại Tầng 1 (Valthera) trước khi chọn Class.`

#### TEST 05: Hoàn thành hướng dẫn Tầng 1 và chọn Class
- Trên console server (hoặc tài khoản có quyền `ashenrpg.admin`), chạy:
  ```text
  ashen admin tutorial <tên_người_chơi> true
  ```
- Người chơi gõ `/ashen class`:
  - GUI **`AshenRPG - Chọn Class`** mở với đủ **4 Class** (`Vanguard`, `Arcanist`, `Ranger`, `Warden`), đúng archetype, chỉ số chính, vai trò và 5 kỹ năng.
  - Chọn 1 Class → lưu thành công và khóa không cho chọn lại bằng `/ashen class`.

#### TEST 06: Dữ liệu được lưu chính xác vào SQLite
- Kiểm tra `server\plugins\AshenRPG\ashen_realms.db`:
  - Bảng `players` chứa đúng `uuid`, `race`, `player_class`, `level = 1`, `tutorial_completed = 1`.
  - Bảng `player_floors` chứa `unlocked_floors = '[1]'`, `completed_quests = '["floor_01_tutorial"]'`.
  - Bảng `schema_migrations` có `version = 1`.

---

### Giai đoạn 2 – Persistence (TEST 07 – TEST 10)

#### TEST 07: Người chơi thoát server
- Ngắt kết nối Minecraft Client khỏi server; kiểm tra console không báo lỗi khi `PlayerQuitEvent` dọn cache.

#### TEST 08: Server restart
- Gõ `stop` trên console → xác nhận log `AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`
- Khởi chạy lại server với `-Xms1G -Xmx2G` → xác nhận `schema v1` nạp lại sạch sẽ, không ghi đè database.

#### TEST 09 & TEST 10: Đăng nhập lại, không phải tạo lại & kiểm tra `/ashen profile`
- Đăng nhập lại vào `localhost:25565`:
  - Không tự động mở GUI tạo lại nhân vật.
  - Chat chào mừng hiển thị đúng `Race`, `Class`, `Level`.
- Gõ `/ashen profile`:
  - Hiển thị đầy đủ tên, UUID, Race, Class, Level, XP, Tầng hiện tại, Gold, trạng thái hướng dẫn Tầng 1, tài nguyên (`HP, MP, STA, Poise`) và chỉ số cơ bản (có nội tại Race).

---

### Giai đoạn 3 – Quyền quản trị (TEST 11 – TEST 12)

#### TEST 11: Tài khoản thường bị từ chối `/ashen admin`
- Với tài khoản không phải OP và không có quyền `ashenrpg.admin`, gõ `/ashen admin` hoặc `/ashen admin help` → bị từ chối với thông báo thiếu quyền.

#### TEST 12: Admin sử dụng lệnh quản trị hợp lệ
- Cấp OP hoặc dùng console thực hiện:
  - `/ashen admin help`
  - `/ashen admin info <player>`
  - `/ashen admin setlevel <player> 5` (thử `5000` hoặc `abc` → bị từ chối)
  - `/ashen admin reset <player>` → nhận nhắc xác nhận 30 giây, chỉ xóa khi gõ `/ashen admin reset <player> confirm` *(chỉ test `reset` trên tài khoản thử nghiệm hoặc sau khi đã backup DB)*.

---

### Giai đoạn 4 – Đồng thời và bảo mật (TEST 13 – TEST 14)

#### TEST 13: Hai người chơi tạo nhân vật đồng thời
- Dùng 2 tài khoản Minecraft `1.21.4` kết nối cùng lúc vào `localhost:25565` và chọn Race → cả 2 lưu thành công vào 2 dòng `uuid` riêng biệt trong SQLite.

#### TEST 14: Chống thao tác GUI bất hợp lệ
- Khi mở GUI Race hoặc Class, thử:
  - Shift-click, nhấn phím số `1–9` (hotbar swap), double-click, nhấn `F` (swap offhand), nhấn `Q` (drop), kéo thả (`drag`) item, và click liên tục nhiều lần.
- Xác nhận: không lấy/tráo được item nào, không tạo giao dịch ghi trùng trong SQLite.

---

### Giai đoạn 5 – Độ bền dữ liệu (TEST 15 – TEST 16)

#### TEST 15: Database gặp lỗi (BẮT BUỘC dùng môi trường kiểm thử riêng)
- **Tuyệt đối không thử trực tiếp trên database nhân vật thật.**
- Trước khi thử:
  1. Dừng server an toàn bằng `stop`.
  2. Sao lưu database thật sang `backups/`:
     ```powershell
     $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
     Copy-Item "server\plugins\AshenRPG\ashen_realms.db" "backups\ashen_realms_$stamp.db"
     ```
  3. Đổi tạm `database.file` trong `server\plugins\AshenRPG\config.yml` trỏ vào một đường dẫn thư mục không hợp lệ (hoặc tên file trong thư mục chỉ đọc), khởi động server để xác minh `AshenRPG` ghi log lỗi rõ ràng và tự vô hiệu hóa sạch sẽ (`disablePlugin`) mà **không** làm crash Paper Server.
  4. Khôi phục lại `config.yml` trỏ về `ashen_realms.db` sau khi test xong.

#### TEST 16: Plugin shutdown và bảo toàn dữ liệu
- Thực hiện cập nhật dữ liệu (chọn Race/Class hoặc `ashen admin setlevel`), ngay sau đó gõ `stop` để tắt server → bật lại server kiểm tra `ashen_realms.db` và `/ashen profile` để xác nhận dữ liệu vẫn được bảo toàn đầy đủ.
