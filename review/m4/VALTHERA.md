# M4 · World 01 · Valthera

## Grip09 và gói quái cùng phiên Paper 1.21.4

[Số liệu và SHA-256](packstack-paper.json) · [Phép đo](probe/PackstackProbe.java) · [Đối chiếu](../../tools/m4/audit_packstack.py)

Kiểm tra hai ZIP đúng phiên bản, gồm cả lớp `bettermodel_modern` của định dạng 46. Grip09 có 6.311 đường dẫn tài nguyên, BetterModel có 6.845. Không có đường dẫn trùng hoặc bộ lọc che gói khác. Cả hai máy chủ HTTP tại 127.0.0.1 trả về đúng từng byte và SHA-1 trong hai phiên Paper, kể cả sau khi khởi động lại. SQLite V4 giữ nguyên nội dung 16 bảng ở cả ba mốc. Hai lượt thoát mã 0. Không truy cập được khóa Yggdrasil trong môi trường chặn DNS ngoài.

Mỗi lượt dùng người chơi giả lập và gọi trực tiếp hai bộ xử lý trên Paper. Với từng gói đã nạp, thử gói còn lại bị từ chối, lỗi tải, URL sai, lỗi nạp hoặc bị gỡ sau khi nạp. Cả 10 tổ hợp giữ trạng thái gói đầu. Trạng thái được xóa khi thoát và không chuyển sang phiên khác cùng UUID. Tổng cộng 82 kiểm tra trạng thái mỗi lượt.

Chưa xác minh luồng mời Grip09 qua đăng nhập thật, thứ tự phản hồi của Minecraft, thao tác từ chối riêng trên giao diện, tải lại atlas hoặc kết quả hiển thị. Cần xem đồng thời HUD, vũ khí, giáp và quái trong client trước khi nghiệm thu hình ảnh. Gói quái vẫn dùng chính sách chung theo từng world.

## Mời nhận gói quái trên localhost · 21/12/2026

[Plugin 0.3](../../tools/m4/visuals/ValtheraVisuals.java) · [Máy chủ gói](../../tools/m4/visuals/TowerPack.java) · [Kiểm tra offline](probe/TowerPackCheck.java) · [Paper](probe/TowerpackProbe.java) · [Kết quả](towerpack-paper.json) · [Đối chiếu](../../tools/m4/audit_towerpack.py)

Mặc định tắt phân phối. Riêng sandbox Paper offline tại 127.0.0.1 có thể thêm `-Dvalthera.pack.local=true` trước `-jar`. Plugin cần 161 model đúng danh mục và đúng build.zip SHA-256 `80e3f8b337088b83ce2f917fc9f5a026016a616394a73bda321df5f3465640de`. Khi thay tài sản phải kiểm lại gói trước khi đổi hash. Giữ Husk nếu bật tính năng nhưng không đủ điều kiện. Không dùng song song với nguồn gửi khác có cùng UUID.

Plugin đọc ZIP ngoài luồng Paper và dùng một bản bất biến cho mọi phiên. HTTP chỉ nghe trên loopback, cổng tự chọn. Chỉ mời người có địa chỉ loopback, qua addResourcePack với UUID riêng `30de609c-35c7-4552-9cba-2869057674e5` và không bắt buộc. Một lần mời mỗi phiên. Chỉ SUCCESSFULLY_LOADED sau lời mời mới cho phép hiện model. Sau từ chối, lỗi hoặc gỡ pack, phản hồi thành công đến muộn không mở lại hiển thị. Muốn thử lại cần kết nối lại. Chính sách dùng chung trong từng tầng của bản 0.2 vẫn áp dụng.

JAR hiển thị `f27ad916d0f88e702679ef931dbdd923cababc94c4bed161bbab80209ec32042`. Hai phiên Paper 1.21.4 build 232 mỗi phiên đọc đúng 6.794.569 byte ZIP qua localhost. Đã đối chiếu CRC, 6.683 phần model, tham chiếu texture và namespace bettermodel. Không có tài nguyên ghi đè namespace Minecraft hoặc UI. Đã thử biến đổi một byte, đường dẫn khác và đóng cổng offline. Không đổi 16 bảng SQLite V4. Lỗi khóa Yggdrasil offline lưu trong JSON.

Player và phản hồi là mô phỏng. Chưa có bằng chứng hộp thoại nhận gói, kết hợp đồng thời với M3, chuyển tầng hay kết quả đồ họa trong Minecraft. Chưa triển khai ra ngoài sandbox. RELEASE HOLD.

## Model và trạng thái nhận pack theo từng thế giới · 21/12/2026

[Plugin 0.2](../../tools/m4/visuals/ValtheraVisuals.java) · [Phép đo](probe/FloorpackProbe.java) · [Đối chiếu](../../tools/m4/audit_floorpack.py) · [Kết quả](floorpack-paper.json)

Chính sách toàn server của bản 0.1 bên dưới chỉ còn giá trị lịch sử. Mỗi thế giới nay tự quyết định có gắn model hay giữ Husk. Chỉ công nhận SUCCESSFULLY_LOADED của đúng phiên và đúng UUID gói. Nếu một người thiếu pack, cùng thế giới vẫn dùng Husk cho tất cả. Cổng liên thế giới và hồi sinh có bước thu hồi hiển thị ở đích cho người chưa xác nhận. Sau khi người đó rời, vòng đồng bộ mỗi 10 tick có thể khôi phục model. Không đổi quái, quyền nhận thưởng hay công thức chiến đấu.

Paper 1.21.4 build 232, BetterModel 2.2.0, ValtheraVisuals 0.2 SHA-256 9c0fe727782519bc7101d83df8b011879481e4d4d5f1d38ec127ea4985287d39. Dùng lại Core F81EF7D15143B57D24F4E23C42AC336196E744B34BF740DD50C38D667B4A88D4. Hai lượt trước và sau restart. Mỗi lượt có bảy Husk thật ở bảy thế giới, mỗi tầng kiểm một trường hợp có phiên mới cùng UUID chưa nhận đúng pack. Tracker tầng đó được đóng, sáu tracker khác giữ nguyên tham chiếu. Gỡ phiên thiếu pack thì tracker được tạo lại. Đã thử thêm nhận đúng gói rồi từ chối. Đối chiếu cả 16 bảng SQLite V4 không đổi.

Trong phép đo, Player là đối tượng mô phỏng, cung cấp trực tiếp danh sách và sự kiện trạng thái cho plugin. Chưa có client, chưa phân phối pack, chưa đo thời điểm người thật vào server, dịch chuyển hay hồi sinh. Không chứng nhận hiển thị riêng cho từng người cùng tầng. Không thay plugin đã triển khai. RELEASE HOLD.

[Cổng tầng 4 và mốc xây Sunfang](DRAKGOR.md)

[Cổng tầng 5–7, kích thước sân boss và điểm tập trung](SUMMIT.md) · Các ghi chú cổng đóng trong báo cáo cũ chỉ mô tả phiên bản tại thời điểm kiểm thử.

## Quy tắc model riêng theo tầng

Mỗi world dùng đúng 12 loài thường, 6 tinh anh, 4 mini boss và 1 Guardian đã đăng ký cho tầng đó. Không lấy model từ tầng khác khi thiếu tệp, sai mã hoặc sai SHA-256. [Kiểm tra 161 bộ](species-audit.json) trên bản sao bảy world xác nhận các tập tọa độ khối khác nhau sau khi bỏ độ dời và các bộ ảnh RGBA khác nhau sau giải mã. Phép so sánh không đánh giá mức độ giống nhau về mỹ thuật.

[Kiểm tra cổng Paper](model-portal-paper.json) · JAR 7693f687d0dbe1ce9be3b70165da5d52734e1d1f1e5192064554bf8063eda32f, 233/233 tập trung, 1.661/1.661 hồi quy. EntityPortalEvent có danh sách listener riêng. Đã chặn cả sự kiện này và EntityTeleportEvent khi đổi world. Moss Crawler và Blossom Mantis đều ở nguyên world sau yêu cầu dịch chuyển thật qua Bukkit. Sự kiện cổng do công cụ thử phát trong Paper bị hủy khi qua tầng, được phép trong cùng world và với Husk Vanilla đối chứng. Chưa thử quái bước vào cổng tự nhiên hoặc hiển thị qua client. Không mở tầng mới bằng phép thử này.

[Cổng tầng 3](KHAZRUND.md) · [Xây map Sylvaris và kết quả 240 nhóm quái](SYLVARIS.md) · [Bản đồ xây dựng](MAP_BUILDER.html)

## Tuyến Nexus – Sylvaris · cập nhật sau kiểm tra bảy world

Trạng thái hiện hành thay cho ghi chú cổng 2 đang quy hoạch bên dưới. Cổng 3 và 4 có kiểm chứng riêng. Cổng 5–7 tiếp tục đóng. Bật riêng progression.nexus-sylvaris-gate trong bản thử đã bật cổng Dawnwatch và Valthera. Tệp mặc định tắt. Cổng đi ở Nexus (−24, 100, 50), điểm đáp Aethelgard (0, 70, 0), lối về (0, 70, 84), điểm đáp Nexus (0, 100, 44). Tọa độ chân, nền ở Y−1. Khối vàng đơn tại điểm đáp, nền vàng 3 × 3 tại cổng. Không dùng cổng Nether. Lối về không kiểm tra lại ấn Sylvaris khi cờ mở cổng 2 đã tắt.

Lối vào cần cùng đời nhân vật, phiên hợp lệ, đã học và chọn lớp, có quyền tầng 1, đủ cấp 8, năm bước nhiệm vụ, chứng nhận hạ Guardian, ấn và quyền tầng 2 được Vance xác nhận. Riêng danh sách [1,2] và ấn không đủ. Không tự dịch chuyển khi nhận ấn. Khi callback về, kiểm tra lại phiên, vị trí trên nền cổng và điểm đáp. Tuyến thử giữ current_floor ở 1, chưa chuyển điều kiện mặc đồ, hồ sơ hoặc hồi sinh sang tầng 2.

[Kết quả](sylvaris-paper.json) · 230 ca tập trung và 1.658 hồi quy. [Fixture](probe/SylvarisFixture.java) dùng tiến độ tổng hợp, có ca cố ý gọi sai generation trong reachKey. [Paper](probe/SylvarisProbe.java) kiểm hai điểm đáp, từ chối thiếu khối vàng và bị chặn, hai lần đọc proof đúng đời sau khi mở lại DB, từ chối sai phiên và sai đời. [Đối chiếu](../../tools/m4/audit_sylvaris.py) giữ nguyên 33 hàng ledger và toàn bộ nội dung SQLite trừ updated_at của người thử. Không có client. Chưa đo PlayerMoveEvent, dịch chuyển người thật, vòng chơi ở Sylvaris hoặc tính tương thích với plugin dịch chuyển khác. RELEASE HOLD.

