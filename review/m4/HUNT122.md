# Summit122 · Thông báo thưởng săn

Khi Core xác nhận lượt hạ ngoài đấu trường Guardian, chat gộp phần thưởng trong 40 tick kể từ lần nhận đầu. Người kết liễu thấy XP cá nhân, vàng và tên nguyên liệu hoặc đá. Mỗi đồng đội chỉ thấy lượng XP đội thực nhận. Nếu đổi vai trong cùng khoảng thời gian, hai loại XP vẫn tách riêng. **Nhật ký** gọi `/ashen hunt history`.

## Giao dịch và phiên

- [ValtheraLoot](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraLoot.java) trả kèm các khoản chia đã ghi trong giao dịch. Không chia lại dựa trên số người ở thời điểm thông báo. Không thay công thức, schema, vật phẩm, ví hay định dạng biên nhận.
- [PaperValthera](../../src/main/java/com/ashenrealms/rpg/listeners/PaperValthera.java) giữ lượt sống tại thời điểm chốt hạ. [PaperSkills](../../src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java) chuyển việc kiểm tra người nhận sang luồng chính, đối chiếu phiên, thế giới, quyền hồ sơ, đời nhân vật và trạng thái sẵn sàng cả khi nhận và gửi.
- [HuntMessages](../../src/main/java/com/ashenrealms/rpg/listeners/HuntMessages.java) bỏ qua kết quả phát lại, mã không khớp và khoản rỗng. Trong một đợt gộp, biên nhận trùng chỉ được tính một lần cho mỗi người. Rời phiên, chết hoặc đổi thế giới có thể làm mất thông báo đang chờ. Phần thưởng đã lưu không bị thu hồi hay cấp lại.
- Việc không nhận được chat không chứng minh giao dịch thất bại. Khi có nghi vấn, kiểm tra nhật ký và `/ashen hunt wallet`.

## Phạm vi kiểm chứng

[SQLite thử nghiệm](../../src/test/java/com/ashenrealms/rpg/database/HuntMessageReceiptTest.java) đối chiếu từng khoản với biên nhận của ba nhân vật, phát lại với đội khác và lỗi khi ghi sau phần chia của đồng đội. [Kiểm thử thông báo](../../src/test/java/com/ashenrealms/rpg/listeners/HuntMessagesTest.java) kiểm quyền riêng tư, mã sai, callback cũ, thanh lọc khi thoát, gộp và tràn bộ đếm tick.

Lần biên dịch test đầu thiếu khai báo SQLException ở phép thử chèn lỗi, đã sửa trước khi chạy bộ test. Thay đổi cục bộ về khối dưới chân quái nằm ngoài bản được kiểm. Chưa kiểm bằng client, chưa kiểm trận săn thật hay tải đông người. RELEASE HOLD.
