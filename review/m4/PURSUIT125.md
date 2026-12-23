# Summit125 · Hồi máu sau khi mất mục tiêu

Quái đi săn, tinh anh, mini boss dùng nhịp quét 5 tick. Guardian và Warden đang còn trận dùng nhịp 1 tick sau khi không chọn được đối thủ. Lần hồi đầu sau 60 tick AI liên tục không có mục tiêu, sau đó mỗi 20 tick thêm 10% HP tối đa, tối đa 100%. Tính theo tick máy chủ. Quái đang quay về sau khi vượt giới hạn được tính là rời giao tranh nếu không còn đạn đang bay. Ngắt chuỗi khi có mục tiêu, mất nhịp quan sát, trúng đòn HP hoặc Poise. Không hồi sinh, không tạo chiến lợi phẩm, không chỉnh sát thương. Khi hồi đầy, bỏ đóng góp chia XP cũ của quái ngoài bãi.

Guardian vẫn kết thúc khi sân trống. Aetherion vẫn hủy trận khi đội hình không hợp lệ, không tự sửa HP do raid quản lý. Không thay cơ chế chống gian lận của săn đơn.

[423/423 tập trung và 2.177/2.177 hồi quy](pursuit125-offline.json). [Đo trên Paper](pursuit125-paper.json) bằng [plugin kiểm thử riêng](../../tools/m6/Pursuit125Probe.java) tạo Ash Boar và Armored Warbear có AI thật, không trọng lực, HP đầu thử 50%. Đối chiếu HP logic và thân qua 152 tick. Lợn rừng hồi ở tick 63, 83, 103, 123, 143. Gấu hồi ở tick 65, 85, 105, 125, 145. Không chạy client, chưa quan sát người chơi thực tế chạy khỏi tầm, đổi mục tiêu tổ đội hoặc Guardian trong trận.

Bộ riêng dựa trên Summit124. NMinimap vẫn nạp trong thử nghiệm không người, F1-02 còn mở. Lệnh /ashen map độc lập. Không dùng bộ này thay thế trực tiếp máy playtest có các thay đổi riêng về tuyết, Lò Rèn và visual thủ công. Các lần chuẩn bị trước thiếu thư mục mẫu rồi trùng thư viện đã dừng trước startup. Lần cuối dùng lại cache localhost đã kiểm trùng byte. RELEASE HOLD.