## Kiểm tra model bảy tầng · Paper 1.21.4, BetterModel 2.2.0

[Bằng chứng từng world, model và UUID](tower-paper.json) · [Mã kiểm tra](probe/TowerProbe.java) · [Kiểm tra pack và log](../../tools/m4/audit_tower.py)

JAR bce1d51ae168042d01fe77502dcff76d7f703c14f1b5a640ddeac2037b55cea9. 228 ca tập trung, 1.656 ca hồi quy, không lỗi hay bỏ qua. Mỗi world dùng một thư mục thử và UUID riêng. Địa hình là bản sao phẳng, không phải map chính thức. Tầng 2–7 nạp lần lượt, không đo tải đồng thời. Mỗi tầng tạo 23 host, kiểm tra tracker rồi thu hồi. Đã từ chối thử Guardian tầng kế tiếp trên cả bảy world, tính cả T1 đưa vào T7. Không giữ tracker sau thu hồi. Đã kiểm SHA-256 của 161 tệp gốc, CRC của pack, 6.683 phần model trong danh sách item và đường dẫn texture tương ứng.

Chưa có client, chưa xác nhận hoạt ảnh và chất lượng hiển thị. Chưa kích hoạt vòng chơi, phần thưởng hoặc cổng tầng 2–7. Số liệu nguồn của những tầng đó dùng để tạo host kiểm thử. Tầng 1 giữ cân bằng Valthera hiện tại. Giữ RELEASE HOLD.

### Khoảng trống ở tâm sân Guardian

| Tầng | Guardian | Mặt sàn dự kiến | Cao trống |
|---|---|---|---|
| 1 | Fallen Guardian | 7 × 7 | 6 |
| 2 | Ancient Forest Warden | 9 × 9 | 9 |
| 3 | Iron Colossus | 9 × 9 | 11 |
| 4 | Primal Behemoth | 23 × 23 | 11 |
| 5 | Veiled Prophet | 15 × 15 | 13 |
| 6 | Crimson Dragon Lord | 55 × 55 | 20 |
| 7 | Celestial Sentinel | 57 × 57 | 26 |

Ước tính từ đường chéo ngang của hộp bao đứng yên, làm tròn lên cạnh lẻ để đặt tâm tại giữa một block. Dự phòng tối thiểu 7 × 7 cho bản vẽ. Tính riêng chiều cao và quỹ đất chạy né. Chưa đo biên độ vung chiêu hoặc bay. Mốc riêng cho 28 mini boss nằm trong [bản đồ](MAP_BUILDER.html).

## Thế giới riêng, cổng và quyền sử dụng model

Mỗi tầng dùng một world độc lập. Nexus là quảng trường trung chuyển. Khi quay lại tầng đã mở, vẫn phải bước vào cổng. Không chồng tầng theo Y hoặc bố trí các tầng cạnh nhau. [Bản đồ](MAP_BUILDER.html) liệt kê tên thư mục M4, đặc điểm từng tầng và 23 model dành riêng cho mỗi tầng. Một số tên thư mục cũ trong PaperCombat chỉ được giữ để tương thích, không dùng làm tên thay thế trong bảng model. Đặc biệt Noctharis ở tầng 5 và Draconis ở tầng 6.

Trong sandbox bật cả progression.valthera-encounters và progression.nexus-dawnwatch-gate, nạp sẵn world_nexus và floor_01_valthera. Mặc định cả hai tùy chọn tắt. Xây cổng T1 tại (−36, 100, 50), cổng về tại (95, 66, 212), nền vàng 3 × 3 ngay dưới chân. Tách điểm đáp ở Nexus (0, 100, 44) và Dawnwatch (95, 66, 175), khối vàng đơn dưới chân, để trống hai ô trên. Không đặt NPC ở lối đi. Khi đổi bản đồ, giữ cổng về cố định và điểm đáp ngoài cổng. Cổng 2–7 mới có quy hoạch. Không đổi tên thư mục save cũ.

Nhân vật hoàn thành hướng dẫn, có lớp và quyền tầng 1 được kiểm tra cache, SQLite, generation và phiên. Đi vào cổng tự yêu cầu dịch chuyển. Lệnh /ashen dawnwatch cũng phải đứng trên nền cổng. Nhân vật đang học dùng cổng T1 đến sân tập riêng khi bật đủ hai cờ đào tạo M3 và có điểm đáp lodestone. Phục hồi sau chết đi theo Sanctuary riêng. Không dùng lệnh dịch chuyển tùy ý giữa các tầng. Chưa nghiệm thu toàn bộ đường đi qua plugin khác.

Tệp config/mob_models.sha256 trong JAR gắn từng ID với tầng và SHA-256 từ 161 blob đã khóa. Atlas kiểm tra toàn bộ danh sách khi nạp. Adapter Valthera kiểm tệp lúc bật, đối chiếu model với loài thực tế và world của host. Tệp sai không được dùng thay thế. Khi không hiển thị được model, host Vanilla vẫn có thể thấy được. Không thay model nóng giữa phiên.

[Biên bản Paper](citygate-paper.json) ghi 226 kiểm thử tập trung và 1.654 hồi quy, không lỗi hoặc bỏ qua. Hai bản sao phẳng dùng hai UUID world và thư mục khác nhau. Khối đặt ở Nexus không đổi tọa độ tương ứng tại Valthera. Đã kiểm tra điểm đáp hai chiều và 23 tracker BetterModel server. Không có người chơi thật. Chưa xác minh đi bộ qua cổng, phân cách tầm nhìn giữa hai client, hiệu ứng hiển thị hoặc tải đồng thời. Sandbox offline không lấy được khóa công khai Yggdrasil, không đánh giá xác thực online. RELEASE HOLD.

## Bàn giao tọa độ để xây song song

Mở [bản đồ thi công](MAP_BUILDER.html) trực tiếp trong trình duyệt. Tầng 1 dùng world `floor_01_valthera`, Bắc là −Z, Đông là +X. Phạm vi thiết kế X và Z từ −1000 đến 999. Bên xây map giữ địa hình, đường đi, cảnh quan và sàn đấu. Core phụ trách kích hoạt quái, nhiệm vụ và hồi sinh. Không cần đặt lồng sinh quái. Y đánh dấu chân, đặt sàn ở Y−1. Điểm hướng dẫn săn đầu tiên X −10, Z 10. Ưu tiên làm đường từ Dawnwatch tới đây.

Giữ sân riêng theo vòng B1–B4 và G. Vành 520–860 chỉ áp dụng cho vùng săn phía bắc theo bố cục mặc định. Các hang không cần nằm trong vành đó. Các vòng tròn ưu tiên hơn khu săn. Giữ trống ít nhất 7 × 7 tại tâm, tránh đặt trần thấp, chướng ngại hoặc nước trên đường lao. Đây là dự phòng xây dựng, cần đo lại độ thoáng từng mô hình trên map thật.

Chọn mốc ở Tầng 1, bấm bản đồ hoặc nhập tọa độ, đặt mốc rồi xuất tệp trước khi đóng trang. Tệp chỉ thay vị trí NPC và sân. Sáu NPC là quỹ đất thiết kế, chỉ NPC nhiệm vụ được tạo bởi ValtheraGivers. Nếu muốn đổi cả khu săn, dùng cú pháp [ví dụ thử](probe/layout-example.yml) cho hunts và first_hunt. Không dùng tọa độ mẫu làm bản thi công. Sáu hình chữ nhật theo thứ tự 1–6, mỗi dòng [X nhỏ, Z nhỏ, X lớn, Z lớn], gồm hai đầu, tối thiểu 96 × 96 và không chồng nhau. Cần khoảng trống cho vành sinh 44 khối bên ngoài các vùng riêng. first_hunt phải ở khu 1. Bản tùy chỉnh thay toàn bộ sáu khu mặc định.

Chỉ cài vào sandbox trước khi khởi động tại `plugins/AshenRPG/valthera-layout.yml` khi bật progression.valthera-encounters. Thiếu tệp dùng mặc định. Không tự sửa thế giới. [Kiểm chứng](layout-paper.json) gồm 216 kiểm thử tập trung, 1.647 hồi quy, Paper localhost trên bản sao phẳng với vị trí người chơi mô phỏng. Sáu khu mới mỗi khu 6 quái thường, điểm cũ 0, bốn mini boss đúng lãnh địa, không lặp trong thời gian chờ. Không dùng mẫu này để kết luận tần suất tinh anh. Chưa kiểm địa hình thật, client hoặc các tầng khác.

[Sổ tay 23 loài](VALTHERA.html) tổng hợp cấp, chỉ số, số đòn dự kiến, tỷ lệ sinh và sản lượng theo mật độ, vùng và chênh lệch cấp. Mở trực tiếp bằng trình duyệt. Tạo lại bằng `python -B tools/m4/bestiary.py`. [Thông số chiến đấu](BEHAVIOUR.md) mô tả 18 loài thường và tinh anh. Bốn mini boss dùng thông số riêng bên dưới. Guardian, XP và vàng đã ghép vào sandbox.

Đạt đã mở M4 sau mốc dừng Grip09. RELEASE HOLD. Đã thử trên Paper localhost, chưa có client. Cấu hình mặc định giữ `progression.valthera-encounters: false`.

## Phương án xây map · Sáu khu săn hỗn hợp mỗi tầng

[Sơ đồ tọa độ](MAP_BUILDER.html) · [Danh sách quái](HUNTING_ATLAS.md). Đang chờ thống nhất bố cục xây dựng. Chưa thay đổi địa hình. Sáu khu mỗi tầng có bốn loài thường và một tinh anh, tỷ lệ tinh anh 2–6%. Mỗi mini boss chỉ sinh tại bãi riêng. Thay thế mô tả sinh ngẫu nhiên mini boss và ba khu ở các mốc lịch sử bên dưới. Rừng thông và Phế tích vịnh chia ở X −100, tương tự Mộ cổ và Bến cảng. Rừng tuyết và Đèo cổ ngữ chia ở X 95.

Mốc offline m4_valthera_mixed đạt 212/212 tập trung và 1.643/1.643 hồi quy. Các tầng 2–7 mới có dữ liệu và kiểm tra quy tắc offline. Các mốc trên sơ đồ là đề xuất theo bản khóa, chưa đo cao độ bản đồ mới.

### Kiểm tra phân bố trên Paper 1.21.4

