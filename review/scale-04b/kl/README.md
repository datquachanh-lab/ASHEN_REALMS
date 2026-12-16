# KL · Kiểm chứng vũ khí vật lý tại ô đánh thường

[session.py](session.py) chạy qua giao thức Minecraft 1.21.4 trên Paper 232 nội bộ. Các số ô người chơi là 1–9, dữ liệu Paper dùng 0–8. Dùng bản sao KJ, từ chối pack. Không dùng ảnh của KJ làm bằng chứng hiển thị KL.

- Lượt đổi. Chọn ô 8, /ashen equip, đọc ô và inventory, đánh, chọn ô 9, /ashen equip, đọc lại và đánh. Kiểm đúng một bản mỗi ID. Thoát và shutdown sạch. Kiếm ở index 0, búa ở index 10.
- Restart cùng JAR. Kiểm index 0, summon golem thử riêng cách 2 block, đọc HP, gửi tương tác đánh kèm swing, đọc HP, /ashen unequip weapon rồi kiểm lại. Máu mục tiêu 100 → 68,56107 → 56,925873. Đây là hai lần đo có và không trang bị. Các ID trong playerdata khớp DB, đòn thường vẫn dùng basic_vanguard. Không suy công thức sát thương từ hai giá trị này.
- Lượt đầy trên bản sao KJ khác. Sau khi ghim búa, dùng 25 stack cobblestone lấp chỗ trống. Cầm kiếm ô 9 và đổi. Búa về ô 9. Tháo riêng bị chặn, hai ảnh chụp dữ liệu inventory qua console giống nhau. Đã kiểm đủ 1600 cobblestone, 9 vật phẩm RPG và đòn thường sau đó.
- [KK](../kk/TierQA.java) dùng bản sao JS Rejoin riêng, cấp fixture qua API Core theo JV. [Phiên giao thức](../kk/profile_session.py) chọn bản vẽ và bấm nút thật qua giao thức, Core tự quyết RNG. Đo model khi cầm tại từng revision, đối chiếu receipt và mã trên menu. Một ID duy nhất từ lúc rèn đến revision 11, T7, 150/150. Không tự tạo item qua QA.

Bản thử đầu phát hiện stagePickup chuyển kiếm sang index 11 khi restart. Bản cuối bỏ qua bước dời vũ khí hợp lệ sẵn ở ô 1, vẫn yêu cầu kiểm chứng quyền giữ. Các lần lỗi công cụ QA trước khi đo gồm sai biến thư mục, thiếu hàm đọc chat và đọc nhầm buffer. Không tính các lần đó là PASS. Lỗi truy vấn khóa công khai do chặn Internet trong sandbox offline, chưa đánh giá xác thực online.
