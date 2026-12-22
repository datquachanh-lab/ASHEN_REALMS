# M6 · Bảng người chơi Thất Giới

## Townwalk85 · Bảy vị trí trang bị

Gõ `/ashen profile gear` hoặc nhấn **Trang bị** trong chat hồ sơ. Trong `/ashen profile gui`, chọn giá giáp ở hàng cuối khi dùng giao diện Vanilla. Nếu dùng bảng chân dung, nhấp phải vào chân dung để xem trang bị, nhấp trái để đọc mốc bộ. Cần quyền xem hồ sơ.

| Bên trái | Ở giữa | Bên phải |
|---|---|---|
| | Mũ | |
| Vũ khí | Áo giáp | Nhẫn |
| Hiệu ứng bộ | Quần giáp | Dây chuyền |
| | Giày | |

Rê chuột để xem bậc, độ hiếm, độ bền, Rune và số ô trống, khóa hoặc hỏng. Ô xám chưa kích hoạt có hướng dẫn cách trang bị. Mở lại để cập nhật. Bảng chỉ đọc, không thay đổi lệnh `/ashen equip`. Không sao chép stack thật, không phát đồ, không mở giao dịch Lò Rèn. Nếu chưa xác minh được phiên, đời nhân vật, vật phẩm hoặc chỉ số, hãy chờ đối soát rồi mở lại. Kiếm chỉ còn trong DB không tự hiện như kiếm đang dùng.

### Kiểm chứng

[Offline](gear85.json) kiểm bảy vị trí, trạng thái thiếu bằng chứng, sai phiên, sai đời, sai ô, revision, ngọc trên giáp hỏng và kiếm không còn hiệu lực. [Paper 1.21.4-232](gear85-paper.json) dùng một máy chủ trống, dữ liệu trang bị tổng hợp, trạng thái pack giả lập và đối tượng nhận bảng thay cho người chơi. [Công cụ](../../tools/m6/GearProbe.java) kiểm 14 bảng Human Vanguard, mỗi bậc T1–T7 có bản Vanilla và bản Royal Regalia. Đã đọc 98 thẻ từ inventory Paper, gồm tên bậc, Rune Ruby, dòng độ bền, khóa model, PDC trống, không có thuộc tính Vanilla và kiểm nhãn bộ 6/6 trên mỗi bảng. Máy chủ thoát mã 0, SQLite V4 toàn vẹn, không có hồ sơ. Lỗi truy vấn khóa Yggdrasil xảy ra trong môi trường offline. Chưa kiểm hình ảnh, thao tác thật, trang bị thật hay tài khoản online.

Trên máy QA có cache đã ghim, dùng `python -B tools/m6/check_gear85.py --report-only` để đối chiếu lại. Chế độ `--run` cần thư mục m4_gear85 chưa tồn tại và dùng bản sao riêng.

[Kho bang](GUILD.md) · [Tổ đội](PARTY.md) · [Nexus](NEXUS.md)

## Hai đường hiển thị

Cờ `progression.player-directory` mặc định tắt. Cần mở Dawnwatch và cờ này trong sandbox. Khi TAB vắng mặt, Paper gửi tiêu đề và chân bảng người chơi, giữ nguyên tên, UUID và thứ tự danh sách. Core nhường bảng nếu tiêu đề hoặc chân bảng đã được hệ thống khác đặt. Khi TAB hoạt động, Core chỉ cung cấp dữ liệu. Không tự chép cấu hình hoặc cài plugin.

[TowerDisplay](../../src/main/java/com/ashenrealms/rpg/listeners/TowerDisplay.java) lưu dữ liệu hiển thị bất biến theo đúng đối tượng phiên. [PaperDirectory](../../src/main/java/com/ashenrealms/rpg/listeners/PaperDirectory.java) lấy dữ liệu trên luồng chính mỗi 10 tick. Phiên phải được chấp nhận, đúng đời nhân vật, có tài nguyên đang hoạt động, không chờ quyền giữ trang bị và có quyền xem hồ sơ. Hủy đời chơi sẽ thu hồi dữ liệu. Khi không có dữ liệu hoặc đã quá 2 giây, các trường đã biết trả chuỗi rỗng. Trường không hỗ trợ trả null khi bộ cung cấp hoạt động. Không dùng giá trị hiển thị để quyết định mở cổng hay cấp thưởng.

| Trường | Giá trị |
|---|---|
| `%ashen_location%` | Tên tầng theo world hiện tại hoặc Nexus, Eternal Nexus |
| `%ashen_floor%` | 1 đến 7, trống ngoài các tầng |
| `%ashen_level%` | Cấp nhân vật |
| `%ashen_class%`, `%ashen_race%` | Lớp, tộc |
| `%ashen_guild%` | Tên bang đã phân tích hợp lệ hoặc dấu gạch ngang |
| `%ashen_party_size%` | Số thành viên đăng ký, 0 khi chưa có tổ đội |