[Mẫu đầu](mixed-paper.json) · [Mẫu mở rộng](sample-paper.json) · [Kiểm tra sáu khu](probe/MixedProbe.java) · [Lấy mẫu](probe/SampleProbe.java) · [Đối chiếu mẫu đầu](../../tools/m4/audit_mixed.py) · [Đối chiếu 240 nhóm](../../tools/m4/audit_sample.py)

Hai bản sao riêng cùng JAR `9f942a206110905e3305908009b0feadede514d5b48fc615d9771d7c94c75585`. Mẫu đầu gồm 36 quái thường, không có tinh anh, 0 quái ngoài khu. Tại bốn bãi thử, luồng sinh thường không tạo thực thể, luồng hang tạo đủ bốn mini boss đúng loài. Giữ nguyên bốn UUID ở lượt kế tiếp. Không sinh lại trong thời gian chờ sau khi thu hồi.

Mẫu mở rộng tách riêng, cố định 40 nhóm mỗi khu, mỗi nhóm dừng khi đủ sáu con hoặc 60 lượt. Tỷ lệ thực nghiệm tính trên số thực thể sinh thành công.

| Khu | X/Z thử | Thường | Tinh anh | Tỷ lệ đo | Nhóm có cả hai loại |
|---|---|---:|---:|---:|---:|
| Rừng thông | −10/10 | 234 | 6 | 2,50% | 6 |
| Phế tích vịnh | −170/−70 | 235 | 5 | 2,08% | 5 |
| Mộ cổ | −63/175 | 227 | 13 | 5,42% | 12 |
| Bến cảng | −170/150 | 229 | 11 | 4,58% | 10 |
| Rừng tuyết | −130/−430 | 229 | 11 | 4,58% | 10 |
| Đèo cổ ngữ | 210/−445 | 225 | 15 | 6,25% | 14 |

Tổng 1.379 thường, 61 tinh anh, 57/240 nhóm hỗn hợp. Đã thấy đủ sáu loài tinh anh tại đúng khu. Dùng vị trí tổng hợp, tải chunk trong công cụ đo, gọi nhanh hàm sinh với RNG gốc, kiểm tra và thu hồi sau mỗi nhóm. Đây là kiểm tra phân bố, chưa đo nhịp gặp thực tế, tải 100 người, client hoặc địa hình của Đạt. Hai Paper dừng sạch mã 0, mạng thử cô lập báo lỗi lấy khóa Yggdrasil.

Theo [phân phối nhiệm vụ 2](BALANCE.md), ưu tiên chỉ đường từ quảng trường tới Rừng thông và Phế tích vịnh. Ở cùng cấp, trung vị lần lượt 17 và 18 mạng nếu bắt đầu với ví rỗng. Không bắt người mới vượt cao nguyên để làm bước này.

## Ranh Dawnwatch và thu hồi quái · 17/12/2026

[Bằng chứng](presence-paper.json) · [Phép đo](probe/PresenceProbe.java) · [Đối chiếu](../../tools/m4/audit_presence.py)

Đã nối bán kính thành 120 vào Core khi bật Valthera, chặn giao tranh với quái Valthera đến 125 khối. Không áp dụng nhầm cho thành ở thế giới khác. Đếm từ nhịp đầu tiên xác nhận thiếu người đủ điều kiện trong 44 khối, bỏ qua khán giả. Thời gian tính từ lúc rời thực tế có thể dài hơn 0–100 tick do nhịp lấy mẫu.

JAR `8cc9d904d8b0032751c18fb3fac96a6d8e9387f21eff963b4f64960325c875fb`, 210/210 tập trung và 1.641/1.641 hồi quy. Paper thử điểm 120, 120,01, 125, 125,01 bằng đại diện vị trí. Ash Boar thật được đặt trong dải ngắt truy đuổi và tự về cách tâm ban đầu dưới 1,8 khối sau 74 tick. Vắng từ tick 99, còn sống sau 1.799 tick, gỡ cả thực thể và đăng ký chiến đấu tại tick 1.899. Không có client, chưa thử đòn đánh trực tiếp hoặc PvP. Paper dừng mã 0.

## Khu săn chỉ kích hoạt khi có người · 17/12/2026

[Kết quả Paper](zone-paper.json) · [Phép đo](probe/ZoneProbe.java) · [Đối chiếu](../../tools/m4/audit_zones.py) · [Tỷ lệ](BALANCE.md)

Thay quy tắc sinh tự do ngoài hai vùng. Cả người kích hoạt và điểm sinh phải nằm trong cùng khu săn. Vùng an toàn và đấu trường luôn bị loại. Hang cố định và Guardian vẫn xét riêng. Giữ nguyên tỷ lệ theo loài, vật liệu và nguồn thưởng. Phạm vi cao nguyên tạm chọn nửa vành phía bắc tính từ tâm thành.

| Khu | Phạm vi | Quái thường | Số thực thể đo được |
|---|---|---|---:|
| Bờ thông | −240 ≤ X < 40, −180 ≤ Z < 60 | 6 loài cấp 1–3 | 6 |
| Nghĩa địa | −260 ≤ X < 60, 60 ≤ Z < 260 | 6 loài cấp 3–6 | 6 |
| Cao nguyên Bắc | Z < 175, cách (95,175) 520–860 khối | 12 loài cấp 5–8 | 6 |
| Ngoài khu | Điểm đối chứng (350,130) | Không sinh ngẫu nhiên | 0 |

Mỗi 100 tick, lấy tối đa một người đủ điều kiện trong mỗi ô 96 × 96 theo khu, loại tâm cách nhau dưới 36 khối. Thử tối đa tám tọa độ trong chunk đã nạp, chỉ quay tỷ lệ một lần. Dừng sinh khi người chơi rời khu. Quái hiện hữu giữ quy tắc cũ, thu hồi sau 90 giây không người trong 44 khối ở 20 TPS.

Kiểm thử cũ dùng X 44 vượt ranh Bờ thông nên ban đầu thất bại. Nay kiểm hai phía ở cùng khoảng cách 44 và đưa ca giới hạn mật độ vào trong khu. Tập trung 206/206, hồi quy 1.637/1.637. JAR `5a902a563e9bd0d61e0a06a62dd0192b20be51adcb5d3cdc6bc44d507b180502`.

Paper localhost chạy từng khu với 12 tọa độ trùng nhau, tối đa 32 lần gọi trực tiếp hàm sinh mỗi khu. Mỗi lượt tối đa một quái mới, 18 UUID riêng biệt. Không sinh khi thiếu người, chưa đủ điều kiện hoặc ngoài khu. Đã thu hồi thực thể giữa các mẫu. Chưa kiểm client, thời gian thực 90 giây hoặc tải nhiều người. Lỗi lấy khóa Yggdrasil trong mạng cô lập. Server dừng sạch, mã 0.

## Tương tác nhiệm vụ · 17/12/2026

[Đối chiếu](../../tools/m4/audit_talk.py) · [Bằng chứng](talk-paper.json) · [Phép đo](probe/TalkProbe.java)

PaperSkills trước đây nhận nhấp phải trước ValtheraGivers, có thể kích hoạt kỹ năng và hủy đối thoại ở ô 1–7. Nay hai loại sự kiện nhấp phải đều nhường cho đúng NPC đang hoạt động. Giữ chặn giao dịch Vanilla và tôn trọng thao tác đã bị hủy. Bãi cấp 1–3 mang mã EAST nhưng từ quảng trường đi về tây bắc 270 bước đến X −10, Z 10 trên bản lưu đã đo.

JAR `390fea1a89c4af7a18a602493bd2a894c3a77fb9f8a3a3e4a521ad1cc9dda364`, 202/202 tập trung, 1.633/1.633 hồi quy. Trên Paper, 18 sự kiện tổng hợp qua hai listener đã đăng ký, ba NPC thật. Chỉ nhấp tay chính thông thường chưa bị hủy đi tới bước kiểm online, đúng một lần mỗi NPC. Không đọc túi khi thử. Ba NPC hết hiệu lực khi rời vùng. Người chơi đại diện luôn offline, chưa thử client, tiêu hao hoặc trao thưởng thật.

## Bốn hang mini boss · 17/12/2026

[Bằng chứng](lair-paper.json) · [Phép đo](probe/LairProbe.java) · [Đối chiếu](../../tools/m4/audit_lair.py)

Kết quả này cập nhật giới hạn về hang ở mốc địa hình bên dưới. Tỷ lệ 0,5% thuộc luồng sinh ngẫu nhiên. Hang cố định được xét riêng mỗi 5 giây, chung giới hạn 6 quái gần và 120 quái toàn thế giới. Mỗi hang dùng chung khóa với mini boss ngẫu nhiên trong vùng bán kính 50 khối của nó. Không cộng 0,5% vào xác suất kích hoạt hang.

| Loài | Tâm X/Z | Vị trí thực X/Y/Z | HP Core |
|---|---|---|---:|
| Armored Warbear | −280/−320 | −283/72/−320 | 1750 |
| Crimson Executioner | 340/−280 | 338/72/−280 | 1450 |
| Gilded Warhound | −340/260 | −343/70/260 | 1300 |
| Wardstone Colossus | 260/320 | 257/72/320 | 1940 |

Paper dùng tọa độ người quan sát tổng hợp và thực thể thật trên bản sao Dawnwatch. Không sinh khi thiếu người đủ điều kiện hoặc có người quá sát. Khi kích hoạt, cả bốn ID giữ nguyên qua nhịp tiếp theo. Sau khi thu hồi thực thể và restart sạch, bốn khóa vẫn ngăn sinh lại. Mốc 11.999/12.000 tick chỉ kiểm offline. Chưa đo với người chơi thật hoặc chờ hết 10 phút trên Paper. Lệnh lọc log trước restart lỗi thứ tự tham số, đã đối chiếu trực tiếp dấu lưu toàn bộ thế giới và kết thúc sạch trong log.

Tập trung 200/200, hồi quy 1.631/1.631, không bỏ qua. SHA-256 JAR `0afa97211ae37e88976904ce88eab1ec4624893549d4a6be933379cf1aa87886`.

## Dawnwatch · Địa hình thử và đường đi · 17/12/2026

[Sơ đồ từ bản lưu Paper](DAWNWATCH.png) · [Bằng chứng](map-paper.json) · [Đối chiếu](../../tools/m4/audit_map.py) · [Kiểm tra vị trí](probe/MapProbe.java)

![Dawnwatch, đường vào đấu trường và bốn hang](DAWNWATCH.png)

