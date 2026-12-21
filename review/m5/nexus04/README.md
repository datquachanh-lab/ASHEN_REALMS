# Cổng Thất Giới · Nexus 04

[Tham quan](index.html) · [Tải 9 world](Ashen-9-worlds-Regions.zip) · [Bằng chứng](paper.json) · [Tổng kiểm](manifest.json)

**[Khởi tạo từ ZIP trống, UUID mới và kiểm 259 vị trí](COLD_START.md)** · [Kết quả sau restart](cold.json)

## Dùng trong sandbox Java 1.21.4

1. Kiểm SHA-256 của ZIP `74f08091191f0e225c9bde226aef158527ce23520f8c072af13db075c9074c41`. Có 260 tệp .mca gồm 36 region mỗi tầng và 4 region mỗi Nexus. Tên thư mục khớp TowerPortal.java. Đây là địa hình mới, không có bản sao nhân vật, UUID world, plugin, level.dat hay cấu hình máy chủ.
2. Chỉ giải nén vào gốc máy chủ thử trống đã dừng. Không chép đè save. Không trộn với bản schematic cũ. Dùng [hướng dẫn M4](../../m4/MAP_HANDOFF.md) cho level-name, UUID từng world và quyền qua cổng. Không dùng UID trong báo cáo của máy thử khác.
3. Trước khi mở cho người chơi, đặt spawn của world_nexus ở (0, 100, 0) hướng nam và world_eternal_nexus ở (0, 100, 0) hướng bắc. Hai điểm này thuộc level.dat, nên ZIP region không mang theo. Trong phép thử, QuestSurvey gọi API Paper riêng cho hai world thử rồi đối chiếu sau lưu. Không đưa plugin đo vào máy chủ thật.
4. Kiểm tra cổng, quyền nhân vật và tải chunk trong bản sao mới. Vị trí người chơi khi trở về từ các tầng là (0, 100, 44). Cổng số 1 nằm bên phải khi nhìn về nam, ở X −36. Cổng số 7 ở X 36. Đường viền vàng xanh dẫn tới tầng 1. Các cổng hoạt động qua Core khi đúng cấu hình, không phải cổng Nether.

## Nội dung đã kiểm chứng

- Bản đồ bảy tầng dùng chính xác dữ liệu [bản nhiệm vụ](../heritage01/README.md). Bảo toàn ba ngoại lệ khoảng trống đã ghi ở tầng 1, 3 và 4. Tất cả 252 region của bảy tầng và 8 region trung tâm được đọc lại từ ZIP, so với SHA-256 từng tệp nguồn.
- Paper localhost, không client. 160 cột kiểm tra gồm 153 ô sàn của 16 cổng và 9 điểm đáp, cộng 7 vị trí NPC. Có 36 lần ngắm trúng khối, gồm 19 mốc di sản, 6 bục phe, 7 bục đóng góp, 4 bục kết cục. Không xác nhận NPC thực sự xuất hiện hay đã thực thi giao dịch.
- Sau khi lưu sạch, 25 vị trí cổng và điểm đáp đúng nền vàng, phía trên thông thoáng. Hai tọa độ spawn đã lưu đúng. Dò đường tới 29 đích trong Nexus và 6 đích tại Eternal Nexus khớp trước và sau, tránh đi xuyên qua cổng trung gian.
- Phiên đầu m4_nexus03 dừng do nền đèn biển tại spawn không thỏa kiểm tra khối kín. Bản 04 đổi nền ở spawn và chân Wayfarer thành vàng. Giữ nguyên kiểm tra. Máy thử offline không lấy được khóa Yggdrasil. JAR M4 dùng để đo có trước sửa nhãn quê hương. Ảnh dựng từ khối, không phải ảnh client.

Chưa nghiệm thu di chuyển qua cổng với người chơi thật, thời gian chạy nhiệm vụ, xác thực công khai hoặc tải. RELEASE HOLD.
