# Nexus · Điểm hướng dẫn và dịch vụ

## Townwalk80 · Khi đã mất phí nhưng chưa lên bậc

Đóng Lò Rèn rồi mở chat. Dòng dưới kết quả nhắc giữ lại trang bị, ghi chi phí một lượt theo cấu hình và có nút **Tìm bãi** cho đúng đá T1–T6. Tại Nexus còn có **So giá**. Nút gọi `/ashen hunt stone_tN` và `/ah find stone_tN` với N là bậc đá. Không tự mua, nâng lại, mở Lò Rèn hay điều chỉnh số dư.

Chỉ hiện khi Dawnwatch hoạt động, có quyền hồ sơ, đúng phiên và đời nhân vật, giao dịch nâng đã hoàn tất, đúng mã và vật phẩm chỉ tăng một revision. Không đưa gợi ý khi thành công, bị từ chối, đang chờ, phát lại hoặc thiếu bằng chứng. Giá từng lượt không cho biết số dư hiện tại.

[Bằng chứng offline](smith-hint80.json) · [Mã kiểm tra](../../src/test/java/com/ashenrealms/rpg/gui/SmithRecoveryHintTest.java). Lần biên dịch thử đầu thiếu khai báo IOException trong lớp test mới, đã sửa. 150/150 tập trung và 2.057/2.057 hồi quy, 0 bỏ qua. Trong 718 đầu vào có 505 tệp khác kiểu xuống dòng CRLF so với Git. Chưa kiểm hiển thị và nhấp bằng client, chưa chạy Paper với JAR này. Không thay tỷ lệ nâng, phí hay cơ chế giao đồ.

## QA71 · Tự kiếm vật liệu cho vũ khí đầu tiên

[Dữ liệu từng hồ sơ](dawnforge71.json) · [Dịch vụ](../../tools/m4/DawnForgeProbe.java) · [Đối soát](../../tools/m4/check_dawnforge.py)

Chạy `python -B tools/m4/check_dawnforge.py` với cache QA71. Mỗi lần tạo lại 56 hồ sơ bằng OnboardingProbe trong một DB tạm. Không cấp vàng, đá hoặc vật phẩm ngoài phần thưởng. Đầu vào là lượt hạ giả lập xen kẽ Ash Boar và Ashen Wolf cấp 3. Dịch vụ tự tính thưởng và quay vật liệu. Phép thử dùng seed 71 cho nâng cấp, chỉ xác nhận giao đồ trong bộ nhớ. Không đo chiến đấu, thời gian hồi quái, túi đồ hay PDC trên Paper.

| Lớp | Vũ khí | Giá T1 | mat_floor_01 / mat_floor_02 |
|---|---|---:|---:|
| Vanguard | Greatsword | 150 | 4 / 2 |
| Arcanist | Staff | 160 | 3 / 2 |
| Ranger | Longbow | 155 | 3 / 2 |
| Warden | Tower Mace | 165 | 3 / 2 |

Trong lượt lưu, cả 56 hồ sơ nhận thưởng nhiệm vụ 2 sau 8–33 lượt hạ. Mỗi lần nâng tiêu 200 vàng và 2 đá T1. Thợ Rèn chưa cho qua khi món đồ vẫn T1. Cả 56 đạt T2 và nhận thưởng nhiệm vụ 3 đúng một lần trong mẫu. Sau khi đóng JVM, kiểm tra lại số dư theo từng biên nhận, hash, chủ, đời, instance, độ bền và chuỗi revision liên tục. Tổng 1.080 lượt hạ, 56 món và 66 lần nâng.

**Rủi ro nhịp chơi.** Có 10 hồ sơ nâng hụt lần đầu. Một hồ sơ đã có đủ đá dự trữ. Chín hồ sơ cần săn thêm từ 2 đến 121 lượt. Mẫu dài nhất hoàn thành nhiệm vụ 2 ở lượt 9, đạt T2 ở lượt 130. Chưa đo tuyến chuyển bãi hoặc tinh anh, chưa thể quy ra thời gian hay kết luận cần tăng tỷ lệ. Số lượt sẽ thay đổi khi chạy lại vì vật liệu rơi ngẫu nhiên.

## QA71 · Từ hồ sơ trống đến nhiệm vụ đầu