[Bộ dựng](../../tools/m4/stage_dawnwatch.py) lấy năm tệp hình học tại `8e9c0727119b4cce42716903985d58aa2031283b`. Trên nền phẳng Y65, dịch thành gốc (+95,+1,+175) và áp địa danh V2 tại tọa độ đã khóa. Không nạp bản đồ CurseForge. Chỉ lấy lệnh đặt khối, giữ nguyên bản nguồn. Lượt đầu 64 hàm, 4.688 lệnh, 252 chunk. Đường tây bị tường chắn. Lượt hai 70 hàm, 4.770 lệnh, 308 chunk với dốc bắc và đường có đèn. Bản lưu riêng tại `.runtime_sandbox/m4_valthera_map2/play2/server/floor_01_valthera`. Không khởi động lại cùng plugin dựng thử.

[Đọc vùng Anvil](../../tools/m4/survey_routes.py) sau shutdown kiểm đường liên tục, mỗi bước ngang một khối, thay đổi độ cao tối đa một khối, đủ khoảng trống đầu. Từ (95,66,175) tới Aldric 20 bước, Gareth 23 bước, Vance 45 bước. Gareth đứng (114,66,171) cạnh đe. Tuyến 695 bước qua cổng nam đến Z370, rẽ đông tới X480 rồi đi về nam, lên dốc bắc đến (474,74,479). Bốn đường từ chân dốc tới điểm đủ chỗ trong hang dài 27–28 bước. Chưa xác minh toàn bộ tuyến từ thành tới từng hang. Chưa đi thử bằng client.

Core dùng đường chéo đáy mô hình khi xoay, chiều cao tối thiểu bằng thân Husk, kiểm tra mặt nền và khoảng trống trong chunk đã nạp. Guardian cần 5×5×6 khối. Paper xác nhận vị trí ba NPC nhiệm vụ, điểm sinh Guardian và bốn vị trí đủ chỗ tại hang. Mini boss vẫn sinh ngẫu nhiên theo vùng. Chưa xác minh mini boss xuất hiện thực tế ở các hang. Bản đồ minh họa không chứng nhận địa hình của bản nền bên ngoài.

JAR `929605e5360db1d596f848a85e1562132161ce39d5c9303446a47badb85e93d1`. Lượt đầu 195/196 do kiểm thử nhận định sai chiều dài 1,79 khối của Rusted Rat. Sửa kỳ vọng, giữ tính toán. Lượt sau 196/196 tập trung và 1.627/1.627 hồi quy. Hai server thử đã dừng sạch. Lỗi lấy khóa Yggdrasil do cô lập mạng. RELEASE HOLD.

## Scavenger Crow · Iron-Beak Dive · 17/12/2026

[Chuyển động](../../src/main/java/com/ashenrealms/rpg/world/valthera/CrowDive.java) · Lấy đà 6 tick, treo ở 2,2 khối, lao theo cung trong 5 tick, hồi thế 8 tick. Hồi chiêu 120 tick. Sát thương gốc 20,25 kèm chảy máu 2,5 giây. Vệt báo trước hướng bay. Mỗi mục tiêu tối đa một lần tiếp xúc trong lần bay. Né ngang quá 0,7 khối tính từ trục đường bay hoặc đánh ngắt khi lấy đà. Quạ vẫn dùng đường đi mặt đất ngoài chiêu.

JAR `15bd93d04fd832ae42c6b06bb03b15a5aef50da23b036f4d48f4aae56a14bb14`. 194/194 tập trung, 1.625/1.625 hồi quy. [Biên bản](crow-paper.json) · [Đối chiếu nguồn và kết quả](../../tools/m4/audit_crow.py).

[Paper quạ](probe/CrowProbe.java) đạt 7/7 trên nền phẳng. Đường trống đi 5,5 khối và chạm một lần. Tường, trần, hụt nền và biên vùng chặn ngay từ đầu. Giảm HP thân thử lúc đang treo khiến quạ đáp tại chỗ. Thêm tường giữa đường dừng ở 1,1 khối. Cả bảy thân đều có trọng lực sau thử. [Guardian](probe/SolarProbe.java) đạt lại 7/7 sau khi dùng chung kiểm tra đường bay. Mục tiêu là điểm đo cố định. Chưa kiểm sát thương lên người chơi, hiệu ứng, hoạt ảnh hay địa hình thật. Chưa mở client. RELEASE HOLD.

## Vance · Mở khóa Sylvaris · 17/12/2026

Gặp Vance tại 95, 66, 220 sau khi hạ Guardian. Bước 5 lưu Ấn Valthera và Solar Heart, cấp 750 vàng và ghi ấn vào `player_floors.obtained_seals`. Nếu đã cấp 8, mở tầng 2 ngay trong giao dịch đó. Nếu còn thiếu cấp, quay lại Vance khi đủ điều kiện. Không dịch chuyển tự động. Tầng đích chưa có bản đồ chơi được trong phép thử.

[Nhật ký](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraJournal.java) kiểm tra cả năm bước, biên nhận hạ Guardian, hai chứng nhận, UUID và đời nhân vật. [Quyền mở tầng](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraPassage.java) giữ các mục cũ hợp lệ trong SQLite V4. Cờ mở tầng riêng lẻ không cấp quyền đi. Dữ liệu ấn sai kiểu, lặp hoặc lỗi JSON khiến giao dịch hoàn tác.

JAR `9778e8cfb83a694719f0805fbecec4f6736a961aa3761551e1689335a4e8f0dc` · 191/191 tập trung, 1.622/1.622 hồi quy. [Bằng chứng](gate-paper.json) · [Đối chiếu sau shutdown](../../tools/m4/audit_gate.py).

- [Lượt 1](probe/PassageProbe.java) dừng tại nâng cấp với REJECTED_VALIDATION. Công cụ gọi từ luồng nền và không có người thật đeo giáp. PaperWeapons.begin yêu cầu luồng chính và quyền giữ vật phẩm. Giữ nguyên kiểm tra này. Chưa xác minh rèn từ client.
- [Lượt 2](probe/GateProbe.java) dùng [bản sao fixture offline đến bước 4](probe/GateFixture.java) với dữ liệu rèn tổng hợp. Trên Paper gọi dịch vụ bằng kết quả hạ quái tổng hợp. Cấp 5 lúc đầu, nhận thưởng ở cấp 6, chưa mở tầng. Sau 13 lượt tính cả Guardian đạt cấp 8. Hai yêu cầu tại Vance, nạp lại hồ sơ và dừng sạch. Vàng từ 1.926 lên 5.024, gồm 2.348 vàng săn và một thưởng 750. Tầng hiện tại vẫn là 1, danh sách mở là [1,2]. Giữ nguyên 30 biên nhận đầu vào, item và hồ sơ đối chứng. Sandbox không kết nối Yggdrasil.
- Chưa kiểm client, nhấp NPC, chiến đấu và dịch chuyển thực tế. Các ghi chú chưa mở tầng 2 bên dưới thuộc mốc cũ. RELEASE HOLD.

## Thưởng săn quái · 17/12/2026

| Nhóm | Số loài | HP | ATK | XP cùng cấp | Vàng | Xác suất đá T1 |
|---|---:|---:|---:|---:|---:|---:|
| Thường | 12 | 100–185 | 11–17 | 25 | 10–15 | 3–7% |
| Tinh anh | 6 | 290–490 | 15–25 | 80 | 29–45 | 20–30% |
| Mini boss | 4 | 1.300–1.940 | 25–37 | 350 | 115–180 | 100% |
| Guardian solo | 1 | 5.320 | 41 | 1.375 | 432–675 | 100% |

Từ cấp 1 lên 8 cần 7.838 XP theo XpProgression. Nếu chỉ hạ quái thường ngang cấp, cần 314 con và kỳ vọng 3.925 vàng. Nếu hạ 250 con thường và 20 tinh anh ngang cấp thì được 7.850 XP và kỳ vọng 3.865 vàng. Cả hai ví dụ bỏ qua nhiệm vụ và phạt chết. Chưa có số phút thực chiến. Mốc 100% đá chỉ đúng khi hệ số bằng 1 hoặc cao hơn.

Quyết định cân bằng thử của M4 dùng cùng hệ số chênh lệch cấp cho XP, vàng và tỷ lệ nguyên liệu. Người chơi cao hơn 1–5 cấp nhận ×0,7, cao hơn 6–10 nhận ×0,25, cao hơn nữa nhận ×0,05. Quái cao hơn 5–10 cấp cho ×1,1. Các trường hợp khác ×1. Làm tròn XP và vàng sau nhân, giới hạn XP theo cấp 50. Lính do boss gọi không cấp thưởng.

[ValtheraLoot](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraLoot.java) ghi chung XP, vàng, nguyên liệu và tiến độ vào giao dịch theo đời nhân vật. Giữ khóa biên nhận V1. Biên nhận cũ thiếu XP và vàng được giữ nguyên, không cấp bù. CharacterManager chỉ cập nhật bộ nhớ sau commit và tính lại chỉ số nếu lên cấp.

JAR `cb32bf4a571c66911fe3e884c51db86c101a70fa6f00895f3dffdd934ea9ffbb` · 188/188 tập trung, 1.619/1.619 hồi quy. [Đo trên Paper](probe/GainProbe.java) bằng 23 hồ sơ tổng hợp cấp 1 với mức cấp tối đa của mỗi loài. 46 yêu cầu, 23 biên nhận, đúng từng chủ và đời. So sánh cache với hồ sơ sau thoát và [đối chiếu bản lưu](../../tools/m4/audit_gain.py) sau khi dừng sạch. [Bằng chứng](gain-paper.json). Không có người đăng nhập, chưa kiểm hạ quái bằng client hay tốc độ kiếm vàng thực tế. Lỗi khóa Yggdrasil do cô lập mạng.

## Guardian · Phá ấn và cú nhảy Eclipse · 17/12/2026

Mốc này thay giới hạn về phá ấn và nhịp bổ ở bản trước. Giữ Shift trong lõi xanh ngọc bán kính 0,85 khối đủ 10 tick liền trước hạn. Ra khỏi lõi, ngắt giữ hoặc đổi đời thì đếm lại. Đồng đội không cộng dồn tiến độ. Có thể né khỏi bán kính nổ 2,5 khối. Eclipse nhảy theo cung trong 6 tick. Nhịp cuối chỉ mở vùng đánh bán kính 2,25 khối khi xác minh điểm đáp.

JAR `59dc36f86275bd819dccff4f87c602fd354eb42a3ac5384144a04c1384555708` · 185/185 tập trung, 1.616/1.616 hồi quy. [Bằng chứng](solar-paper.json) · [Đo Paper](probe/SolarProbe.java) · [Trình kiểm](../../tools/m4/audit_solar.py).

