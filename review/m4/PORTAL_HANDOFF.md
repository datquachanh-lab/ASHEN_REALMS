# Cổng Thất Giới · Bảng mốc dành cho người xây map

## Quyền vào cổng JAR 64 và địa hình QA61K

[Dữ liệu](gate-ledger64.json) · [Kiểm tra dịch vụ](../../tools/m5/GateLedgerProbe.java) · [Đối chiếu bản lưu](../../tools/m5/gate_ledger.py)

Trên bản sao tạm của 21 DB hành trình solo và đôi, kiểm 28 trạng thái nhân vật × 8 điểm đến. 133 trường hợp cho phép và 91 trường hợp từ chối khớp số ấn, kể cả khi đã hạ Guardian nhưng chưa nhận ấn. Cả 28 phiên sau khi kết thúc đều không còn quyền dùng phiên cũ vào Dawnwatch. Các số này đo quyết định của dịch vụ, chưa xác minh thao tác chuyển world của Paper.

Đọc bản lưu đã đóng của QA61K. Kiểm tra 16 cổng, 9 điểm đáp, 9 mã world riêng và 75 tọa độ quanh mỗi tâm cổng trong Core. Đường đi xuất phát ở quảng trường (0, 100, 12) hoặc điểm về Nexus (0, 100, 44). Bảng dưới dùng tọa độ khối, dừng tại ô đầu tiên của vùng kích hoạt 3 × 3.

| Điểm đến | Tâm cổng Nexus X/Z | Từ quảng trường | Từ điểm về | Điểm đáp X/Y/Z | Tâm cổng về X/Y/Z | Bước về |
|---|---|---:|---:|---|---|---:|
| Valthera | -36/50 | 72 | 40 | 95/66/175 | 95/66/212 | 36 |
| Sylvaris | -24/50 | 60 | 28 | 0/70/0 | 0/70/84 | 83 |
| Khazrund | -12/50 | 48 | 16 | 0/62/0 | 0/62/84 | 83 |
| Drak’Gor | 0/50 | 37 | 5 | 0/66/0 | 0/66/84 | 83 |
| Noctharis | 12/50 | 48 | 16 | 0/70/0 | 0/70/84 | 83 |
| Draconis | 24/50 | 60 | 28 | 0/80/0 | 0/80/84 | 83 |
| Aetherion | 36/50 | 72 | 40 | 0/108/0 | 0/108/84 | 83 |
| Eternal Nexus | 0/-50 | 64 | 96 | 0/100/0 | 0/100/24 | 23 |

24 tuyến, tổng 1.287 bước lưới, không đi qua cổng khác trước đích. Mỗi đoạn chỉ thay đổi X hoặc Z, giữ Y, kiểm nền và khoảng trống ở chân và đầu. Cho phép một lớp tuyết trên đường đi. Điểm đáp giữ quy tắc chặt hơn của Core. Mảng `turns` trong dữ liệu liệt kê các điểm rẽ X/Z. Chuỗi `destinations` đi từ tầng 1 đến tầng 7 rồi Eternal Nexus, số 1 nghĩa là được phép.

Chạy `python -X utf8 -B tools/m5/gate_ledger.py` ở worktree có các bản lưu đã khóa. Công cụ chỉ đọc địa hình, không sửa chỉ dẫn, không nạp Paper. Giới hạn còn lại gồm va chạm khi lệch tâm khối, thực thể, thay đổi thời tiết, khóa giao tranh và xử lý sự kiện khi bước vào cổng.

