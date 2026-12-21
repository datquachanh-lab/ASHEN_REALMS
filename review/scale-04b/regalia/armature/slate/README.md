# M3 · Sentinel · Đối chiếu bộ nhớ và hình ảnh

Bản phát triển trong .runtime_sandbox/m35_armature/slate. RELEASE HOLD.

| Chỉ số | inlay2 | slate |
|---|---:|---:|
| ZIP (byte) | 100422277 | 74844835 |
| Atlas lớp ngoài | 1664 × 832 | 1344 × 672 |
| Atlas quần | 896 × 448 | 704 × 352 |
| Dung lượng RGBA8 cơ sở nếu nạp đủ 196 bộ, MiB | 1335,25 | 860,5625 |

Dung lượng tính bằng tổng diện tích hai atlas × 196 × 4 byte, chưa tính mipmap, bộ nhớ phụ hoặc chính sách nạp texture. Chưa đo VRAM trong client.

## Bằng chứng

- ui/royal/armature/trim_atlas.py dùng khối 2×4×2, hai chỉ mục mỗi texel, vùng trống bên phải UV ngoài tọa độ 56/64, khoảng đệm 2 pixel. PNG dùng filter 0. slate_check.py giải mã độc lập 392 ảnh cuối, khớp RGBA từng voxel và mẫu UV dự phòng 512×256 của phần biped. Ngoài các atlas và hai shader armature, mọi tệp trong gói giữ nguyên nội dung.
- Bản trung gian trim và slate giải mã thành cùng 392 ảnh. HouseView kiểm tra trim với inlay2, 14 bảng PNG và views.csv (3.920 lượt dựng) giống từng byte. 
- AtlasTiming.java đo hai lượt vẽ giáp GL_TIME_ELAPSED tại 320×320 trên RTX 3060, có thể bao gồm thời gian chờ CPU. Mỗi CSV có 5 bộ × 24 tư thế × 4 lần đo sau một lượt làm nóng mỗi tư thế. SHA-256 buffer RGBA lượt đầu mỗi tư thế giống nhau trên cả 5 CSV. Trung vị theo thứ tự inlay2, trim, trim, inlay2, slate lần lượt 0,641 / 0,636 / 0,648 / 0,654 / 0,657 ms. Chưa chứng minh tăng tốc.
- RegaliaWardrobeTest và RegaliaSkinTest đạt 4/4. NativePackCheck xác nhận 11 gói qua localhost, từ chối byte thay đổi. Không có giao dịch Lò Rèn hoặc F5 trực tiếp trong lượt này. Chưa kiểm nhiều người, client khác GPU hoặc shader bên thứ ba.

## Bản thử tiếp theo · view · PARTIAL

Bản view thay điều kiện everyoneReady của admission. Chỉ dùng bản sao localhost. [Bằng chứng Paper](viewers.json). Gốc bằng chứng nằm trong .runtime_sandbox/m35_armature/slate/v1. Không có cửa sổ Minecraft.

- JAR view/target/AshenRPG.jar SHA-256 26c39a1c81c0792f996ea5fb7958407b613f560eca14c852188c146d9658698c. Pack slate giữ nguyên. Sentinel-M3-viewers-QA.zip SHA-256 45745828ba8a30cb1bea6014c3fa05f2fab321f5022725a79269fe0f4a8ba3a5.
- PaperWeapons.renderArmor dùng trạng thái Regalia của chính người mặc trên stack thật. RegaliaViews dùng sendEquipmentChange cho người khác đang theo dõi, cùng world, còn online và có quyền nhìn thấy. Chỉ dựng bốn vị trí Sentinel. Giữ màu giáp mặc theo tier đã xác minh. Khi thay đồ, bắt đầu theo dõi hoặc đổi trạng thái pack, tính lại sau sự kiện trên luồng chính. Không ghi DB hoặc tạo stack trong túi.
- 166 XML, 1.501 đạt, 0 bỏ qua. RegaliaViewerTest kiểm logic lựa chọn và ánh xạ vị trí. Chưa kiểm hỗn hợp bằng hai client thật.
- Paper 1.21.4 build 232, hai phiên giao thức localhost từ chối cả hai pack. B nhận gói trang bị mặc định 4.098 byte có khóa instance và chuỗi Sentinel, tiếp theo hai bản hiển thị 24 byte. Đối chiếu ordinal EquipmentSlot và thứ tự đăng ký Items trên JAR Paper cho thấy FEET 898, LEGS 897, CHEST 896, HEAD 895, mỗi ô một món sắt, 0 component thêm hoặc xóa. Không có khóa instance trên hai bản hiển thị. Không suy ra đã che PDC trong gói Paper mặc định. Chuỗi Sentinel trong gói đầu chưa đủ xác định asset_id.
- Cả 9 instance lưu trong playerdata giữ nguyên vị trí, số lượng, PDC và asset_id. Sáu bảng không đổi. Shutdown mã 0, không còn listener ở hai cổng.
- Cần xác minh thêm A nhận B từ chối và ngược lại, tháo mặc, nâng bậc, theo dõi lại và F5. Chưa loại trừ một khoảng hiển thị sai trước bản cập nhật kế tiếp. RELEASE HOLD.

