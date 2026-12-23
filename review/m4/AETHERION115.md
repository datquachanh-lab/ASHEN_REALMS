# Summit115 · Aetherion tại Eternal Nexus

**RELEASE HOLD** · Mẫu phát triển chạy trên localhost. [Xem BBMODEL](../../asset_workspace/eternal_nexus/eternal_aetherion.bbmodel) · [Luồng trận và phiếu mùa](AETHERION114.md)

![Bốn góc dựng trực tiếp từ model và atlas](aetherion115.png)

Vầng sáng vỡ có sáu ấn, cánh phân mảnh và lõi sao tím giúp nhận ra Aetherion giữa các vùng báo đòn. Ảnh trên được dựng từ hình học và atlas ở tư thế nghỉ, chưa có ảnh Minecraft. Kích thước ngang, cao và sâu lần lượt là 5,40 × 4,97 × 1,77 khối. Model có 10 xương, 264 khối và 3.168 tam giác trước chuyển đổi. Atlas 256 × 256 được nhúng trong tệp.

## Phạm vi tích hợp

- `MobModels` kiểm riêng mã và SHA-256 của Aetherion ở `world_eternal_nexus`. Danh sách 23 model mỗi tầng giữ nguyên. Không dùng Aetherion trên bảy tầng.
- `AetherionRaid.spawn` gắn hình lên Husk sau khi đăng ký trận. `AetherionFight` gửi tín hiệu ở tick bắt đầu của từng đòn. Chuyển động nghỉ dùng `idle`. Bốn tín hiệu là `mark`, `cross`, `pulse` và `eclipse`. Tính sát thương, vùng đánh và thời điểm trúng vẫn do Core quyết định.
- Bộ hiển thị dùng chung trong một thế giới. Khi có người xem chưa nhận pack, bộ hiển thị trở về Husk theo cơ chế cũ. Cần kiểm lại khi có người thật vào và từ chối pack.

## Tính tương thích

[Kiểm tra pack](../../tools/m6/audit115.py) so sánh trực tiếp với Summit114. Tất cả 6.847 đường dẫn cũ còn nguyên, một tệp thay đổi nội dung là `bm_models.json`. Thêm 59 JSON hình học và một PNG. Mọi khối có đủ sáu mặt, UV nằm trong biên, pixel RGBA khớp atlas gốc. Cả 1.275 mục cũ giữ nguyên nội dung model theo thứ tự, nhưng **778 mã dịch thêm 9** sau khi chèn 498–506.

Dùng đồng bộ Core, ValtheraVisuals, thư mục BetterModel và pack trong cùng bộ. Không trộn với pack hoặc cache Summit114. Nếu cần quay lại, dùng nguyên bộ Summit114 trên bản sao riêng. Chưa kiểm trường hợp client giữ pack cũ.

## Kiểm chứng

- [Maven offline](aetherion115-offline.json) đạt 11/11 tập trung và 2.139/2.139 hồi quy. Đối chiếu 751 đầu vào Git, bytecode các lớp thay đổi và 314 XML hồi quy. Giữ SQLite V4.
- [Paper 1.21.4-232](aetherion115-paper.json) cùng BetterModel 2.2.0, Java 21 và 10 plugin. Hai lần khởi động nhận 162 model, hai pack tải qua loopback đúng hash, chín UID khớp, SQLite toàn vẹn, không có hồ sơ, hai lần tắt sạch. Mỗi lần còn 15 cảnh báo mốc bản đồ trước lúc thế giới sẵn sàng và lỗi khóa Yggdrasil trong môi trường offline.
- [Phép thử riêng trên Paper](aetherion115-probe.json) dùng Husk tạm, kiểm từ chối khi thiếu thẻ boss, đúng một tracker khi đủ điều kiện, không thêm hitbox, cả bốn tín hiệu được nhận trên cùng UUID và dọn tracker sau khi xóa thực thể. Các tín hiệu được gửi liên tiếp trong một tick để kiểm API. Chưa quan sát chuyển động hoàn chỉnh hoặc chiến đấu thật.
- Chưa kiểm đăng nhập, nhận pack, góc nhìn, hoạt ảnh theo nhịp sát thương, tải nhiều người hoặc bỏ phiếu trên client. Chưa xác nhận chất lượng mỹ thuật trong game.

Bộ riêng `Summit115-private.zip` ở máy phát triển. [Quy trình dựng](../../tools/m6/summit115.py) giữ nguyên 751 tệp từ Summit114, thay bốn tệp và thêm một BBMODEL. Kho Git chỉ chứa mã, hình mẫu và kết quả đã lọc.
