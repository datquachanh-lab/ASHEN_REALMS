# M4 · Nền sinh quái và điểm vào bãi

[Bản đồ tương tác](FARM_ROUTE_V4.html#route) · [Dữ liệu kiểm chứng](columns-paper.json) · [Probe](probe/ColumnsProbe.java) · [Kiểm tra](../../tools/m4/audit_columns.py)

## Hướng dẫn xây dựng

Chọn cấp, mở “Chọn điểm đứng và xem vùng sinh quái”, chọn một trong sáu bãi của tầng. Nhấp vào sơ đồ hoặc dùng phím mũi tên. Đứng tại hình thoi ngoài bãi chưa kích hoạt lượt sinh của người đó. Nên bố trí biển chỉ dẫn ở lối vào, nối đường tới tâm và chừa các khoảng nền liền mạch theo nhiều hướng cách điểm farm 18–44 khối.

Trong 42 tâm bãi, ít ô ứng viên nhất là Noctharis 2 (2.938 ô), Valthera 2 (3.004) và Sylvaris 2 (3.150). Ưu tiên giữ mặt bằng ở các bãi này. Số ô tính theo tâm khối X/Z, chưa trừ vật cản. Không dùng làm xác suất spawn. [HuntCells.java](../../tools/m4/HuntCells.java) lấy dữ liệu từ HuntingAtlas của JAR. Đã đối chiếu độc lập 42 tâm với đa giác và kiểm 42 cổng ngoài ranh giới. SHA-256 HTML DDBA20E0F9D972417C3AB9446A00C99E55FE80BB3AD4644421B70B03BB96FFB2.

## Điều kiện phía server

PaperValthera.attempt và rollHunt dùng chung cho quái thường và tinh anh. Tối đa tám lượt chọn tọa độ, trong chunk đã tải và cùng bãi. Tìm nền gần cao độ người chơi trong ±8 khối, loại nền magma, khoảng trống dưới hai khối và điểm quá gần người khác. Trước đây một cột không có chỗ đứng đã tiêu hết lượt sinh. Nay thử tiếp tọa độ khác trước khi quay mật độ và loài. Khi đã quay, không quay lại dù bị chặn bởi kích thước riêng của model, biên thế giới hoặc thực thể khác. Không thay cơ chế mini boss và Guardian.

## Kết quả

JAR 3D3CC6680BF337191B0759C1CB78B60580764B081D6C7FC20511D7F271774C49. Tập trung 479/479, hồi quy 1.806/1.806. Paper 1.21.4 build 232 trước và sau restart, mỗi lượt dùng các hướng định sẵn tại 42 tâm bãi trên nền thử. Gọi huntColumns với rollHunt, bỏ qua hố, magma, trần thấp và sinh đúng một thực thể bản địa tại vị trí thứ tư.

Riêng Valthera 1, mỗi lượt gọi spawnHunts 128 lần với hai vị trí đủ điều kiện và một vị trí không đủ điều kiện đứng sát nhau. Cả hai lượt có sáu quái cuối mẫu, tối đa một quái mới mỗi lần gọi. Kiểm khoảng cách tối thiểu tới cả ba vị trí, giới hạn sáu con gần mỗi vị trí và đúng bãi. Đây là tọa độ giả lập, chưa đo người chơi thật, tải đồng thời, tốc độ theo thời gian hoặc địa hình xây tay. Hai lần shutdown sạch, 16 bảng và SHA-256 SQLite giữ nguyên. Log offline báo lỗi khóa Yggdrasil. RELEASE HOLD.