[Sơ đồ 16 chiều giữa chín thế giới](../m5/summit05/circuit.html) · [Phạm vi thử trên Summit V5](../m5/summit05/README.md#qua-chín-thế-giới).

## Kiểm tra 126 tuyến về

Lượt ret01 trên townwalk28 dừng tại tuyến 22, cửa bãi 4 Sylvaris. Sai số khoảng cách ngay dưới một khối ở khúc rẽ khiến HuntDirectory bỏ qua cả nhịp sáng. Townwalk29 đánh dấu đích cho đoạn ngắn có độ dài dương. NexusReturnTest giữ ca hồi quy. Kiểm tập trung 162/162, hồi quy 1.951/1.951, không bỏ qua. Đối chiếu 677 tệp src và pom.xml khớp bản đóng gói. SHA-256 JAR `e79f57a5bfdb5d8f809f8928087ec7d6cda810f2193e69df60a38e4aad2d5421`.

Lượt ret02 trên Paper 1.21.4 dùng [probe](../../tools/m5/NexusReturnProbe.java) với vị trí giả lập tại thành, sáu cửa bãi, sáu tâm bãi, bốn điểm chờ mini boss và điểm hẹn Guardian của mỗi tầng. 126/126 tới điểm chờ, 40.219 nhịp, 307.483 lời gọi phát hạt. Không hạt nào đi vào vùng kích hoạt theo X/Z. Log cục bộ tại `.runtime_sandbox/m4_townwalk29/summit-ret02/fit.log`. Paper đã lưu và dừng, JAR và DB sandbox cũ đã phục hồi.

[Lần đọc đầu](../m5/summit05/return-paper.json) nhận diện 121 tuyến. Năm tuyến Draconis đi trên gạch Nether đỏ ở Y=79 với hai ô khí phía trên tại ba điểm bị báo. [Đối chiếu lại](../m5/summit05/return-columns.json) sau khi thêm loại nền này vào [bộ kiểm](../../tools/m5/audit_nexus_return.py) xác nhận 126/126 đường lấy mẫu có lối đi, chênh cao tối đa một khối mỗi bước. Không sửa địa hình. Người chơi mô phỏng đi theo tối đa bốn điểm sáng mỗi nhịp. Chưa đo điều khiển, độ rõ hạt sáng, lệnh hoặc dịch chuyển thực tế bằng client.

## Theo đường sáng về Nexus

Tại Nexus, `/ashen tower` mở bảng tám cổng. Trong bảy tầng, sau khi hoàn thành hướng dẫn và chọn lớp, dùng cùng lệnh ngoài giao tranh để tra cổng về Nexus. Nếu đang trên tuyến được hỗ trợ của bản đồ V4 hoặc Summit V5, đi theo ánh sáng qua thành. Gõ lại để tắt. Điểm chờ nằm trước tâm cổng ba khối về phía bắc. Người chơi tự bước về phía nam lên nền vàng để qua cổng. Tại Eternal Nexus, [đường sáng về Nexus](NEXUS.md#từ-eternal-nexus-về-quảng-trường) dừng ở (0, 100, 21) trước cổng về (0, 100, 24).

Đường sáng thay tuyến săn đang theo khi khởi tạo được. Kiểm tra lại phiên, đời nhân vật, quyền, trạng thái chiến đấu, trang bị, tài nguyên và cổng hoạt động. Không thay đổi quyền đi qua cổng, không dịch chuyển bằng lệnh. Khi đã đủ điều kiện qua tầng, `/ashen quest` nhắc lệnh về Nexus trên bản đồ có đường dẫn.

**Kiểm ngoại tuyến townwalk28.** [Ba ca kiểm mới](../../src/test/java/com/ashenrealms/rpg/gui/NexusReturnTest.java) gồm 49 tuyến mô phỏng từ bảy tâm thành và 42 lối vào bãi. Điểm dừng chỉ dẫn nằm ngoài vùng kích hoạt. [Đối chiếu bản đồ](../../tools/m5/nexus_return.py) đọc trực tiếp bản ZIP Summit V5, xác nhận [73.109 ô đường trong thành](../m5/summit05/nexus-return.json) có nền và khoảng trống, bảy đoạn vào cổng thông thoáng và đủ chín khối vàng mỗi nền. Kiểm tĩnh không bao gồm vật cản do thực thể hoặc thay đổi thế giới sau nạp.

161/161 tập trung (41 XML), 1.950/1.950 hồi quy (272 XML). Chưa xác minh lệnh, hạt sáng và bước qua cổng bằng client hoặc Paper trên phiên bản này.

## Tầng 1 · Hướng dẫn từ Nexus đến Rừng thông

**[Cập nhật M5 trên bản đồ thật](../m5/arrival01/README.md)** · Sân tập nay đáp tại X 98, Z 175. X 95, Z 175 dành cho người đã chọn lớp. Chỉ dẫn dưới đây ghi lại bản thử trước khi tách điểm đáp.

Người chưa chọn lớp có thể dùng `/ashen hunt` hoặc `/ashen quest` để xem bước tiếp theo khi bật tuyến hướng dẫn. Từ sân tập X 95, Z 175, đi tới mốc X 98, Z 175 rồi theo đường ra phía bắc. Gần X 37, Z 21, hướng dẫn chuyển sang tâm bãi X 20, Z −50. Tìm quái thường, tránh tinh anh. Đánh trúng bằng kiếm ô 1 và né bằng F trong cùng một mạng. Sau khi đánh trúng, chỉ dẫn tìm quái dừng lại. Chờ lưu thành công trước khi chọn lớp.

[Kết quả](firstlesson-paper.json) · [Phép đo](probe/FirstlessonProbe.java) · [Đối chiếu](../../tools/m4/audit_firstlesson.py)

JAR `47B08B40DFB8F1F681B21FF9DBBB8F12A53C21CC13A43AF795399F5D0C816ED1`. Offline 241/241 ca tập trung và 1.869/1.869 hồi quy. Hai lượt Paper 1.21.4-232 thoát mã 0. Hồ sơ thử bị chặn chọn lớp và vào thành sớm. Khi kết thúc lượt tập chỉ mới né, lượt mới bắt đầu ở 0/2. Sau khi đủ hai bước, hồ sơ chọn được Vanguard, vào được thành và không được tập lại. Sau restart, cả 16 bảng khớp ngoài thời điểm cập nhật hồ sơ thử. Ba hàng mới so với dữ liệu gốc, không thêm vàng, XP hay ấn.

Phép đo dùng phiên và lượt sống tổng hợp, gọi trực tiếp dịch vụ trên Paper. Chưa kiểm bằng người chơi thật các lệnh, cổng, đòn đánh, né và hồi sinh. Lỗi lấy khóa Yggdrasil trong môi trường offline. Hai tùy chọn hướng dẫn vẫn tắt mặc định.

## Sân tập Tầng 1 · Điểm đáp riêng của người mới

Tại Nexus, người đang học và người đã chọn lớp dùng chung cổng (−36, 100, 50). Khi bật hướng dẫn, đích của người mới là **LODESTONE** ở Valthera, khác với điểm đáp **GOLD_BLOCK** trong Dawnwatch. Giữ hai ô AIR phía trên. Chọn sàn trong biên world, đã có dữ liệu chunk, có lối tới bãi tập và tránh vùng an toàn khi tập đánh. Không dùng hai vị trí đo bên dưới làm tọa độ map chính thức.

Trong bản sao thử, bật `progression.valthera-training` và `progression.nexus-training-gate` cùng cổng Dawnwatch. File `plugins/AshenRPG/combat.yml` dùng khóa `valthera-training-spawn` gồm world `floor_01_valthera`, x và z tại tâm khối (thêm 0,5), y nguyên tại chân. Hai cờ vẫn tắt mặc định. Không đặt hai điểm đáp chồng nhau.

Trước đây `PaperCombat.trainingSpawn` đòi chunk đã nạp ngay sau khi xác minh dữ liệu nhân vật. Nay `PracticePad` ghi nhận UUID thế giới và tọa độ, nạp bất đồng bộ với `generate=false`. `PaperSkills.arriveTraining` kiểm lại phiên, đời, điều kiện hướng dẫn, vị trí gốc khi dùng cổng, cấu hình đích, chunk và khoảng trống. Hai giai đoạn cùng dùng hạn 5 giây của `TrainingGate`. Không cấp thêm thời gian khi SQLite trả lời. Không thay điều kiện hoàn tất bài học.

### Bằng chứng sandbox

JAR SHA-256 `B216963A61EBC7A16E369776264287368EBEA0F28394883860FFAEFA55A966D2` · 224/224 tập trung · 1.867/1.867 hồi quy · 251 XML. [Đối chiếu](../../tools/m4/audit_practiceload.py). Paper 1.21.4 build 232 trên localhost, các mốc thời gian bao gồm xử lý callback và kiểm nền trong phép đo.

| Mẫu | Trước restart | Sau restart |
|---|---:|---:|
| [Có sẵn trong bộ nhớ](practiceload-paper.json) · 45, 66, 52 | 11 ms | 11 ms |
| [Có trên đĩa, chưa nạp](practicecold-paper.json) · 205, 66, 71 | 100 ms | 48 ms |

[Mẫu đã nạp](probe/PracticeloadProbe.java) và [mẫu chưa nạp](probe/PracticecoldProbe.java) dùng yêu cầu tổng hợp, phản hồi chunk thật và đổi nền tạm trên hai bản sao riêng. Mỗi lượt chỉ nhận kết quả nạp một lần. Từ chối nền cỏ, thiếu đích và đầu bị chắn. Chấp nhận đá nam châm khi đủ khoảng trống. Sau shutdown, cỏ và hai ô khí khớp lại, 16 bảng SQLite không đổi. Có lỗi lấy khóa Yggdrasil khi chạy offline. Chưa kiểm người chơi đi qua, xác minh quyền thật lúc dịch chuyển, thực hiện bài học hoặc độ trễ khi đông người. RELEASE HOLD.

Hệ tọa độ X, Y, Z tính tại chân nhân vật. Lối đi dùng nền vàng 3 × 3 tại Y−1. Điểm đáp cần ít nhất một khối vàng ở tâm tại Y−1. Để trống hai khối tại Y và Y+1 bằng AIR, chừa lối đi ra, giữ tâm nằm trong biên world. Không dùng portal Nether. Mỗi thế giới có cổng quay về Nexus riêng. Cả tám đường về cùng đáp tại **world_nexus (0, 100, 44)**.

| World đích | Cổng đi tại world_nexus | Đáp ở thế giới đích | Cổng về tại thế giới đích |
|---|---|---|---|
| floor_01_valthera | −36, 100, 50 | 95, 66, 175 | 95, 66, 212 |
| floor_02_sylvaris | −24, 100, 50 | 0, 70, 0 | 0, 70, 84 |
| floor_03_khaz_drumm | −12, 100, 50 | 0, 62, 0 | 0, 62, 84 |
| floor_04_drakgor | 0, 100, 50 | 0, 66, 0 | 0, 66, 84 |
| floor_05_noctharis | 12, 100, 50 | 0, 70, 0 | 0, 70, 84 |
| floor_06_draconis | 24, 100, 50 | 0, 80, 0 | 0, 80, 84 |
| floor_07_aetherion | 36, 100, 50 | 0, 108, 0 | 0, 108, 84 |
| world_eternal_nexus | 0, 100, −50 | 0, 100, 0 | 0, 100, 24 |

Mốc Valthera theo Waystone của preset V4 hiện tại. Eternal Nexus là khu kết thúc riêng. Tọa độ trên đã đối chiếu với 16 tuyến Core trên Paper. Không dựng hay sửa bản đồ của Đạt.

## Khi cổng từ chối hoặc chờ quá lâu

Người mới bước lên nền vàng ở Nexus (−36, 100, 50) để vào sân tập khi hướng dẫn đang mở. Đã học xong thì chọn lớp bằng `/ashen class`. Nhân vật đã chọn lớp đi cùng cổng tới Dawnwatch. Khi cổng báo còn giao tranh, chờ hết số giây được thông báo nếu không có đòn mới, rồi bước ra và vào lại. Nếu đang đối soát trang bị, thi triển kỹ năng hoặc bị khống chế, chờ trạng thái này kết thúc. Cổng không tự thử lại.

Trước đây, lỗi tạm thời có thể hiển thị lời nhắc chọn lớp ngay cả khi người chơi đã chọn. Hết thời gian chờ có thể không có thông báo. PaperSkills nay phân biệt nguyên nhân tại thời điểm đọc quyền và sau khi tải đích. TrainingGate thu hồi yêu cầu hết hạn 5 giây. Chỉ báo hết hạn cho phiên đang được phép chơi, đúng đời và còn đứng trên nền cổng. Chế độ hướng dẫn cũ không dùng nền cổng có gợi ý lệnh riêng. Không thay đổi điều kiện mở khóa, điểm đáp hoặc công thức giao tranh.

[Bằng chứng](passhint-paper.json) · [Phép thử](probe/PasshintProbe.java) · [Đối chiếu](../../tools/m4/audit_passhint.py)

JAR `A0486DB7091B21FA3267AF0B3248CA888A9E9A140A23CF597C679A078366E505` đạt 199/199 tập trung và 1.857/1.857 hồi quy, 248 XML, không bỏ qua. Paper 1.21.4 build 232 kiểm 16 tuyến × 2 giai đoạn chờ. Trước restart đã đo 100 lần trước hạn rồi thấy thu hồi sau 5,005 giây. Sau restart ghi 101 lần rồi thu hồi sau 5,050 giây. Đã kiểm vào lại cùng thời điểm với vé cũ, từ chối callback muộn và kết thúc vé mới một lần. Hai phiên thoát sạch, 16 bảng SQLite V4 khớp đầu vào, không có đăng nhập. Log giữ lỗi khóa Yggdrasil ngoại tuyến.

Probe gọi trực tiếp expireGate qua bộ lập lịch Paper với Life tổng hợp và Player rỗng. Chưa chứng minh đường gọi tự nhiên từ tick của người chơi, độ trễ truy vấn hoặc tải chunk thật, thông báo client hay dịch chuyển liền mạch. RELEASE HOLD.

## Trạng thái bản sao QA phẳng

**0/16 tuyến đủ cả hai đầu.** Chỉ hai điểm đáp Nexus và Valthera đúng chuẩn. 22 vị trí cần chỉnh, tổng cộng 142 khối nền và 20 khối trống. Cả 20 khối cản nằm ở Khazrund, nơi điểm đáp và lối về nằm trong đất. Riêng lối đi Eternal Nexus chưa thể kết luận vì chunk (−1, −4) và (0, −4) mới ở initialize_light. Không tính chín cột chưa đọc được vào số khối cần sửa. Không áp các số liệu của bản sao QA cho map thật.

[Chi tiết từng khối](transit-sites.json) · [Đo trên Paper](transit-paper.json) · [Đối chiếu tâm cổng](../../tools/m4/transit_sites.py) · [Cách kiểm bản sao map đã dừng](MAP_HANDOFF.md)

## Điều kiện qua cổng

PaperSkills kiểm quyền trước khi yêu cầu chunk sẵn có. Rời vùng cổng bằng di chuyển hoặc dịch chuyển sẽ hủy yêu cầu đang chờ. Nhập lại tạo yêu cầu riêng. Giới hạn năm giây tính chung cả hai bước. Trước khi đi, Core kiểm lại phiên, đời nhân vật, vị trí, trạng thái chiến đấu, cấu hình tuyến, world, chunk và điểm đáp. Lỗi nạp khu vực không còn dùng thông báo thiếu nhiệm vụ.

Bản 7643C955EAADB1A30316CEAE43DB72A69923B004E7590DA88F75725A61F38F32 đạt 473/473 tập trung và 1.800/1.800 hồi quy. Hai phiên Paper 1.21.4 build 232 trên localhost đều thoát mã 0. Probe dùng yêu cầu tổng hợp trong TrainingGate và truy vấn chunk thật không tạo mới. Đã đối chiếu 25 tâm với bản lưu sau restart và kiểm toàn bộ 16 bảng SQLite không đổi. Lỗi Yggdrasil do cô lập mạng. Chưa kiểm người chơi bước qua cổng, điều khiển client hay bản đồ thật. RELEASE HOLD.

## Kiểm độc lập bằng nền tạm

[Bằng chứng](pads-paper.json) · [Phép thử Paper](probe/PadsProbe.java) · [Đối chiếu sau khi dừng](../../tools/m4/audit_pads.py)

Một bản sao phẳng riêng dùng cùng JAR. Paper nạp hoàn chỉnh hai chunk còn thiếu của cổng Eternal Nexus trong bản sao này. Mỗi lượt trước và sau restart kiểm 144 cột tại 16 lối đi và 9 cột điểm đáp. Khi có nền vàng và hai ô trống, cả 16 cặp đều đạt kiểm tra khối. 459 trường hợp sai nền, chắn chân hoặc chắn đầu bị từ chối mỗi lượt. Công cụ lưu và khôi phục 459 khối trong cùng tick, kiểm lại BlockData. Sau khi dừng, 24 vị trí đã biết khớp kết quả đọc đĩa cũ. Vị trí thứ 25 đã đọc được và còn thiếu nền sau khi hoàn nguyên. Không giữ lại cổng xây sẵn.

Mỗi lượt, năm hồ sơ tổng hợp gọi trực tiếp các hàm kiểm quyền vào tầng 2–7 và Eternal Nexus. Hồ sơ đủ bảy ấn được phép cả 7 lần. Bốn hồ sơ còn lại bị chặn cả 28 lần, gồm hồ sơ đã hạ Guardian nhưng chưa nhận ấn đầu. Bản sao đầu vào, sau lần dừng thứ nhất và sau restart khớp đủ 16 bảng SQLite. Hai phiên thoát mã 0. Lỗi lấy khóa Yggdrasil khi offline. Hai nhóm thử quyền và nền chạy riêng, chưa chứng minh luồng PlayerMoveEvent đến dịch chuyển người chơi thật.
