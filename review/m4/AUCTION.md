# Chợ Nexus · Valen

## Đổi thế giới hoặc hồi sinh

Townwalk44 · Khi kết thúc lượt hiện diện, chợ thu hồi trang lô và phiếu chưa xác nhận. Quay lại Nexus, gõ `/ah` để xem danh sách mới. Một trang trả về muộn không thể thay danh sách mới. Khi tạo phiếu đăng bán, danh sách mua cũ đóng lại. Chọn mã lô không còn trên trang hiện hành không xóa phiếu vừa tạo. Nếu đã xác nhận mà chưa biết kết quả, hãy tra `/ah history` trước khi thao tác lại.

[Đối chiếu](economy-visits.json) · [Công cụ Paper](../../tools/m5/EconomyVisitProbe.java) · [Kiểm tra dữ liệu](../../tools/m5/audit_economy_visits.py). Đạt 75/75 tập trung, 1.993/1.993 hồi quy. Trên Paper, gọi trực tiếp PaperSkills.retire cho 12 tổ hợp gồm hai kiểu kết thúc lượt, ba loại phiếu chợ và hai phía của giao dịch kho bang. Thu hồi cả phiếu trao đổi trực tiếp và phiếu kho. Trang mới vẫn chọn được lô. Tất cả 16 bảng giữ nguyên dữ liệu. Phiên mô phỏng, chưa phát sự kiện qua cổng hoặc chết thật, chưa thử nút trên client và không gửi giao dịch vào SQLite trong phép đo này. Sandbox không lấy được khóa Yggdrasil.

## Tra lô cũ sau khi đi săn

Trong bản phát triển, dùng `/ah history` rồi nhấn **Xem giao dịch cũ hơn** để tra trang trước, kể cả khi 64 biên nhận mới nhất không có lô hàng. Nút dùng `/ah history before <mã biên nhận>`. Máy chủ kiểm tra chủ, đời nhân vật và trạng thái đã giao của biên nhận làm mốc. Mỗi trang hiện tối đa năm lô khác nhau. Lô đã bán hoặc đã rút chỉ hiện theo phiếu kết thúc. Phiếu mở lô cũ không làm lặp doanh thu ở trang tiếp theo. Nếu trạng thái thay đổi trong lúc lật trang, hãy mở lại trang đầu hoặc tra mã lô để xem kết quả mới nhất.

Thử nghiệm SQLite kiểm tra lô nằm sau 66 giao dịch khác, trang đầu trống, mã của người khác, mã không tồn tại và số dư sau tra cứu. Chưa thử nút trên client.

## Nút xác nhận cũ và lô cuối

Nếu mở hai phiếu liên tiếp rồi nhấp nút của phiếu cũ, chợ báo mã không khớp và giữ phiếu mới đến đúng hạn ban đầu. Trước đây, thao tác này làm mất phiếu mới vì PaperAuction xóa trước khi so mã. Nút khớp chỉ dùng được một lần. Hết hạn từ tick 400, kể cả khi bộ đếm tick đổi dấu. Khi chưa rõ kết quả, xem `/ah history` trước khi giao dịch tiếp.

Townwalk24 đạt 95/95 tập trung, 1.936/1.936 hồi quy. [Kiểm nút](../../src/test/java/com/ashenrealms/rpg/listeners/AuctionConfirmationTest.java) gồm chín cặp thao tác đăng, mua, rút, nhấp lặp, sai phiên, chủ và đời nhân vật.

| Thứ tự gửi vào hàng đợi | Kết quả sau mở lại SQLite | Biên nhận mỗi bản |
|---|---|---:|
| AB, BA · Người bán ngoại tuyến | Người đầu giữ 3 đá và 30 vàng, người sau giữ 150 vàng. Người bán có 7 đá và 120 vàng | 3 |
| ABR, ARB, BAR, BRA | Cùng kết quả mua. Rút sau bị từ chối | 3 |
| RAB, RBA | Người bán có lại 10 đá và 0 vàng. Hai bên mua giữ 150 vàng mỗi người | 2 |

