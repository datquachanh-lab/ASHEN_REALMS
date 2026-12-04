# PAPER 1.21.4 TEST SERVER SETUP – ASHEN REALMS

Tài liệu thiết lập môi trường **Paper 1.21.4 Test Server** riêng biệt phục vụ nghiệm thu Milestone 1 cho plugin **AshenRPG**.

> **Lưu ý:** Đây là môi trường Development/Testing cục bộ (`localhost:25565`), không mở port Internet và không dùng cho production.

---

## 1. Thông tin kỹ thuật

| Thành phần | Giá trị |
|---|---|
| **Paper Version & Build** | Paper `1.21.4` – Build `#232` (`STABLE`) |
| **Nguồn tải chính thức** | `https://fill-data.papermc.io/v1/objects/5ee4f542f628a14c644410b08c94ea42e772ef4d29fe92973636b6813d4eaffc/paper-1.21.4-232.jar` |
| **SHA-256** | `5ee4f542f628a14c644410b08c94ea42e772ef4d29fe92973636b6813d4eaffc` |
| **Java Version** | Eclipse Temurin JDK `21.0.13.1` (LTS) |
| **Server Directory** | `C:\Users\Admin\Desktop\ASHEN_REALMS\server\` |
| **Plugin & Version** | `AshenRPG` `1.0.0-SNAPSHOT` (`server/plugins/AshenRPG.jar`) |

---

## 2. Cấu hình `server.properties`

File: `server/server.properties`

```properties
server-port=25565
max-players=10
view-distance=6
simulation-distance=4
online-mode=true
difficulty=normal
gamemode=survival
pvp=true
enable-command-block=false
motd=ASHEN REALMS - Milestone 1 Test Server (Paper 1.21.4)
```

---

## 3. Bước thủ công bắt buộc: Chấp nhận Mojang EULA

Server Paper **không được phép** tự động chấp nhận EULA thay người dùng. Trước khi khởi chạy lần đầu:

1. Đọc Điều khoản sử dụng Minecraft EULA tại: `https://aka.ms/MinecraftEULA`
2. Tạo (hoặc chỉnh sửa) file `C:\Users\Admin\Desktop\ASHEN_REALMS\server\eula.txt` với nội dung:
   ```properties
   eula=true
   ```

---

## 4. Lệnh khởi chạy & dừng server an toàn

- **Working directory:** `C:\Users\Admin\Desktop\ASHEN_REALMS\server`
- **Mức RAM đề xuất ban đầu** (phù hợp với ~3.08 GB RAM trống ghi nhận trên máy): `-Xms1G -Xmx2G`

Khởi chạy bằng Java 21:

```powershell
cd C:\Users\Admin\Desktop\ASHEN_REALMS\server
java -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui
```

Dừng server an toàn (để `AshenRPG.onDisable()` flush toàn bộ dữ liệu và đóng SQLite sạch sẽ):

```text
stop
```

> Tuyệt đối không tắt console đột ngột bằng dấu `X` khi đang có thao tác ghi database.

---

## 5. Cách xem log & backup database

- **Xem log realtime:** Theo dõi trực tiếp trên cửa sổ console server hoặc đọc file `server/logs/latest.log`.
- **Backup SQLite database** (nên thực hiện trước khi nâng cấp plugin hoặc test thay đổi lớn):
  ```powershell
  $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
  Copy-Item "server\plugins\AshenRPG\ashen_realms.db" "backups\ashen_realms_$stamp.db"
  ```

---

## 6. Kiểm thử plugin

- Địa chỉ kết nối từ Minecraft Client `1.21.4`: `localhost:25565`
- Thực hiện đầy đủ **16 kịch bản kiểm thử** theo hướng dẫn tại [MILESTONE_1_TESTING.md](MILESTONE_1_TESTING.md).
- Sau khi kiểm thử thực tế, ghi nhận kết quả vào `docs/MILESTONE_1_PAPER_ACCEPTANCE_REPORT.md`.
