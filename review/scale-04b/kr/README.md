# KR · Lò Rèn · Nguyên liệu và đá

[Ảnh duyệt](../../../ui/royal/smith_supplies.png) · [Pack Foundry](../../../ui/royal/AshenRoyalFoundry.zip) · [Nguồn hình](../../../ui/royal/build_foundry.py)

Hai ô 38 và 42 (đếm từ 0) nằm hai bên nút xác nhận 40. Chúng chỉ thuộc giao diện, không mang mã hành động, item instance hay số dư độc lập.

- Chế tạo T1 hiện hai nguyên liệu sau khi chọn mẫu. Đọc số lượng cần từ công thức và số dư từ cùng lượt đọc ví dùng cho nút rèn. Trước khi có số dư chỉ ghi nhu cầu. Mọi chi phí do Core kiểm lại khi người chơi xác nhận.
- Ghép đá hiện năm viên nguồn và một viên kết quả bằng tên trên thẻ. Chỉ chọn được nguồn T1–T6. T7 chỉ là kết quả. Không chuyển vật liệu ảo thành stack thật.
- 18 công thức sử dụng 11/14 nguyên liệu. Hình cho mat_floor_12 đến mat_floor_14 đã sẵn sàng, không thêm công thức để làm chúng xuất hiện.
- Chỉ dùng model mới sau khi chính pack Foundry báo tải thành công cho kết nối hiện tại. Khi dùng pack cũ hoặc không pack, giữ vật liệu Vanilla. Nếu mất pack giữa lúc đang mở Lò Rèn, đóng bảng dùng hình đó. Không thay texture toàn bộ ngọc lục bảo hay các vật liệu dùng chung. Mọi tệp Sentinel ngoại trừ mô tả pack giữ nguyên.

## Kiểm chứng

Dùng `python -B ui/royal/build_foundry.py` để xuất từ Sentinel và YAML. Dùng `python -B review/scale-04b/kr/verify.py <JAR>` để đối chiếu hash pack, 21 đường dẫn từ cấu hình trong JAR, model, PNG và công thức. Cần Python, Pillow, PyYAML và font Windows cho ảnh duyệt.

Cấu hình tùy chọn `royal-ui.foundry-url` ưu tiên trước Sentinel. Để trống để dùng lại thiết lập cũ. Không thay cấu hình production. Chưa chạy Paper hoặc client với Foundry. Cần kiểm hiển thị thực, rê chuột, đổi công thức, đóng bảng khi mất pack, kiểm túi và giao dịch sau khi bấm hai ô xem. Chưa nghiệm thu RC-19B. RELEASE HOLD.
