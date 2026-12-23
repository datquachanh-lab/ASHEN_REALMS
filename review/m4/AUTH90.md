# Townwalk90 · Xác thực trong lúc tải nhân vật

**Sandbox localhost · RELEASE HOLD** · [Bản 89](AUTH89.md) · [Plugin và shader](COMPASS88.md) · [Số liệu offline](auth90-offline.json)

Bản 89 kiểm tra API mỗi tick. Một tác vụ tải xong giữa hai lần kiểm tra vẫn có thể tiếp tục khi kết nối chưa đổi nhưng đã mất xác thực. Bản 90 kiểm tra lại lúc nhận kết quả tải trên luồng Paper và khi kiểm tra kết nối trước khi mở quyền trang bị. Nếu API trả về mất quyền, LoginGate loại kết nối đó ngay và lên lịch dọn phiên. Một tín hiệu muộn cho cùng kết nối không thể mở lại phiên. Khi dùng AuthMe, lời gọi kiểm quyền ngoài luồng chính trả về từ chối.

## Kiểm chứng

[Hai lượt Paper 1.21.4](auth90-paper.json) dùng cùng Core 90 trên bản sao mới. Lượt đầu không AuthMe, lượt sau bắt buộc AuthMe và nạp NMinimap. Cả hai dừng mã 0, tám thế giới ngoài Nexus cùng ID, SQLite V4 toàn vẹn, không có hồ sơ. Hai gói lượt sau phục vụ qua localhost có kích thước 6.794.569 và 74.892.938 byte. Cấu hình Vanilla đặt bản đồ tròn bên trái, không bật radar quái mặc định. Không lấy được khóa Yggdrasil trong môi trường cô lập. Chưa có người chơi đăng nhập.

- LoginGateTest kiểm việc mất quyền trước tick kế tiếp, API trả về đúng lại và việc thu hồi ngay giữa lúc xác minh. Hai ca xác minh máy trạng thái trong Java.
- 64/64 tập trung và 2.099/2.099 hồi quy offline. 303 XML hồi quy, không bỏ qua ca nào. Đối chiếu 729 đầu vào và bảy lớp trong JAR với bản biên dịch.
- Không thay đổi cấu trúc SQLite, công thức chiến đấu, tài sản gốc hoặc cấu hình production.

## Kiểm tra còn chờ với client Vanilla 1.21.4

Dùng tài khoản thử riêng trên localhost. Không dùng thông tin đăng nhập thật. Không chụp phần nhập mật khẩu, không chia sẻ log thô.

| Ca | Quan sát cần có |
|---|---|
| Chưa đăng nhập | Không mở hồ sơ, trang bị, chợ, trao đổi hoặc gợi ý lệnh RPG. Đối chiếu số hồ sơ trong DB trên bản sao sau khi tắt. |
| Đăng nhập và khôi phục phiên | Ghi thứ tự sự kiện join, xác thực, khởi tạo hồ sơ. Đúng một phiên cho kết nối hiện tại. Nếu sự kiện đến quá sớm, ghi nhận trường hợp bị kẹt. |
| Mất xác thực khi đang tải | Nếu quan sát được ranh giới, kiểm tra không cấp quyền, không công bố hồ sơ muộn và không ảnh hưởng phiên mới. Không suy từ đăng xuất bình thường. |
| Chấp nhận pack | Kiểm bản đồ tròn góc trái trên Nexus, xoay và đi qua cổng. Kiểm tên thế giới, hướng, vị trí, mép bản đồ, F5, chat, Hồ sơ và Lò Rèn. |
| Từ chối pack | Kiểm vẫn chơi được, không thấy lớp đồ họa hỏng và không có vật phẩm lạ thay thế ô đồ. |

Chưa chứng minh khóa mọi tương tác trước đăng nhập, khả năng chống giả danh, hiệu năng đông người hay tương thích hiển thị trên client. Giữ xác thực công khai và triển khai thật ở trạng thái chờ.
