# Grip07 · 17/12/2026 · M3 · PARTIAL

Một client Minecraft Java 1.21.4 từ cache, Paper localhost 127.0.0.1:25719, Scale04A Human nam Vanguard. Paper ghi EQUIPPED_VALID/23.76 lúc 17:50:15 và SUCCESSFULLY_LOADED lúc 17:51:08. [Bản offline](../verified.json) và [đối soát sau phiên](checks.json).

| Quan sát | Bằng chứng | Giới hạn |
|---|---|---|
| Cầm tay phải, ô 1 | [Góc thứ nhất](first.png) | Lưỡi hướng lên bên phải, tâm ngắm thoáng. Chắn tay kiếm chạm cuối dòng Poise. |
| F5 | [Sau](rear.png) · [Trước](front.png) | Kiếm hướng lên khi đứng. Chỉ xác minh mẫu T3 này. |
| Đánh vào không khí bằng J | [Còn thấy một phần](strike1.jpg) · [Khuất khỏi khung](strike3.jpg) · [Hiệu ứng F5](strikeF54.jpg) | Ba lần đánh riêng, ảnh Computer Use. F5 chưa bắt được giữa nhịp vung. Chưa xác định nguyên nhân kiếm khuất. |
| Di chuyển | Paper ghi vị trí cách điểm đầu 6,68 khối lúc 17:53:06. Playerdata cuối phiên cách điểm đầu 21,14 khối. | Khoảng cách thẳng, chưa đủ để đánh giá bám tay liên tục khi vừa đi vừa chém. |

So với bản nguồn slate/grip04, 9 stack có ID instance trong playerdata khớp ô, số lượng, loại, template, owner, generation và revision. Hai kiếm T3 giữ 130/140 revision 4 và 110/140 revision 5. Bốn bảng trong checks.json khớp theo SHA-256 của danh sách repr các hàng đã sắp xếp và mã hóa JSON. Không suy ra mọi byte DB giống nhau. Client và Paper đều thoát mã 0.

Đề xuất kiểm tra độ hạ tay trong mô phỏng và khoảng trống HUD trước khi thay đổi tư thế. Giữ nguyên giáp. RELEASE HOLD.
