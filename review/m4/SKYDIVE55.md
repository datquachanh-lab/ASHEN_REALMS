# Townwalk55 · Hiệu ứng chiến đấu

[Xem chuyển động ngoại tuyến](spells55.html) bằng cách lưu tệp HTML rồi mở trong trình duyệt. Chọn class hoặc Quái và boss, xoay góc nhìn, kéo thanh thời điểm. Trang dùng tọa độ khung hình từ Java, mô phỏng màu và nội suy chậm. Sáu mẫu đối thủ minh họa hình khối, không đại diện cho toàn bộ bộ chiêu của từng tầng.

## Thay đổi

- Vanguard có vệt chém hai lớp và tường khiên. Arcanist có ấn xoay, cầu lửa, cột lửa và băng. Ranger có vệt tên, bẫy và mưa tên. Warden có thánh ấn, sóng thanh tẩy và vòng bảo hộ.
- Bốn class có 24 hiệu ứng tính cả đòn thường. Chỉ người thi triển thấy hình khối của mình. Bảy kỹ năng tộc giữ lớp hạt. Tia trúng đích cần xác nhận riêng của Core.
- Quái thường, tinh anh, mini boss và Guardian dùng hình khối theo dạng đòn, cấp và màu tầng. Giữ nguyên cảnh báo trước đòn. Lúc phát chiêu, chỉ người đang theo dõi và thấy quái trong bán kính 32 khối từ điểm phát mới được gửi hình khối. Đạn và lao tới chỉ hiện vệt ở đầu đòn. Không dùng hình khối trang trí để phán định trúng đòn.
- Hình khối không lưu vào world. Ngân sách đồng thời tối đa 144 BlockDisplay cho class và 144 cho đối thủ trên mỗi PaperSkills. Ngưỡng quái thường và tinh anh 56, mini boss 88, Guardian 144. Khi thiếu chỗ bỏ qua toàn bộ lớp 3D của đòn mới, giữ tín hiệu hạt. Chưa đo tải thực tế.

## Bàn giao Skydive · Chưa chạy client

Chỉ dùng bản sao Paper có JAR Townwalk55 được đối chiếu với PROJECT_REVIEW. Không dùng Townwalk52R hoặc 53 để chấm hiệu ứng mới. Chưa có địa chỉ phiên 55 hoạt động.

| Ca | Thao tác | Bằng chứng cần ghi |
|---|---|---|
| V01 | Với từng class có sẵn, quay đòn thường và chiêu đặc trưng ở góc thứ nhất và F5. | Tên chiêu, hướng nhìn, khả năng thấy tâm ngắm, vệt không che HUD. Ghi riêng class chưa thử. |
| V02 | Quan sát một quái thường và một tinh anh. Né khỏi vùng cảnh báo. | Quay từ lúc báo đến hết đòn. Phân biệt hiệu ứng tung đòn với tín hiệu đánh trúng. |
| V03 | Khi có đủ điều kiện chơi, kiểm mini boss và Guardian. | Ghi tầng, đòn và từng nhịp. Đối chiếu tâm trụ, hướng quét, thời điểm phát, cảnh báo khi ngắt chiêu. |
| V04 | Quan sát từ hai người cùng khu vực, rời vùng rồi đăng nhập lại. | Đối chiếu góc nhìn, không còn khối treo, vật phẩm phát sinh hoặc hình khối cũ sau chuyển thế giới. |

Ưu tiên video ngắn vì đòn thường chỉ kéo dài 4 tick, kỹ năng 10 tick và đối thủ 6 tick. Không cần sửa hồ sơ, cấp đồ hoặc ép xuất hiện boss. Không suy ra PASS khi thiếu cảnh quay.
