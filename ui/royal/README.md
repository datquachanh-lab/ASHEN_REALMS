# Ashen Realms · Hoàng Gia

Mở [Preview.html](Preview.html) từ thư mục đã tải về. Chọn lớp, tộc và giới tính, bấm từng biểu tượng rồi xoay góc nhìn. Khung minh họa dùng hình V5 hiện có. Đường hạt lấy từ CastCue.frame trong JAR HP. Chuyển động được phát chậm, lặp lại để so sánh. Chớp tiếp xúc cần trúng đích thực tế nên không có trong mô phỏng.

![Vanguard](draw/demo-bar0.png)
![Arcanist](draw/demo-bar1.png)
![Ranger](draw/demo-bar2.png)
![Warden](draw/demo-bar3.png)

[Hồ sơ](draw/demo-profile.png) · [Sổ kỹ năng](draw/demo-3.png) · [Lò Rèn](draw/demo-4.png)

Các ảnh minh họa bố cục sử dụng số và biểu tượng mẫu. Trong game, ô 1 giữ vật phẩm thật của Core, ô 6 theo tộc, ô 7 là tuyệt kỹ. Ô 8–9 dành cho đồ thật. Số vàng, công thức và vật phẩm Lò Rèn theo dữ liệu khi mở. Người chơi rê vào vật phẩm để xem chi phí. Hồ sơ dùng số tài nguyên làm tròn và chỉ số hiệu lực. Khi thiếu tộc, giới tính, hoặc chuỗi dài quá vùng hiển thị, hồ sơ dùng giao diện cơ bản. Chân dung đại diện tộc và giới tính, không phản ánh trang bị đang mặc.

## Gói tùy chọn cho Java 1.21.4

Chạy python build.py với JDK 21, Tahoma và Times New Roman trên Windows từ checkout có đủ 14 ảnh V5. ForgeArt.java dựng sprite, glyph và các khung từ panel.png và atlas.png. Hai nguồn mỹ thuật này được tạo mới với ImageGen. Preview.html chứa mẫu quỹ đạo đã trích riêng từ JAR HP. Sau khi đổi kỹ năng cần lấy mẫu lại.

- AshenRoyal.zip · format 46 · SHA-1 580a7a65ea36d66fed96af22c94152f0db40a7f9
- ID dùng cho bản này `6573a410-1d05-4b86-872f-42cdb7e29082`. Khi kiểm sandbox, server cần gửi đúng ID và pack tùy chọn. Chỉ bật tiêu đề font sau SUCCESSFULLY_LOADED của phiên đó. Cài ZIP phía client riêng lẻ không bật được tiêu đề. Chưa cấu hình phát pack.
- Gói đổi khung hotbar chung và chọn biểu tượng cho 27 model theo chuỗi custom_model_data riêng. Cần kiểm xung đột nếu có pack khác thay cùng sprite hoặc model. Không đổi PDC, đồng hồ hồi chiêu, giao dịch hoặc identity.
- Chờ kiểm trong client về căn nhãn, lớp vẽ trên item, dấu tiếng Việt, màn hình thấp, GUI scale, tương phản hồi chiêu, từ chối pack, ngắt kết nối và chi phí hạt. Chỉ caster thấy hiệu ứng bổ sung. Mỗi lần phát có tối đa 12 hoặc 30 hạt bụi trong 2 hoặc 8 tick. Một chớp tối đa 5 hạt nếu còn hiệu ứng và có báo cáo trúng hợp lệ, nhìn thấy mục tiêu. Đòn đến trễ có thể không có chớp.

RELEASE HOLD.