Không đưa vàng, UUID, dữ liệu giao dịch hay đời nhân vật vào placeholder. Đọc từ luồng phụ không truy vấn SQLite, gọi Bukkit hoặc tra lại người chơi bằng tên. Nếu plugin chuyển OfflinePlayer thành một đối tượng khác, trả rỗng để tránh lẫn phiên.

## Kết nối tùy chọn

### QA71 · Đối chiếu nội dung Core với mẫu TAB

Chạy `python -B tools/m6/placeholder/package_local.py --qa71` trong worktree có cache QA71. [Công cụ](../../tools/m6/placeholder/package_local.py) kiểm chữ ký công khai của `displayPlaceholder` và dùng thư viện đã lưu từ Surefire. [Phép thử](../../tools/m6/placeholder/DirectoryProbe.java) gọi trực tiếp TowerDisplay trong JAR, chỉ đưa thư mục tạm, JAR Core và thư viện vào classpath. Không nạp lớp thử thay Core.

- Core SHA-256 `74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136`.
- Paper API SHA-256 `3feb8489c6a603f5b7bb9f623cf67dae42b893827f8b5fedb2c2b69648c168a0`.
- 945/945 tổ hợp khớp phần chữ tiêu đề và chân bảng sau khi bỏ mã màu và tự thay trường trong mẫu YAML. Gồm 7 tộc × 4 lớp cùng trạng thái chưa chọn × 9 world × 3 cỡ đội (0, 2, 5). Cỡ 0 dùng cấp 1 chưa có bang. Hai cỡ kia dùng cấp 50 và bang BìnhMinh.
- Kiểm các trường tại thời điểm 1 ns trước hạn và đúng hạn 2 giây. Hai đối tượng bằng nhau nhưng khác tham chiếu không nhận nhầm dữ liệu. Thu hồi phiên cũ giữ đúng địa điểm Nexus và cỡ đội 0 của phiên mới. Không trả UUID hoặc vàng qua cache.

Hai lần đầu phép so sánh tiêu đề thất bại trên Windows. Công cụ hiện truyền mẫu dạng byte UTF-8 giữ nguyên LF. Không sửa giao diện. Không có JAR PlaceholderAPI và TAB trong cache đã kiểm. **NOT_RUN** cho đăng ký expansion, thay biến bằng plugin, màu, hiển thị client và tải. Không tạo JAR cầu nối trong lượt này.

### Khi đã có plugin trong cache

