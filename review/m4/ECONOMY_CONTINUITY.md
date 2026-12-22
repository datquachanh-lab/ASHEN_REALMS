# M6 · Đối chiếu tài sản sau khởi động lại

## QA71 · Cùng dùng 150 vàng để mua trên chợ và trao đổi

[Kết quả mở rộng 15/15](economy-queue71-gold.json) gồm chín ca bên dưới và sáu thứ tự mới. B có 150 vàng. A đề nghị đổi 10 đá T3 lấy 150 vàng (T). B mua lô 3 đá T3 giá 150 vàng của C (B). C yêu cầu rút lô (C).

| Thứ tự | Kết quả khi mở lại SQLite |
|---|---|
| BTC, BCT | C nhận 150 vàng, B nhận 3 đá, A giữ 10 đá. Chợ ghi bán và mua. |
| TBC | B hết vàng trước khi mua. C rút lô thành công. A nhận 150 vàng, B nhận 10 đá. |
| TCB, CTB, CBT | C rút lô trước khi mua. B nhận 10 đá từ A, A nhận 150 vàng. |

Đã kiểm số dư vàng trong bộ nhớ và lịch sử chợ trước khi đóng. Sau khi mở lại, cả sáu DB đều còn tổng 150 vàng và 13 đá, không còn lô mở. Các yêu cầu được xếp hàng theo thứ tự xác định trên dịch vụ thật của JAR QA71. Chưa thử qua client.

## QA71 · Ba yêu cầu dùng cùng 10 đá T3

[Kết quả 9/9](economy-queue71.json) trên SQLite V4 tạm. Chạy `python -B tools/m6/check_queue.py` từ worktree có JAR và bộ kiểm thử QA71. Công cụ giữ hàng đợi DB đến khi các yêu cầu đã xếp hàng, kiểm tra phản hồi rồi mở lại từng DB chỉ đọc sau khi JVM thoát.

| Thứ tự | Kết quả thực đo |
|---|---|
| TGA, TAG | A trao đổi với B, nhận 150 vàng. B nhận 10 đá. Hai biên nhận. |
| GAT, GTA | Kho bang nhận 10 đá. Một biên nhận. |
| ATG, AGT | Chợ giữ một lô 10 đá giá 150 vàng. Một biên nhận. |
| GL, LG | Gửi trước khi rời bang thì đá vẫn ở kho. Rời trước thì yêu cầu gửi bị từ chối, A giữ đá. |
| XTGA | Đổi phiên A trước khi hàng đợi chạy. Cả ba yêu cầu cũ bị từ chối, không có biên nhận. |

Trong sáu hoán vị đầu, hai yêu cầu sau đều báo `INSUFFICIENT`. Mỗi ca bảo toàn tổng 150 vàng và 10 đá kể cả lô chợ. Đã đối chiếu chủ sở hữu, generation, hash và trạng thái biên nhận. Phạm vi chỉ gồm thứ tự xử lý xác định trên một hàng đợi. Chưa đo tải Paper hay giao dịch đồng thời từ client.

## Lô Skydive khi người bán ngoại tuyến

Townwalk51 dừng sạch lúc 18:13:19. Đã chạy lại lệnh Townwalk47c bên dưới với tham số bổ sung `--townwalk51-sha256 429d93720aa119df71cc7becffbfc0e9a21ecd682f6d7a3827e23295d2c26b29`. Chuỗi bản sao 46 → 47c → 51 khớp số dư, đời nhân vật, ba biên nhận và không còn lô mở.

**Đối chiếu sau QA12 đạt trong mẫu này.** Paper Townwalk47c khởi động từ bản sao dữ liệu đã chốt của Townwalk46, dừng sạch lúc 17:41:42 ngày 22/12/2026, mã thoát 0. Không còn WAL hay SHM. Kiểm tra toàn vẹn SQLite đạt. Cả ba biên nhận giữ nguyên toàn bộ trường. Không còn lô mở. Đời nhân vật và số dư giữ nguyên sau lần mua, A có 150 vàng và 8 đá T3, B có 0 vàng và 2 đá T3. Đây là đối chiếu dữ liệu lưu, chưa kiểm tra giao diện chợ sau restart. Năm phép thay đổi trên bản sao trong RAM về vàng, tên, đời, số lượng và nội dung biên nhận đều bị phát hiện.

