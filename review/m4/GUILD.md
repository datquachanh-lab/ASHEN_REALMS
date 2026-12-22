# Bang hội Thất Giới · bản phát triển

## Townwalk82 · Rời bang và xác nhận giải tán

Thành viên dùng `/ashen guild leave` để rời bang. Với bang chủ, lệnh này chỉ kiểm tra điều kiện giải tán. Nếu còn người khác, xem `/ashen guild list`. Nếu kho còn tài sản, xem `/ashen guild vault` rồi phân phát trước. Bang chủ có thể nhận lại nguyên liệu từ kho bằng lệnh phân phát cho chính mình.

Khi chỉ còn bang chủ và kho trống, chat hiện tên bang cùng nút xác nhận trong 400 tick (khoảng 20 giây ở 20 TPS). Bỏ qua nút để hủy. Nút cũ không xác nhận thay cho phiếu kho. Khi nhận xác nhận, Core kiểm lại phiên, đời nhân vật, mã bang, danh sách và tồn kho trước khi xóa liên kết thành viên trong cùng giao dịch. Nếu nghi ngờ kết quả, kiểm tra danh sách trước khi thử lại.

Xác nhận nằm ở lớp lệnh Paper. API nội bộ vẫn có phương thức rời bang dùng cho dịch vụ tin cậy. Không đổi cách định danh bang hay chuyển quyền sở hữu kho. [Kiểm thử SQLite](../../src/test/java/com/ashenrealms/rpg/database/GuildClosureTest.java) và [kiểm thử phiếu](../../src/test/java/com/ashenrealms/rpg/listeners/GuildClosureTokenTest.java) chạy offline. Chưa kiểm nút chat trên Paper hoặc client.

## Phiếu kho và quản lý thành viên

Townwalk44 · Đổi thế giới, chết hoặc thoát sẽ đóng phiếu chưa xác nhận của người thao tác. Nếu người nhận rời lượt hiện diện, phiếu phân phát cho họ cũng đóng. Khi trở lại, tạo phiếu mới. Việc đóng phiếu không hủy giao dịch đã gửi. Nếu chưa rõ kết quả, dùng `/ashen guild vault history` để tra cứu.

