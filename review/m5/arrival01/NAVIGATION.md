# Đường đi của quái trên bảy tầng V4

## Kiểm tra bổ sung hai điểm tại Valthera

[Dữ liệu từng tick](../../m4/wake-02.json) · [Probe Paper](../../m4/probe/MobWakeupProbe.java) · [Đối chiếu](../../../tools/m4/audit_wake.py)

Core 815f688a, Paper localhost, không client. Lượt 01 dừng khi biên dịch công cụ do còn tham chiếu biến returning. Lượt 02 gọi spawnHost ở tâm hai ô cũ với đúng loài. Cả hai ra cấp 3 thay vì cấp 1 cũ. Đây là kiểm tra địa hình có chủ đích, giữ nguyên mẫu sinh ngẫu nhiên 250/252 bên dưới.

| Loài | X Y Z | Số nút đường gần | Tiến về tâm sau 5 tick di chuyển |
|---|---|---:|---:|
| Ash Boar | 14 66 -83 | 13 | 0,396 khối |
| Hollow Archer | -13 66 -70 | 11 | 0,391 khối |

Hai chunk đều ENTITY_TICKING từ tick đo đầu tiên. Tuổi 0 và 1 chưa chạm đất, chưa tìm thấy đường. Từ tuổi 2 cả hai chạm đất và tìm được đường gần. Không phát hiện nút thiếu khoảng trống. Chưa tìm được đường thẳng tới đích xa ở tâm bằng phép gọi findPath. Chưa xác định lý do tuổi vẫn bằng 0 ở tick thứ năm trong lượt lịch sử. Chưa đo truy đuổi người chơi. Đã thu hồi hai quái, dừng sạch, đối chiếu 16 bảng ngoại trừ thời điểm cập nhật hồ sơ và khôi phục đúng hash DB cùng JAR sandbox.

[252 lượt sinh](navigation.csv) · [Tổng hợp theo tầng](navigation.json) · [Phép đo](../../../tools/m5/NavigationProbe.java) · [Đối chiếu](../../../tools/m5/navigation_report.py)

## Điều kiện đo

Dùng sandbox riêng `.runtime_sandbox/m4_towncity01`, Paper 1.21.4-232, Java 21, Core `ff02a0f8825516189f5c25db04117360c7d4034730439923cdde392d78f8c731`. Không đăng nhập client. Đợt đầu dừng trước khi sinh vì bảy tầng được tạo ở Easy dù server.properties ghi Normal. Sau khi chỉnh bằng API Paper trên bản thử, cả chín world lưu Difficulty 2 và doMobSpawning false. Đã xác nhận khi khởi động lại. [Trình tạo sandbox](../../../tools/m5/ColdMapProbe.java) cũng đặt hai giá trị này khi tạo mới. Không thay mặc định máy chủ công khai.

Điểm quan sát mô phỏng ở tâm bãi. Gọi spawnHunts của Core nhiều lần cho tới khi đủ sáu quái, tối đa 100 lần. Không can thiệp RNG. Không đo nhịp sinh tự nhiên. Mỗi mẫu kiểm thực thể Husk, tracker BetterModel, loài, tầng, vùng, cấp, thuộc tính tốc độ và sát thương, khoảng trống tại nơi sinh. Kiểm tra đường đi bằng Pathfinder của Paper, yêu cầu di chuyển trên đường 12 khối nếu tìm được. Thu hồi bằng retire, không giết quái.

## Lượt đo sau năm tick máy chủ

|Tầng|Thực thể|Loài đã gặp|Tinh anh|Tìm được đường gần và tiến tới|Tìm được đường tới tâm|
|---|---:|---:|---:|---:|---:|
|Valthera|36|14|2|34|19|
|Sylvaris|36|12|0|36|20|
|Khazrund|36|15|3|36|26|
|Drak’Gor|36|13|2|36|21|
|Noctharis|36|13|1|36|20|
|Draconis|36|11|0|36|18|
|Aetherion|36|14|3|36|19|

- 252 UUID riêng tại 42 bãi, 92 loài và 11 tinh anh trong mẫu. Không suy tỉ lệ tinh anh từ số này.
- Tại tick sinh, 0/252 đã chạm đất và 0/252 có đường gần. Sau năm tick, 250/252 đã chạm đất và có đường gần. Năm tick tiếp theo cả 250 con tiến gần tâm hơn 0,1 khối. Hai con ở bãi 1 Valthera có tuổi thực thể 0 khi xét đường. Chưa xác minh đường đi của hai UUID đó.
- Không thấy nút đường gần nào vi phạm ValtheraHost.fits. Kiểm theo ô chân tại các nút, chưa xét hình học chuyển động giữa hai nút hay xuyên model trên client.
- Pathfinder báo có đường tới tâm cho 127/127 mẫu trong 32 khối, 16/36 ngoài 32 đến 35 khối, 0/89 ngoài 35 khối. FOLLOW_RANGE 35. Chưa phân lập nguyên nhân các ca xa. Tâm là điểm thử, không phải yêu cầu mọi quái phải phát hiện người chơi từ điểm sinh. Giữ nguyên tầm phát hiện, giới hạn truy đuổi và công thức.
- Log easy-navigation.log lưu lần dừng ở Easy. initial-navigation.log đo ngay tick sinh. navigation.log ghép từng UUID ở ba thời điểm. Các lần khởi động offline có lỗi lấy khóa Yggdrasil. RELEASE HOLD.

## Tự quay về khi không có mục tiêu

[42 mẫu mới](homecheck.json) · [Tổng hợp](../../../tools/m5/home_report.py) · [Trình chạy](../../../tools/m5/navigation.py)

Mỗi tầng thử sáu quái ở bãi số 1. Chờ tối thiểu năm tick và tối đa 40 tick để nhóm chạm đất. Trong lần này cả bảy nhóm đều sẵn sàng ở tick thứ năm. Cả 42 quái tìm được đường gần, tiến về tâm và đi xa điểm sinh hơn ba khối. Sau yêu cầu đi ra ban đầu, công cụ chỉ đọc tọa độ. Core tự điều khiển khi không có mục tiêu. Cuối 160 tick quan sát, cả 42 con ở trong bán kính 1,5 khối quanh điểm sinh ban đầu. Không thay kết quả 250/252 ở lượt trước bằng mẫu này.

Chưa kiểm khóa mục tiêu người chơi thật, đổi mục tiêu, lối đi trong giao tranh, animation client hay tải nhiều người. Dùng dữ liệu trên cho phạm vi tìm đường và quay về ở các bãi đã đo.