A và B là hai người mua, R là yêu cầu rút của chủ lô. Tám bản sao riêng của cùng một lô 3 đá T3 giá 120 vàng. Giữ luồng xử lý SQLite đến khi toàn bộ yêu cầu đã vào hàng đợi và chưa yêu cầu nào xong. Mở lại từng DB, kiểm lịch sử, từ chối mua, rút và đăng lại cùng mã. Đối chiếu năm hồ sơ, vàng, số đá, đời nhân vật và 22 biên nhận tính cả biên nhận mở có sẵn trên từng bản. Không còn lô mở. Chỉ kiểm dịch vụ và hàng đợi đơn trong điều kiện tắt sạch. Chưa thử nút chat bằng client, mất điện hoặc nhiều máy chủ ghi chung.

[Tổng hợp và hash](auction-queue.json) · [Mã thử](probe/AuctionQueue.java) · [Trình chạy](../../tools/m4/auction_queue.py) · [Đối soát](../../tools/m4/economy_reconcile.py)

Tại `world_nexus`, đến **−22, 100, −8** và nhấp phải Valen, hoặc dùng `/ah` tại Nexus ngoài giao tranh. Cần hoàn thành hướng dẫn, chọn lớp và chờ tài nguyên sẵn sàng. Người bán có thể thoát game sau khi đăng bán.

| Thao tác | Cách dùng |
|---|---|
| Tìm hàng | `/ah` hoặc `/ah page 2`. Tối đa sáu lô mỗi trang. |
| Chọn nguyên liệu hoặc đá | Nhấn **Tìm hàng** hoặc gõ `/ah find`. Chọn một trong 7 bậc đá hoặc 14 mã nguyên liệu. |
| So giá | `/ah find stone_t3` hoặc `/ah find mat_floor_14 2`. Các nút chuyển trang giữ mã đang tìm. |
| Xem ví | Nhấn **Ví** hoặc gõ `/ah wallet`. Dùng `/ah wallet 2` hoặc nhấn **Sau** để chuyển trang. |
| Đăng bán | `/ah sell stone_t3 3 120`. Đọc lại số lượng và giá rồi nhấn xác nhận. |
| Mua | Chọn **Mua** cạnh lô. Kiểm tra tổng vàng trước khi nhấn xác nhận lần cuối. |
| Thu hồi | `/ah mine` rồi **Rút** và xác nhận. Chỉ người đăng đúng đời nhân vật được rút. |
| Lịch sử | `/ah history` hiện tối đa năm lô khác nhau trong 64 biên nhận đã giao gần nhất, lọc theo đời nhân vật. |
| Tra chính xác | `/ah history <mã lô>` dùng mã hiển thị trước khi xác nhận. Tra được cả lô cũ ngoài cửa sổ lịch sử. |

## Từ ví đến lô bán

Ví hiển thị vàng và các loại nguyên liệu, đá cá nhân có số dư dương, tối đa sáu dòng mỗi trang. Phần đã ký gửi nằm ở **Đang bán**. Xem kho bang riêng bằng `/ashen guild vault`. Ngay cả bang chủ cũng chỉ thấy số dư cá nhân trong ví chợ.

Nhấn **So giá** cạnh mã hàng để xem các lô tương ứng. Nhấn **Bán** để điền phần đầu lệnh. Ví dụ, sau `/ah sell stone_t3`, gõ thêm `3 120` để đăng 3 đá lấy tổng cộng 120 vàng. Nhấn Enter để xem lại rồi xác nhận. Số dư có thể thay đổi từ lúc xem ví đến lúc xác nhận. Nếu không đủ, lô sẽ không được đăng.

### Kiểm ví ngoại tuyến

[Kết quả](wallet-offline.json) · [Đọc số dư](probe/WalletReadback.java) · [Đối chiếu](../../tools/m4/wallet_readback.py). Bản `m4_townwalk19` đạt 72/72 tập trung và 1.929/1.929 hồi quy, gồm kiểm nút chat Adventure, phiên cũ, sai đời và tách kho bang. Đã đối chiếu 65 số dư nhân vật trên 13 bản sao SQLite từ 5 kịch bản Paper. Nội dung logic không thay đổi sau khi đọc. Chưa chạy lệnh ví trên Paper hoặc client. Bằng chứng Paper bên dưới áp dụng cho bản chợ trước khi thêm ví.

## So sánh trước khi mua