[Kiểm thử ngoại tuyến](../../src/test/java/com/ashenrealms/rpg/listeners/GuildConfirmationTest.java) kiểm tra phiếu loại thành viên trả về muộn không thay phiếu kho mới. [Phép đo trên Paper](AUCTION.md#đổi-thế-giới-hoặc-hồi-sinh) dùng phiên mô phỏng và phiếu phân phát. Chưa thử thao tác loại thành viên trên client.

## Tra cứu kho qua nhiều trang

Dùng `/ashen guild vault history` rồi nhấn **Xem phiếu cũ hơn**. Thao tác mở trang từ biên nhận ngay sau mốc đã đọc theo thứ tự mới đến cũ. Mỗi trang xét tối đa 64 biên nhận đã giao trong đời nhân vật đang chơi và hiển thị tối đa năm phiếu của bang hiện tại. Giao dịch phát sinh trong lúc đọc sẽ xuất hiện khi quay về trang đầu.

Bang chủ có thể đối chiếu một khoản cụ thể bằng mã phiếu của bang. Nút lật trang chỉ cho phép duyệt lịch sử của chính người xem. Một thành viên gửi nút cho người khác sẽ không cấp quyền duyệt sổ của mình.

[Kiểm chứng lời mời trên Paper townwalk27](PARTY.md#kiểm-chứng-dịch-vụ-liên-lạc-trên-paper) · Phiên thử QA3 dùng mã lấy từ nút đã chuyển qua JSON. Mã cũ không tiêu thụ lời mời mới. Dịch vụ nhận đúng một lần, từ chối phát lại. QA3 rời bang, sĩ số trở về ba. Chưa thử nhấn nút qua client.

## Lời mời trong chat

Người nhận thấy tên bang chủ, tên bang và hai nút **Tham gia** và **Từ chối**. Mỗi tin mời có mã riêng, hết hạn sau 600 tick (khoảng 30 giây khi máy chủ chạy 20 tick/giây). Tin hết hạn không thể dùng để trả lời lời mời đến sau. Bấm lại nút cũ cũng không xóa phiếu kho hoặc phiếu loại thành viên đang chờ.

Nếu không bấm được trong chat, dùng `/ashen guild accept` hoặc `/ashen guild decline`. Lệnh gõ tay không có mã nên áp dụng cho lời mời đang chờ. Kiểm tra kỹ tên bang trong tin mới nhất trước khi nhập. Chỉ gia nhập sau khi dịch vụ kiểm tra phiên, đời nhân vật, bang chủ, sĩ số và ghi thành công.

## Xác nhận kho và loại thành viên

PaperGuild giữ một phiếu cho mỗi phiên và đời nhân vật. Trong cùng bang, bấm nút cũ hoặc gửi sai loại thao tác không tiêu thụ phiếu mới và không gia hạn 400 tick. Khi đổi bang, hết hạn hoặc thoát phiên, phiếu không còn dùng được.

[Ba ca kiểm tra](../../src/test/java/com/ashenrealms/rpg/listeners/GuildConfirmationTest.java) bao gồm cả hai chiều giữa kho và loại thành viên, bấm lại, hết hạn qua giới hạn bộ đếm tick, đổi phiên và đời nhân vật. Hồ sơ cục bộ `.runtime_sandbox/m4_townwalk25` có 25 XML tập trung (108/108) và 269 XML hồi quy (1.939/1.939), không lỗi hoặc bỏ qua. Đã đối chiếu toàn bộ src và pom.xml với bản thử. Chưa đo nút chat mới trên Paper hoặc client.

[Bằng chứng Paper](guild-paper.json) · [Đối chiếu](../../tools/m4/audit_guild.py) · [Tổ đội](PARTY.md) · [Quy tắc model từng tầng](GUARDIAN_CONTRIBUTION.md)

## Người chơi

Dùng sau hướng dẫn, khi đã chọn lớp và nhân vật đã sẵn sàng. Bang tồn tại qua lần đăng nhập. Tổ đội săn quái vẫn độc lập.

| Lệnh | Hành vi |
|---|---|
| `/ashen guild create BìnhMinh` | Lập bang, tên 3–20 chữ hoặc số, chuẩn hóa Unicode và so trùng không phân biệt hoa thường. |
| `/ashen guild invite An` | Bang chủ mời người đang online, hai người phải thấy nhau. |
| `/ashen guild accept` hoặc `decline` | Trả lời lời mời. Hết hạn sau 600 tick hoặc khi đổi phiên. |
| `/ashen guild list` | Danh sách cả người vắng mặt. Dấu ★ chỉ bang chủ. |
| `/ashen guild chat <tin>` | Gửi tối đa 160 ký tự mỗi 20 tick cho thành viên sẵn sàng có thể thấy người gửi. |
| `/ashen guild kick An` | Bang chủ xem trước tên và UUID thành viên đang offline. Nhấn xác nhận trong 400 tick để loại người đó. |
| `/ashen guild leave` | Thành viên rời bang. Bang chủ xem điều kiện và xác nhận riêng nếu muốn giải tán. |

Giới hạn thử 30 người. Chưa có chuyển quyền hay xử lý bang chủ vắng lâu. Không dùng chung ID bang để chia thưởng Guardian.

### Tra cứu phiếu kho

Trước khi xác nhận góp hoặc phát, lưu mã phiếu hiện trong chat. Dùng `/ashen guild vault history` để xem tối đa năm phiếu cá nhân của bang hiện tại trong 64 giao dịch đã giao gần nhất. Khi bang chủ phát đồ, phiếu thuộc người nhận. Bang chủ có thể dùng `/ashen guild vault history <mã phiếu>` để tra một khoản của bang. Thành viên khác chỉ tra được phiếu của mình. Lệnh không hiển thị danh tính đối tác.

Không thấy phiếu trong danh sách chưa đủ để kết luận chuyển thất bại. Tra bằng mã đầy đủ rồi đối soát nếu chưa rõ, tránh phát lại. Lệnh đọc không gia hạn hoặc dùng phiếu xác nhận. Khi rời bang, đổi phiên hoặc lập bang khác cùng tên, quyền tra cứu cũ không còn hiệu lực.

### Xác nhận loại thành viên

Tên chỉ dùng để tìm một hồ sơ duy nhất trong bang, không phân biệt hoa thường. Từ chối khi tên trùng, tự loại, người đang online hoặc quyền bang chủ chưa xác minh. Thành viên đang online có thể chủ động rời bang. Bước xem trước không trừ tài sản. Nếu nhận thông báo kết quả chưa rõ, cần đối chiếu danh sách trước khi thao tác tiếp.

Mã xác nhận chỉ dùng một lần, gắn với phiên bang chủ, mã bang, UUID và đời nhân vật đích. Đăng nhập rồi thoát cũng làm mất hiệu lực lần xem trước. Trong giao dịch, dịch vụ kiểm lại quyền, hai đời nhân vật, trạng thái offline và hồ sơ đích. Chỉ xóa liên kết bang của thành viên đó. Phiên đăng nhập bắt đầu sau lần kiểm cuối đọc kết quả từ hàng đợi SQLite. Không trả về ví những gì đã đóng góp, không chuyển kho hay đổi người sáng lập.

## Kho bang

* `/ashen guild vault` xem số dư chung. Chỉ nhận `mat_floor_01` đến `mat_floor_14` và `stone_t1` đến `stone_t7`.
* `/ashen guild vault deposit stone_t3 9` đóng góp chín đá từ ví của mình. Vật liệu đã góp vẫn thuộc kho khi rời bang.
* `/ashen guild vault give An stone_t3 7` cho phép bang chủ phân phát bảy đá cho An nếu An cùng bang và đang online. Bang chủ có thể nhận về ví của mình. Kho còn dư sẽ chặn giải tán.
* Kiểm tra tên và số lượng rồi nhấn xác nhận trong 400 tick. Mỗi phiếu chuyển từ 1 đến 9.999 đơn vị. Thay phiếu, đổi phiên hoặc đổi bang làm mất hiệu lực phiếu cũ.

Kho sử dụng khóa riêng `guild/<nonce>/<mã>` dưới đời nhân vật bang chủ. Dịch vụ kiểm tra tư cách, chủ và hai đời nhân vật trong giao dịch. Trừ, cộng và biên nhận `GUILD_RESERVE_V1` cùng commit. Không chuyển vũ khí, giáp, tiền hoặc ấn tầng. Nếu kết quả chưa rõ, giữ mã phiếu và đối soát trước khi lập phiếu khác.

## Dữ liệu

SQLite V4 giữ `players.guild_id`. Khóa gồm phiên bản, UUID và đời bang chủ, UUID ngẫu nhiên của bang và tên. Mời lại sau khi lập lại bang. Ghi trong giao dịch có kiểm đời nhân vật và giá trị cũ. Công bố vào cache sau commit. Lưu nhân vật thông thường trên V4 bỏ qua trường này. Reset bị chặn khi còn liên kết bang, kể cả khóa cũ chưa xác định. Cần đối soát thủ công các khóa cũ. Không dùng bản cũ có thể ghi đè guild_id để mở lại dữ liệu mới.

## Kiểm chứng

Maven offline trong `.runtime_sandbox/m4_guild4` đạt 695 ca tập trung và 1.749 ca hồi quy. Giữ lại các thư mục thử trước đó gồm lỗi tương thích hàm tạo ResetReview, kỳ vọng sai của ca reset và khai báo ngoại lệ còn thiếu trong ca mới.

Paper localhost dùng năm hồ sơ tổng hợp. Lập bang, từ chối tên trùng, mời ba người, một người rời bang, chặn giải tán khi còn thành viên và kiểm tra chặn reset. Sau restart đối chiếu danh sách và cache. Chưa kiểm lệnh, chat, PvP hoặc HUD với client thật. Lỗi truy xuất khóa Yggdrasil khi cô lập mạng, chưa kiểm xác thực online.

Cùng phiên đối chiếu 161 tệp model với SHA-256 và kiểm mọi tổ hợp world, loài, model trước và sau restart. Dấu vân tay hình học chỉ so sánh danh sách khối đã sắp xếp theo tọa độ, gốc xoay và góc xoay, bỏ tên và UUID. Chưa kết luận về độ khác biệt thị giác khi chuyển động.

### Kiểm kho

[Kết quả](vault-paper.json) · [Kiểm tra độc lập](../../tools/m4/audit_vault.py). Bản `m4_vault` đạt 698/698 tập trung, 1.752/1.752 hồi quy. Với 5 hồ sơ tổng hợp trên Paper, thành viên góp 9/10 đá T3, bang chủ phân phát 7 cho người khác. Hai lần khởi động đều kết thúc mã 0. Đối chiếu 16 bảng xác nhận ví còn 1 và 7, kho còn 2, hai biên nhận không đổi sau phát lại. Công cụ đối chiếu ban đầu yêu cầu nhầm trường tổng hợp receipts trong payload đơn lẻ, đã sửa và kiểm lại trên cùng bản lưu. Chưa kiểm tương tác nhấp xác nhận trong client.

### Loại thành viên offline

[Bằng chứng](membership-paper.json) · [Phép đo](probe/MembershipProbe.java) · [Kiểm tra bản lưu](../../tools/m4/audit_membership.py)

JAR `05471e1c7c43dd6b03003d5737c1e8d44c1258d7c8315a93a6d3b6f750d09135`. Đạt 320/320 ca tập trung và 1.772/1.772 hồi quy, 220 XML. Ca ví ngoại tuyến kiểm riêng thành viên góp 8/10 đá, sau khi bị loại còn 2 đá cá nhân và kho vẫn có 8. Từ chối tên trùng, phiên cũ và xác nhận quá hạn.

Paper 1.21.4 dùng 5 hồ sơ tổng hợp, 4 người trong bang. Dịch vụ từ chối xem trước khi đang online, từ chối mã cũ sau một lượt vào và thoát, chấp nhận đúng một lần với mã mới rồi từ chối phát lại. Sau khi nạp lại hồ sơ và restart, bang còn đúng 3 người, mã bang giữ nguyên. So sánh 16 bảng với dữ liệu đầu vào và hai bản lưu. Các bảng ngoài players không đổi. Hai lượt thoát mã 0. Chưa kiểm giao diện xác nhận bằng client hay xác thực online.

RELEASE HOLD.