[Kết quả](onboarding71.json) · [Luồng Java](../../tools/m4/OnboardingProbe.java) · [Đối chiếu SQLite](../../tools/m4/check_onboarding.py)

Chạy `python -B tools/m4/check_onboarding.py` trên máy có bản dựng QA71 và bộ kiểm thử tương ứng. Công cụ dùng SQLite V4 tạm. Đã kiểm đủ 7 tộc × 2 giới tính × 4 lớp qua dịch vụ trên JAR.

1. Tạo nhân vật bằng chọn tộc, chọn giới tính. Chưa hoàn thành hướng dẫn thì chưa chọn được lớp và chưa đủ quyền vào thành. Gọi API hoàn tất hướng dẫn với quà Lò Rèn tắt như QA71. Yêu cầu hoàn tất lần hai bị từ chối.
2. Đóng và mở lại DB. Khi chưa chọn lớp, quyền vào Dawnwatch vẫn bị từ chối. Chọn lớp thành công thì được vào thành và không được học lại. Gặp chỉ huy nhận 150 vàng, số dư bộ nhớ khớp.
3. Mở lại DB lần hai. Hồ sơ đúng đời 1 và đúng tổ hợp đã chọn. Gặp lại chỉ huy không phát thưởng mới. Danh mục xác nhận tầng 1, chưa cho qua tầng 2. Sau khi JVM thoát, đọc lại 56 biên nhận riêng của nhiệm vụ `q_world_01_01`, kiểm hash, chủ, đời, số dư và trạng thái đã giao.

Hai lần mở lại chỉ áp dụng cho DB và dịch vụ. Sự kiện hoàn tất bài tập, thao tác giao diện, dịch chuyển và quá trình khởi động lại Paper chưa được thử ở lượt này.

## Từ Eternal Nexus về quảng trường

Ở Eternal Nexus, dùng `/ashen tower` ngoài giao tranh để tìm cổng về. Theo ánh sáng đến X 0, Y 100, Z 21. Đi tiếp về phía nam đến nền vàng ở Z 24. Gõ lại lệnh để tắt. Lệnh không cấp quyền qua cổng. Hệ thống dùng cùng kiểm tra phiên, đời nhân vật và điều kiện di chuyển với chỉ dẫn ở Nexus. Đổi thế giới sẽ dừng chỉ dẫn cũ.

Chỉ bật khi dùng bộ đường V4 đi kèm Summit V5. Nếu chỉnh quảng trường, [kiểm lại lưới](../../tools/m5/eternal_grid.py) trước khi dùng. Trong phạm vi X/Z từ −60 đến 60, 12.807 ô có nền và đủ hai ô khí. Loại vùng 5×5 quanh cổng, 12.782 ô còn lại đều có đường đến điểm chờ. [Kiểm tra từng bước](../../src/test/java/com/ashenrealms/rpg/gui/NexusFinaleTest.java).

**Townwalk30** · 164/164 tập trung, 1.953/1.953 hồi quy, không bỏ qua. [Kết quả và SHA-256](../m5/summit05/plaza-paper.json) · [Phép đo](../../tools/m5/PlazaProbe.java) · [Đối chiếu](../../tools/m5/audit_plaza.py). Paper 1.21.4 trên Summit V5, log `.runtime_sandbox/m4_townwalk30/summit-plaza01/fit.log`. Tám cổng từ hai điểm tại Nexus và chín điểm ở Eternal Nexus. 25/25 tuyến dừng đúng hướng, 5.560 lần gọi phát hạt trên đường có nền và trống đầu. Khi đổi thế giới mô phỏng, không phát thêm hạt. Paper đã dừng và khôi phục JAR cùng DB sandbox. Phép đo gọi trực tiếp NexusWalk với Player mô phỏng, chưa kiểm nhập lệnh, hình ảnh hay bước qua cổng trên client.

[Mở bản đồ](MAP_BUILDER.html) · [Hội đồng](COUNCIL.md) · [Danh vọng](REPUTATION.md) · [Bảng người chơi](DISPLAY.md)

## Tìm nguyên liệu trước khi qua cổng

### Chọn cổng trên quảng trường Nexus V4

Ngoài giao tranh, mở `/ashen tower` và chọn một tầng hoặc Eternal Nexus. Đi theo đường sáng tới cách tâm cổng ba khối rồi tự bước tiếp về phía Nam cho tầng 1–7 hoặc phía Bắc cho Eternal Nexus. Chọn lại cùng biểu tượng để tắt. Nếu đứng ngoài lưới quảng trường, trở về nền Y 100 rồi chọn lại. Đường sáng dừng sau một phút đứng yên hoặc năm phút dẫn đường theo tick máy chủ.