Paper 1.21.4 đạt 7/7 đường thử vật lý bằng Husk. Đường trống đi 6,5 khối, đỉnh cao thêm 1,25 khối, đáp tại Y=74. Tường, trần thấp, hụt sàn và vượt biên đều chặn từ đầu. Ngắt giữa đường hoặc thêm tường sau khi bật nhảy đều dừng ở 2,167 khối và không xác nhận đánh trúng. Lỗi lấy khóa Yggdrasil do sandbox offline. Chưa đo HP người chơi, thao tác Shift và hình ảnh trên client.

## Fallen Guardian · Trận đấu sandbox · 17/12/2026

Mốc hiện hành thay trạng thái chưa nối trận ở các mục trước. [Đấu trường](../../src/main/java/com/ashenrealms/rpg/listeners/GuardianArena.java) và [AI](../../src/main/java/com/ashenrealms/rpg/listeners/GuardianFight.java) chỉ bật cùng cờ giao tranh. Cần class, chìa khóa và phiên hợp lệ. Trong bán kính 10 khối quanh (480, 74, 480), chọn ô trống 8 hoặc 9, giữ Shift và nhấp phải lên mặt trên của nền. Nhóm tạm 1–5 người, thời gian ghi danh 200 tick, kiểm tra lại trước khi sinh boss. Không đặt khối, không ép tải chunk và không dùng vật phẩm thật làm khóa. Kết thúc khi không còn ai đúng phiên ở trong sân. Lính triệu hồi không tính vào thưởng săn quái.

[Ba pha](../../src/main/java/com/ashenrealms/rpg/world/valthera/FallenGuardian.java) · Khiên giảm 60% đòn trực diện, hai đòn thường liên tiếp của cùng người kích hoạt phản đòn. 65% HP mở thức tỉnh và ấn sàn, nhóm từ 3 triệu hồi hai dân binh. Dưới 30% bỏ khiên, giảm 20% hồi chiêu. Vỡ 420 Poise mở 2 giây nhận 150% sát thương và xóa tầng Solar Charge. Mỗi tầng tăng 10% sát thương Judgment, tối đa ba. Thông số triển khai thử gồm tăng 25% sát thương khi cuồng nộ sau 9.600 tick, ấn thường gây 1× ATK, chảy máu và bỏng 8% mỗi nửa giây trong 3 giây hoặc 12% trong 5 giây nếu nặng. Chiêu nhiều nhịp chia đều tổng hệ số. Có né ấn, chưa có thao tác phá ấn riêng. Nhịp cuối Eclipse hiện dùng vùng bổ, chưa có chuyển động nhảy vật lý.

[Bằng chứng](guardian-paper.json) · [Trình kiểm](../../tools/m4/audit_guardian.py) · JAR `b9f8bee141079b76ec0a8a8ec3e1bce382cf671b641f5dc442a26df6e52dfbdd`. 505 đầu vào, 183 XML. 180/180 tập trung, 1.611/1.611 hồi quy. Lượt đầu bài kiểm yêu cầu đánh lại ở tick 39 dù Solaris hết hồi thế ở 42 và kiểm sai lúc Judgment hồi tại 358. Đã sửa mốc kiểm thử, giữ log. [Sổ tay](VALTHERA.html) qua 6.300 tổ hợp.

[Paper](probe/GuardianProbe.java) dùng nền tổng hợp và 5 Husk, truyền trực tiếp năm mức HP, gọi Core để đo 100 sát thương gốc thành 40 trước khiên, 100 phía sau và 150 khi vỡ Poise. Đối chiếu hiển thị trên thân 1.024 HP. Hai lính được tạo và dọn, 8/8 tín hiệu hoạt ảnh BetterModel nhận trong cùng lượt đo. Paper thoát 0, lưu lỗi khóa Yggdrasil do chế độ offline. Không có client. Không suy ra cả trận đã chạy. Còn thiếu kiểm chứng đăng ký, di chuyển, camera, đòn thật, tương tác ngoài nhóm, nhận thưởng và quay lại Vance trên bản đồ thật. Chưa mở tầng 2. RELEASE HOLD.

## Điều kiện vào trận và chứng nhận Guardian · 17/12/2026

[GuardianTrial](../../src/main/java/com/ashenrealms/rpg/world/valthera/GuardianTrial.java) · [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/database/ValtheraJournalTest.java) · [Bằng chứng offline](guardian-trial-offline.json). 172/172 tập trung trên bản tiếp theo, gồm bảy ca nhật ký. Chưa đóng gói hay xác minh phần bổ sung này trong Paper. Kết quả hồi quy 1.600 ở mốc trước chỉ thuộc JAR Dawnwatch.

Nhóm 1–5 người cùng thế giới trong bán kính 45 khối quanh (480,480). Toàn bộ phải có quyền bước 4. Khóa theo đời, chưa tiêu hao khi vào trận. Đối chiếu lại danh sách, UUID, phiên, lượt sống, đời nhân vật và cấp trước khi gắn UUID thực thể. HP/ATK lần lượt 5.320/41, 8.778/47,15, 12.236/53,30, 15.694/59,45, 19.152/65,60. Từ 3 người bật cờ gọi lính và mở rộng vùng đánh.

Thử nghiệm offline dùng kết quả hạ boss tổng hợp. Sai trận hoặc người hạ đổi phiên thì đóng lần thử, không phát quyền nhận thưởng. Chọn chính sách tạm chỉ người còn hiện diện đúng phiên khi hạ boss mới có phần. Mỗi người có giao dịch riêng cho vật liệu và bằng chứng chiến thắng, không bảo đảm nguyên tử cả nhóm. Nhóm 5 còn 4 người cho đúng 4 mã giao dịch. Khi gặp Vance, bước cuối cấp 750 vàng, ấn và Solar Heart dưới dạng chứng nhận. Điều kiện tầng 2 cần đủ cấp 8 và cả hai chứng nhận. Không đổi tầng tự động. Còn thiếu nối thao tác vào trận, AI Guardian, xác nhận danh sách hiện diện trên Paper, giao diện và bản đồ thật.

## Dawnwatch · Tiến độ nhận chìa khóa · 17/12/2026

[Nhật ký](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraJournal.java) dùng biên nhận SQLite V4 theo UUID và đời nhân vật. Lưu tối đa 8 lần hạ ở đồng cỏ, 2 tinh anh và 1 mini boss tại đúng bước, cùng giao dịch nguyên liệu. Mỗi mục tham chiếu lần hạ đã chốt. Không nhập hồi tố lượt hạ. Mốc T2 chấp nhận trang bị còn thuộc đời này có bằng chứng chế tạo và nâng T1 lên T2 thành công trước đó. Không dùng bằng chứng nhiệm vụ để cấp lại hoặc kích hoạt trang bị.

| Bước | Gặp | Điều kiện | Thưởng |
|---|---|---|---|
| 1 | Aldric | Có tộc và quyền vào Valthera | 150 vàng |
| 2 | Aldric | 8 quái hợp lệ, có 4 mảnh sắt và 2 lõi đá | 300 vàng và 2 đá T1 |
| 3 | Gareth | Có biên nhận đạt T2 | 300 vàng và 2 đá T1 |
| 4 | Vance | 2 tinh anh chỉ định và 1 mini boss | 450 vàng và quyền thử thách |

Mỗi lần tương tác nhận tối đa một bước. Nguyên liệu thu thập được đối chiếu số dư, không trừ. Thưởng bước 1 độc lập với quà huấn luyện. Chìa khóa là bằng chứng bước 4, không tạo stack. Đây là các lựa chọn triển khai cần kiểm cân bằng. Tại mốc này bước 5, mở cổng và trận Guardian vẫn khóa. Không cấp thưởng cho một biên nhận hạ Guardian riêng lẻ.

[Đối chiếu](journal-paper.json) · [Trình kiểm](../../tools/m4/audit_journal.py) · JAR `2099234c77603cdd81917ff6d4cdf2f5a75793f8efad1b63ab3eba747e3a5955`. 169/169 tập trung, 1.600/1.600 hồi quy. Lượt đầu fixture CRAFT_T1 gọi thẳng markDelivered bị từ chối đúng quy tắc. Sửa fixture dùng đặt chỗ và xác nhận giao, giữ kiểm tra từ chối đường tắt. SQLite tổng hợp kiểm trùng, sai đời, khởi động lại, lỗi tràn ví và nâng cấp bằng TierUpgradeEngine. [Paper](probe/JournalProbe.java) dùng điểm quan sát cố định, ba NPC thật trên nền thử, không tạo NPC giữa không trung, tránh đe, không sinh trùng, dọn sạch khi hết điểm quan sát. Không có client, chưa kiểm chuột phải, nhận thưởng trực tiếp hoặc địa hình bản đồ phát hành. Paper thoát 0, lỗi lấy khóa Yggdrasil do chế độ offline được lưu trong log.

## Gilded Warhound · 17/12/2026

Hiện hành khi bật giao tranh trong sandbox, 12 thường, 6 tinh anh và 4 mini boss có thể được chọn. Khi chưa có quái gần, điểm sinh hợp lệ và vùng đủ 600 giây hồi, cơ hội mỗi lượt là 95,5% thường, 4% tinh anh, 0,5% mini boss chia đều bốn loài (0,125% mỗi loài). Khi có từ 0 đến 6 quái, nhân lần lượt với 100%, 90%, 80%, 60%, 40%, 20%, 0%. Trong lúc chờ hồi, lượt chọn mini boss bị bỏ qua. Các mốc ít hơn bốn mini boss bên dưới là lịch sử.

Warhound cấp 8, HP 1.300, ATK 31, DEF 8, RES 12, Poise 190, đi/chạy 0,26/0,43. Dùng Poise và tốc độ từ hồ sơ hành vi thay cho hai giá trị nháp 205 và 0,37. Ngang cấp, mỗi lần hạ hợp lệ cho 10–15 mảnh sắt, 5–8 lõi đá, 3–5 đá T1. Cao hơn 11 cấp trở lên, mỗi lượt độc lập còn 5%, xác suất trắng cả ba bằng 0,95³. Sổ tay đã kiểm 6.300 tổ hợp, có kỳ vọng trên 100 lượt hạ và tỷ lệ trắng.

[Cơ chế](../../src/main/java/com/ashenrealms/rpg/world/valthera/Warhound.java) · dấu con mồi 6 giây gắn với phiên và đời nhân vật, tăng tốc lướt 15%. Thanh tẩy đúng chảy máu đang hoạt động hoặc né cú vồ bằng khung miễn sát thương khiến Alpha mất dấu, ngừng tấn công và DEF về 0 trong 1,2 giây. Hết chảy máu tự nhiên không mở cửa sổ phản công. Tiếng hú có thể bị ngắt, nếu thành công tăng tốc và ATK 25% trong 7 giây. Lướt vòng chọn Ranger, Arcanist và Warden, tối đa 5,5 khối, nối cú vồ có báo đòn riêng. Thông số thử do nhóm phát triển chọn cho chảy máu là 12% ATK mỗi 0,5 giây trong 5 giây khi cắn, 8% trong 3 giây khi quét đuôi. Cùng nguồn làm mới hiệu ứng. Chưa chốt cân bằng qua chơi thực.

