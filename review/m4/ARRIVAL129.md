# Summit129 · Chọn bãi khi vừa đến tầng mới

Ở Sylvaris, cổng có thể mở khi nhân vật đạt cấp 8 và đã hoàn thành các điều kiện Valthera. Bãi đầu tiên có quái từ cấp 9. Mở cổng không đảm bảo người chơi đã ngang cấp với quái. Không thay đổi khóa tầng, thưởng, độ khó hay số dư.

Tại Tầng 2–7, khi Core vừa xác minh quyền ở tầng, nhân vật trong bán kính 12 khối và chênh cao tối đa 3 khối từ điểm đáp có thể thấy tên tầng, cấp hiện tại và dải cấp của bãi do la bàn chọn. Cần phiên hợp lệ, đúng đời và đủ điều kiện đi lại. Có thể thấy lại sau khi đăng nhập tại điểm đáp. Không gửi theo từng bước chân.

- **Nhiệm vụ** mở `/ashen quest guide`. Nếu cấp còn thấp, ưu tiên nhiệm vụ trong thành và cảnh báo quái mạnh hơn. Không tự động nhận nhiệm vụ.
- **Dẫn tới bãi** dùng `/ashen hunt guide` khi đủ cấp bãi và có tuyến. Khi nhấp, máy chủ xét lại điều kiện giống nút la bàn trong bảng săn, tính lại từ vị trí và cấp hiện tại. Nhấn lại cùng tuyến để tắt. Lệnh thủ công vẫn theo quy tắc của la bàn.
- **Bảng săn** mở `/ashen hunt`. Không tự dịch chuyển, không ép mở menu, không thay lựa chọn tuyến nếu người chơi chưa nhấn.

[Offline](arrival129-offline.json) · 514/514 tập trung, 2.185/2.185 hồi quy, 776 đầu vào đã đối chiếu. [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/gui/FloorArrivalTest.java) so bãi gợi ý và tuyến theo từng cấp, kiểm chặn sai thế giới, ngoài vùng, cấp và đời không hợp lệ.

[Paper và restart](arrival129-paper.json) · Sáu điểm đáp đạt kiểm tra an toàn của Core. Đã đọc lại 48 thông báo sau khi mã hóa bằng Adventure, gồm 42 cấp nằm trong dải và 6 cấp ngay dưới ngưỡng. Bảng sau lấy tại tâm điểm đáp, vị trí khác có thể gợi ý bãi cùng dải gần hơn.

| Tầng | Bãi gần điểm đáp | Cấp quái |
|---|---|---|
| 2 Sylvaris | 2 · Tán hoa | 9–11 |
| 3 Khazrund | 1 · Mỏ nhiệt | 17–19 |
| 4 Drak’Gor | 1 · Cồn bọ cạp | 24–26 |
| 5 Noctharis | 1 · Nghĩa địa chuông | 31–33 |
| 6 Draconis | 1 · Sườn dung nham | 38–40 |
| 7 Aetherion | 1 · Đảo sao | 46–48 |

[Đầu đo Paper](../../tools/m6/Arrival129Probe.java) gọi trực tiếp hàm dựng thông báo với dữ liệu cấp độ mẫu. Không kiểm việc người chơi đi qua cổng, đăng nhập, thời điểm nhận tin, bấm nút hoặc đi hết tuyến. Chưa đưa Core mới lên máy playtest. RELEASE HOLD.