Chỉ đường tới cổng hoạt động không cấp quyền đi qua. Đọc điều kiện nhiệm vụ, cấp và ấn trong menu. Cổng tắt khi tạo menu hoặc khi chọn sẽ không trả tọa độ mới. Core vẫn kiểm tra quyền tại nền cổng. Đường đi dùng [lưới xuất từ bản đồ](../../tools/m5/nexus_grid.py), không tự cập nhật khi người xây đổi địa hình. Cờ nhận diện V4 lấy từ tuyến Valthera, nên phải dùng đúng quảng trường đi kèm.

**[Kiểm thử ngoại tuyến](../m5/arrival01/nexus-offline.json)** · 18/18 tập trung, 1.901/1.901 hồi quy. [Kiểm tra đổi trạng thái](../../src/test/java/com/ashenrealms/rpg/gui/NexusWalkTest.java) truyền điều kiện mở rồi đóng vào hàm chỉ hướng của từng cổng. JAR `33CE4E3B5602CC8449D4AF51E9E01B864DF5E17ACBB6166D5DDB3161BDC18DF2`.

**[Paper 1.21.4-232](../m5/arrival01/nexus-paper.json)** · [Phép đo](../../tools/m5/NexusProbe.java) dùng tám đích × mười vị trí xuất phát (tâm, điểm đáp và tám lối vào). 80/80 đường đi mô phỏng từng khối có nền đặc, trống hai khối và không kích hoạt nền cổng. Đọc menu thật với nhật ký giả định đã đủ ấn, so sánh tám cổng hoạt động và menu mô phỏng đóng tất cả. Mỗi dòng visits ghi cổng, ô GUI, số ô địa hình riêng đã kiểm cho đích đó và số tuyến. Log tại `.runtime_sandbox/m4_towncity01/walk07/fit.log`. SQLite trước và sau khớp, Paper dừng sạch. Yggdrasil không lấy được khóa trong môi trường offline. Chưa có client, thao tác chuột thật, kiểm hình ảnh hạt sáng hoặc dịch chuyển thật.

### Nhiệm vụ và vật liệu

Khi đã vào tầng, dùng `/ashen quest` ngoài giao tranh để xem bước hiện tại, tiến độ hạ quái và số nguyên liệu còn thiếu ở bước thu thập. Tra `/ashen hunt` để chọn bãi. Trên [bản V4](TERRAIN_V4.md), nhãn [NV2] và [NV4] chỉ loài thuộc bước tương ứng. Chỉ những lượt hạ sau khi đã nhận bước mới được tính. Hãy giao nhiệm vụ thu thập trước khi dùng nguyên liệu để rèn.

Tại bước rèn, gặp thợ rèn để xác minh giao dịch. Sau khi nhận chìa, hạ Guardian rồi quay về NPC nhận ấn. Nếu nhận ấn khi còn thiếu cấp, đủ cấp rồi quay lại người giữ cổng để xác nhận. Tra cứu từ xa không nhận thưởng hay mở cổng. Khi về Nexus, dùng `/ashen tower` để kiểm tra lối đi.

[Ước tính một vũ khí](TOWER_JOURNEY.md) · [Ước tính cả bộ giáp](ARMOR_JOURNEY.md)

## Dawnwatch · Sau khi tới Valthera

Từ điểm đáp (95, 66, 175), đi về phía nam đến Z 195. Dừng trước nền vàng về Nexus. Trên bố cục V4, hai NPC dịch vụ ở cùng cao độ Y 66. Nếu vị trí bị chắn, NPC có thể đứng lệch tối đa ba khối theo X hoặc Z, hai khối theo Y.

| Gặp ai | X, Z | Nhấp phải khi đã chọn lớp |
|---|---|---|
| Merchant Elena | 110, 195 | Xem số vàng và nguyên liệu T1 của nhân vật đang chơi. Nhấp dòng lệnh để điền sẵn `/trade `, rồi tự nhập tên và điều khoản. |
| Dawnwatch Quartermaster | 80, 195 | Xem kho nếu đã vào bang. Nếu chưa có bang, xem lệnh bang hội. |

