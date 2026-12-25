# Summit141 · Đối chiếu playtest 25/12/2026

**RELEASE HOLD** · Bản phát triển chỉ kiểm offline. Không thay JAR, pack, bản đồ, tài khoản hay dữ liệu của phiên chơi.

## Hai phiên bản cần phân biệt

- Trên đĩa, hai JAR trong `.runtime_sandbox/m4_playtest116_f1/server/plugins` khớp SHA-256 trong báo cáo. Log startup lúc 07:34 ghi 162 model, keepInventory trên 11 world, GPS, Frame127 và Done sau 21,230 giây. Không có dòng /ERROR hoặc /SEVERE ở lần đọc. Log startup không kiểm chứng hành vi trong trận.
- Pack cục bộ khớp SHA-1 trong server.properties. Kiểm được 12 ô phủ chọn nhân vật, 12 ô phủ kỹ năng và 147 model có dịch chuyển tay phải góc thứ ba [0, 5, 4.5]. Chưa xác minh pack trên máy người chơi khác.
- Mã mới chỉ nằm trong worktree phát triển. [Mã băm và kết quả](open141-offline.json) tách file playtest khỏi bằng chứng offline.

## Săn và giao dịch

Luật playtest thay thế hướng dẫn ghép ở Summit138–140. Mini-boss không thu mảnh. Vẫn phải đúng bãi, đủ điều kiện nhân vật và đứng ngoài vùng cấm sinh quái. Guardian cần **hoàn thành bước 4**. ValtheraQuests.evaluate cộng số lượt hạ các loài mục tiêu. ValtheraJournal kiểm tiến độ cùng các điều kiện vào tầng. Cấu hình tầng 1–6 yêu cầu 1 lượt mini-boss, tầng 7 yêu cầu 2 lượt, kèm mục tiêu tinh anh. Không có điều kiện hạ đủ bốn loài khác nhau. Giữ nguyên các ngưỡng này.

- /ashen hunt keys hiển thị số dư. Chat cũ hoặc lệnh bind không trừ mảnh. /ashen hunt open mở một hòm. /ah find t1 đến t7 tìm hàng ở Nexus. Quy tắc khóa trước đây vẫn được kiểm riêng ở tầng lưu trữ. PaperValthera chọn LairPolicy.OPEN một cách tường minh.
- Mảnh và hòm trước giảm theo cấp lần lượt là 30% và 3% với quái thường, 55% và 10% với tinh anh. Mini-boss có 75% cơ hội rơi phần chìa khi đủ điều kiện nhận thưởng. Mảnh còn giao dịch được, nhưng việc mở sân không tạo nhu cầu tiêu mảnh. Cần đo cung cầu trước khi cân bằng thêm.
- HuntShare chỉ cấp phần thưởng cho thành viên vẫn hợp lệ sau kiểm tra cấp và đời nhân vật. Gộp XP ×3, vàng và phần rơi được phép của Warden vào cùng một lần ghi và một thông báo. Không nhân bản đá hoặc nguyên liệu rèn. Lịch sử mới lấy số lượng từ biên nhận nguồn đã kiểm tra và cờ hỗ trợ. Biên nhận cũ thiếu cờ vẫn chỉ chứng minh XP, không tự cộng bù.
- Hệ số Arcanist và bán kính Sacred Shield được giữ theo playtest. Tỷ lệ giảm hệ số khác tỷ lệ giảm sát thương. Với đầu vào bằng 0 cho phần cộng thêm, Meteor Fall trước phòng thủ từ 24 × 2,45 = 58,8 xuống 21 × 2,15 = 45,15 (giảm 23,2%). Không áp dụng tỷ lệ này cho mọi người chơi.

## Kiểm chứng

Kết quả cuối 386/386 tập trung, 2.239/2.239 hồi quy trong 339 báo cáo XML, không bỏ qua ca nào. Đối chiếu src và pom.xml khớp bản sao m4_townwalk141d. Không đóng gói JAR mới.

Lần đầu gặp 5 lỗi giữa kỳ vọng khóa sân, định tuyến ngoài đường và chữ nhận chìa. Giữ ca khóa riêng, thêm ca mở không cần biên nhận, kiểm lại đích đến khi lệch đường và giữ kiểm tra từ chối trạng thái sân sai. Hồi quy kế tiếp phát hiện 7 ca cũ về lớp phủ và cân bằng. Đã cập nhật các giá trị tham chiếu độc lập từ thiết kế playtest, kiểm đủ 24 ô của tiêu đề chọn tộc. Không đổi công thức để khớp test.

[Warden141Probe](../../tools/m4/Warden141Probe.java) dùng 48 nhóm thử độc lập trên SQLite V4, mỗi nhóm có người kết liễu, một Warden và một Vanguard. Mô phỏng 32 lần hạ tinh anh và 16 lần hạ mini-boss tầng 1. Gửi lại từng kết quả, kiểm tra 96 ví và nhật ký. Mẫu Warden nhận tổng 3.448 vàng, 19 mảnh, 11 phần chìa và 6 hòm. Đây là một mẫu ngẫu nhiên, không phải mức thưởng đảm bảo. Chưa kiểm điều khiển nhân vật, hiển thị client, xác thực hay tải thực tế. Không phát hành.
