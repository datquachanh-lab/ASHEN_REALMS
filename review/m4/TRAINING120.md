# Summit120 · Bài tập đầu tiên tại Valthera

Người chơi mới có thể nhận kiếm tập ngay trong vùng an toàn. Trước đây `PaperSkills.refresh` chỉ thử gửi thông báo bắt đầu lúc đồng bộ thanh kỹ năng. `train` bỏ qua khi còn ở vùng an toàn, và bước ra khỏi vùng này không nhất thiết đồng bộ lại. Gõ `/ashen hunt` vẫn có thể hỏi tiến độ.

## Thanh hướng dẫn riêng

Trong gói sandbox bật hướng dẫn và Dawnwatch, Core đọc trạng thái mỗi 10 tick trên Tầng 1 cho người chơi đủ điều kiện tập, có quyền hồ sơ, đã xác minh phiên và trang bị, ở chế độ Survival hoặc Adventure. Thanh dùng BossBar Vanilla. Không cần pack. Không chiếm ô vật phẩm hoặc thanh HP.

| Trạng thái | Nội dung |
|---|---|
| Chưa nhận diện đúng kiếm tập | Kiểm tra ô 1 và chỗ trống trong túi |
| Vùng an toàn | Ra ngoài để tập, tra vị trí bằng `/ashen hunt` |
| 0/2 | Đánh trúng quái và né |
| 1/2 | Chỉ nhắc động tác còn thiếu |
| 2/2 | Chờ xác nhận từ Core |
| Không xác nhận được | Kiểm tra `/ashen profile`. Không tự gửi lại |

F là phím đổi tay mặc định. Nếu đã đổi phím, dùng phím đổi tay hiện tại. Phải hoàn thành cả hai hành động trong cùng lượt sống và thế giới. Không mở lớp, cho vàng hay cấp vật phẩm qua thanh hướng dẫn. Thanh bị gỡ khi mất điều kiện, kết thúc lượt sống hoặc tắt plugin.

## Đối chiếu

[Offline](training120-offline.json) đạt 185/185 tập trung và 2.158/2.158 hồi quy. [Paper](training120-paper.json) đạt 20 trạng thái. Khởi động lại sau khi gỡ công cụ đo, không có người chơi, SQLite V4 toàn vẹn. Gói riêng dùng lại 755 tệp từ Summit119. Vẫn có cảnh báo mốc bản đồ và lỗi lấy khóa xác thực online trong môi trường cô lập.

- [Kiểm thử trạng thái](../../src/test/java/com/ashenrealms/rpg/listeners/TrainingHudTest.java) kiểm cả hai thứ tự, đọc tiến độ khi chưa bắt đầu, sai đời, đổi lượt sống và thông báo đến muộn.
- [Phép đo Paper](../../tools/m6/Training120Probe.java) dùng trạng thái đầu vào tổng hợp trên một BossBar thật không có người xem. Mỗi trạng thái được vẽ hai lần để so nhãn, màu và mức hiển thị. Phép đo không chứng minh người chơi thấy thanh hoặc đã thực sự hoàn thành bài tập.
- Chưa mở client. Cần kiểm từ vùng an toàn tới bãi quái, đầy túi, né hoặc đánh trước, chết khi đạt 1/2 và chọn lớp sau khi lưu. RELEASE HOLD.