**Ví dụ giao dịch.** `/trade An mat_floor_01 2 gold 10` đề nghị đưa An hai mảnh sắt để nhận 10 vàng. Giá do hai người thỏa thuận. Đứng cách nhau tối đa tám khối và cùng xác nhận. Elena chỉ giúp tra số dư và mã hàng. Muốn đưa hàng lên sàn đấu giá, về Nexus gặp Valen. Muốn nộp vào kho, dùng lệnh riêng của bang và đọc phiếu trước khi xác nhận.

[Trao đổi](TRADE.md) · [Kho bang](GUILD.md) · [Đường trong thành](DAWNWATCH_ROUTES.html)

### Kiểm chứng dịch vụ Dawnwatch

[Dữ liệu](dawnservice-paper.json) · [Công cụ đo](probe/DawnserviceProbe.java) · [Đối chiếu](../../tools/m4/audit_dawnservice.py). JAR `11EF93AF29EC435F9F2EAD15B8689E60F80048144321F13813EB49024049142C`, 220/220 tập trung và 1.863/1.863 hồi quy, 250 XML. Ba ca DawnwatchWalletTest kiểm ghi đè tọa độ dịch vụ, đọc lặp không trừ tiền hoặc tạo biên nhận, tách chủ và từ chối đời sai.

Paper 1.21.4 build 232, hai lần khởi động, năm NPC thật trên mỗi lượt với vị trí người xem giả lập. Elena và quản kho đứng đúng mốc. Gareth lệch một khối về Bắc và Tây do đe. Cập nhật lặp không sinh thêm NPC, rời khu vực thì gỡ. Cả bảy hồ sơ đời 1 trả số vàng, mảnh sắt, lõi đá và đá T1 khớp bản nguồn qua hai lượt đọc. 16 bảng SQLite V4 giữ nguyên. Có lỗi lấy khóa Yggdrasil trong môi trường offline. Chưa kiểm nhấp NPC, dòng lệnh gợi ý, tương tác kho hoặc giao dịch trên client. RELEASE HOLD.

### Kiểm chứng sổ nhiệm vụ

[Bằng chứng](scroll-paper.json) · [Đo trên Paper](probe/ScrollProbe.java) · [Đối chiếu](../../tools/m4/audit_scroll.py). Với Dawnwatch đang bật và quyền hồ sơ, lệnh dùng dữ liệu theo UUID, đời nhân vật và tầng hiện tại. Kết quả trả về phải còn trùng phiên, thế giới, quyền và yêu cầu gần nhất. Không quét lịch sử nâng bậc khi tra cứu, để NPC kiểm chứng lúc trả nhiệm vụ.

467/467 tập trung, 1.797/1.797 hồi quy, 228 XML. Mỗi lượt Paper trước và sau restart kiểm 11 mẫu đọc và nội dung hướng dẫn trên 5 hồ sơ tổng hợp. Hai yêu cầu sai đời và tầng chưa mở bị từ chối đúng nguyên nhân mỗi lượt. Cả hai lượt thoát mã 0. Công cụ đối chiếu ban đầu nhầm 5 hồ sơ được tra cứu với tổng số hồ sơ. Hai lần tạo khóa thử ở ValtheraJournalTest.reachKey sinh thêm 2 hồ sơ đối chứng không có khóa. Đã đối chiếu lại cùng ba bản lưu với đủ 7 hồ sơ, toàn bộ 16 bảng và 378 dòng ledger không đổi. Lỗi lấy khóa Yggdrasil khi offline. Chưa đo đường gọi lệnh từ client hay ngắt kết nối khi trả kết quả. RELEASE HOLD.

[Mô phỏng chi phí tại 42 khu](FORGE_SURVEY.md) · [Số liệu từng khu và cấp](forge-survey.tsv)

Ở Đỉnh bão cấp 45, trung vị để đủ chi phí nâng T6 lên T7 là 688 lần hạ quái nếu chỉ săn trong khu. Giả định hạ thêm một mini boss sau mỗi 25 quái trong khu đưa trung vị xuống 250 lần hạ tính cả mini boss. Khi đó vàng thường là khoản cuối cùng còn thiếu. Chưa tính quãng đường, thời gian hồi sân hoặc cạnh tranh với nhóm khác. Không thay đổi giá và tỉ lệ theo số liệu mô phỏng.