Kết quả tìm xếp theo đơn giá tăng dần trước khi chia trang. Nếu đơn giá bằng nhau, ưu tiên tổng giá thấp hơn rồi đến lô mới hơn. Ví dụ, 3 đá giá 4 vàng đứng trước 2 đá giá 3 vàng. Mua lô đầu trả đủ **4 vàng** và nhận cả 3 đá. Giá có dấu ≈ đã làm tròn, chỉ dùng để tham khảo. Chợ không bán lẻ. Lô của bạn hiện nút rút.

Danh sách có thể thay đổi khi người khác mua hoặc rút lô. Mã lô vẫn gắn với lựa chọn đã xem. Khi lô không còn, giao dịch không chuyển sang lô khác trên cùng dòng. Mở danh sách mới sẽ hủy bước xác nhận cũ.

### Kiểm định tìm kiếm

[Kết quả](catalogue-offline.json) · [Đối chiếu](../../tools/m4/catalogue_readback.py) · [Mã thử](probe/CatalogueReadback.java). Bản `m4_townwalk18` đạt 69/69 ca tập trung và 1.926/1.926 hồi quy. 630 truy vấn ngoại tuyến trên 3 bản sao Paper lịch sử, 5 hồ sơ × 21 mã × 2 phạm vi mỗi bản. Chỉ bản giữa có lô đá T3 mở. Các mã khác kiểm kết quả trống. Test riêng kiểm nguyên liệu 14, thứ tự giá lẻ, phân trang, phiên cũ và mua lô đã bán. Hàm lọc dùng khóa vật liệu trong SQLite V4, chưa đo hiệu năng khi chợ đông. Chưa kiểm giao diện chat hoặc chạy tính năng tìm trên Paper.

### Paper · Hai yêu cầu mua cùng lô

[Mã băm và số liệu](catalogue-paper.json) · [Kịch bản](probe/CatalogueProbe.java) · [Đối chiếu độc lập](../../tools/m4/audit_catalogue_live.py)

JAR `015e5c342acf2c106a23728584c3b6276cb30c8e6f26437a8fc2e07d9cf10f10`. Bản sao SQLite V4 từ m4_auction2. Paper 1.21.4 trên localhost với năm phiên tổng hợp. Hai lần tắt sạch. Đã phục hồi JAR và dữ liệu sandbox trước, kiểm SHA-256 trùng khớp.

| Mốc | Kết quả |
|---|---|
| Người bán đăng 7 lô rồi thoát | Hai người mua thấy 6 lô ở trang đầu và 1 ở trang sau. Đá T2 trống. Lô 3 đá T3 giá 4 đứng trước 2 đá giá 3. |
| Gửi hai yêu cầu trước khi đợi kết quả | Một BOUGHT và một UNAVAILABLE. Người mua còn 146 vàng và có 3 đá, người còn lại giữ 150 vàng. 9 biên nhận, 6 lô mở. |
| Khởi động lại, rút 6 lô | Người bán có 4 vàng và nhận lại 7 đá. Mua lô đã rút bị từ chối. 15 biên nhận, 0 lô mở. |

Đối chiếu từng ví, mã lô, ký gửi, đời nhân vật, nội dung và checksum biên nhận bằng `python -B -X utf8 tools/m4/audit_catalogue_live.py 01`. Chưa chứng minh hai tác vụ giành khóa cùng thời điểm, thao tác chat qua client, chịu tải hay phục hồi khi mất điện.

## Khi quay lại sau khi mất kết nối

Tra ở Nexus khi đã sẵn sàng. Người đăng thấy **Đang bán**, **Đã bán** hoặc **Đã rút**. Người mua thành công thấy **Đã mua**. Kết quả ghi số lượng và tổng vàng của lô, không công bố danh tính bên kia. Lệnh tra không hủy phiếu đang chờ, cũng không gia hạn thời gian xác nhận. Nếu không thấy lô hoặc nhận lỗi đối soát, giữ mã và báo quản trị viên trước khi thử lại.

Lô mở cần biên nhận gốc và hàng ký gửi khớp. Lô đã rút cần biên nhận trả và không còn ký gửi. Lô đã bán cần đủ biên nhận mở, bán và mua khớp cả hai đời nhân vật, không còn ký gửi hay biên nhận rút. Lịch sử không tự hoàn tiền hoặc phát lại nguyên liệu.