[Bằng chứng](warhound-paper.json) · [Kiểm chứng](../../tools/m4/audit_warhound.py) · JAR `f249f1212698eef3079ee9e8af2357fdacae4b427fab47574bf39da0ff0412b8`. 497 đầu vào, 181 XML, 165/165 tập trung và 1.596/1.596 hồi quy, không bỏ qua. [Đo Paper](probe/WarhoundProbe.java) dùng Husk thực và điểm tiếp xúc cố định. Vồ 7,5 khối trong 6 tick, khi tăng tốc 15% còn 5 tick. Gặp tường dừng ở 3,75 khối. Lướt vòng lệch ngang 1,316 khối và kết thúc sau điểm ngắm 1,25 khối. Lướt đuôi ngang 4 khối. Mỗi đường ghi một tiếp xúc mẫu duy nhất. Paper thoát mã 0, lỗi lấy khóa Yggdrasil trong môi trường offline được giữ trong log. Không đăng nhập client. Chưa xác minh chọn mục tiêu giữa nhiều người, né và thanh tẩy trực tiếp, địa hình dốc, hoạt ảnh trên client hoặc tải thực.

## Wardstone Colossus · 17/12/2026

[Đối chiếu](colossus-paper.json) · JAR `4299bdc0d14d5a0f37dfd7980383efcd1749dd8a727b8364c8bb78b02fd7b6ef`. Đạt 157/157 tập trung và 1.588/1.588 hồi quy. [Kiểm chứng](../../tools/m4/audit_colossus.py) gồm đầu vào, lớp đã đóng gói và log. Lượt tập trung đầu có hai lỗi trong bài kiểm mới, kỳ vọng sai loại ngoại lệ khi gắn trùng và so nhầm đòn chính với đòn phụ của Vanguard. Giữ log tại `.runtime_sandbox/m4_valthera_colossus/focused.log`. Lượt sau dùng hai mục tiêu chính ở hai trận độc lập và đối chiếu đúng IllegalStateException.

Khi bật giao tranh, ba mini boss đã tham gia chọn sinh. Tỷ lệ mỗi loài 0,125%, cộng 0,375% khi mật độ bằng 0 và đủ hồi vùng. Thay thế số loài đang mở ở các mục cũ. [Sổ tay](VALTHERA.html) đã kiểm lại 6.300 tổ hợp. Cột số đòn của Colossus tính khi lõi đóng và chưa có khiên.

[Cơ chế](../../src/main/java/com/ashenrealms/rpg/world/valthera/Colossus.java) · 1.940 HP, 260 Poise, ATK 25, DEF 15, RES 13, đi/chạy 0,16/0,25. Đòn quét 180°, chấn động hai vành 3,5 và 7 khối cách nhau 4 tick, trong choáng 1 giây. Khe nứt 8,5 × 2,5 khối gây bỏng 4 giây và mở lõi 44 tick. Ở 50% HP trở xuống, boss có một lần rung chuông khi chọn đòn trong tầm 6 khối. Tích lũy lượng Poise thực trừ trong 19 tick, kể cả khống chế chuyển thành hao Poise. Đủ 120 ngắt chuông. Nếu chưa đủ, khiên 12% HP tồn tại tối đa 200 tick kể cả khi mất mục tiêu. Đây là bộ đếm riêng với trạng thái khựng do cạn Poise.

Quy ước thử nghiệm gồm phát hiện 18, truy đuổi 40, bỏng 8% ATK phép mỗi 0,5 giây, mỗi vành gây đủ hệ số 2,35 nếu trúng tại nhịp đó. Đòn cận chiến hoặc đạn có tia chạm trực diện vùng ngực từ 48% tới 80% chiều cao thân Husk mới hưởng hệ số lõi. Khi trúng lõi, nhân 1,75 thay cho giảm vật lý 15%, nhân đôi Poise và khựng 1,5 giây nếu phá được Poise. Đòn diện rộng và sát thương định kỳ không hưởng thưởng. [Kiểm kỹ năng](../../src/test/java/com/ashenrealms/rpg/skills/ValtheraColossusTest.java) và [kiểm tia](../../src/test/java/com/ashenrealms/rpg/listeners/ValtheraCoreRayTest.java).

[Paper](probe/ColossusProbe.java) · 4 Husk × 219 tick trên thế giới phẳng, Normal, localhost, không người chơi. Công cụ đặt HP cho ba thân thử, gọi chọn đòn và cấp đầu vào sát thương qua MobCombatSink, chủ động mở lõi con thứ tư tại tick 12. Agent chạy đồng hồ và phép đo dùng hộp va chạm, góc thân thật với tia thử. Không có đòn từ người chơi.

| Đầu vào | Kết quả |
|---|---|
| 119,99 Poise | Khiên 232,8 ở tick 19, còn 147,8 sau 100 sát thương VL, hết tại tick 219 |
| 120 Poise hoặc 80 + 40 chuyển đổi | Không phát khiên, cả hai phát tín hiệu khựng |
| Tia trước / sau | Nhận trước, loại sau. 100 VL và 10 Poise thành 175 / 20 ở tick 55, về 85 / 10 ở tick 56 |

BetterModel nhận ba tín hiệu chuông, một khe nứt, hai khựng. Paper thoát mã 0. Chưa xác minh tầm ngắm theo model hiển thị, chiến đấu trên client, sinh ngẫu nhiên thực tế hoặc thưởng cho người chơi.

## Crimson Executioner · 17/12/2026

[Bằng chứng](executioner-paper.json) · JAR `f00267b05e377e59cd3b5f92a7697033eb55c8b2af777d36656ab40efa01eec0` · 148/148 tập trung, 1.579/1.579 hồi quy. [Kiểm nguồn, JAR và log](../../tools/m4/audit_executioner.py). Hai lần chuẩn bị trước đó thiếu tham số Poise trong fixture, sau đó kiểm nhầm Stagger thành Stun. Giữ log trong `.runtime_sandbox/m4_valthera_executioner{,2}/focused.log`. Bản 3 kiểm riêng thời hạn khựng và loại khống chế. Thay thế các số loài đang mở ở các mục cũ. Khi bật giao tranh, cả gấu và Varek có tỷ lệ riêng 0,125% trên lượt hợp lệ lúc mật độ 0 và vùng đã hồi. Tổng mini boss đang mở là 0,25%. [Sổ tay](VALTHERA.html) đã kiểm lại 6.300 tổ hợp.

[Cơ chế](../../src/main/java/com/ashenrealms/rpg/world/valthera/Executioner.java) · 1.450 HP, ATK 37, DEF 10, RES 10, 220 Poise, đi/chạy 0,21/0,34. Mỗi đòn trực tiếp trừ HP cộng một dấu, tối đa 3, làm mới 8 giây, tách theo UUID boss và sinh mệnh người chơi. Guillotine chỉ tăng 35% nếu đã đủ 3 dấu từ trước. Cảnh báo khi vừa đủ 3 dấu. Nhát bổ dài 5, rộng 2 khối và không lao. Tempest chia ba nhịp. Hook khựng 0,5 giây ở nhịp đầu, nhịp sau chém chảy máu. [Bảy ca offline](../../src/test/java/com/ashenrealms/rpg/skills/ValtheraExecutionerTest.java) kiểm cả né, đỡ, thanh tẩy, hết hạn và tách dấu.

Tại 55% HP trở xuống, lần chọn chiêu phù hợp đầu tiên trong 7 khối gọi cờ một lần. Vùng cố định tăng 20% ATK và tốc đánh trong 240 tick. Ngắt hô lệnh bằng khống chế cứng vẫn chuyển thành hao Poise theo luật boss. Rời vùng hoặc ngắt hô lệnh khiến boss ngừng tấn công 24 tick. Giả định thử nghiệm gồm bán kính phát hiện 18, truy đuổi 40, chiều cao vùng ±2,5, giảm tốc 15% trong 2 giây ở nhịp dựng cờ, chia đều sát thương đa nhịp, cho phép thanh tẩy dấu, không tiêu dấu khi bổ. Tốc đánh rút ngắn các giai đoạn của đòn bắt đầu trong vùng, làm tròn lên theo tick và giữ nguyên hồi chiêu.

[Đo Paper](probe/ExecutionerProbe.java) · Thế giới phẳng Normal, localhost, không client. Ba Husk thật, đặt HP thân 562/1.024 sau khi kiểm không kích hoạt ở đầy máu. Công cụ gọi trực tiếp chọn chiêu và dựng cờ theo đồng hồ chiêu, dùng dịch chuyển để đo biên. Agent xử lý ngắt và hết hạn. Kiểm 747 trạng thái qua 249 tick mỗi con.

| Ca | Quan sát |
|---|---|
| Ngắt ở tick 8 | Poise 220 → 210, không có cờ, cửa phản công kết thúc tick 32 |
| Rời vùng | Còn hiệu lực tại 7 khối, mất tại 7,5 khối ở tick 31, quay lại không nhận lại, hết khựng tick 55 |
| Để hết hạn | Hiệu lực từ tick 9 đến hết 248, tắt ở 249, không phát sinh khựng |

BetterModel nhận 3 tín hiệu dựng cờ và 2 tín hiệu khựng. Paper thoát mã 0. Chưa kiểm trận người chơi thật, xử lý dấu trên client, chọn mục tiêu tự nhiên, sinh tự nhiên hoặc phát thưởng boss.

## Armored Warbear · 17/12/2026

[Bằng chứng](warbear-paper.json) · JAR `633a255b2baf19a73538ad8a46a348d6cd5b9c357849f36c1ff248e198adf96b` · 141/141 tập trung, 1.572/1.572 hồi quy. [Đối chiếu](../../tools/m4/audit_warbear.py) cả nguồn, lớp trong JAR và số liệu Paper. Thay thế tình trạng chưa mở mini boss bên dưới cho riêng Armored Warbear. Ba loài còn lại tiếp tục bỏ lượt. Chỉ sinh khi bật giao tranh Valthera, 0,125% mỗi lượt hợp lệ ở mật độ 0. Hồi vùng 600 giây theo tick sau khi tạo thành công, riêng Đông, Tây và phần còn lại. Mốc này nằm trong bộ nhớ phiên Paper. Chưa kiểm sinh tự nhiên hoặc thưởng trong trận thật.

