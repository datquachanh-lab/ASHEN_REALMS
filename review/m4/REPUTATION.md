# Danh vọng phe phái · Hội đồng Elarion

## Townwalk93 · Xem danh vọng cá nhân

Gõ `/ashen reputation` khi đã chọn lớp, hoàn thành hướng dẫn, ngoài giao tranh và có quyền xem hồ sơ. Người chưa chọn phe nhận hướng dẫn đến Nexus Z −24 từ cấp 20. Sau khi chọn phe, bảng chat ghi tổng điểm, ngày Việt Nam, số quái hợp lệ, tình trạng hiến nạp và các tầng còn thiếu điểm Guardian. Thắng trước lời thề không tính. Đây là tiến độ danh vọng, khác với danh sách ấn mở tầng. Gõ `/ashen guild reputation` để xem tổng của bang.

Lệnh cá nhân dùng cùng phép đối soát biên nhận với bảng bang. Không đọc số dư ví, tạo phiếu hiến, xác nhận giao dịch hoặc sửa trọng số phiếu bầu. Tiến độ ghi ngày tại thời điểm đọc. Gõ lại sau 0 giờ để cập nhật. Nếu danh vọng bị tắt, bảng báo chưa mở. Hệ thống dùng chung giới hạn tra cứu hai giây của sổ nhiệm vụ. Phản hồi cũ bị bỏ qua khi phiên, thế giới hoặc đời nhân vật đổi.

### Phạm vi kiểm chứng

- [Offline](reputation93-offline.json) · 113/113 tập trung và 2.106/2.106 hồi quy. Kiểm nội dung sáu phe, trạng thái hoàn tất ngày, không chọn phe, đọc sai đời, đọc khi còn phiếu hiến và ghi nhận đúng Tầng 7 sau restart.
- [Paper 1.21.4](reputation93-paper.json) · [Công cụ](../../tools/m6/reputation93.py) chạy [dịch vụ Paper](../../tools/m6/Reputation93Probe.java) với bản sao SQLite V4 tổng hợp. Bốn hồ sơ chưa chọn phe, sau đó mỗi hồ sơ lập một lời thề qua dịch vụ Hội đồng. Tám lượt tra sau khi chọn và tám lượt sau restart, mỗi hồ sơ có 0 điểm. Giữ 1.316 biên nhận gốc, chỉ thêm bốn lời thề. Cả 16 bảng khớp qua restart. Hai lần thoát mã 0. Không truy cập được khóa Yggdrasil trong sandbox.
- Chưa nhập lệnh thật, chưa kiểm hiển thị client, đổi ngày thực hay tải nhiều người. Không chuyển kết quả đọc dịch vụ thành nghiệm thu giao diện. Dùng `python -B tools/m6/reputation93.py --report-only` trên máy QA để đối soát bản lưu.

[Bản đồ xây dựng](MAP_BUILDER.html) · [Hội đồng](COUNCIL.md) · [Bằng chứng](prestige-paper.json) · [Đối chiếu sau shutdown](../../tools/m4/audit_prestige.py)

## Xây sảnh

Tại world_nexus, đặt bảy bục đọc sách trống cùng cao độ Y 100, Z −32. Dùng sàn Y 99, đặt bảng tên ngay sau bục, chừa khoảng thao tác trước mặt. Từ khu chọn phe ở Z −24 đi về phía bắc sẽ gặp hàng bục này trước cổng kết truyện. Chừa đường đi ở hai bên bục giữa.

| X | Biển tầng | Nguyên liệu | Mã ví |
|---:|---|---|---|
| −18 | 1 · Valthera | Ashen Iron Shard | mat_floor_01 |
| −12 | 2 · Sylvaris | Gỗ Cổ Thụ | mat_floor_03 |
| −6 | 3 · Khazrund | Hợp Kim Hắc Luyện | mat_floor_05 |
| 0 | 4 · Drak’Gor | Ancient Beastbone | mat_floor_07 |
| 6 | 5 · Noctharis | Grave Metal | mat_floor_09 |
| 12 | 6 · Draconis | Draconic Scale | mat_floor_11 |
| 18 | 7 · Aetherion | Astral Alloy | mat_floor_13 |

