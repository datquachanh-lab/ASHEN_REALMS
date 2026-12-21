# M3 · Hiển thị Human Vanguard T1 trong túi đồ

[Trước](previous.png) · [Sau ở mức 1](t1-gui1.png) · [2](t1-gui2.png) · [3](t1-gui3.png) · [4](t1-gui4.png) · [Phối cảnh](t1-world.png) · [Đối chiếu RGBA và độ sâu](frames.json)

## Phạm vi

Bản trước bỏ qua hình khối V5 khi phép chiếu trực giao nên nhân vật trong túi chỉ có lớp giáp phẳng. inventory.py dùng cùng thể tích V5 với bản chia vạt, đổi hai shader cho phép chiếu trực giao. Tia bắt đầu tại từng điểm màn hình và đi song song trục nhìn. Không đổi texture, mesh hoặc dữ liệu nhân vật. R4Appearance thêm mã SHA-1 cho bản thử localhost.

## Phép đo

ShaderRead.java đọc từ JAR 1.21.4 trong cache và sau đó đọc có ZIP qua bộ nạp của Minecraft. GuardCheck chạy trong OpenGL ẩn với tham số -Dguard=true qua ArmCheck. Đối chiếu ba chương trình gồm shader gốc, bản chia vạt và bản bổ sung trực giao. Lấy hệ số 30 từ fwc (InventoryScreen) trong 1.21.4. Dùng ma trận thử với bốn mức phóng đại, sáu hướng quay và một phép phối cảnh, khung 320 × 320. Skin thử Kai tay Slim. Hình trên là kết quả dựng lại, không phải ảnh F2. Mỗi bộ ảnh minh họa ba trong sáu hướng.

guard_check.py đối chiếu 204 khung mỗi bản. 120 khung giáp sắt, vàng, kim cương, Netherite, 30 khung Vanguard T2 và 24 khung texture T1 cũ trực giao đều khớp shader gốc. 6 khung phối cảnh T1 khớp bản chia vạt. Chỉ 24 khung trực giao T1 mới đổi màu và độ sâu so với bản chia vạt. Đối chiếu dùng cùng dữ liệu texture giữa các lần chạy, không đánh giá nội dung mọi pack bên thứ ba.

## Giới hạn

Gói thử trong .runtime_sandbox/m35_armature/inventory/AshenRoyalRegalia.zip có SHA-256 e1f71ce4743c3e80971a0fbd808c1530274837a0d983b532a2586ceb7b19c70e. Còn cần kiểm E, F5, cắt biên vương miện, đổi món, từ chối pack và chuyển động trong client. Chưa xác minh các shader bên ngoài. Không thay gói mặc định. RELEASE HOLD.

Kiểm thử Maven offline trong inventory/plugin đạt 1.496/1.496, không bỏ qua ca nào. SHA-256 JAR 9BF8BCD171EE6CB9558DC84B40C2F3B0AF9671764298466A8066AD7638DED79A. NativePackCheck xác nhận cả năm gói qua localhost và từ chối từng bản sửa một byte.

## Bản sao cho kiểm tra F5

Nguồn m35_lion_view dùng mũ T2. Chọn m3_kp_session vì đủ bốn món T1 từ lịch sử, không sửa tier. Bản sao thử tại .runtime_sandbox/m35_vanguard_f5/server, chưa khởi động. Không sao chép EULA, log, lịch sử lệnh, bản remap hay JAR plugin cũ. Đã so SHA-256 của từng tệp sao chép và xác minh không có tệp chung qua hardlink. Máy chủ thử giữ 127.0.0.1 và độ khó Peaceful. Không cài thành phần hiển thị rời.

[Đối chiếu trước khi chạy](fixture.json) bằng fixture_check.py trên SQLite chỉ đọc và NBT lưu sau shutdown. Bốn slot giáp 100–103 đều có duy nhất một stack tương ứng, cùng chủ, đời 1, revision 3. Đã kiểm checksum 71 dòng giao dịch của nhân vật, đối chiếu bản ghi chế tạo và 3 lần hao mòn mỗi món với biên nhận cha. Không suy ra trạng thái custody đang online từ tệp lưu.

PlayerPackCheck.java chạy bằng JAR thử. Gọi R4Pack trên cổng loopback tạm với lựa chọn Human nam Vanguard và UUID thử. Đường dẫn assets/minecraft/textures/entity/player/slim/kai.png. SHA-256 của PNG 8e268719aaf5cbcc1d2786a8fc695797a4264037f239fe93c745c65b5df6a4a8, trùng từng byte với mẫu GPU. Gói Regalia không ghi đè đường dẫn này. Chưa kiểm thời điểm gửi pack, SUCCESSFULLY_LOADED, EQUIPPABLE sau join, E hoặc F5 thực tế. Phải kiểm cả bốn asset ID ashen:sentinel/human_vanguard_t1 khi online trước khi nhận ảnh.