Lệnh kiểm tra lại trên máy QA có các bản lưu gốc là `python -B tools/m4/check_skydive_sale.py --qa12-sha256 06a8cef21747599d0838f883b3f2a531052f9e75e293929f2fdf5b8f2a7cdf2a`.

Chạy `python -B tools/m4/check_skydive_sale.py` tại thư mục dự án có đủ hai bản lưu Townwalk46 và log Paper. Công cụ mở SQLite chỉ đọc, kiểm SHA-256 trước và sau, từ chối bản còn WAL hoặc SHM. Các tệp gốc ở máy thử. Bản sao trên GitHub không chứa hồ sơ người chơi.

Lô `84535081-3c14-4c5c-8a04-bfa93505cd86` có ba biên nhận khớp cùng mã lô gồm đăng bán, bán và mua. Không còn lô mở. Hai nhân vật đều thuộc đời 1. Log Paper ghi A rời lúc 07:42:44, B xác nhận lúc 07:45:41 và A trở lại lúc 07:45:59.

| Nhân vật | Vàng trước → sau | Đá T3 trước → sau |
|---|---:|---:|
| A | 0 → 150 | 10 → 8 |
| B | 150 → 0 | 0 → 2 |

Tổng 150 vàng và 10 đá được bảo toàn. Kiểm tra lại bộ năm nhân vật cho kết quả trùng báo cáo lịch sử và phát hiện đủ 27 sai lệch trong bộ nhớ. Phạm vi kết luận là số dư ví và biên nhận của lượt này. Chưa chứng minh hành vi khi sập máy chủ hoặc nhiều người tranh mua trên client.

## Nút lịch sử qua hai lượt Paper

Townwalk40 dùng chung [ReceiptLinks](../../src/main/java/com/ashenrealms/rpg/listeners/ReceiptLinks.java) cho `/trade history`, `/ah history` và `/ashen guild vault history`. Chọn **Mới nhất** để quay lại đầu danh sách sau khi đã lật trang. Lệnh tra theo mã vẫn dùng riêng. [Ngoại tuyến](receipt-links-offline.json) đạt 319/319 tập trung và 1.976/1.976 hồi quy.

Paper 1.21.4 localhost chạy hai lượt cùng JAR `bf991db06389bb62285ea8eb07b865821ca3075b40d37ea78a6b7b529700aea0`. Lượt đầu dùng bản sao bộ dữ liệu trống giao dịch với năm nhân vật thử. Lượt hai dùng bản sao SQLite sau khi tắt sạch lượt đầu. [Công cụ QA](../../tools/m5/ReceiptPageProbe.java) đối chiếu thứ tự mã đã lưu, chuyển nút qua Adventure JSON, kiểm lệnh RUN_COMMAND, phân tích đối số bằng bộ đọc của Core rồi gọi dịch vụ. Cả hai lượt đều cho kết quả sau.

| Lịch sử của người bán | Mục | Trang | Nút |
|---|---:|---:|---:|
| Trao đổi | 12 | 3 | 4 |
| Lô đã rút | 6 | 2 | 2 |
| Góp kho bang | 6 | 2 | 2 |

[Đối chiếu lần đầu](history-pages-paper.json) · [Sau restart](history-pages-restart.json). 42 biên nhận gồm 24 phiếu trao đổi hai phía, 6 mở lô, 6 rút lô và 6 góp kho. Ví người bán còn 4 đá T3, kho có 6, người mua giữ 150 vàng. Không còn lô mở. So sánh 16 bảng sau restart phát hiện duy nhất `players.updated_at` tăng ở cả năm người, phù hợp với thao tác lưu trong `CharacterManager.unloadPlayer`. Giữ nguyên thứ tự và toàn bộ nội dung 42 phiếu. Hai lượt đã khôi phục DB và JAR ban đầu của sandbox.