## Quy tắc thử

Thiết kế ngày 17/12 nêu ba nguồn điểm. Các mức dưới đây là đề xuất cho sandbox. Danh vọng theo UUID và đời nhân vật. Không mua điểm bằng vật phẩm Vanilla, không cộng điểm từ biên nhận trước khi gia nhập, không tăng trọng số bỏ phiếu.

- Sau khi chọn phe ở cấp 20, dùng tay trống nhấp phải bục để xem danh vọng, tiến độ ngày và lượng nguyên liệu đang có.
- Săn đủ 5 quái thường hoặc tinh anh chênh không quá 5 cấp so với nhân vật nhận 10 điểm. Tự tính từ lần săn đầu hợp lệ trong ngày. Không cần quay về trả nhiệm vụ.
- Mỗi Guardian của một tầng cho 25 điểm ở lần thắng được ghi nhận đầu tiên sau khi chọn phe. Thắng lại vẫn áp dụng quy tắc loot hiện hành nhưng không cộng lại danh vọng của tầng đó.
- Hiến 4 đơn vị nguyên liệu chính ở một trong bảy bục nhận 5 điểm. Chỉ một lần mỗi ngày cho cả bảy bục. Sau khi đọc số dư, giữ Shift và nhấp phải cùng bục trong 200 tick. Khi đổi số dư, ngày, phiên, đời hoặc bục, cần đọc lại. Ngày đổi lúc 0 giờ Việt Nam.
- Danh vọng tích lũy qua ngày. Chưa có phần thưởng đổi điểm hoặc hạng phe. Không thay đổi giá rèn, sát thương, xác suất loot hoặc công thức nâng cấp.

Mặc định tắt. Bật eternal-council.enabled và eternal-council.reputation cùng hệ thống nhiệm vụ và cổng Dawnwatch trên bản sao sandbox. Khi tắt, dữ liệu cũ vẫn còn. Chưa đánh giá chi phí đọc lịch sử danh vọng dài hạn ở tải 100 người.

## Bằng chứng và giới hạn

JAR `bad926d359024593d47954ef342f8fff946459c179d723843e3a6d0da20d8895`. 277/277 ca tập trung, 1.705/1.705 hồi quy. Có kiểm tra sai đời, xác nhận ngày cũ, sai bục, số dư thay đổi, trừ đồng thời, lỗi ghi biên nhận sau bước trừ và đọc lại sau mở lại SQLite. Chưa quan sát chuyển ngày thực tế.

Paper localhost sử dụng dịch vụ của plugin trên bản sao dữ liệu tổng hợp. Bảy hồ sơ cấp 50, đủ sáu phe, mỗi hồ sơ thử một loại nguyên liệu. [Công cụ đo](probe/PrestigeProbe.java) đặt rồi hoàn trả bảy bục trên map phẳng. Gọi dịch vụ với xác nhận mô phỏng, sáu lượt săn và hai lần thắng Guardian Aetherion mỗi người, cả lượt gửi lặp. Mỗi người nhận 40 điểm, ví trừ đúng 4 nguyên liệu ngoài số loot cộng vào. Kiểm tra toàn bộ số dư, vàng và các hàng item_instances trong SQLite. 2.296 biên nhận cũ giữ nguyên, thêm 112 dòng gồm 7 lời thề, 56 giao dịch chiến lợi phẩm và 49 biên nhận danh vọng. Paper dừng sạch.

Chưa kiểm chứng nhập liệu từ client, chiến đấu trực tiếp, inventory vật lý hoặc tải cao. Không suy ra tương tác Shift thành công từ kết quả dịch vụ. RELEASE HOLD.
