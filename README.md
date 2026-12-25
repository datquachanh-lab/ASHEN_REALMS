# ASHEN REALMS · The Eternal Tower

**Summit141 · Đang phát triển M6 · RELEASE HOLD**

[Bàn giao cho Antigravity](BAN_GIAO_ANTIGRAVITY_SUMMIT141.md) · [Tiến độ](PROJECT_REVIEW.md) · [Kết quả kiểm thử](review/m4/OPEN141.md)

Sân mini-boss mở, Guardian cần hoàn thành bước nhiệm vụ thứ tư. Đã đối chiếu ví và thưởng Warden offline. 386/386 ca tập trung và 2.239/2.239 ca hồi quy đạt. Bản 141 chưa chạy Paper hoặc client.

### Các mốc trước

[Khởi đầu Valthera](review/m4/TOWER_JOURNEY.md) · 56 tổ hợp từ tạo nhân vật đến vũ khí T2, kiểm offline bằng Core 93.

[Danh vọng phe phái](review/m4/REPUTATION.md) · `/ashen reputation` xem tiến độ cá nhân. `/ashen guild reputation` xem tổng của bang.

[Quyền đọc bảng theo phiên](review/m4/DIRECTORY92.md) · 2.102 ca hồi quy offline đạt. 945 thẻ tổng hợp khớp qua bộ phân tích PlaceholderAPI. Chưa đo hiển thị trên client.

[Bảng người chơi M6](review/m4/DIRECTORY91.md) · TAB và PlaceholderAPI đã bật trên localhost. Chưa kiểm với người chơi. Kiểm log chưa đạt do thiếu danh sách kiểm tra mã độc khi chạy offline.

[Xác thực khi tải hồ sơ](review/m4/AUTH90.md) · 2.099 ca hồi quy offline đạt. Hai lượt Paper localhost dừng sạch. Chưa kiểm đăng nhập và hiển thị minimap trên client.

[Thông báo chat và danh vọng bang](review/m4/CHAT87.md) · [Mẫu chat ngoại tuyến](review/m4/chat87.html) · [AuthMe và bản đồ tròn](review/m4/COMPASS88.md). Đã chạy thử plugin trên localhost không người chơi. Chưa xác minh đăng nhập hay hiển thị qua Minecraft.

[Gói thử Summit85](review/m5/SUMMIT85.md) · Dùng lại chín thế giới Summit82. Bản cập nhật riêng chỉ chứa Core 85 và thông tin đối chiếu. [Kết quả Paper không có người chơi](review/m5/summit85-paper.json).

[Bảng trang bị](review/m4/DISPLAY.md) · Gõ `/ashen profile gear` hoặc nhấp phải chân dung trên hồ sơ có pack. Xem bảy vị trí, độ bền, Rune và mốc bộ. Đã kiểm [2.086 ca offline](review/m4/gear85.json) và [98 thẻ trên Paper](review/m4/gear85-paper.json) với dữ liệu thử, chưa mở client.

[Client QA83 · Antigravity](review/m4/QA83_CLIENT_PROGRESS.md) · Đã kiểm hai người cùng săn, tổ đội, kho bang, trao đổi và chợ trong phạm vi báo cáo. [Core 84](review/m4/QA84_RECOVERY.md) xử lý đăng nhập tay không sau khi rơi kiếm có biên nhận và giảm phát lại gói skin. [2.082/2.082 ca offline](review/m4/recovery84.json). Chưa kiểm bản sửa bằng client.

[Hội đồng Elarion](review/m4/COUNCIL.md) · Xem trước tác dụng của từng kết cục bằng `/ashen quest` hoặc nhấp phải tại bục. Sau bỏ phiếu, chỉ báo hiệu ứng đang áp dụng khi đã xác minh. [2.074/2.074 ca offline](review/m4/council-guide83.json). Gói thử Summit82 vẫn dùng Core 82.

[Summit82](review/m5/SUMMIT82.md) · Một gói QA cho chín thế giới, Core 82, ngoại hình và bốn kết cục. Paper đã kiểm 17 bục và khôi phục từng kết cục sau restart trên bốn bản sao với hồ sơ tổng hợp. Chưa kiểm gameplay bằng client.

