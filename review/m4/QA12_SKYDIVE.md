# Nexus và cổng Valthera · QA12

## Kết quả trước khi sửa

Skydive đã xác nhận QA01–08 trên hai client. Người bán ngoại tuyến nhận 150 vàng và còn 8 đá T3. Người mua còn 0 vàng và có 2 đá T3. Hai bên thấy lịch sử tương ứng với một lô. QA09–10 đạt với đội 2/5, A là trưởng nhóm. QA11 mở được bảng bảy tầng. QA12 bị chặn do người chơi đứng trên mái đồng hồ Y=141. Chưa có bằng chứng chuyển thế giới.

## Bản sửa Townwalk47

Paper 1.21.4 build 232 chọn mặt trên của đồng hồ ở Y=140 dù điểm gốc của Nexus đặt tại Y=100. Bản đồ khởi tạo mới chuyển điểm xuất hiện sang Z=12. Trên bản lưu cũ, plugin kiểm tra thế giới, vùng đĩa vàng, vật liệu và khoảng trống khi đăng nhập. Đá lát được phép có một lớp tuyết mỏng. Không thay đổi khối của đồng hồ hay ghi đè vị trí người chơi ở tầng khác.

JAR thử có SHA-256 `3655f1265d5951acf19a6055e7cc458bf94333f5c1a5a305646065cb661d4d0a`. Đã đối chiếu 696 tệp trong src với bản đóng gói, 5 XML kiểm thử tập trung (24 ca), 284 XML hồi quy (2.000 ca), 0 lỗi và 0 bỏ qua. Dữ liệu đầu vào lấy từ bản sao sau khi Paper dừng sạch. Hai hồ sơ đều lưu ở Y=141. Trạng thái khởi động Paper chỉ xác nhận nạp plugin và bản đồ.

## Kiểm tra trước khi tạo bản đồ mới

Chạy `python -B tools/m5/test_nexus_spawn.py -v` tại thư mục dự án. Hai bài kiểm tra đã đạt. Trên ZIP chín thế giới, cột cũ bị chắn ở (0, 140, 0), cột mới có gạch đá ở Y=99 và không khí từ Y=100 đến Y=319. Kiểm tra cũng từ chối nền bị thiếu và vật cản ở độ cao 100, 101, 140 hoặc 319. SHA-256 của ZIP vẫn là `74f08091191f0e225c9bde226aef158527ce23520f8c072af13db075c9074c41`.

ColdMapProbe đã biên dịch với kiểm tra riêng cho Nexus. Khi mở thế giới đã lưu, điểm đứng có thể có một lớp tuyết. Các cổng phụ vẫn kiểm nền vàng và khoảng trống hai khối để giữ trần mỏ Khazrund. Chưa chạy lại quy trình tạo mới cả chín thế giới trên Paper.

## Kiểm lại bằng Skydive

Chỉ dùng client thử 1.21.4 từ cache và bản sao Paper localhost. Không dùng lệnh quản trị, không nhảy từ mái, không thay đổi kho đồ. Giữ ảnh F2 kèm tọa độ F3 và giờ cho từng mốc.

1. Dùng Scale04A đăng nhập lại. Bản lưu cũ ở gần (-7.26, 141, 1.85). Trước khi di chuyển, kiểm tra vị trí mới (0.5, 100, 12.5) tại quảng trường và đồng hồ vẫn ở trên. Nếu còn trên mái, dừng và báo SPAWN-01.
2. Khi chưa lập đội, gõ /ashen party list. Cần thấy “Bạn chưa có tổ đội” kèm hướng dẫn lập và nhận lời mời.
3. Mở /ashen tower, chọn Valthera. Kiểm tra đường sáng. Nếu thiếu, ghi riêng lỗi dẫn đường. Có thể đi theo các mốc X/Z (0,12) → (0,18) → (-36,18) → (-36,47). Đã kiểm tra nền và khoảng trống tĩnh trên bản lưu cũ ở Y=100.
4. Bước về phía Nam (+Z) tới cổng (-36,100,50). Chụp trước và sau khi qua. Đối chiếu log hoặc bằng chứng thế giới đích floor_01_valthera và vị trí Dawnwatch gần (95,66,175). Riêng nhãn overworld trên F3 không chứng minh đã chuyển thế giới.
5. Nếu còn phiên thử, đăng nhập lại tại Valthera để xác minh người chơi không bị kéo ngược về Nexus. Scale04B là mẫu bổ sung ở giữa mái. Không tạo giao dịch mới.

QA12 chỉ đạt khi thực sự chuyển đúng thế giới. Ghi lại nguyên văn thông báo từ chối hoặc lỗi nếu có. Giữ RELEASE HOLD.
