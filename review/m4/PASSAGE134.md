# Summit134 · Chỉ đường trên minimap

Tuyến được vẽ lên bản đồ của từng người qua sự kiện AsyncMapRenderEvent của NMinimap 1.0.9-quickfix-3. Bản này gỡ hiệu ứng dẫn đường END_ROD trong thế giới. Mốc tọa độ vẫn dùng được nếu không có minimap. Các hiệu ứng chiến đấu giữ nguyên.

![Minh họa từ sự kiện Paper, nền mô phỏng theo lưới đường Nexus](passage134-gps.png)

- Chọn cổng trong `/ashen tower`, chọn bãi, dịch vụ hoặc điểm chờ trong `/ashen hunt`. Chọn lại để dừng tuyến đang theo. Lối đi qua cổng vẫn do người chơi tự bước qua.
- Tuyến tím viền tối cập nhật khi di chuyển. Mũi tên trắng ở mép khung chỉ hướng đi tiếp. Hình thoi vàng đánh dấu đích. Các đường đã có dữ liệu dùng mốc rẽ. Những điểm chỉ có tọa độ hiện hướng thẳng trong tối đa 30 giây, không bảo đảm tránh vật cản.
- Sau nhiệm vụ cuối tầng, nếu còn thiếu cấp, `/ashen quest` cho nút dẫn tới bãi phù hợp. Khi đã đủ điều kiện mở đường và có cổng hoạt động, nút chuyển sang chỉ đường về Nexus.

## Bằng chứng

[Kiểm thử ngoại tuyến](passage134-offline.json) đạt 208/208 tập trung và 2.211/2.211 hồi quy, gồm 42 tuyến từ thành tới bãi và các lối ra Nexus. [Paper](passage134-paper.json) kiểm 43 lựa chọn luyện cấp, 7 hướng về và 6 giới hạn cấp qua hồ sơ giả lập.

Tại `.runtime_sandbox/m4_passage134/fresh.log`, công cụ [Passage134Probe](../../tools/m6/Passage134Probe.java) gửi sự kiện thật với hai đối tượng người chơi mô phỏng. Tuyến từ X 0 Z 12 qua X 0 Z 47 và X -36 Z 47 đến X -36 Z 50 đổi 379 pixel ở A. B nhận đúng nền ban đầu. Sau khi A dừng, bản đồ của A cũng trở về nền ban đầu. Ảnh trên mô phỏng địa hình và tâm người xem, chưa kiểm shader, hướng xoay hoặc độ rõ trên client.

Bản thử khởi động và restart qua localhost. Không có người chơi đăng nhập. Không thay server Radmin. Không dùng ZIP cũ của Summit132 để xác nhận hiển thị. RELEASE HOLD.