[Mã kết nối](../../tools/m6/placeholder/AshenPlaceholders.java) dùng expansion nội bộ theo [hướng dẫn PlaceholderAPI](https://wiki.placeholderapi.com/developers/creating-a-placeholderexpansion/). [Mẫu cấu hình](../../tools/m6/placeholder/tab-section.yml) dành cho [header/footer TAB](https://github.com/NEZNAMY/TAB/wiki/Feature-guide:-Header-&-Footer) trên backend có [hỗ trợ PlaceholderAPI](https://github.com/NEZNAMY/TAB/wiki/Placeholders).

Từ gốc worktree, `python -B tools/m6/placeholder/package_local.py` chỉ kiểm YAML và tập trường. Khi có JAR PlaceholderAPI đã xác minh trong cache, tùy chọn `--papi <đường-dẫn>` biên dịch bộ kết nối riêng bằng JDK 21 cùng Core và Paper của sandbox. Không dùng stub để chứng nhận tương thích. Đầu ra chỉ nằm ở thư mục sandbox và không ghi đè gói cũ.

Cần kiểm bằng plugin thật việc đăng ký, reload, huỷ đăng ký, lúc TAB nhận dữ liệu, khi rời bang, khi đổi world, khi đăng nhập lại và khả năng nhường quyền hiển thị cho hệ thống khác. Cần client xác minh cách trình bày, độ rộng và dấu tiếng Việt. Chưa đánh giá tải 100 người.

## Bằng chứng ngày 18/12/2026

[Đối chiếu](display-paper.json) · [Mã đo](probe/DisplayProbe.java) · [Mã kiểm](../../tools/m4/audit_display.py). JAR `4BB45229F02C48EB4244715892126554184F0A9BFA629B22ED8F95F768217865`. Bản đầu m4_display gặp lỗi tạo hồ sơ thử do gọi đổi đời đã khởi tạo. Bản m4_display2 tạo hồ sơ mới chưa xác định đời, giữ nguyên chặn đổi đời. Tập trung 710/710, hồi quy 1.764/1.764, 219 XML và 595 đầu vào khớp.

Hai phiên Paper localhost đều thoát mã 0. Mỗi lượt dùng 5 hồ sơ tổng hợp và một đối tượng OfflinePlayer mô phỏng. Công cụ gọi trực tiếp phần tạo thẻ, công bố và thu hồi dữ liệu ở 7 tầng, đọc lại bằng API công khai từ luồng phụ, kiểm Component tiêu đề và chân bảng. Không có người chơi đăng nhập. Chưa chứng minh vòng tick với Player thật, hiển thị trên màn hình hoặc chuyển tầng trong game. Đối chiếu thêm 16 bảng cho giao dịch Valen qua restart, 7 NPC và quyền model. Lỗi khóa Yggdrasil do môi trường offline.

Hai YAML đọc được, sáu tên trường trong mẫu khớp với Core. Không tìm thấy hai JAR ngoài trong cache đã kiểm tra. Biên dịch plugin cầu nối, nạp PlaceholderAPI và TAB thật đều NOT_RUN.

## Vị trí trong hồ sơ và bảng người chơi

[Tầng 1 · Valthera](01-VALTHERA.html) · [Bằng chứng hai lượt Paper](location-paper.json)

Hồ sơ cá nhân lấy vị trí từ world đang đứng. Giá trị lưu trong hồ sơ và quyền qua cổng được giữ riêng. Tầng 3 hiển thị Khazrund, ID vẫn là `floor_03_khaz_drumm`. Hai Nexus không mang số tầng. Hồ sơ có pack viết gọn Eternal Nexus thành E. Nexus. Khi không biết world, hồ sơ ghi rõ tầng đã lưu.

Lượt đầu phát hiện lỗi khởi tạo vòng khi Route nạp trước TowerPortal. Đã chuyển bộ nhớ đệm tuyến vào enum và kiểm 16 tâm cổng ở cả hai thứ tự nạp. Sau sửa đạt 38/38 ca tập trung và 1.845/1.845 ca hồi quy, 246 XML, không bỏ qua.

Paper 1.21.4 build 232, JAR `2CC30A34C691513829B29F427BF9C939358C78E848912855D799EA934EC32C9D`. Trước và sau restart, mỗi lượt kiểm 9 world đã nạp với hồ sơ tổng hợp giữ tầng lưu 1. Đối chiếu ô 14 của túi hồ sơ, mã ký tự vị trí và vàng ở hai cỡ giao diện, chat và dữ liệu bảng người chơi. Cả 16 bảng SQLite V4 khớp dữ liệu ban đầu sau mỗi lần tắt. Sandbox ngoại tuyến không truy vấn được khóa Yggdrasil. Chưa kiểm hình ảnh client, di chuyển qua cổng bằng người chơi thật hoặc plugin TAB ngoài.

## Hiệu ứng bộ trang bị

Trong `/ashen profile`, rê chuột lên tên bộ để đọc mốc 2, 4 và 6 món. Với `/ashen profile gui`, Vanilla có thẻ giáp xích ở ô 48 (đếm từ 0). Bảng có pack giữ nguyên bố cục. Bấm hai cột trái vùng chân dung để đóng bảng và xem các mốc trong chat. Chỉ hiện bộ khi có món hiệu lực và các modifier trang bị khớp snapshot của phiên. Nếu đang đối soát, hãy mở lại sau. Không dùng trang bị thử của Lò Rèn làm bằng chứng.

JAR `63766496F22FA0909AD41A74B3FB9E9F2350B530B2CFB779DF59E3ED02AABB7E`. Sau khi sửa dữ liệu thử đạt 150/150 ca tập trung và 1.851/1.851 ca hồi quy trong 247 XML. Lượt đầu trừ 100 trên mũ độ bền 120 nên chưa làm hỏng mũ. Lượt Paper đầu gửi dây chuyền đời 1 cùng revision nên Core giữ nguyên vật phẩm. Đã giữ log hai lượt này. Chỉ chỉnh phép thử.

[Bằng chứng](kitprofile-paper.json) · [Probe](probe/KitprofileProbe.java) · [Đối chiếu](../../tools/m4/audit_kitprofile.py)

Paper 1.21.4 build 232 trước và sau restart đều kiểm 8 trạng thái tổng hợp trên cùng JAR. Có 0–6 món rồi dây chuyền hỏng. Revision 0 bị từ chối, 1 được nhận. Vẫn có 6 ô lưu, 5 món hiệu lực, chỉ mốc 2 và 4 hoạt động. Kiểm nội dung thẻ trong inventory Paper, PDC trống, hover chat có dữ liệu và hai cỡ bảng có pack giữ trống các ô. Các trạng thái tạo lại trong bộ nhớ mỗi lượt, dùng proxy nhận lời gọi mở túi. Cả 16 bảng SQLite V4 khớp trước và sau. Chưa kiểm click, hover hiển thị, phiên thật, quyền sở hữu vật lý hoặc tải pack trên client. Lỗi khóa Yggdrasil ngoại tuyến được ghi riêng.

RELEASE HOLD.
