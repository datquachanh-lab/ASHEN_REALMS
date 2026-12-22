# Compass88 · Paper 1.21.4 và client Vanilla

**Thử nghiệm localhost · RELEASE HOLD**. Chưa cho người chơi vào. Không dùng hồ sơ hoặc tài khoản thật. [Kết quả kiểm tra](compass88.json).

## Plugin và giới hạn

- [AuthMe 6.1.0](https://github.com/AuthMe/AuthMeReloaded/releases/tag/6.1.0) · Hai tệp Paper và Spigot 1.21 khai báo API 1.21.11 nên không cài vào 1.21.4. Bản Spigot Legacy khai báo 1.16, mô tả hỗ trợ 1.16–1.19. Nó bật được ở bản thử 1.21.4 nhưng nằm ngoài dải tác giả nêu. Không coi là cấu hình phát hành. Chưa có GeoIP. Yggdrasil không truy cập được ở chế độ cô lập.
- [NMinimap](https://github.com/NezuShin/NMinimap) · [Modrinth vs7q7Kqc](https://modrinth.com/plugin/nminimap/version/vs7q7Kqc) có nhãn 1.21.4 nhưng tác giả mô tả hỗ trợ từ 1.21.11. Gói sinh tự động yêu cầu định dạng 75. Chưa xác minh gói tin map và marker trên client 1.21.4.
- [AnvilORM 1.0.2](https://github.com/NezuShin/AnvilORM/releases/tag/V1.0.2) và [PacketEvents 2.15.1](https://github.com/retrooper/packetevents/releases/tag/v2.15.1) lấy từ tác giả. Chỉ JAR chính thức và thư viện cần thiết trong sandbox. Chưa sao chép ra production.

## Bản đồ

Cấu hình thử hiển thị tròn bên trái, tỉ lệ 1, tắt radar quái mặc định, bỏ cờ mẫu ở world không tồn tại. Cập nhật mỗi 5 tick, tối đa 2 luồng dựng. Dùng RAM và dựng theo nhu cầu. Windows đã báo AccessDeniedException khi thay hai tệp cache Drak’Gor lúc bật cache đĩa. Chưa đo RAM khi nhiều người khám phá.

[Trình ghép cục bộ](../../tools/m6/minimap88.py) giữ gói Grip09 gốc, ghép font và phần vẽ minimap vào bản riêng định dạng 46, kết hợp shader Hồ sơ và Lò Rèn. Core chỉ chấp nhận đúng kích thước và checksum của bản ghép. Không đưa gói tài nguyên hoặc JAR bên thứ ba lên GitHub. [Kiểm tra OpenGL](../../tools/m6/ShaderCheck88.java) dùng thư viện LWJGL trong cache, đưa texture tổng hợp với mã góc tròn bên trái vào shader. Không chạy Minecraft.

## Trước khi mở cho người chơi

1. Core hiện khởi tạo phiên ở PlayerConnectionListener.onPlayerJoin. Chưa chứng minh đăng nhập AuthMe hoàn tất trước hồ sơ, trang bị, giao dịch và tài nguyên. Kiểm riêng LoginEvent, RestoreSessionEvent, LogoutEvent và API isAuthenticated. Không bật xác thực công khai.
2. Sau khi được phép mở client, kiểm nhận và từ chối pack, thứ tự gói, xoay, qua cổng, HUD, F5, chat, Hồ sơ, Lò Rèn và khả năng tắt bản đồ. Mặt nạ mẫu chưa chứng minh bản đồ thế giới hoặc hướng nhìn.
3. Hoàn nguyên thử nghiệm bằng cách bỏ bản sao này và dùng bộ Summit82 đã khóa cùng Core tương ứng. Không đưa dữ liệu thử sang server thật.
