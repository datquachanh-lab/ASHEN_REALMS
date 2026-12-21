# M5 · Khởi tạo từ ZIP và nạp lại bằng Core

[9 world](index.html) · [ZIP](Ashen-9-worlds-Regions.zip) · [Log và SHA-256](cold.json) · [Khoảng trống Paper](fits.json) · [Ước tính theo bãi](spawn-fits.csv)

## Kết quả sandbox

Java 21.0.13, Paper 1.21.4 build 232, AshenRPG `cea2b0d9b3c05758cdc7ec1dd1d51a62a6dd644a8020acd119701fe93bd611a5`. Bộ region `74f08091191f0e225c9bde226aef158527ce23520f8c072af13db075c9074c41`. Cấu hình thử, thư viện và phần phụ thuộc lấy từ cache M4. Không mang sang hồ sơ người chơi, SQLite, UID hoặc level.dat cũ. RELEASE HOLD.

| Bước | Bằng chứng |
|---|---|
| Giải nén | 260 tệp region thuộc chín thư mục world, kiểm từng SHA-256 trước khi nạp. |
| Khởi tạo | Paper tạo UID và level.dat, đặt spawn và bán kính 0. Chín UID khác nhau và khác bản cũ. Dừng sạch. |
| Nạp lại | Cấu hình khóa bảy UID theo thứ tự tầng, UID kết truyện riêng. Paper nạp Nexus, AshenRPG tự nạp tám world phụ. Công cụ đo không tạo hộ world khi khởi động lại. Cả chín UID và spawn giữ nguyên. |
| Sau lưu | 25/25 vị trí cổng và điểm đáp đúng. 528 tuyến bảy tầng và 35 tuyến hai trung tâm khớp bản tham chiếu. Đã đọc lại 36 mốc, phép thử tia ngắm thuộc [phiên trước](paper.json). |
| Đo chỗ đứng | Một lượt Paper bổ sung gọi trực tiếp ValtheraHost.fits. 210 mẫu bãi thường và tinh anh, 28 mini boss, 7 Guardian và 14 vị trí viện binh đều đủ chỗ. |

Cấu hình phẳng ban đầu của công cụ thử thiếu trường layers cho tám world phụ. Lượt m4_cold09 bị loại. Tại m4_cold10, WorldCreator lấy generator-settings từ server.properties đã nạp bằng Java Properties. Không còn lỗi layers. Sandbox localhost không tra được tên máy và khóa Yggdrasil. Không có đăng nhập hoặc thay đổi xác thực.

## Quy trình cho bản sao QA mới

1. Đặt level-name=world_nexus. Dùng thư mục trống, ZIP đã kiểm và môi trường Paper biệt lập. Không đưa tệp probe vào máy chủ thật. ZIP không tự tạo level.dat hoặc ánh xạ UUID.
2. Nạp các thư mục region bằng Paper khi chưa có người chơi. Với bản phẳng, truyền đủ cấu hình lớp đất cho mọi world phụ. Đặt spawn Nexus và Eternal Nexus ở (0, 100, 0), hướng nam ở Nexus và bắc ở Eternal Nexus. Bảy tầng dùng tâm thành như [bảng spawn](cold.json). Tránh để spawn tự chọn trên mái hoặc đồng hồ cát.
3. Sau khi lưu sạch, chạy `python -B tools/m4/map_pins.py <thư-mục-server> --floors 7 --finale` trên bản sao tin cậy. Dùng kết quả của chính bản sao đó trong cấu hình AshenRPG thử. Không chép UID từ báo cáo.
4. Khởi động với Core, kiểm tám dòng Tower map ready đúng tên và UID. Sau khi dừng sạch, kiểm `python -B tools/m4/portal_check.py <thư-mục-server> --floors 7 --finale`. Nếu có FIX hoặc UNKNOWN, chưa mở cho người chơi.

[Khởi tạo](../../../tools/m5/cold_maps.py) · [Probe hai chế độ](../../../tools/m5/ColdMapProbe.java) · [Đối chiếu](../../../tools/m5/cold_report.py) · [Đo trực tiếp](../../../tools/m5/FitProbe.java) · [Tổng hợp](../../../tools/m5/cold_fit_report.py)

## Phạm vi

Bộ xét tĩnh ban đầu chưa phân loại tuyết khối, đất nung đỏ và đồng cắt phủ sáp. Đã kiểm Material.isOccluding trên Paper trước khi dùng các loại nền này để tính lại. Mỗi dòng CSV là một loại quái tại một bãi, cột fits đếm các vị trí ứng viên đủ chỗ. Dòng example là một ví dụ tính lại trên bản lưu. Tọa độ trực tiếp đã gọi hàm Core nằm trong fits.json.

Chưa đo dịch chuyển qua cổng hoặc hồi sinh bằng client, quyền vào tầng của người chơi, hiển thị model, xác suất rơi, tốc độ săn, tải đồng thời hoặc khôi phục sau sự cố. Không suy các kết quả trên sang JAR khác.