Ở Nexus, dùng `/ashen tower` rồi xem mô tả từng tầng để biết hai nguyên liệu có thể rơi và loại đá nâng cấp. Cổng chưa mở vẫn cho xem nguồn đồ. Biểu tượng không cấp quyền dịch chuyển. Trong Lò Rèn, xem nguyên liệu của công thức để biết tên tầng, xem mục nâng bậc hoặc ghép đá để biết nơi săn đá.

| Tầng sớm nhất có đủ nguồn nguyên liệu tự săn | Công thức T1 |
|---|---|
| 1 · Valthera | Greatsword, Staff, Longbow, Tower Mace và bốn món giáp Ashen |
| 2 · Sylvaris | Longsword, Warhammer |
| 3 · Khazrund | Grimoire, Ring |
| 4 · Drak’Gor | Wand, Crossbow, Amulet |
| 5 · Noctharis | Twin Daggers, Halberd |
| 6 · Draconis | Runic Blade |

Tầng sớm nhất tính theo nguyên liệu khó tiếp cận nhất trong từng cặp. Vẫn cần đủ vàng và số lượng trong ví. Bảng chưa tính giao dịch giữa người chơi hay thời gian săn. Tầng 7 có Astral Alloy và Divine Essence, hiện không nằm trong 18 công thức T1.

**Nâng trang bị T6 lên T7** cần 8 đá T6 và 6.000 vàng mỗi lần theo cấu hình thử. Săn đá T6 ở Draconis và Aetherion. Ghép 5 đá T6 và 100 vàng chỉ nhận 1 đá T7. Cả sáu công thức nâng trang bị hiện không tiêu thụ đá T7. Lò Rèn cảnh báo ở cả thẻ chọn và nút ghép. Không đổi giá, xác suất hoặc giới hạn bậc.

[Bằng chứng](supply-paper.json) · [Kiểm tra tuyến săn](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraForgeRouteTest.java) · [Kiểm tra menu Paper](probe/SupplyProbe.java)

JAR `c637057ff5d8a189134a6c8a6336475d861c4362b008f3104eb59db3610c7ff2` đạt 409/409 tập trung, 1.774/1.774 hồi quy. Offline kiểm bảng rơi của quái thường và tinh anh tại 42 khu bằng chuỗi số ngẫu nhiên có hạt giống cố định, không ước lượng tỉ lệ từ số lượt này. Mỗi lần Paper kiểm 14 thẻ tầng với tiến độ giả lập và 12 tổ hợp ghép đá trên ItemStack thật. Hai lần thoát mã 0, so sánh 16 bảng SQLite không đổi. Chưa kiểm thao tác client hoặc xác thực online. Sandbox cô lập báo lỗi lấy khóa Yggdrasil.

## Vị trí NPC

Đặt sàn đặc Y 99 trong `world_nexus`. Tọa độ dưới đây là chân NPC. Chừa khoảng trống ít nhất hai khối ở Y 100–101. Khi điểm bận, NPC tìm vị trí gần trong phạm vi ba khối ngang và hai khối dọc. NPC không tự xây nền hoặc ép nạp chunk.

| Điểm | X | Z | Nhấp phải |
|---|---:|---:|---|
| Keeper of the Mark | 0 | −10 | Hướng dẫn theo tiến độ tập luyện và chọn lớp |
| Grand Blacksmith Orin | 22 | −8 | Mở Lò Rèn bằng quyền hiện có của /ashen blacksmith |
| Auctioneer Valen | −22 | −8 | Mở [chợ nguyên liệu](AUCTION.md) qua /ah |
| Guild Registrar Mara | −18 | 18 | Xem [kho bang](GUILD.md) hoặc hướng dẫn lập bang |
| Council Envoy | 0 | 24 | Hướng dẫn vào phe khi Hội đồng mở |
| Chronicle Archivist | 0 | −30 | Hướng dẫn tra danh vọng tại bảy bục |
| Tower Wayfarer | 0 | 38 | Mở bảng /ashen tower khi đủ điều kiện. Đi bộ qua cổng để đổi tầng |

Chronicle Archivist đứng cách mốc gốc hai khối về phía nam để chừa bục tại X 0, Z −32. [Trao đổi trực tiếp](TRADE.md) sử dụng /trade với người đứng gần. Valen và Mara gọi dịch vụ nội bộ của Core.

## Thợ rèn tại bảy tầng

