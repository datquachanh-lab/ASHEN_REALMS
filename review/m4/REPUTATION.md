# Danh vọng phe phái · Hội đồng Elarion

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
