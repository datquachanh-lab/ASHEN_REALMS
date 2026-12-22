# Townwalk84 · Đăng nhập sau tử trận và gói ngoại hình

## Phạm vi QA83

[Biên bản Antigravity](QA83_CLIENT_PROGRESS.md) tại [d983ed7](https://github.com/datquachanh-lab/ASHEN_REALMS/commit/d983ed7) dùng Summit82 và JAR Core 83. Mã SHA-256 khớp [bản đóng gói](council-guide83.json) và JAR trong thư mục m4_townwalk83. Bảy commit sau 708ae97 đến d983ed7 chỉ bổ sung tài liệu. Các số liệu client dưới đây do Antigravity báo cáo, chưa đối chiếu trực tiếp ảnh hoặc DB c83.

- Hai client đã kiểm các luồng tổ đội, kho bang, trao đổi, chợ, từ chối đổi đội trong trận Guardian. Lượt săn Ash Cultist ghi nhận người hạ quái nhận 13 XP, 12 vàng và một đá T1. Người cùng đội gần đó nhận 12 XP. Có dịch chuyển hỗ trợ.
- Giữ nguyên OWNER_PASS và NOT_RUN trong biên bản. Chìa thử chưa chứng minh chuỗi nhiệm vụ tự nhiên. Chưa xác minh chiến thắng Guardian bằng biên nhận của lượt đó. Hai ca NO_WEAPON khi thử BUSY không chứng minh mất kiếm T5.
- Biên bản từng ghi hai tài khoản có quyền OP tạm trên c83. Chưa xác minh thu hồi, không dùng bản này để phát hành.

## Khi mất dấu vũ khí

Trước đây, nếu còn ô WEAPON trong DB mà không đọc được đúng stack, PaperWeapons bỏ yêu cầu kiểm tra và giữ trạng thái chờ. Không có lần nhặt lại thì hết 200 tick.

Core 84 chỉ mở nhánh vào tay không nếu vật phẩm vắng mặt trong các ô nhìn thấy (kể cả con trỏ, rương Ender và bảng đang mở). DeathDurability đối chiếu ô lưu, chủ, đời, bản ghi vật phẩm, chuỗi biên nhận và chi tiết hao mòn WEAPON tại đúng revision mới nhất, từ cái chết EFFECTIVE với keepInventory tắt. Không lấy thời gian chờ làm bằng chứng. Không khẳng định đồ còn trên mặt đất.

- Kiểm lại phiên và vật phẩm trước khi chốt tài nguyên. Nếu nhặt được trong lúc chờ thì dùng lại vé ban đầu để kiểm stack thật. Nếu vẫn vắng, tính lại chỉ số không có vũ khí. Giữ ô lưu để tìm lại đúng instance.
- Không tạo đồ, tự giao lại, sửa PDC khi vắng mặt hoặc xóa ô DB. Khi nhặt thật vẫn phải qua xác minh, CAS khi cần và đọc lại trước khi cộng bonus.
- Ngoài phạm vi gồm thiếu biên nhận, revision khác, chết khi không xác minh được kiếm, vũ khí đã hỏng trước khi chết hoặc keepInventory bật. Có thể tiếp tục bị từ chối. Không có dữ liệu để khẳng định cả hai tài khoản QA83 đều đủ điều kiện.

## R4 HD

RoyalUi.Offers đề nghị Royal Regalia riêng cho người mới vào. R4Pack chỉ đóng gói skin theo ô và pack.mcmeta. Màn tải Mojang chưa chứng minh mọi client tải lại 74,9 MB.

R4Appearance giữ ZIP đã phát khi tất cả ô đang có người vẫn ánh xạ đúng. Khi hết người sẽ xóa bản đang phát. Nếu ô có người chưa chọn, xung đột, thay tộc, giới tính hoặc lớp, Core phải loại ánh xạ cũ khi không còn đúng. Đổi ngoại hình thực vẫn có thể gây tải lại. Không thay UUID hay tăng giới hạn 18 ô.

## Bằng chứng

[Đối chiếu offline](recovery84.json) · [Kiểm tra SQLite](../../src/test/java/com/ashenrealms/rpg/database/DeathDurabilityTest.java) · [Kiểm tra quyết định phát gói](../../src/test/java/com/ashenrealms/rpg/appearance/R4PublicationTest.java).

SQLite thử có kiếm T1 giảm từ 140 xuống 130, revision 0 lên 1. Kiểm riêng việc mở lại DB và việc áp dụng chỉ số. Với cổng kiểm chứng mô phỏng, STR cộng thêm và Weapon Power lần lượt là 0 và 10 khi chưa có bằng chứng hoặc còn revision cũ. Sau đối soát là 6 và 18, giữ nguyên khi đọc lại. Chưa chạy Paper, đo thời gian tải, xác minh nhặt thực hay tái hiện T5 trên client với Core 84.

RELEASE HOLD.
