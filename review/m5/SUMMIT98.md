# Summit98 · Bản thử tích hợp cho Paper 1.21.4

**Đã kiểm khởi động và restart trên localhost. RELEASE HOLD.** Chưa có lượt đăng nhập thật. Không triển khai công khai.

[Tóm tắt hai lượt](summit98-paper.json) · [Công cụ đóng gói và kiểm](../../tools/m6/summit98.py) · [Kiểm thử của Core 97](../m4/windows97-offline.json)

## Gói nằm trên máy QA

`.runtime_sandbox/Summit98-private.zip` có 741 tệp, 273.507.702 byte. SHA-256 `8e45acea05f4ee9d8f6d70b544c30ccde4d39b078a6416bcf2be8328a58253e0`. Bản riêng có thư viện và plugin bên thứ ba, không đưa lên GitHub. Không kèm Paper, EULA, server.properties, cơ sở dữ liệu hoặc playerdata.

- Từ [Summit82](SUMMIT82.md), giữ nguyên 473 tệp. Thay Core bằng [Townwalk97](../m4/FORGE_WINDOWS.md), gói Regalia bằng bản ghép minimap và thêm `authme-required: true` vào cấu hình AshenRPG trong bản sao. Cấu hình mùa thử sandbox-82 được giữ nguyên.
- Thêm AuthMe Legacy, NMinimap, AnvilORM, PacketEvents, cấu hình minimap tròn bên trái và 260 tệp cache thư viện. Đối chiếu từng tệp cache với hai bộ thử cũ. Mặc định radar quái tắt. Không chuyển tài khoản hoặc cấu hình riêng AuthMe cũ.
- [TAB và PlaceholderAPI](../m4/DIRECTORY91.md) vẫn thử riêng vì bước kiểm log nghiêm ngặt bị chặn khi không truy cập được danh sách cảnh báo. Không tắt cơ chế kiểm tra an toàn.

## Phạm vi đã đo

| Quan sát | Lần đầu | Sau khi mở lại |
|---|---:|---:|
| Thời gian tới Done do Paper ghi | 27,443 giây | 18,033 giây |
| Bảy tầng, Nexus và Eternal Nexus đúng UID | 9/9 | 9/9 |
| Model tháp và skin cục bộ do Core ghi | 161 và 28 | 161 và 28 |
| Gói tải qua HTTP localhost khớp SHA-256 | 2/2 | 2/2 |
| Hồ sơ Core, AuthMe, minimap | 0, 0, 0 | 0, 0, 0 |
| Mã thoát | 0 | 0 |

Thứ tự ghi log là AuthMe bật thành công, Core đăng ký yêu cầu tín hiệu đăng nhập và xác minh API, rồi Core báo sẵn sàng. SQLite Core V4, AuthMe và NMinimap đều qua kiểm tra toàn vẹn. Kiểm cả hai lần đóng sạch. Mỗi lượt có hai cảnh báo hostname chuyển sang localhost và lỗi lấy khóa Yggdrasil trong môi trường offline.

[Giới hạn phiên bản](../m4/COMPASS88.md) vẫn còn. AuthMe Legacy và NMinimap nằm ngoài phạm vi hỗ trợ công bố cho bản thử này. Chưa chứng minh bảo vệ tài khoản, đăng nhập lại, hiển thị minimap, chuyển tầng thực tế, giao dịch hay tải nhiều người. Số model trong log không chứng minh chất lượng hiển thị.

## Tái kiểm trong môi trường phát triển

Dùng Java 21, Python có PyYAML và psutil, cache Paper và cấu hình localhost theo [Summit80](SUMMIT80.md). Không chạy trong thư mục production.

- `python -B tools/m6/summit98.py --report-only` kiểm bằng chứng đã lưu, không khởi động server.
- `python -B tools/m6/summit98.py --run` chỉ dùng trên máy QA có ZIP đúng hash và chưa có thư mục `.runtime_sandbox/m4_summit98`. Dùng cổng 25755 trống, kiểm từng tệp trước khi chạy, tự dừng sau mỗi lượt. Không cần các bản sao AuthMe cũ để chạy ZIP đã khóa.
- `--stage` chỉ dùng khi chưa có ZIP, cần đầy đủ nguồn và cache đã đối chiếu. Không ghi đè ZIP, không dùng kết quả có checksum khác.