[Kết quả ngoại tuyến](auction-history-offline.json) · [Đọc lại bản sao](auction-readback.json) · [Công cụ](../../tools/m4/auction_readback.py). JAR `3f577bf487267b3937f4415ca3f8c3cee6f83f9ef31a3a30dd606589e9505d77`. Đạt 56/56 tập trung và 1.920/1.920 hồi quy. Kiểm 60 lần đọc qua dịch vụ trên các bản sao m4_auction2, gồm 5 nhân vật, 2 lần mở DB, 2 cách tra và 3 mốc. Lô 3 đá T3 giá 120 vàng đi từ chưa đăng tới đang bán rồi đã bán. Chỉ bên mua thành công thấy mục đã mua. Đối chiếu toàn bộ nội dung SQLite và SHA-256 nguồn trước và sau. Chưa kiểm lệnh qua client trên JAR này.

Giá cố định cho cả lô. Ví dụ trên bán cả ba đá với tổng 120 vàng. Chưa có trả giá cạnh tranh, phí chợ hoặc tự hết hạn. Giới hạn thử 10 lô mở mỗi người, 1–9.999 đơn vị/lô và tổng giá 1–999.999.999 vàng. Phiếu xác nhận có hiệu lực 400 tick. Lô đã đăng tồn tại đến khi bán hoặc rút.

Chấp nhận 14 mã `mat_floor_01` đến `mat_floor_14` và 7 mã `stone_t1` đến `stone_t7`. Chợ không chuyển quyền trang bị RPG. Xem thêm [giao dịch hai chiều](TRADE.md) và [kho bang](GUILD.md).

## Đối soát và giới hạn

[AuctionManager](../../src/main/java/com/ashenrealms/rpg/character/AuctionManager.java) trừ nguyên liệu khi đăng lô và ghi biên nhận AH_OPEN_V1 trong cùng giao dịch. Dùng bảng auction_listings của V4 với khóa lot1/ và trường item_instance_id chứa tham chiếu material/đời/mã/số lượng cho lô nguyên liệu. Không tạo item instance. Lô kiểu cũ không tham gia chợ này. Cần kiểm tra mọi công cụ quản trị đọc cột đó trước triển khai.

Khi mua, đối chiếu biên nhận và đời người bán rồi xóa có điều kiện đúng lô, chuyển nguyên liệu và vàng, ghi AH_SELL_V1 và AH_BUY_V1 trong một giao dịch. Rút lô ghi AH_CANCEL_V1. Chặn reset khi còn lô mở. Nếu không rõ kết quả, dừng giao dịch và đối chiếu theo mã lô. Không hoàn thủ công khi chưa xác minh.

## Bằng chứng phát triển

[Kết quả Paper](auction-paper.json) · [Kiểm tra SQLite](../../tools/m4/audit_auction.py) · [Probe](probe/AuctionProbe.java). JAR SHA-256 `509ECC3ACBDC675E7037ED10727118B118A03C1162FC87DBCED4C61A4AB68259`.

Lượt đầu đạt 706/706 tập trung, hồi quy có một ConcurrentModificationException khi kiểm tra phản hồi quản trị bất đồng bộ. Đã sửa AshenCommandTest để chờ nội dung cần kiểm và đọc bản sao danh sách, giữ nguyên điều kiện nghiệm thu. Cập nhật ca kiểm số NPC từ 5 lên 7 và kiểm thêm danh tính cùng tọa độ Valen, Mara. Bản m4_auction2 đạt 706/706 và 1.760/1.760, không bỏ qua ca nào. Đối chiếu 592 đầu vào, 218 XML và 16 bảng.

Hai phiên Paper localhost dừng mã 0. Thử dịch vụ bằng 5 hồ sơ tổng hợp. Lô 3 đá T3 được trừ khỏi 10 đá, chặn reset người bán và vẫn có sau restart. Khi người bán offline, hai yêu cầu mua nối tiếp qua hàng đợi SQLite. Người mua đầu còn 30/150 vàng và nhận 3 đá, người sau giữ 150/150 và không nhận đá. Người bán nạp lại có 120 vàng và 7 đá. Đối chiếu biên nhận mở, bán, mua và danh sách trống. Tạo 7 NPC thật bằng tọa độ người xem mô phỏng trên nền thử, kiểm không tạo trùng và thu hồi khi rời vùng ở cả hai lượt. Xác thực Yggdrasil bị chặn do môi trường offline.

Chưa nghiệm thu thao tác nhấp thật trên client, thử tải, lỗi mất điện hay vận hành công khai. RELEASE HOLD.