Phạm vi đã đo là phiên mô phỏng qua dịch vụ Paper. Chưa kiểm gửi lệnh từ client, hiển thị nút, quyền của người chơi qua bộ phân phối lệnh Bukkit hay thao tác chuột. Chưa kiểm tải đông người.

## Lịch sử cá nhân qua nhiều trang

Townwalk39 dùng chỉ mục có sẵn của SQLite V4 để giới hạn truy vấn theo UUID và đời nhân vật ngay từ đầu. Cả ba dịch vụ đọc theo thứ tự ghi vào sổ, lấy tối đa 64 tiêu đề đã giao và một dòng tiếp theo. Các giao dịch mới trong lúc lật trang không đẩy lùi mốc đang xem. Mỗi lần mở trang, dịch vụ xác minh lại quyền và trạng thái hiện tại. Để thấy các cập nhật mới nhất, mở lại trang đầu.

[Kết quả](history-compat.json) · [Công cụ](../../tools/m4/history_compat.py). Đạt 317/317 tập trung và 1.974/1.974 hồi quy, không bỏ qua ca nào. Kiểm thêm việc đổi đời nhân vật, tách phiếu kết thúc khỏi phiếu mở lô và quyền duyệt kho khi có khoản góp mới giữa hai lượt đọc.

Trên bản sao của chín tệp SQLite trong hồ sơ cũ, các công cụ Java cũ chạy với lớp đã biên dịch của Townwalk39. Toàn bộ 30 dòng trao đổi, 30 dòng chợ và 180 dòng kho bang trùng kết quả cũ. Mã băm nội dung logic của bản sao và mã băm tệp nguồn giữ nguyên. Các mẫu này kiểm tra tương thích. Dữ liệu nhiều trang được kiểm riêng bằng SQLite tổng hợp. Chưa chạy Paper hay client với bản mới.

[Trao đổi](TRADE.md) · [Chợ Nexus](AUCTION.md) · [Kho bang](GUILD.md) · [Mã kiểm tra độc lập](../../tools/m4/economy_reconcile.py) · [Kết quả và mã băm](economy-continuity.json)

Đã đọc chín bản lưu SHA-256 khớp hồ sơ QA ở ba sandbox. Mỗi sandbox có năm nhân vật thử và ba mốc gồm ban đầu, sau lần tắt sạch thứ nhất và sau lần khởi động lại. Mỗi dòng dưới đây là một nhóm hồ sơ riêng.

| Luồng | Sau lần tắt đầu | Sau khởi động lại và tắt lần hai | Lỗi thử bị phát hiện |
|---|---|---|---:|
| Trao đổi | 2 biên nhận, người bán còn 8 đá T3 và nhận 150 vàng | 2 biên nhận giữ nguyên, bên mua giữ 2 đá | 8/8 |
| Chợ | 1 biên nhận mở lô, 7 đá trong ví, 3 đá ký gửi | Lô đóng, 3 biên nhận, người bán nhận 120 vàng, người mua nhận 3 đá | 11/11 |
| Kho bang | Nộp 9 đá, chia 7 đá, còn 2 đá trong kho | 2 biên nhận, ví và kho không đổi | 8/8 |

## M6 · Ba luồng trên cùng năm hồ sơ

[Bằng chứng Paper](economy-paper.json) · [Công cụ đo](probe/EconomyProbe.java) · [Đối chiếu SQLite](../../tools/m4/audit_economy_live.py) · [Kiểm quyền đọc kho ngoại tuyến](vault-readback.json)

JAR `1116cb243205c69b098441ae044febed578096a8c8b9368fee8fb8add7ac5df2` khớp 754 lớp Core đã biên dịch. Kiểm tập trung 66/66, hồi quy 1.923/1.923. Tra cứu kho trên ba bản sao ngoại tuyến đạt 180/180 lượt, gồm hai lần mở mỗi bản, phiên hợp lệ và phiên hết hiệu lực, năm người, ba kiểu tra. Bản đầu chưa có bang. Dữ liệu logic không đổi.

