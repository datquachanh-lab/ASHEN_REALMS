# ASHEN REALMS · R4 HD · Split01

**Đạt ca trùng ô 14 trên hai client localhost ngày 13/12/2026.** Chưa duyệt production.

## Đối chứng

- [Trước khi sửa](before.png) — ảnh cũ của cặp thử. Hai nhân vật cùng về skin mặc định.
- [Sau khi sửa, máy A](A-dwarf.png) và [máy B sau khi vào lại](B-dwarf.png) — Dwarf nữ bên trái, Dwarf nam bên phải.
- [Máy A trước khi B ngắt](A-umbrakin.png) và [máy B sau kết nối lại](B-umbrakin.png) — Umbrakin nữ và Dwarf nam cùng xuất hiện đúng.
- Năm ảnh A còn lại ghi Human, High Elf, Beastfolk, Seraphim và Drakari nữ. Ảnh PNG sau sửa đều là F2 gốc.

## Cách hoạt động

Mỗi kết nối giữ ô tự nhiên của mình. Khi hai UUID cùng rơi vào ô 14, máy chủ gửi cho từng bên một định danh hiển thị tạm của người kia tại ô 15 trong danh sách và lúc tạo thực thể. Máy chủ vẫn dùng UUID thật cho nhân vật. Mỗi bên nhận một Resource Pack riêng. Trên máy A, noor là nam và steve là nữ. Trên B, thứ tự đảo lại. Không đổi gói trang bị.

## Kiểm chứng

Paper 1.21.4 build 232, Java 21, hai danh tính offline thử nghiệm, TLauncher Release 1.21.4. Không cài mod bổ sung. Menu hiện Modded. Cả hai nhận pack trên loopback. Dùng nhân vật đã chọn giới tính và lệnh quản trị đổi tộc B trong bản sao. Không kiểm lại luồng tạo nhân vật mới.

| Kiểm tra | Kết quả |
|---|---|
| Dwarf nam cố định cạnh 7 tộc nữ, cùng ô gốc | 7/7 cặp ảnh trên A. Cả hai báo tải thành công cho từng cặp |
| Đối chiếu cache hai máy | 14 lượt nạp trong vòng đầu. SHA-1 từng ZIP khớp tên cache, 28 PNG khớp từng byte với JAR. Xem packs.json |
| Vào lại rồi đổi về Dwarf | Hai máy nạp đúng thứ tự Umbrakin rồi Dwarf, thêm 4 lượt đối chiếu. Có 2 ảnh trên B |
| Bộ chia ô | 500 danh sách mô phỏng 18 chỗ. Từ chối chỗ thứ 19. Kiểm 18 đường dẫn với DefaultSkinHelper 1.21.4 |

Khi chuyển cửa sổ sau lượt thứ bảy, B thoát với EXCEPTION_ACCESS_VIOLATION tại glfw.dll+0x101ab. Chưa xác định nguyên nhân. A và Paper tiếp tục chạy. B vào lại qua TLauncher. Sau kiểm tra, B đã về Dwarf nữ. Hai client thoát, Paper dừng mã 0, không còn listener trên 25653/25654.

## Giới hạn và hoàn tác

- Chỉ hai người thật trong sandbox. Bộ chia dành một ô cho mỗi người, tối đa 18 kể cả bản thân. Chưa đo tải. Chưa xác minh chat, chặn người dùng, spectator hay tích hợp khác phụ thuộc UUID hiển thị. Chỉ dùng danh tính thử.
- R4 HD cần chấp nhận pack. Khi thay đổi danh sách hoặc ngoại hình có màn hình tải lại. Không bảo đảm ngoại hình khi từ chối pack hoặc có nguồn skin ngoài.
- Bản thử là JAR AshenRPG riêng, chứa 28 texture của 14 ngoại hình. Không cài cạnh JAR cũ. Mã nguồn trong ZIP chỉ gồm phần ngoại hình và hai phép kiểm. Bản gốc giữ nguyên.
- Chỉ bật trong split01/server thử offline tại 127.0.0.1, hai chỗ, cổng game 25653 và pack 25654. Cần cả r4-local.enabled và r4-local.split-slots. Để hoàn tác, dừng sandbox này và dùng lại sandbox cũ. Không chép dữ liệu người chơi giữa hai nơi.