[Bang hội](review/m4/GUILD.md) · Bang chủ cần xác nhận riêng khi giải tán. Kiểm lại thành viên và tồn kho trong giao dịch. Core 82 đạt [2.070/2.070 ca offline](review/m4/guild-closure82.json), chưa chạy Paper hoặc client.

[Tổ đội](review/m4/PARTY.md) · Chuyển đội trưởng bằng `/ashen party promote <tên>`, mời thành viên ra bằng `/ashen party kick <tên>`. Core 81 đạt 2.063/2.063 ca offline. [Paper với đội mô phỏng](review/m4/party-leadership81-paper.json) chặn cả 70 tổ hợp có người xếp hàng Guardian. Chưa kiểm bằng người chơi thật. Gói Summit80 vẫn dùng Core 80.

[Ngoại hình Summit80](review/m5/SUMMIT80.md#ngoại-hình-tùy-chọn) · Đã đối chiếu 161 model quái với Core, 23 mẫu riêng cho mỗi tầng. Hai gói tài nguyên không trùng đường dẫn khi kiểm tra offline.

[Tổng quan mới nhất](PROJECT_REVIEW.md) · [Gói dữ liệu chín thế giới cho sandbox](review/m5/SUMMIT80.md) · [Lò Rèn sau nâng hụt](review/m4/NEXUS.md) · [Hướng dẫn kiếm đá T1](review/m4/HUNTING_ATLAS.md)

Core Townwalk80 đạt 2.057/2.057 kiểm thử hồi quy offline. [Paper đã nạp và khởi động lại Summit80](review/m5/summit80-paper.json) với hai gói tài nguyên trên localhost, không có người chơi. Chưa kiểm hiển thị trong game. GitHub lưu mã, địa hình và tài liệu. JAR cùng metadata Paper của chín thế giới cần lấy từ bộ nhớ cục bộ.

### Mốc lịch sử Townwalk45

[Dẫn đường tại Nexus](review/m5/summit05/README.md#dẫn-đường-tới-cổng-từ-nexus) · Dùng `/ashen tower 1` đến `/ashen tower 7` để tìm cổng tầng cụ thể. Đạt 99/99 ca tập trung và 1.996/1.996 ca hồi quy. Paper kiểm 63 lựa chọn và tám đường đến cổng, chưa kiểm client thật.

[Chợ Nexus](review/m4/AUCTION.md) và [kho bang](review/m4/GUILD.md) đóng các phiếu chưa xác nhận khi người chơi đổi thế giới, chết hoặc thoát. Đạt 75/75 ca tập trung và 1.993/1.993 ca hồi quy. Đã kiểm 12 tổ hợp trên Paper với phiên mô phỏng.

[Trao đổi trực tiếp](review/m4/TRADE.md) · Đề nghị chưa đủ xác nhận được hủy khi một bên đổi thế giới, chết hoặc thoát. Đạt 69/69 ca tập trung và 1.987/1.987 ca hồi quy. Đã kiểm số dư và biên nhận trên Paper với phiên mô phỏng.

[Tiến độ toàn dự án](PROJECT_REVIEW.md) · [Quái và bãi săn M4](review/m4/README.md) · [Bản đồ chín thế giới M5](review/m5/summit05/README.md) · [Tổ đội M6](review/m4/PARTY.md)

Người chơi có thể dùng `/ashen party endless` để báo chặng Tháp Vô Tận và `/ashen party list` để so chặng trước khi đăng ký. Bản Townwalk42 đạt 325/325 ca tập trung và 1.982/1.982 ca hồi quy ngoại tuyến. Trên [bản sao dữ liệu mùa](review/m4/party-stage-readback.json), 11 cặp cùng chặng và 10 cặp khác chặng cho kết quả đúng.

Chưa kiểm hai lệnh này với tổ đội người chơi thật. Kiểm thử tải 100 người, xác thực công khai và triển khai production vẫn chờ phê duyệt.

> [Thiết kế gameplay V2](ASHEN_REALMS_MASTER_GAME_DESIGN_V2.md) · Trạng thái từng cơ chế, quyết định còn mở và bằng chứng sandbox

### Trang bị và giao diện · RELEASE HOLD

[Báo cáo hiện hành](SCALE_04B_PROGRESS.md) · [Hướng dẫn giao diện](ui/royal/README.md) · [Đối chiếu mũ đã lưu](review/scale-04b/jb/result.json)

| Mục | Xem trước HTML sau khi tải về | Kiểm tra trên Paper |
|---|---|---|
| Chỉ số khi rê chuột | [Đại kiếm T2 và T3](review/scale-04b/ix/preview.html) | [Hai vật phẩm đã lưu](review/scale-04b/ix/result.json) · [84 mẫu](review/scale-04b/iw/result.json) |
| Khảm rune | [Bảy trạng thái](review/scale-04b/iy/preview.html) | [Bảng rune](review/scale-04b/iy/result.json) · [Nút xác nhận](review/scale-04b/iz/result.json) |
| Rèn và nâng bậc | [Chọn món, độ hiếm và bậc](review/scale-04b/ja/preview.html) | [18 bản vẽ](review/scale-04b/iu/result.json) · [756 bảng nâng bậc](review/scale-04b/ja/result.json) |

Các bảng trên được kiểm trong bộ nhớ Paper. Trải nghiệm rê chuột trên client với bản mới còn chờ xác minh. [Hồ sơ tên dài](review/scale-04b/ij-name.png) · [Ẩn dòng tài nguyên sau bảng lớn](review/scale-04b/is.json).

> [IR · Đăng nhập lại và tháo mũ T1](SCALE_04B_PROGRESS.md) · [Ảnh và đối soát](review/scale-04b/ir/) · PASS trong mẫu QARanger · RELEASE HOLD

> [IQ · Hồ sơ, Lò Rèn và mũ T1 trên Minecraft](SCALE_04B_PROGRESS.md) · [Ảnh và bằng chứng](review/scale-04b/iq/client/) · PARTIAL · RELEASE HOLD

> [II · Kiểm tra 90 ô trên Paper](SCALE_04B_PROGRESS.md) · [Bằng chứng](review/scale-04b/ii/result.json) · Client NOT_RUN · RELEASE HOLD

> [IH · Mũ Sentinel và tooltip](SCALE_04B_PROGRESS.md) · [Plugin thử riêng](ui/royal/panel-view/) · Client PARTIAL · RELEASE HOLD

> [IG · Chỉ số và trần HP của mũ Sentinel](SCALE_04B_PROGRESS.md) · [Số đo offline](review/scale-04b/ig/result.json) · Paper NOT_RUN

> [IF · Xác nhận giáp đã mặc](SCALE_04B_PROGRESS.md) · [Kết quả offline](review/scale-04b/if.json) · Paper NOT_RUN

> [IE · Rèn và giao mũ T1](SCALE_04B_PROGRESS.md) · [Ảnh giao dịch](review/scale-04b/ie-delivered.png) · [Tooltip còn lộ](review/scale-04b/ie-hover.png)

> [ID · Đối chiếu sáu thẻ Lò rèn](SCALE_04B_PROGRESS.md) · [Hướng dẫn trang bị](review/scale-04b/id-help.png) · [Pack Guide](ui/royal/README.md) · RELEASE HOLD

> [IB · Bản vẽ Lò rèn](SCALE_04B_PROGRESS.md) · [Trước khi chọn](review/scale-04b/ib-preview.png) · [Đã chọn](review/scale-04b/ib-selected.png)

> [IA · Hồ sơ và Lò rèn trên Minecraft](SCALE_04B_PROGRESS.md) · [Hồ sơ](review/scale-04b/ia-profile.png) · [Lò rèn](review/scale-04b/ia-smith.png) · RELEASE HOLD

> [Lịch sử HZ · Bảng lớn 960 × 480](SCALE_04B_PROGRESS.md) · [Lỗi tooltip trước IA](review/scale-04b/hz-smith-hover.png) · RELEASE HOLD

> [HY · Hồ sơ và Lò Rèn không hiện lưới túi](SCALE_04B_PROGRESS.md) · [Hồ sơ](review/scale-04b/hy-profile.png) · [Lò Rèn](review/scale-04b/hy-smith.png) · RELEASE HOLD

> [HV · Kiểm tra trong Minecraft](SCALE_04B_PROGRESS.md) · [Ảnh hồ sơ](review/scale-04b/hv-profile.png) · [Pack Journal](ui/royal/AshenRoyalJournal.zip) · RELEASE HOLD

> [HT · Xem từng lần trúng](ui/royal/README.md) · [62 cảnh ngoại tuyến](review/scale-04b/ht.json) · RELEASE HOLD
> [HS · Tín hiệu trúng đòn](ui/royal/README.md) · [1.379/1.379 ngoại tuyến](review/scale-04b/hs.json) · Chưa đo trên client · RELEASE HOLD
> [HR · Giá kỹ năng theo cấp](ui/royal/README.md) · [1.371/1.371 ngoại tuyến](review/scale-04b/hr.json) · 588 lượt thi triển trên 28 tổ hợp · RELEASE HOLD
> [HQ · 25 biểu tượng Lò Rèn](ui/royal/README.md) · [1.342/1.342 ngoại tuyến](review/scale-04b/hq.json) · Chưa chạy client · RELEASE HOLD
> [HP · Giao diện Hoàng Gia và 31 hiệu ứng](ui/royal/README.md) · [Xem trước](ui/royal/Preview.html) · 1.338/1.338 offline · Chưa chạy client · RELEASE HOLD
> [HM–HN · Ảnh nghiệm thu và giới hạn](SCALE_04B_PROGRESS.md) · [Sổ kỹ năng](review/scale-04b/hm-skills.png) · [Lò Rèn](review/scale-04b/hm-gold.png) · [Hồ sơ](review/scale-04b/hm-defense.png) · 1.335/1.335 ngoại tuyến · RELEASE HOLD
> [HL · Mô tả 31 kỹ năng và xử lý nhấp chuột](SCALE_04B_PROGRESS.md) · 1.334/1.334 ngoại tuyến · Chờ kiểm trên Paper · RELEASE HOLD
> [HK · Sổ kỹ năng tương tác](review/scale-04b/skills.html) · Tải HTML và mở ngoại tuyến để xem 31 tín hiệu thi triển.
> [HI · Sổ kỹ năng, hồ sơ, Lò Rèn và hiệu ứng](SCALE_04B_PROGRESS.md) · 1.332/1.332 ngoại tuyến · RELEASE HOLD
> [HG–HH · 27 biểu tượng kỹ năng Vanilla](SCALE_04B_PROGRESS.md) · 1.329/1.329 ngoại tuyến · [Seraphim Ranger trong Minecraft](review/scale-04b/hh-ready.png) · RELEASE HOLD
> [HF · Menu trên Paper và thanh kỹ năng Seraphim Ranger](SCALE_04B_PROGRESS.md) · 56 mô tả ItemStack · 1 nhân vật thật trong sandbox · RELEASE HOLD
> [HE · Thanh kỹ năng theo tộc và lớp](SCALE_04B_PROGRESS.md) · 28 tổ hợp đối chiếu ngoại tuyến · 1.326/1.326 kiểm thử · RELEASE HOLD
> [HC–HD · Xem giá rèn trước khi chọn lớp](SCALE_04B_PROGRESS.md) · 1.297/1.297 ngoại tuyến · Đã kiểm tra 4 lớp và quyền Thợ Rèn trên Paper · RELEASE HOLD
> [HB · Giá rèn đã kiểm trên Paper cho đủ bốn lớp qua HA và HB](SCALE_04B_PROGRESS.md) · Ba lớp thiếu 5–15 vàng sau tập luyện · RELEASE HOLD
> [GZ–HA · Tra vũ khí Tầng 1 theo lớp](SCALE_04B_PROGRESS.md) · `/ashen blacksmith cost` · 1.290/1.290 ngoại tuyến · RELEASE HOLD
> [GY · Heavy Strike khi đổi phiên giữa tick](SCALE_04B_PROGRESS.md) · 1.285/1.285 ngoại tuyến · ADM-03 vẫn PARTIAL · RELEASE HOLD
> [GW–GX · Phân biệt trượt có tính phí và thiếu nguyên liệu](SCALE_04B_PROGRESS.md) · 1.283/1.283 ngoại tuyến · [Ảnh Minecraft](review/scale-04b/gx-rejected.png) · RELEASE HOLD
> [GR–GU · Xem trước chỉ số tại Thợ Rèn](SCALE_04B_PROGRESS.md) · 1.278/1.278 ngoại tuyến · [Ảnh Minecraft](review/scale-04b/gu-preview.png) · RELEASE HOLD
> [GO–GP · Nhân vật mới tập luyện, rèn và trang bị Greatsword T1](SCALE_04B_PROGRESS.md) · 1.272/1.272 ngoại tuyến · Thưởng sandbox mặc định tắt · RELEASE HOLD
> [GB · Iron Wall sau khi vào lại](SCALE_04B_PROGRESS.md) · Giữ 68/90 MP và hồi chiêu theo mốc cũ · 2 ảnh F2 · RELEASE HOLD
> [FY và FZ · Vào lại nhanh](SCALE_04B_PROGRESS.md) · 1.250/1.250 ngoại tuyến · Đã sửa lỗi hồi sớm trong mẫu Paper sau trúng đòn · RELEASE HOLD
> [FU · Đổi giáp và đăng nhập lại](SCALE_04B_PROGRESS.md) · 1.242/1.242 ngoại tuyến · Paper đạt trong mẫu hai phiên cách nhau 19,123 giây
> [FS · Iron Wall và Heavy Strike trên Paper](SCALE_04B_PROGRESS.md) · Cờ giao tranh đúng 120 tick mỗi lần · 35/38 ca Vanguard đạt, 3 ca còn thiếu bằng chứng · RELEASE HOLD

> [FO/FP · Hồi STA sau né đã kiểm trên Paper](SCALE_04B_PROGRESS.md) · 1.233/1.233 offline · Mặc định tắt · RELEASE HOLD

> [FN · Hồi tài nguyên](SCALE_04B_PROGRESS.md) · 1.224/1.224 offline · Chỉ kiểm bộ tính, chưa bật trên Paper · RELEASE HOLD

> [FL · Bài tập Valthera thử nghiệm](SCALE_04B_PROGRESS.md) · 1.209/1.209 offline · Mặc định tắt · [FM · Đã mở lại menu lớp sau restart trên Paper](review/scale-04b/fm-rejoin.png) · RELEASE HOLD

> [FI · Bảo toàn tiến độ hướng dẫn](SCALE_04B_PROGRESS.md) · 1.191/1.191 offline · FJ/FK đạt phạm vi lệnh và GUI trên Paper · RELEASE HOLD

> **[Tổng quan dự án và ba câu hỏi rà soát](PROJECT_REVIEW.md)** · [Ma trận Vanguard](review/scale-04b/MATRIX.md) · 35 PASS, 3 PARTIAL qua nhiều bản sandbox.

> **[Tiến độ hiện tại · 16/12/2026 · SCALE-04B DX và DZ](SCALE_04B_PROGRESS.md)** · RELEASE HOLD. Phần dưới lưu kết quả lịch sử.

> **[SCALE-04B progress and QA / Tien do kiem thu](SCALE_04B_REVIEW.md)** (15-12-2026) - RELEASE HOLD

# ASHEN REALMS: THE ETERNAL TOWER

**[Đọc tiến độ và bằng chứng kiểm thử ngày 13/12/2026](PROJECT_REVIEW.md)** · Nhánh rà soát R4 HD. Bản Maven tắt R4 theo mặc định. Bản thử xử lý trùng ô Split01 nằm riêng trong [hồ sơ thử nghiệm](review/r4-hd/split01/QA.md).

Dự án Minecraft MMORPG – High Fantasy – Soulslike chạy trên **Paper 1.21.4**, sử dụng **Java 21**, **Apache Maven 3.10.2**, **SQLite** và plugin lõi **AshenRPG**.

> Tài liệu thiết kế tổng thể gốc: [MASTER_BLUEPRINT.md](MASTER_BLUEPRINT.md) (không chỉnh sửa trực tiếp khi triển khai code).

## 1. Cấu trúc thư mục

```text
ASHEN_REALMS/
├── docs/                        # Tài liệu thiết lập và lộ trình phát triển
│   ├── PROJECT_SETUP.md
│   └── DEVELOPMENT_ROADMAP.md
├── plugins/                     # Nơi lưu trữ plugin JAR triển khai (chỉ copy khi được xác nhận)
├── server/                      # Thư mục chạy Paper 1.21.4 server kiểm thử
├── backups/                     # Bản sao lưu dữ liệu / database
├── build/                       # Thư mục phục vụ đóng gói bổ sung
├── src/
│   ├── main/
│   │   ├── java/com/ashenrealms/rpg/
│   │   │   └── AshenRPG.java    # Entry point tối thiểu của plugin
│   │   └── resources/
│   │       └── plugin.yml       # Metadata plugin Paper 1.21.4
│   └── test/
│       └── java/com/ashenrealms/rpg/
│           └── AshenRPGTest.java
├── MASTER_BLUEPRINT.md          # Tài liệu kiến trúc và thiết kế gốc
├── pom.xml                      # Cấu hình Maven build & Shade SQLite JDBC
├── README.md
└── .gitignore
```

## 2. Yêu cầu môi trường

- **JDK**: Eclipse Temurin JDK 21
- **Build Tool**: Apache Maven 3.10.2
- **Minecraft Server**: Paper 1.21.4
- **Git**: Khuyến nghị cài đặt để quản lý phiên bản (xem [docs/PROJECT_SETUP.md](docs/PROJECT_SETUP.md))

## 3. Cách build plugin

Mở terminal tại thư mục gốc `ASHEN_REALMS/` và chạy:

```powershell
mvn clean package
```

Sau khi build thành công, file plugin nằm tại:

- `target/AshenRPG.jar`

> Lưu ý: `pom.xml` khai báo `paper-api` ở scope `provided` (không đóng gói vào JAR) và đóng gói `sqlite-jdbc` bằng `maven-shade-plugin` kèm `ServicesResourceTransformer` để giữ nguyên driver `META-INF/services/java.sql.Driver`.

## 4. Cách cài đặt plugin

1. Chuẩn bị server Paper 1.21.4 trong thư mục `server/` (đảm bảo đã có `server/plugins/`).
2. Sao chép file build mới nhất vào thư mục plugins của server (không tự động ghi đè plugin đang chạy khi server chưa dừng):

```powershell
Copy-Item "target\AshenRPG.jar" "server\plugins\AshenRPG.jar"
```

*(Hoặc copy sang `plugins\AshenRPG.jar` nếu dùng thư mục `plugins/` dùng chung theo cấu hình server của bạn.)*

## 5. Cách chạy server kiểm thử

Di chuyển vào thư mục `server/` và khởi chạy Paper 1.21.4 bằng Java 21 (khuyến nghị 6 GB RAM theo `MASTER_BLUEPRINT.md`):

```powershell
cd server
java -Xms6G -Xmx6G -jar paper-1.21.4.jar --nogui
```

Nếu chạy lần đầu:
1. Server sẽ tạo `eula.txt` và dừng lại.
2. Mở `server/eula.txt`, đổi `eula=false` thành `eula=true`.
3. Chạy lại lệnh khởi động server ở trên.

Để tắt server an toàn (để kiểm tra `onDisable` và giải phóng tài nguyên), gõ lệnh trong console server:

```text
stop
```

## 6. Cách kiểm tra log

Kiểm tra trực tiếp trên console server hoặc đọc file log tại `server/logs/latest.log`:

1. **Khi bật plugin (`onEnable`)**, tìm các dòng log tương tự:
   ```text
   [AshenRPG] ========================================
   [AshenRPG]   AshenRPG v1.0.0-SNAPSHOT - Starting
   [AshenRPG]   Project : ASHEN REALMS: THE ETERNAL TOWER
   [AshenRPG]   Server  : 1.21.4-...
   [AshenRPG]   Java    : 21...
   [AshenRPG] ========================================
   [AshenRPG] AshenRPG v1.0.0-SNAPSHOT enabled successfully.
   ```
2. **Khi tắt server (`onDisable`)**, tìm các dòng log:
   ```text
   [AshenRPG] Disabling AshenRPG v1.0.0-SNAPSHOT...
   [AshenRPG] AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.
   ```
3. Kiểm tra không có `ClassNotFoundException`, `UnsupportedClassVersionError` hoặc lỗi `InvalidPluginException`.

## 7. Tài liệu liên quan

- Thiết lập môi trường & cấu hình Maven: [docs/PROJECT_SETUP.md](docs/PROJECT_SETUP.md)
- Lộ trình phát triển theo Milestone: [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md)
- Tài liệu thiết kế tổng thể: [MASTER_BLUEPRINT.md](MASTER_BLUEPRINT.md)