Gấu có 1.750 HP, 250 Poise, ATK 27, DEF 15, RES 9, đi 0,20 và chạy 0,35. Tầm phát hiện 18, giới hạn truy đuổi 40 khối và đòn cơ bản là lựa chọn thử nghiệm. [Bộ chiêu](../../src/main/java/com/ashenrealms/rpg/world/valthera/Warbear.java) làm tròn lên từng giai đoạn theo tick. Đập đất giảm 20% DEF trong 5 giây, húc hất tung và choáng 0,8 giây, gầm đẩy lùi và tăng 20% DEF trong 6 giây. Chỉ giữ mức cao hơn khi trùng hiệu ứng cờ phòng ngự. Húc đụng khối đặc hoặc bị đỡ bằng parry khi đang lao làm vỡ tối đa một lớp mỗi lần. Choáng 1,65 giây và nhân sát thương nhận 1,5 sau giảm giáp. Hết ba lớp mất giảm 25% vật lý, chạy nhanh hơn 15%, sát thương chí mạng nhận nhân 1,25. [Năm ca offline](../../src/test/java/com/ashenrealms/rpg/skills/ValtheraWarbearTest.java) kiểm thời hạn, Counter, né, sinh và vòng đời giáp.

[Ba làn Paper](probe/WarbearProbe.java) gọi trực tiếp giai đoạn lao trên ba Husk, không có người chơi. Hai làn đầu qua ValtheraAgent, làn biên dùng ValtheraRush với điều kiện vị trí thử. Cùng phép đo 100 sát thương vật lý đầu vào MobCombatSink, chưa tính giảm trừ DEF ở bước trước đó.

| Làn | Quãng đường | Lớp còn | Choáng | HP bị trừ |
|---|---:|---:|---|---:|
| Trống | 9,5 | 3 | Không | 75 |
| Tường đá | 4,20 | 2 | Có | 112,5 |
| Biên cấm | 3,5625 | 3 | Không | 75 |

BetterModel nhận 3 tín hiệu húc và 1 tín hiệu vỡ giáp. Paper thoát mã 0. Chưa xác minh hình ảnh client, Counter trên người chơi thật, mặt nghiêng hay vật cản không kín. Sổ tay đã kiểm 6.300 tổ hợp vùng, mật độ, chênh cấp, tổ đội, sát thương gốc và hồi vùng bằng Node.

## Thanh máu boss · 17/12/2026

[Bản thiết kế 24 kỹ năng và trạng thái](BOSSES.md) lấy từ [dữ liệu bàn giao](boss-spec.json) qua `tools/m4/export_boss.py`. Cả năm hệ số tổ đội trùng với cấu hình World 01. Sổ tay dùng Poise và tốc độ của bản thiết kế này cho năm trùm. Chưa bật sinh tự nhiên, AI hay phát thưởng boss.

[Kết quả Paper](boss-health-paper.json) · JAR `0db85c448ff56a47394a6e1cd4169511cece1060f24d3f830dce2f34f475b9fe` · 136/136 tập trung, 1.567/1.567 hồi quy. Core giữ HP đầy đủ trong NonPlayerCombatRegistry, Paper hiển thị theo tỷ lệ trên thân Husk tối đa 1.024 HP. Khi đọc lại, chỉ quy đổi ngược thay đổi từ ngoài Core. Xét kết liễu theo HP Core sau đòn đánh.

[Phép thử](probe/BossHealthProbe.java) trong Paper 1.21.4 cô lập, không client. Gọi trực tiếp MobCombatSink, phép chiếu của PaperSkillScene và thao tác ghi HP của PaperSkills trên năm Husk thực. Sau 1.024 sát thương cả năm còn sống. Sau đòn kế tiếp Core còn chính xác 0,125 HP từng con. Đòn cuối đưa về 0, mỗi UUID ghi đúng một EntityDeathEvent. Đòn sau chết không trừ thêm. Paper thoát mã 0. [Kiểm tra bằng chứng](../../tools/m4/audit_boss_health.py) đối chiếu cấu hình và tỷ lệ từng lần ghi. Chưa đo chuỗi đòn người chơi, AI, thưởng, HP theo tổ đội hoặc hình ảnh client.

## Hiệu ứng, đường đạn và đòn lao · 17/12/2026

[Đối chiếu mới nhất](travel-paper.json) từ [trình kiểm tra](../../tools/m4/audit_travel.py) trên 485 đầu vào. JAR `fa1fedb212bdd2ff67177364bbd00d1c5576e847e2ac13053893e006a8cbac1c`. Maven offline đạt 115/115 ca tập trung và 1.565/1.565 hồi quy, 175 XML. Các số dưới đây thay thế giới hạn về đường đạn, lao và hiệu ứng ở mục AI ban đầu.

- [Hiệu ứng](../../src/main/java/com/ashenrealms/rpg/skills/ValtheraEffects.java) dùng kết quả của đòn chính, loại đòn né, bị đỡ, khiên hấp thụ toàn bộ HP và phiên đã kết thúc. Khi có Guardian Bond, không gắn hiệu ứng lên người nhận sát thương chia sẻ. Hiệu ứng định kỳ thuộc đúng sinh mệnh người nhận, giữ UUID quái trên kết quả sát thương, kiểm lại vùng và quyền nhận sát thương ở từng nhịp. [23 ca offline](../../src/test/java/com/ashenrealms/rpg/skills/ValtheraEffectsTest.java) bao gồm thanh tẩy, hết hạn, chết, đổi sinh mệnh, xuyên giáp và miễn khống chế. Vết thương giảm hồi HP chủ động, chưa áp dụng cho hồi thụ động.
- [Đường đạn](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraFlight.java) quét từng đoạn theo tick. Chỉ người đủ điều kiện khi bắn và còn đúng sinh mệnh lúc va chạm mới được xét. Đạn thường dừng ở người đầu tiên, đạn xuyên chỉ xét mỗi UUID một lần. [5 ca offline](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraFlightTest.java) gồm đổi đời, né khỏi đường bắn, vật cản và hai người thẳng hàng.
- [Đòn lao](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraRush.java) dựa trên vị trí thực của thân quái giữa các tick. [Phép đo Paper](probe/TravelProbe.java) trên 1.21.4-232 Normal, localhost, không người chơi. 7 thân Husk đi đúng 3,5–6 khối tùy loài, mỗi lần ghi một tiếp xúc tại điểm thử 3 khối và không trúng điểm lệch bên 1,3 khối. Làn thứ tám có tường, Ash Boar dừng ở 1,714 khối, không chạm mục tiêu. Đạn thử chạm hộp va chạm Iron Golem sau bốn bước khi trống, gặp tường ở bước thứ hai khi có vật cản. Paper thoát mã 0, không kiểm xác thực online do cô lập mạng.
- **PARTIAL**. Probe gọi bộ xử lý chuyển động trực tiếp, không giả đăng nhập. Điểm chạm, hộp va chạm và định danh đo hình học không chứng minh HP hay trạng thái người chơi. Chưa đo chiến đấu hoàn chỉnh, va chạm ở dốc, bay và bổ nhào thực tế của quạ, AI bầy đàn, số quái đông hoặc phân phối gói model. Không có client.

## AI thường và tinh anh ban đầu · 17/12/2026

[Bảng hiện hành](BEHAVIOUR.md) dùng Poise và tốc độ đi/chạy của 18 loài từ [thiết kế chuyển động](../../src/main/resources/config/valthera_behaviour.yml). Hai cột này thay thế thông số thử cũ. [Trình trích xuất](../../tools/m4/export_behaviour.py) đọc dữ liệu tĩnh từ MOBS_SPEC trong Git 8e9c072. Đã đối chiếu chuyển động và các trường kỹ năng với world_01_movement_and_skills.json của bản bàn giao.

- [Đồng hồ chiến đấu](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraBehaviour.java) làm tròn từng giai đoạn lên tick, không bù đòn lỡ và không chạy lại nhịp đã xử lý. [Điều khiển trên Paper](../../src/main/java/com/ashenrealms/rpg/listeners/ValtheraAgent.java) kiểm phiên, sinh mệnh, vùng an toàn, khoảng truy đuổi, tầm nhìn và khống chế. Sát thương qua CombatHits. Hủy đánh Vanilla của host được quản lý. Tốc độ quay lại vị trí và đòn cơ bản là thông số thử. Với chiêu nhiều nhịp, chia hệ số sát thương cho số nhịp.
- [Bằng chứng](behaviour-paper.json) đối chiếu 480 đầu vào, 173 XML và JAR `1c826f5d1dcf2a27f1a8b77370a135d7ef7529b118cba8fea368a9d1a0f5753c`. Tập trung 67/67 trước khi thêm hiệu ứng hỗ trợ, hồi quy sau cùng 1.537/1.537. Có kiểm hồi chiêu, ngắt chiêu, né theo hướng, làm mới và hết hạn buff giáp theo đời quái. [Trình đối chiếu](../../tools/m4/audit_behaviour.py) đọc log của sandbox m4_valthera_ai.
- Paper 1.21.4-232 trên localhost, Normal, 0 client. [Probe](probe/BehaviourProbe.java) gọi trực tiếp dịch vụ hình ảnh. 24/24 lệnh clip kỹ năng và một lệnh đánh thường được BetterModel nhận đúng UUID. 18 loài × 5 lần đo khớp, gồm sau gọi chiêu, sau gỡ tracker và khi tạo thân quái mới không plugin hiển thị. Shutdown sạch mã 0. Lỗi lấy khóa Yggdrasil trong mạng cô lập, không kiểm đăng nhập online.
- **PARTIAL**. Probe tắt AI trên thân quái và không tạo cuộc chạm trán. Chưa kiểm đường tự chọn mục tiêu, chiến đấu với người thật, chia thưởng hay hình ảnh client. Chiêu lao và bắn hiện kiểm vùng theo hướng đã khóa. Còn thiếu quỹ đạo, bay/lướt, hành vi bầy đàn đầy đủ, chặn đòn và một số hiệu ứng phụ gồm chảy máu, giảm hồi phục, độc, giảm tốc, phá giáp, đẩy lùi. Khống chế chuyển qua Core chưa xác minh tác dụng trong game. Không dùng kết quả đo tracker làm bằng chứng đánh trúng. Bốn mini boss và Guardian chưa bật.

## Chỉ số trên Paper và liên kết model trước AI ngày 17/12/2026

[Core](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraHost.java) tạo thân quái, [plugin hiển thị tùy chọn](../../tools/m4/visuals/ValtheraVisuals.java) nhận yêu cầu qua ServicesManager. Không có plugin thì giữ Husk. Bản Core SHA-256 `7ccb5716120670825bc3f393f439e30c67c2da14326bc6054e5c6bdd1b467cd3` qua 1.533/1.533 ca trên 172 XML. Hai lượt Paper 1.21.4-232 trên localhost kết thúc mã 0, không có người chơi, không kiểm xác thực online. Cả hai ghi lỗi lấy khóa Yggdrasil khi mạng bị cô lập.

