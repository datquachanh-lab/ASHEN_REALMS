# KP · Sentinel · M3

[Pack](../../../ui/royal/AshenRoyalSentinel.zip) · [Ảnh duyệt](../../../art/atelier_sentinel/README.md) · [Thử nghiệm](tests.json)

Pack riêng cho Java 1.21.4, format 46. SHA-1 `3710097ef7e63ca778a5396db641de79de9e954c`. JAR thử nghiệm SHA-256 `742D256D209B6969F7DF9DB9BA31F26948D7654DB1BCCB834E248DCD1E59231F`. Chạy `python -B ui/royal/build_sentinel.py <client-1.21.4.jar>` để tạo từ Atelier và thư viện Sentinel có sẵn. Đối chiếu 12 nhánh chọn gồm sáu vật liệu thật và sáu hình Lò Rèn, giữ nguyên nhánh dự phòng. Các tệp Atelier còn lại ngoài mô tả pack giữ nguyên.

Trong sandbox, đặt `royal-ui.sentinel-url` trỏ tới pack trên localhost. Để trống để quay lại cơ chế chọn pack trước KP. Thiết lập cũ vẫn hoạt động. Không bật đồng thời với dịch vụ R4 local hay pack máy chủ khác. Không cấu hình production.

Mã hình lấy từ tộc và class của chủ đã lưu cùng mẫu và bậc. Thiếu class thì không tạo mã Sentinel. Stack thật giữ vật liệu gốc, không gán item_model riêng, không chỉnh equippable, chỉ bổ sung chuỗi custom_model_data khi có thể. Việc chọn mã không cấp quyền sử dụng vật phẩm. Không làm giáp nổi hoặc thay các lớp giáp sắt.

## Đối chiếu Paper 232 · SQLite V4

Hai bản sao độc lập từ KM giữ đồ, kiểm hash DB và playerdata trước chạy. Client giao thức 769 từ chối đề nghị pack. Không có client đồ họa. Công cụ ban đầu trùng tên biến thư mục với luồng log, Paper dừng mã 0 trước login. Hai phiên đo sau dùng cùng JAR, mỗi phiên mở một tài khoản. Cảnh báo phân giải tên máy và truy vấn khóa Yggdrasil do môi trường localhost. Không kiểm chứng xác thực online.

- [Đăng nhập](result.json) · Sáu mã T1 khớp thẻ Lò Rèn và playerdata. Không có item_model tùy chỉnh trên chín món thật. Bảy bảng khớp trước và sau, cầu nối vũ khí 23,76.
- [Nâng cấp](upgrade.json) · Ba thao tác qua Lò Rèn, mỗi lần 200 vàng và hai đá T1. Mũ revision 3 → 4, nhẫn và dây chuyền 1 → 2. Tên và lore trong playerdata cùng ghi T2, mã hình T2 trên menu mở lại trong phiên và trên vật phẩm lưu. Giữ nguyên vị trí, độ bền, owner, generation và 9 ID. Kiểm generation bằng owner_generation_id, request_key bằng ID/revision trước. Không có giao dịch kiếm.
- Chưa đo tốc độ tải, ảnh render trên Minecraft, nhân vật khác, nhánh nâng trượt trang bị hoặc tự đổi hình sau khi thay class trong phiên. Hai công cụ giao thức cần sandbox riêng, chỉ chạy nâng cấp trên bản sao có đủ điều kiện. Không chạy lại trên dữ liệu đã sử dụng.

RELEASE HOLD · Chưa mở M4.
