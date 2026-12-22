# Trao đổi trực tiếp

## Townwalk64 · Khi SQLite bỏ qua bước cộng số dư

Trong SQLite thử nghiệm, một trigger tạm dùng `RAISE(IGNORE)` để bỏ qua bước cộng nguyên liệu. Bản 63 không kiểm số dòng đã ghi. Bản 64 yêu cầu đúng một dòng, nếu không sẽ báo lỗi để giao dịch hoàn nguyên. Phép cộng dồn vàng và nguyên liệu cũng kiểm giới hạn số nguyên 64 bit trước khi ghi. Không thay đổi schema hay dữ liệu cũ.

| Phép thử độc lập | Kết quả trên bản 64 |
|---|---|
| Trao đổi 2 đá T3 lấy 150 vàng, bỏ qua bước cộng đá | Hai người giữ 10 và 0 đá, 0 và 150 vàng. Không tạo biên nhận. |
| Mua lô 3 đá giá 120 vàng, bỏ qua bước cộng đá | Lô vẫn còn, người bán còn 7 đá khả dụng, người mua còn 150 vàng. Chỉ còn biên nhận đăng bán. |
| Gửi 2 đá vào kho bang, bỏ qua bước cộng kho | Cá nhân vẫn có 10 đá, kho không tăng và không tạo phiếu. |
| Cộng 1 đá hoặc 1 vàng khi đã đạt giới hạn | Từ chối ghi, số dư vẫn là số nguyên tối đa. |

[Kiểm thử](../../src/test/java/com/ashenrealms/rpg/database/EconomyCreditTest.java) · [Đối chiếu Surefire](economy-credit64.json). Lần biên dịch đầu của bài thử dùng sai kiểu callback JUnit. Sau khi sửa callback, cùng bộ kiểm thử thất bại 5/5 trên mã cũ và đạt 5/5 trên mã mới. Chỉ dùng SQLite tạm. Chưa có bằng chứng người chơi từng gặp điều kiện này trên máy chủ.

## Khi một bên đổi thế giới, chết hoặc rời phiên

Townwalk43 hủy đề nghị còn chờ ngay khi Core kết thúc lượt hiện diện của một bên. Kể cả khi quay lại cùng địa điểm, hai người phải tạo và xác nhận đề nghị mới. Khi đã đủ hai xác nhận và chuyển sang xử lý, đóng phiên không hủy giao dịch. Nếu chưa thấy kết quả, hãy dùng `/trade history <mã đề nghị>` trước khi giao dịch tiếp.

Trước đây, một xác nhận có thể còn hiệu lực khi cả hai quay lại gần nhau trong cùng phiên sau khi đổi thế giới. [TradePreviews](../../src/main/java/com/ashenrealms/rpg/listeners/TradePreviews.java) tách đề nghị đang mở khỏi giao dịch đã gửi. [PaperSkills](../../src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java) thu hồi lúc kết thúc lượt hiện diện. Hết 600 tick thì nút xác nhận mất hiệu lực. Máy chủ dọn phiếu mỗi 20 tick và khi xử lý lệnh, nên thông báo có thể đến muộn hơn hạn một chút.

[Kết quả](trade-visits.json) · 69/69 tập trung và 1.987/1.987 hồi quy, không bỏ qua ca nào. [Phép thử Paper](../../tools/m5/TradeVisitProbe.java) thu hồi đề nghị từ từng phía và quan sát phiếu thứ ba đã tự đóng khi kiểm ở tick 625. Cả ba bị từ chối. Phiếu thứ tư đã tách khỏi danh sách chờ, vẫn xử lý khi gọi thu hồi. [Đối soát](../../tools/m5/audit_trade_visits.py) xác nhận một đá T3 đổi 30 vàng, hai biên nhận cùng mã, không có giao dịch thừa. Phiên, thao tác xác nhận và lời gọi thu hồi được mô phỏng. Chưa kiểm sự kiện chết, đổi thế giới hoặc tin nhắn trên client. Sandbox không lấy được khóa Yggdrasil.

## Xem giao dịch cũ hơn

Trong bản phát triển, gõ `/trade history` rồi nhấn **Xem giao dịch cũ hơn**. Nút có thể xuất hiện cả khi trang hiện tại trống vì phần thưởng đi săn cũng tạo biên nhận. Mỗi lần đọc tối đa 64 dòng tiêu đề và một dòng để kiểm tra còn dữ liệu. Nếu đủ năm kết quả trước khi hết trang, lần tiếp theo bắt đầu ngay sau biên nhận thứ năm được hiển thị.

Nút dùng `/trade history before <mã biên nhận>` và chỉ hoạt động với biên nhận đã giao của đúng tài khoản, đúng đời nhân vật. Mã biên nhận khác mã đề nghị. Khi chưa chắc giao dịch đã hoàn tất, hãy tra mã đề nghị trước khi tạo đề nghị mới.

## Tra cứu khi mất kết nối