- [Đo đầu](host-paper.json) và [đo lại](host-swing.json) bằng [BalanceProbe](probe/BalanceProbe.java). Mỗi lượt có 18 thực thể đúng một tracker, không hitbox phụ. HP hiện tại, HP tối đa, ATK, DEF, RES, Poise và tốc độ khớp cấu hình khi gắn, 40 tick sau và khi gỡ plugin hình ảnh trên cùng UUID. 18 thực thể khác tạo khi plugin đã tắt cũng khớp. RES và Poise đo tại PDC. Plugin đo gọi cùng hàm tạo thân quái, tắt AI và không đăng ký quyền nhận thưởng.
- Lượt sau chuyển tín hiệu vung đòn từ MONITOR sang LOW, sau guard LOWEST và trước Core xử lý HIGH. Một Husk Ash Boar đánh Iron Golem thật. BetterModel nhận một lệnh attack và listener thử tại HIGH hủy sát thương, HP 100 → 100. Đây là đối chứng thứ tự nhận tín hiệu, chưa đo sát thương lên người chơi hoặc hình ảnh chuyển động. [Công cụ đóng gói riêng](../../tools/m4/visuals/build.py) tạo nội dung JAR trùng từng mục với plugin hiển thị lượt sau.
- Chính sách tạm thời dùng model khi mọi phiên online xác nhận gói Valthera có UUID `30de609c-35c7-4552-9cba-2869057674e5`. Nếu thiếu xác nhận, toàn server dùng thân cơ sở. Khi không có người chơi, plugin có thể gắn tracker để kiểm trên server. Chưa phân phối gói, chưa kiểm client từ chối, trộn người có và không có pack, hoặc cảnh đông người. Chưa nối hitbox riêng, AI, mini boss và Guardian.

## Cân bằng Valthera ngày 17/12/2026

[Bảng 23 loài](BALANCE.md) và [cấu hình riêng](../../src/main/resources/config/valthera_balance.yml) giữ trung bình sáu chỉ số và ba xác suất của mỗi nhóm khi chọn đều. Bộ sinh theo vùng dùng hai khung tọa độ gợi ý, lấy mẫu theo diện tích và giảm cơ hội khi đông quái. Phân bố khi chơi thật còn phụ thuộc địa hình, số người và cách chọn mục tiêu.

[Đối chiếu offline](balance-checks.json) khớp 475 đầu vào với bản sao. Lần đầu lỗi kiểu Map khi đọc hồ sơ loài, đã sửa ở bản sao thứ hai. Tập trung 64/64, hồi quy 1.533/1.533 trên 172 XML. [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraBalanceTest.java) đối chiếu hai loại sát thương với Core, mật độ, ranh vùng, tổng ngưỡng rơi. [Tính phân phối nhiệm vụ](../../tools/m4/balance.py) kiểm trung bình từng vùng. Kết quả Paper mới nhất ở phần trên.

[Đối chiếu mô hình độc lập](model-checks.json) dùng [plugin đo](probe/ModelProbe.java) trên Paper không người chơi. Lượt đầu thiếu metadata thư viện, lượt hai ở Peaceful mất host. Ở Normal, 23 host riêng còn hoạt động khi đo, 209 clip tra được, sau dọn còn 0. ZIP qua CRC, 232 mục trỏ đến 1.126 model và 23 texture. Chưa nối các mô hình này vào luồng sinh quái, chưa quan sát hình ảnh trên client.

## Kiểm tra Paper ngày 17/12/2026 trước cân bằng

- [Lượt đầu](encounters.json) thất bại dù 1.530 ca offline đã đạt. Class loader của plugin không tìm thấy L32X64MixRandom khi gọi RandomGenerator.getDefault. Hai điểm tạo bộ sinh số trong M4 chuyển sang SplittableRandom, giữ nguyên bảng tỷ lệ.
- [Lượt sau](provider.json) kiểm 473 đầu vào và 511 class. Maven offline đạt 1.530/1.530 trên 171 XML, không bỏ qua. JAR `7a1b384cf89a15eed95a725a6c22cb1aefcd4a07d274ab93c9af36a634de9b19`. Sandbox mới dùng các lớp đất phẳng khai báo rõ, tránh lỗi layers của cấu hình rỗng ban đầu.
- [Log và DB hai lượt](paper.json). Paper 1.21.4 trên 127.0.0.1:25741, hai tiến trình lần lượt kết thúc mã 0. Lượt sau AshenRPG nạp thành công. [Plugin đo riêng](probe/ValtheraProbe.java) quan sát hai listener HIGHEST và MONITOR. Một Husk ngoài M4 chết thật, danh sách drop tại MONITOR giữ 3 giấy đánh dấu và 7 XP do probe đặt. Ở tick 340 không có người chơi hoặc Husk có tên. SQLite V4 quick_check ok, không có hàng giao dịch, vật phẩm hoặc số dư. Lỗi lấy khóa Yggdrasil do cô lập mạng, không kiểm xác thực online. Không kiểm vật rơi sau khi thành entity.
- [Adapter](../../src/main/java/com/ashenrealms/rpg/listeners/PaperValthera.java) chỉ bật trong bản sao, dùng Husk thử cho Normal và Elite. Chưa bật miniboss, Guardian, kỹ năng riêng hoặc BetterModel. Chưa xác minh nhánh có người chơi, di chuyển vào vùng an toàn, đòn kết liễu đến ví hay tải thực. Vẫn cần phân bổ quái theo vùng, kiểm chunk, giới hạn và AI trong game.
- [Cửa sổ chết](../../src/main/java/com/ashenrealms/rpg/listeners/ValtheraDeaths.java) đối chiếu sự kiện trong lần ghi HP, trạng thái chết, thế giới, phiên, đời và tham chiếu đòn Core. Chỉ gửi giao dịch nguyên liệu cho người kết liễu đã xác minh. Kiểm thử offline bao gồm bảy ca về chết và bốn ca về đòn đánh, chưa kiểm chia thưởng tổ đội. Không tuyên bố chống mất thưởng khi crash.

## Đối chiếu bản đồ

[Kết quả tĩnh](overlay.json) từ [trình đọc lệnh](../../tools/m4/check_overlay.py) trên overlay V2. Tọa độ gốc của thợ rèn chứa đe, bốn tâm hang có lửa trại, tâm Guardian có bệ và lửa trại. Sáu vị trí lân cận có mặt nền và khoảng trống theo lệnh dựng hình. Năm NPC còn lại thiếu dữ liệu nền hoặc khoảng trống. Giá trị null là chưa biết. Chưa thay tọa độ gốc, chưa kiểm va chạm trên bản đồ thật.

## Lịch sử kiểm thử trước khi nối Paper

## Dữ liệu

- [Bản trích World 01](../../src/main/resources/config/valthera.yml) lấy từ commit `8e9c0727119b4cce42716903985d58aa2031283b` của dự án chung. [Trình xuất](../../tools/m4/export_valthera.py) đối chiếu ID và tên clip của 23 BBMODEL từ Git, NPC giao nhiệm vụ và ID trong danh mục M3. Không chuyển đổi model.
- 12 thường, 6 tinh anh, 4 miniboss, 1 Guardian. Đã đối chiếu 209 tên clip, chưa kiểm playback. Sáu NPC Dawnwatch. Ba mã knight_steel, valor_essence, upgrade_stone_t1 lần lượt chuyển thành mat_floor_01, mat_floor_02, stone_t1. Thứ tự hai nguyên liệu theo danh sách World 01.
- Giả định để thử offline gồm áp hệ số chống farm lên xác suất từng dòng với trần 100%, chênh cấp thiếu quy tắc dùng 1,0. Nhiệm vụ kiểm số dư nguyên liệu, chưa trừ ví. Điều kiện cổng gồm cấp 8, xong năm bước, ấn và thánh vật theo YAML.

### Phạm vi kiểm chứng ban đầu

17/12/2026 · Maven offline trong `.runtime_sandbox/m4_valthera_wallet`. Lượt tập trung đạt 40/40 (30 cũ, 10 mới). Hồi quy đạt 1.519/1.519, 0 lỗi, 0 bỏ qua. Đã cộng lại 169 XML và đối chiếu 469 tệp đầu vào với worktree. [Mã băm và số đếm](offline.json).

- [Valthera](../../src/main/java/com/ashenrealms/rpg/world/valthera/Valthera.java) chọn nhóm theo 9.550 / 400 / 50 trên 10.000 giá trị, chặn vị trí trong thành và đấu trường, giới hạn theo người và thế giới, khoảng cách và cooldown miniboss. Lượt miniboss bị khóa trả về rỗng. Guardian yêu cầu khóa trong đấu trường, quy mô 1–5 người.
- [Nhiệm vụ](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraQuests.java) chỉ đánh giá điều kiện và trả mô tả thưởng. Chưa lưu tiến độ, cấp vàng, XP, khóa, ấn hoặc thánh vật. Không dùng kết quả trực tiếp để mở cổng khi chưa xác minh nguồn dữ liệu.
- [Ví](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraLoot.java) ghi ba loại tài nguyên và biên nhận trong cùng giao dịch khi có kết quả rơi. Lượt trống vẫn có biên nhận. Khóa dựa trên UUID cuộc chạm trán và người nhận, kiểm tra đời gốc và nội dung trước khi trả biên nhận cũ. Không sinh ItemStack. Cần đánh giá chi phí đọc lịch sử vì WeaponTransactions cũng đọc biên nhận DELIVERED theo chủ.
- [Kiểm thử quy tắc](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraTest.java) và [kiểm thử ví](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraLootTest.java) dùng dữ liệu tổng hợp. Không chứng nhận chống crash hay tải thực.

## Điều kiện để mở rộng kiểm thử gameplay

1. Nếu tính từ tâm Dawnwatch (95,175), khoảng cách bốn hang tới tâm lần lượt 621,01 / 516,77 / 443,23 / 219,66 khối. Ba hang sau lệch vành đai 520–860. Kiểm tra địa hình thực tế trước khi dùng điều kiện khoảng cách này.
2. Kiểm tra trên Paper có người chơi từ PaperSkills.afterHit tới setHealth và ví, xác minh thế hệ, phần thưởng và quyền nhận khi tổ đội cùng đánh.
3. Chỉ cho phép qua cổng khi tiến độ bền vững khớp đời nhân vật. Giữ riêng bài hướng dẫn ValtheraTraining đã có ở M3.
