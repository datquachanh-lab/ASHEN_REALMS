# ASHEN REALMS · M3 · Giáp Sentinel T1–T7

Mở index.html sau khi giải nén. Chọn tộc, nhân vật, lớp rồi chọn bậc để phóng lớn. overview.png đặt cạnh nhau các bộ T7. Mỗi bảng tộc có bốn hàng Vanguard, Ranger, Arcanist, Warden và bảy cột T1 đến T7.

## Phạm vi

7 tộc × 4 lớp × 7 bậc = 196 bộ giáp mặc, 784 biến thể theo vị trí. Hai giới dùng chung giáp trên skin riêng. Các bộ dùng chung cấu trúc cơ thể và có thể chia sẻ đường nét. Dáng mũ, dấu hiệu ở ngực, hoa văn, màu và các lớp giáp tạo sự khác biệt. Cánh và sừng được cách điệu gọn quanh mũ. Giữ nguyên model nguồn V5. Không thay công thức nâng cấp.

## Kiểm chứng ngoại tuyến

- Đối chiếu 196 định nghĩa và 392 atlas. inventory.json lưu dấu vân tay các phần và chênh lệch giữa hai bậc kề nhau.
- views.csv ghi 3.920 lượt dựng GPU, gồm 196 bộ × 2 giới × 2 kiểu tay × 5 tư thế. Không ghi nhận pixel tay áo lộ trong vùng đo. 14 bảng ảnh dùng góc trước nam Classic và nữ Slim.
- Kiểm logic chọn và cắt ảnh bằng Node cho 392 tổ hợp. Chưa kiểm trình duyệt thật.
- Maven offline 1.496 đạt, 0 lỗi, 0 bỏ qua. Kiểm localhost cho 9 gói chấp nhận đúng byte và từ chối bản sửa một byte.

## Giới hạn

Ảnh dựng ngoại tuyến. Chưa xác nhận F5 lúc chạy, xoay người, vung tay, đổi tier trong game, phối đồ khác bậc hoặc hiển thị với người xem thứ hai. Chưa đo bộ nhớ và tốc độ client khi tải đủ bộ. RELEASE HOLD.

## Bản thử riêng trong .runtime_sandbox/m35_armature/houses

- AshenRoyalRegalia.zip SHA-256 b1ab7824423ccb9e4a217c769dd8a26b323815b7a4821c70d6ae1a465bdc029c
- SHA-1 3a9e30e6698526bf76b3456e95d5e4450e34d526
- AshenRPG.jar SHA-256 0378D4950281EB3F59A51EFEEC3B36D4A6C6BBAAB574A88B625099BF9B371508

Gói xem ảnh độc lập không chứa plugin hay Resource Pack.