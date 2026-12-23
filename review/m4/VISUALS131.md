# Summit131 · Thanh máu và vòng đời mô hình quái

**Phạm vi** · Bản phát triển trên Paper 1.21.4 build 232, BetterModel 2.2.0, SQLite V4. Không thay plugin manual v6 trên máy chơi thử. RELEASE HOLD.

## Thay đổi

- [ValtheraHost](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraHost.java) đưa HP tối đa của cấu hình trận vào adapter. Chữ ký hai tham số cũ vẫn dùng được. Với host không có HP logic do Core cung cấp, adapter không đoán con số.
- [ValtheraVisuals 0.4](../../tools/m4/visuals/ValtheraVisuals.java) chọn idle, walk hoặc run theo quãng đường trên mặt phẳng. Đòn vung không xác nhận trúng. Chỉ phát phản hồi mất máu khi số đo giảm. Mẫu cách bốn tick có thể bỏ qua đòn bị hồi bù giữa hai lần đo.
- Tên và HP dùng TextDisplay không lưu xuống world. Khi chết hoặc bị gỡ, chỉ dọn nhãn và tracker của đúng host. Lượt sau một tick chỉ thử dọn lại đối tượng cũ nếu còn mở. Không quét xóa registry. Giữ chính sách nhận pack, không đổi gamerule, loot hoặc giáp.
- NMinimap và AshenFrame127 được giữ bật. Chưa kiểm lại ngắt kết nối trên client.

## Bằng chứng

[Offline](visuals131-offline.json) · 553/553 tập trung, 2.188/2.188 hồi quy, không bỏ qua. Kiểm 778 đầu vào của Core. Adapter biên dịch riêng.

[Probe](../../tools/m6/Visuals131Probe.java) · [Paper](visuals131-paper.json) · Thử bằng thực thể trong bản sao trống, không dùng hồ sơ người chơi. Guardian cơ sở hiện 5.320 rồi 2.660 HP khi đổi máu thân Husk từ 1.024 xuống 512. Kiểm trạng thái idle, lệnh attack của Ash Boar và hurt của Guardian. Sau khi đặt HP bằng 0, tracker đóng, nhãn biến mất, Ash Boar và Husk thường vẫn còn. Gỡ Ash Boar riêng cũng dọn nhãn. Lượt restart bỏ probe. Lỗi lấy khóa online trong môi trường cô lập và cảnh báo marker sớm được ghi riêng.

**Chưa chứng minh** · Chuyển động nhìn từ client, gói hủy thực nhận, xác ảo F1-05, sát thương của người chơi, PvE nhiều người, tải thực tế. Không đánh dấu F1-05 đã hết chỉ dựa vào trạng thái tracker. Khi kiểm client, cần hai góc nhìn cùng trận, đứng yên sau lúc boss chết, chưa đổi tầng hoặc ra khỏi tầm nhìn.