Nhấp phải bình thường để đối thoại nhiệm vụ. Giữ Shift và nhấp phải để vào Lò Rèn qua cùng lệnh của Core. Chọn tay chính trống để tránh dùng vật phẩm khi tương tác. Không cần nâng lại trang bị khi trả nhiệm vụ. NPC không tự xác nhận công thức hoặc tự nâng bậc.

## Phạm vi

NPC Nexus dùng cờ cổng Dawnwatch. Khi có người ở cách mốc dưới 48 khối và nền trong chunk đã nạp, Core tạo NPC tạm. Ra khỏi vùng sẽ thu hồi NPC trong lần cập nhật tiếp theo. Để tương tác, đứng trong tầm 5 khối, có tầm nhìn, ở Survival và chờ nhân vật sẵn sàng. Trạng thái chờ xác minh trang bị chặn thao tác.

## Kiểm chứng

Hiện tại có 7 điểm dịch vụ, xem [kiểm tra Valen và Mara](AUCTION.md). Bằng chứng 5 điểm dưới đây thuộc bản trước khi mở chợ và kho bang.

[Bằng chứng Paper](nexus-paper.json) · [Mã thử](probe/DeskProbe.java) · [Đối chiếu](../../tools/m4/audit_desk.py). JAR `0c349336fbda5ddf2191de9f5ee9a3e221b0793a3df97cdd963a0374f8c8bf11`. Kiểm thử tập trung 636/636, hồi quy 1.735/1.735. Đã đối chiếu 212 báo cáo XML và 576 đầu vào.

Hai phiên Paper localhost đều thoát mã 0. Mỗi phiên dùng tọa độ người xem giả lập, tạo năm NPC thật, cập nhật lặp giữ năm UUID, thu hồi đủ năm khi không còn ai gần đó. Lần khởi động lại có năm UUID mới. Nội dung 16 bảng SQLite giữ nguyên. Máy chủ ngoại tuyến không lấy được khóa Yggdrasil. Chưa kiểm thao tác tay chính, Shift, quyền lệnh và giao diện trên client. Chưa nghiệm thu map xây thật.

## Trả nhiệm vụ và mở cổng

Khi đang làm nhiệm vụ săn và thu thập, NPC cho biết số đang có và số cần của từng nguyên liệu. Màu xanh chỉ cho biết đã đủ nguyên liệu đó. Vẫn phải hoàn thành số lượt săn. Bước này kiểm số dư trong ví, không thu nguyên liệu.

Đã hạ Guardian nhưng chưa nhận ấn thì gặp người giữ cổng của chính tầng đó. Nếu nhận ấn trước khi đủ cấp, lên cấp xong cần trở lại người giữ cổng để xác nhận. Chỉ đi tiếp khi có quyền qua cổng. Ở sân Guardian, nhấp nền thường để vào thử thách cốt truyện. Khối crying_obsidian dành cho Tháp Vô Tận khi mùa tương ứng đã mở.

[Đối chiếu hành trình](quest-path-paper.json) · [Công cụ kiểm](../../tools/m4/audit_path.py). Bản sau thay đổi lời thoại dùng JAR `5542e9cf03ca08c54f8ac7b0807283ccb757e65e16f9d86bf636a539c4b8c7fd`. Đạt 637/637 tập trung, 1.736/1.736 hồi quy. SQLite thử ngoại tuyến ở tầng 4 xác nhận gặp thợ rèn sau khi đủ cấp 30 vẫn chưa mở tầng 5. Sau khi gặp người giữ cổng, đã mở tầng 5.

Trên Paper, hai hồ sơ tổng hợp gọi dịch vụ nhật ký. Hồ sơ đầu đã hạ Guardian tầng 1. Thợ rèn hướng dẫn gặp Vance, chưa mở tầng 2. Vance cấp 750 vàng, ấn và Solar Heart, mở Sylvaris. Hồ sơ hai nhận 150 vàng bước đầu, có 7/4 và 1/2 nguyên liệu. Hai phiên dừng mã 0. Lỗi in chữ Việt trên console công cụ sau lần tắt đầu được xử lý bằng cách chạy riêng phần restart. Đối chiếu 16 bảng trước và sau restart khớp, không có thêm thưởng. Chưa đo thao tác client hoặc bước qua cổng thực tế trong hai phiên này.

RELEASE HOLD.