Trong sandbox riêng `.runtime_sandbox/m4_townwalk17/economy`, Paper 1.21.4 nạp chín world. Lượt đầu bị công cụ kiểm bản đồ từ chối đường dẫn trước giao dịch. Đã kiểm SHA-256 trùng bản đầu, lưu log ở `path-rejected`, biên dịch riêng công cụ kiểm bản đồ cho đúng đường dẫn mới. Hai lượt sau kết thúc mã 0, mỗi lượt xác minh 29 lần đọc qua dịch vụ. Chỉ lượt đầu trong hai lượt này thực hiện giao dịch.

| Mốc | Người bán | Người mua | Kho bang |
|---|---|---|---|
| Ban đầu | 10 đá T3 | 150 vàng | Chưa lập |
| Sau khi góp 4 và phát 3, tính từ phiếu | 6 đá | 3 đá và 150 vàng | 1 đá |
| Sau trao đổi 2 đá lấy 30 vàng, tính từ phiếu | 4 đá và 30 vàng | 5 đá và 120 vàng | 1 đá |
| Bán 3 đá qua chợ lấy 120 vàng, kiểm SQLite trước và sau restart | 1 đá và 150 vàng | 8 đá | 1 đá |

Cả hai mốc chốt có đúng 7 biên nhận đã giao, 0 lần giao đang giữ chỗ, 0 lô mở. Kiểm độc lập 16 bảng bằng `python -B -X utf8 tools/m4/audit_economy_live.py`. Hai tệp khác mã băm. Các hàng chỉ khác thời điểm cập nhật hồ sơ `players.updated_at`. Người thử là phiên tổng hợp, chưa xác minh cú pháp lệnh, chat, nhấp xác nhận, thao tác đồng thời trên client hoặc mất điện. Lỗi lấy khóa Yggdrasil trong môi trường cô lập không dùng để kết luận xác thực online.

## Cách đối chiếu

Chạy `python -B -X utf8 tools/m4/economy_reconcile.py` từ gốc worktree chứa các bản lưu thử. Chương trình chỉ đọc các đường dẫn trong [trade-paper](trade-paper.json), [auction-paper](auction-paper.json) và [vault-paper](vault-paper.json). Dừng nếu thấy WAL, SHM, journal hoặc mã băm khác hồ sơ. SQLite mở ở chế độ chỉ đọc. Không chạy được nếu chỉ có báo cáo mà thiếu bản lưu.

1. Xác nhận tính toàn vẹn SQLite, năm UUID và đời nhân vật không đổi. Mọi biên nhận đã có ở mốc đầu phải còn nguyên sau restart.
2. Tính lại số dư từ hồ sơ ban đầu và lịch sử giao dịch, phân biệt từng chủ, đời và mã tài sản. Kho bang dùng mã riêng của bang. Hàng ký gửi mở phải còn đúng chủ, số lượng, mã nguyên liệu, giá và thời điểm đăng.
3. So khớp hai chiều trao đổi, hoặc ba biên nhận khi bán lô. Kiểm trạng thái đã giao, mã thao tác, số tiền, nội dung, checksum và quyền sở hữu ghi trên biên nhận. So từng ví với số dư tính được.

## Giới hạn

Bộ [21 lỗi ban đầu](economy-reconciliation.json) được mở rộng thành 27 lỗi, gồm quay ngược toàn bộ dữ liệu về mốc ban đầu và sửa thời điểm trên biên nhận cũ ở cả ba luồng. Các thay đổi chỉ xảy ra trên cấu trúc dữ liệu trong RAM. Ca sai đời của kho bang ban đầu bị phát hiện khi đọc ví. Đã đưa kiểm đời lên trước để cả ba luồng trả cùng nguyên nhân.

Đây là phép kiểm độc lập trên bản lưu Paper lịch sử. Chưa chứng minh chịu mất điện, tính nguyên tử giữa SQLite và inventory, quyền bang ở từng thời điểm trong quá khứ hay hành vi client. Chỉ dùng khi không có nguồn thu chi khác, không đổi đời và sổ ban đầu trống. Không áp dụng trực tiếp cho database thật. Khi có sai lệch, giữ nguyên các mốc và đối chiếu thủ công theo mã giao dịch. Không tự cấp lại tiền hoặc nguyên liệu.

**RELEASE HOLD.**
