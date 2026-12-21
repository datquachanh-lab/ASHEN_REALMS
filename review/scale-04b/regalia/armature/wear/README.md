# M3 · Human Vanguard V5 · Kiểm tra bốn vị trí giáp

**OFFLINE PARTIAL · Minecraft F5 NOT_RUN · RELEASE HOLD**

[Ảnh Slim](wear-slim.png) · [Ảnh Classic](wear-classic.png) · [Số đo](combinations.txt) · [SHA-256](verification.json)

NativeArm.java gọi gco và gdh từ bản cache 1.21.4 đã kiểm hash để lấy các đỉnh, pháp tuyến, trục và UV. Không gọi vòng lặp game. BodyCheck.java đưa các nhóm đỉnh vào OpenGL 3.2 với góc xoay dựng riêng. Sử dụng cùng texture Kai của bản thử cho cả hai kiểu tay nhằm so hình học. Đây không phải ảnh F2 hay bộ skin Classic riêng.

wear.py chuyển mesh Human nam V5 thành dữ liệu thể tích cho mũ, thân, tay, quần và giày trên cùng một bộ Sentinel T1. Hai chi đối xứng sử dụng hình học bên phải. Tà và áo choàng dùng độ xòe cố định dưới đai. Không có mô phỏng vải, chưa loại trừ xuyên khi nhảy, cúi hay đánh. Chưa kiểm trực tiếp các góc nhìn sát tường.

Đã kiểm 16 tổ hợp × 3 góc × 2 dáng tay. Mỗi điểm ảnh mới trên bộ kết hợp phải xuất hiện ở một trong những món mặc riêng trong phép thử tương ứng. Mặt trước và chéo phân biệt 16 trạng thái. Phía sau phân biệt 12, kiểm độ sâu cho thấy chính áo choàng che quần. 198 phép chiếu biên và 4 đối chứng trong controls.txt dùng dữ liệu gói giáp tay trước đó với shader mới. Không gán kết quả đó cho cả bộ.

Gói V5-wear-local.zip chỉ dùng riêng trong thư mục thử. Không ghi đè Regalia. Chưa chứng minh client nạp shader, FPS, chi phí VRAM, đồng bộ khi chạy thật, tương thích các pack khác hoặc multiplayer. Hai texture dữ liệu chiếm 40 MiB RGBA chưa kể mipmap. Không triển khai hàng loạt.
