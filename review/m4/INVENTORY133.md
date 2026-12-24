# Summit133 · Giữ đồ cho bản chơi thử

**F1-09** · Tiện ích riêng cho bản sao playtest 1.21.4. Bộ phát triển chính vẫn là Summit132. Không gắn luật giữ đồ với plugin đồ họa, chế độ nhận pack, AuthMe hoặc mã xử lý sát thương. RELEASE HOLD.

## Phạm vi và cách dùng

- Chỉ dùng trên bản sao dành riêng cho playtest, bảo toàn thư mục gốc. ZIP riêng chứa 762 tệp gốc cùng hai tệp bổ sung là `plugins/PlaytestInventory.jar` và `plugins/PlaytestInventory/mode.txt` ở chế độ `keep`. Không thay thế nguyên thư mục máy chủ có dữ liệu người chơi.
- Khi Paper khởi động, tiện ích kiểm tra 9 thế giới theo tên và UUID đã đóng trong JAR, cùng Nether và End của Nexus theo đường dẫn và loại môi trường. 11 UUID được đối chiếu với tệp `plugins/PlaytestInventory/original.tsv` từ lần chạy đầu. Không động tới thế giới khác. Tệp gốc không bị cập nhật khi restart.
- Trước khi cho người chơi vào, kiểm tra log `Inventory133 verified mode=keep worlds=11`. Nếu thiếu xác nhận, dừng thử và kiểm tra log. Tiện ích không khóa kết nối. Không dùng reload. Nếu UUID sai hoặc bản lưu bị hỏng, giữ nguyên bằng chứng và đối chiếu bản sao trước khi tiếp tục.
- Muốn hoàn nguyên, dừng sạch, đổi nội dung `mode.txt` thành `restore`, khởi động lại và chờ `Inventory133 verified mode=restore worlds=11`. Sau khi dừng sạch mới gỡ tiện ích và lưu lại bản đối chiếu. Chỉ xóa JAR không hoàn nguyên gamerule đã ghi xuống world. Nếu quản trị viên thay đổi luật trong phiên, thay đổi đó có thể bị thay thế ở lần khởi động sau.
- Luật giữ đồ của Minecraft cũng ảnh hưởng XP Vanilla. Không thay thưởng, XP Core, revision hoặc công thức hao mòn RPG. Không áp dụng cho production. Khi kiểm nhánh rơi đồ cần dùng sandbox riêng với luật đã xác nhận tắt.

## Kiểm chứng

[Tiện ích](../../tools/m6/inventory133/PlaytestInventory.java) · [Logic](../../tools/m6/inventory133/KeepPolicy.java) · [Ca offline](../../tools/m6/inventory133/KeepPolicyTest.java) · [Chạy Paper](../../tools/m6/inventory133.py) · [Kết quả](inventory133-paper.json).

- Offline dùng giá trị ban đầu hỗn hợp. Kiểm lỗi sau khi ghi, từ chối ghi, sai danh sách, trùng hoặc sai UUID và tệp hỏng. Hoàn tác khi API báo lỗi không thay thế bản sao lưu, chưa thử mất điện.
- Paper 1.21.4 build 232, 0 người chơi, 3 lần dừng mã 0. Lần đầu chuyển 11 thế giới từ false sang true. Restart vẫn true, 0 thay đổi. Lần khôi phục trả 11 thế giới về false. Sau mỗi lần tắt, đọc tệp level.dat để đối chiếu thẻ keepInventory duy nhất của từng bản đồ, UUID và hash bản lưu ban đầu. Cả ba lượt SQLite kiểm tra toàn vẹn đạt. Cảnh báo mốc sớm và lỗi lấy khóa online của môi trường cô lập vẫn được ghi nhận.
- Không thay Core hay ValtheraVisuals và không chạy lại Maven. Chưa thử chết với túi đồ thật hoặc kiểm client. Chưa triển khai lên máy chơi chung.