Mã đề nghị hiển thị ngay trước nút xác nhận. Khi vào lại, dùng `/trade history` để xem tối đa 5 giao dịch trong 64 biên nhận đã giao gần nhất của tài khoản, lọc theo đời nhân vật hiện tại. Những hoạt động khác cũng chiếm chỗ trong cửa sổ này. Dùng `/trade history <mã đề nghị>` để tìm chính xác kể cả khi giao dịch đã ra ngoài cửa sổ.

Mỗi bên chỉ thấy mã giao dịch, loại và số lượng mình đã đưa và nhận. Cần đủ hai biên nhận đã giao, khớp từng chủ, đời, mã, nội dung và checksum. Nếu bị thiếu bằng chứng hoặc không thấy giao dịch, giữ nguyên tài sản và báo quản trị viên kèm mã. Không gửi lại chỉ vì lịch sử trống. Tra cứu không xác nhận, hủy hay thực hiện lại đề nghị.

[Kiểm thử](trade-history-offline.json) · [Đối chiếu dữ liệu cũ](trade-readback.json) · [Công cụ](../../tools/m4/trade_readback.py). JAR `c3cd7c6e940dbe3a71757cea7b48ca78fd7f31a23d802b726011a533c9d3364f`. Ngoại tuyến đạt 53/53 tập trung, 1.917/1.917 hồi quy. Đã thử giao dịch thiếu một biên nhận, đổi phiên, sai đời và mã cũ ngoài cửa sổ sau 66 lần chuyển.

60 lượt đọc dịch vụ trên bản sao ba mốc từ QA cũ, mỗi mốc gồm hai lần mở DB × năm nhân vật × hai kiểu tra. Trước giao dịch không ai thấy kết quả. Sau khi đổi và sau restart, một bên đưa 2 đá T3 nhận 150 vàng, bên kia thấy chiều ngược lại. Ba hồ sơ khác không thấy giao dịch. Nội dung SQLite từng bản sao và SHA-256 ba nguồn giữ nguyên. Chưa kiểm chat hoặc thao tác đăng nhập thực trên JAR này.

Hai người đã hoàn thành hướng dẫn và chọn lớp, nhìn thấy nhau trong phạm vi 8 khối, cùng thế giới và ngoài trận Guardian.

1. Ví dụ `/trade An stone_t3 2 gold 150` đề nghị đưa An hai đá T3 và nhận về 150 vàng. Dùng mã `gold`, `mat_floor_01` đến `mat_floor_14` hoặc `stone_t1` đến `stone_t7`. Mỗi bên đưa một loại, từ 1 đến 999.999 đơn vị. Hai loại phải khác nhau.
2. Đọc hai dòng “Bạn đưa” và “Bạn nhận”. Hai bên nhấn xác nhận trên cùng đề nghị trong 600 tick. `/trade cancel` hủy trước khi đủ xác nhận. Không khóa ví lúc xem trước.
3. Máy chủ kiểm lại phiên, khoảng cách và quyền khi đủ xác nhận. Giao dịch trên luồng SQLite kiểm lại phiên, đời nhân vật, số dư và giới hạn. Sau khi chuyển sang xử lý, rời game không tương đương hủy giao dịch. Đối soát theo mã hiển thị nếu chưa rõ kết quả.

Không nhận trang bị, ấn tầng, số dư kho bang hoặc vật phẩm trong túi. Hai lượt ghi ví và hai biên nhận cùng một giao dịch SQLite V4. Chỉ đồng bộ vàng sau commit. Bản ghi thiếu một phía hoặc lệch nội dung sẽ bị từ chối.

## Phạm vi kiểm chứng

[TradeManager](../../src/main/java/com/ashenrealms/rpg/character/TradeManager.java) · [PaperTrade](../../src/main/java/com/ashenrealms/rpg/listeners/PaperTrade.java) · [Bộ kiểm thử](../../src/test/java/com/ashenrealms/rpg/database/ValtheraTradeTest.java)

Các ca ngoại tuyến bao gồm xác nhận thiếu hoặc trùng, hết hạn, hủy, đổi phiên, sai đời, thiếu số dư, trùng mã khác người nhận và lỗi ghi biên nhận thứ hai. Cần hai client thật để nghiệm thu chat, thao tác bấm và di chuyển trong lúc xác nhận.

[Đối soát Paper](trade-paper.json) · [Công cụ đọc bằng chứng](../../tools/m4/audit_trade.py). Bản `m4_trade` đạt 702/702 tập trung, 1.756/1.756 hồi quy. Hai phiên localhost dùng 5 hồ sơ tổng hợp. Chặn khi chỉ một bên xác nhận. Đổi 2 đá T3 lấy 150 vàng và kiểm cache. Sau restart lặp yêu cầu cũ trả REPLAY. Đối chiếu 16 bảng, đá 10/0 thành 8/2 và vàng 0/150 thành 150/0. Hai biên nhận giữ nguyên. Đã bỏ trường báo cáo bang không liên quan khi xuất JSON. Chưa đo xác thực online.

RELEASE HOLD.