## Lịch sử · admission

Phát hiện R4Appearance.start từ chối mọi tệp trên 32 MiB. NativePackCheck ở trên chuyển byte thẳng vào R4Pack nên không chứng minh bước nạp từ đĩa. Không ghép JAR trước sửa với gói slate.

R4Appearance.start hiện gọi loadRegalia. Chỉ ngoại lệ đúng 74.844.835 byte khớp SHA-256 của slate mới đi qua giới hạn cũ. Vẫn kiểm SHA-1 cho pack, giữ điều kiện Paper offline bind 127.0.0.1, không có server pack khác, không theo liên kết tượng trưng khi mở tệp.

- admission/target/AshenRPG.jar SHA-256 E782032AE76406584BEAA98D30F2435EC7F14D9C0B166370F99314FB3EB11EAC
- Sentinel-M3-localhost-QA.zip SHA-256 f5ac1d95f8cb180d84c43d7718fe53efd5f4cd270ea9997df7c5135b48c50f30. Chỉ chứa hai tệp đã so byte sau đóng gói, dành riêng bản sao thử localhost. Không giải nén đè lên server cũ.
- admission/target/surefire-reports gồm 165 XML, 1.499 đạt, 0 lỗi, 0 bỏ qua. Có ba test RegaliaArchiveTest. Source và pom của lượt chạy khớp worktree tại thời điểm đối chiếu.
- ui/royal/armature/ArchiveLoadCheck.java kiểm nguồn lớp trong JAR, dùng loadRegalia rồi R4Pack ở cổng ngẫu nhiên localhost, kiểm HTTP 200, độ dài, SHA-1 và từng byte cho slate và gói cũ 25.434.392 byte. Xem admission/admission.log.
## Paper localhost · Kiểm chứng khởi động và dừng

**PASS trong phạm vi server, 0 đăng nhập.** [Đối chiếu dữ liệu và SHA-256](paper-startup.json). Log cục bộ tại .runtime_sandbox/m35_armature/slate/paper-check/console.log. Bản sao từ m35_lion_view, plugin lấy từ Sentinel-M3-localhost-QA.zip. Java 21, Paper 1.21.4 build 232 tự remap JAR, bind 127.0.0.1:25719. Không có plugin khác trong thư mục nạp.

- AshenRPG báo R4 local bật với 28 skin. Sau Done, GET /regalia.zip qua 127.0.0.1:25644 trả HTTP 200, application/zip, 74.844.835 byte và SHA-256 đúng. Không có người chơi kết nối. Cảnh báo offline-mode đúng phạm vi sandbox.
- Dừng bằng stop, lưu mọi chiều thế giới, thoát 0, hai cổng đóng. SQLite V4 quick_check ok. Đối chiếu toàn bộ giá trị từng hàng có tính số lần xuất hiện trong sáu bảng ở JSON, cùng SHA-256 của hai playerdata. Không phát hiện thay đổi. 149 tệp nguồn được kiểm cũng giữ nguyên.
- Chưa xác minh offer khi join, nhận hoặc từ chối trong client, F5 lúc chạy, giao dịch nâng tier hay reconnect trên JAR này. M3, RELEASE HOLD.

## Từ chối gói trên Paper · Hai phiên giao thức 769

[Đối chiếu hai phiên](declined.json). Sandbox riêng .runtime_sandbox/m35_armature/slate/opt, log console.log. Cùng JAR admission và pack slate. Thư mục thử ban đầu có đường dẫn quá dài trên Windows nên lần sao chép đầu dừng trước startup. Chỉ chạy bản sao đường dẫn ngắn.

- Hai danh tính thử hiện có lần lượt vào localhost. Mỗi phiên nhận đúng một đề nghị Regalia với SHA-1 đã khóa và một đề nghị skin R4. Cả hai đề nghị đều tùy chọn. Hai phiên trả DECLINED, Paper ghi nhận 2/2 vẫn online, sau đó ngắt kết nối bình thường và dừng server mã 0.
- Sáu bảng ở JSON giữ nguyên mọi hàng. Đối chiếu playerdata trước và sau thấy 9 instance RPG duy nhất, khớp người giữ, ô, loại, số lượng, PDC và asset_id. Bốn ô giáp sắt 100–103 không có asset_id tùy chỉnh đã lưu. Không quan sát màn hình.
- Giới hạn hiện hành theo PaperWeapons.everyoneReady và renderArmor. Khi một người chưa nạp Regalia, mọi người dùng lớp mặc Vanilla vì cùng đọc một stack. Chưa xác minh hình ảnh khi hai người lựa chọn khác nhau. Chưa thử tải client thực hoặc đăng nhập lại bằng client trên JAR admission.

## Định danh gói và JAR cũ trước sửa

- AshenRoyalRegalia.zip SHA-256 598b2e50abaa7476aa8091b59c2ec575a25f590f15af1cfd69d73f9294bf8bdf
- SHA-1 ccd055edd7b0b962dd98b8134f374eece4866f38
- plugin/target/AshenRPG.jar SHA-256 68BBB97D1E594247E4B491CD503E918B9C4BC23BD04D6277D8D8D2AB9B16D85A
