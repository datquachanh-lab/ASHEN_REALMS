# M4 · Bàn giao map từng tầng

## Kết quả trên nền thử theo cao độ V4

[Dữ liệu đối chiếu](course-paper.json) · [Tầng 1 Valthera](01-VALTHERA.html) · [Sổ cao độ](GRADE_BOOK.html)

Paper 1.21.4 đã đọc lại 1.184.639 cột trên 8.016 chunk sau khi khởi động lại. Hai phiên đều ghi đúng 23 vị trí NPC. Valthera có thêm một điểm đáp, tổng cộng 24 mốc. Sau khi tắt Paper, công cụ đọc region tìm được đường đi bộ cho 455/455 tuyến, 24/24 mốc và 7/7 đường về cổng. Đủ khoảng trống tại 25 vị trí cổng và 7 đấu trường Guardian theo bộ kiểm tra. 42 bãi với 210 cặp bãi và loại quái đáp ứng kích thước tại 931.175/931.175 phép kiểm vị trí. Con số này tính riêng từng loại quái.

Đây là nền đá kiểm thử cô lập. Chưa chứng minh quái xuất hiện đúng tần suất, người chơi đi hết tuyến hay công trình xây xong còn đủ lối. Cần đo lại trên bản sao map thật sau khi đặt công trình.

Cả hai phiên có cảnh báo Paper tới 20 giây khi công cụ QA phân giải lặp lại đường dẫn world, sau đó hoàn tất và thoát mã 0. Mã dùng lúc đo được lưu tại `.runtime_sandbox/m4_bossbook/course/recorded.java`, trùng SHA-256 của CourseProbe.java trong báo cáo. Bản tối ưu phân giải một lần mỗi world đã biên dịch riêng, chưa đo lại độ trễ trên Paper.

## Sinh quái trên nền V4 đã lưu

[Chi tiết theo bãi và mã kiểm tra](meadow-paper.json). Paper 1.21.4 build 232, bản sao riêng của nền trên, không có client. Công cụ gọi `spawnHost` cho 210 cặp bãi và loại quái, gồm 126 model riêng biệt. Các tầng không dùng chung ID. Đã đối chiếu model, tracker BetterModel, vị trí và cấp độ trên server. Không có quái sinh từ 42 lần gọi `spawnHunts` khi điểm quan sát chưa được tiếp nhận.

Mỗi bãi có 50 lượt `spawnHunts` ngẫu nhiên với điểm quan sát giả lập ở tâm. Mỗi lượt dọn quái trước khi đo tiếp. Tất cả 2.100 lượt sinh được một quái ở khoảng cách 18–44 khối. Số tinh anh theo tầng lần lượt là 10, 14, 14, 16, 8, 13 và 17 trên 300 lượt mỗi tầng. Tổng cộng 92/2.100 (4,38%), kỳ vọng 84 theo cấu hình 2%, 3%, 4%, 4%, 5%, 6% cho sáu bãi. Ba bãi không gặp tinh anh trong mẫu ngẫu nhiên. Các lượt gọi trực tiếp không tính vào tỷ lệ.

Chưa đo tần suất theo thời gian khi bãi có sẵn quái, trải nghiệm đánh thật hay hình ảnh trên client. Lượt chuẩn bị đầu dừng vì đọc nhầm chunk lân cận chưa hoàn chỉnh, lưu riêng ở `.runtime_sandbox/m4_bossbook/meadow-incomplete-chunks`. Lượt hoàn tất chỉ yêu cầu chunk đã kiểm tra sau restart, giữ nguyên Core. Log ở `.runtime_sandbox/m4_bossbook/meadow/paper.log`. Đối chiếu lại bằng `python -B -X utf8 tools/m4/audit_meadow.py` trên bản sao đã tắt.

## Đặt nền cho NPC

**Dawnwatch · Hai vị trí dịch vụ đã có NPC.** Xem cột `dawnservice_xyz` trong [bảng tọa độ](npc-sites.csv) và [hướng dẫn](NEXUS.md). Cột `sandbox_xyz` giữ lượt cũ chỉ kiểm NPC nhiệm vụ. Waystone là điểm đáp. Không đặt thêm dân làng thủ công vào năm vị trí Core quản lý.

[Bảng 24 mốc để mở trong Excel](npc-sites.csv) · [Xuất lại bảng](../../tools/m4/giver_sheet.py). Tại X, Z đã ghi, dùng khối đặc như đá ở `support_y`, để trống hoàn toàn `feet_y` và `head_y`. Chừa lối tiếp cận, không chắn tầm nhìn. Giữ nền vàng tại Waystone. Các cột cuối chỉ mô tả bản thử, không thay tọa độ thiết kế. Điểm dịch chuyển, Merchant Elena và Dawnwatch Quartermaster không thuộc 21 NPC nhiệm vụ do ValtheraGivers quản lý trong phép thử.

[Paper với nền có sẵn](giverwalk-paper.json) · [Đo NPC](probe/GiverwalkProbe.java) · [Đối chiếu](../../tools/m4/audit_giverwalk.py). Hai lượt, mỗi lượt 6/21 NPC có mặt khi đưa vị trí người xem giả lập tới gần. Ba ở Valthera và ba ở Drak’Gor. Gareth hiện tại (114,66,171) cạnh đe đúng như dự đoán, dù bản thiết kế ghi (115,66,172). Core giữ cùng thực thể khi cập nhật lặp, gỡ khi người xem rời khu vực. Lần đo sơ bộ dừng vì tên Bukkit có mã màu §6. Đã so phần chữ của customName trên cùng JAR.

[Paper với bệ tạm](giverpad-paper.json) · [Đo trên bản sao riêng](probe/GiverpadProbe.java) · [Kiểm lại 45 khối và SQLite](../../tools/m4/audit_giverpad.py). Tầng 2, 5, 6, 7 có 12 mốc lơ lửng. Tầng 3 có ba mốc trong đất. Trước khi đặt bệ, cả 15 đều vắng. Với một khối đá và hai khối không khí, 15/15 xuất hiện đúng mốc qua hai lần đến và rời từng vị trí. Hoàn trả nền thì 15 NPC lại vắng. Sau restart lặp lại cùng kết quả. Đã đối chiếu vật liệu sau shutdown và 16 bảng dữ liệu. Hai phép đo dùng Paper 1.21.4 build 232, JAR `182D6790449AF71EF17BE6E978232E1B670ED0D3CD913500B4AE0BBE0822D00B`. Không có người chơi thật, chưa kiểm nhấp chuột, giao nhiệm vụ hay đường đi trên map cuối. RELEASE HOLD.

## Từ điểm đáp đến 24 mốc trong thành

Trên bản sao Paper 1.21.4 đã dừng, chạy `python -B tools/m4/npc_walk.py "D:/QA/server" --floors 1`. Tăng lên 7 khi có đủ map. Thêm `--full` để lấy từng bước X,Y,Z. Công cụ chỉ đọc các region và [sổ cao độ V4](grade-book.json). Dùng tọa độ thiết kế cố định, không áp dụng tùy chỉnh từ plugin. Kiểm tra nền vàng riêng bằng `portal_check.py`.

- `WITNESS` tìm thấy đường bốn hướng trong phạm vi 4 khối quanh tuyến, đúng thứ tự rẽ, tránh cả cột cổng về. Vẫn cần kiểm tra nhảy và tương tác trong game.
- `CHECK_START` xem lại nền và hai khối trống ở điểm đáp. `CHECK_ROAD` xem `last` và `next`. `UNKNOWN` hoặc `LIMIT` chưa đủ dữ liệu kết luận. Các khối ngoài danh sách hỗ trợ có thể cần kiểm tra thủ công.
- Với mốc NPC, `EXACT` đủ khoảng trống ngay vị trí thiết kế. `NEARBY` đề xuất điểm khác theo thứ tự tìm của `ValtheraGivers.site`, bán kính 3 khối và chênh cao tối đa 2. Xem `alternative` để kiểm đường tới đó. `CHECK_SITE` chưa tìm thấy điểm phù hợp. Chưa kiểm chunk đang nạp, biên world, tính chắn sáng thực của Bukkit, NPC xuất hiện hay tầm nhìn. Mã thoát 2 nếu có đường hoặc vị trí cần xem lại.

[Kết quả trên bản sao đã dừng](npc-walk.json) · [Công cụ](../../tools/m4/npc_walk.py) · [Kiểm thử](../../tools/m4/test_npc_walk.py). Trên `.runtime_sandbox/m4_sealroute/play/server` có 7/24 đường tới đúng mốc, gồm điểm đáp Valthera. Gareth có đe tại (115,66,172), có đường thay thế 23 bước đến (114,66,171). Đường đến người giữ cổng Drak’Gor dừng gần (8,66,71). Năm tầng còn lại cần xem lại cao độ điểm đáp trên bản thử phẳng. Kết quả này chỉ mô tả sandbox. 15 ca công cụ đạt, trong đó 24 tuyến đều đi được trên nền phẳng giả lập riêng đúng cao độ từng tầng.

**Cao độ bảy tầng** · [Tra trực tiếp](GRADE_BOOK.html) · [Bộ dựng gồm hai trang HTML, bảng cổng, đường tới 24 NPC và bảy CSV](M4-Seven-Floors-Grades.zip) · [Hướng dẫn](GRADE_GUIDE.md). Sử dụng tuyến Dawnwatch mới. Giữ bản X/Z cũ để so sánh. Bệ Guardian tầng 6 đã tính cả góc xa nhất của ô chờ 55 × 55. Độ dốc ở rìa đảo tầng 7 cần thêm 97 cột đỡ. Đọc độ cao đề xuất cùng với giới hạn từng loại quái.

[Kiểm tra dữ liệu](grade-check.json) · [Tạo mặt cắt](../../tools/m4/road_grades.py) · [Kiểm độc lập](../../tools/m4/check_grades.py) · [Trình duyệt](../../tools/m4/check_upper_build.cjs). Đã đối chiếu 84 mốc và 39.688 dòng xuất ở cả 390 và 1.220 px. Đã tính thêm 537 cột chống đường NPC tại Drak’Gor. Trên lưới đề xuất, kiểm đường bốn hướng qua 455 tuyến và bảy lối về. Kiểm bệ boss, ô đăng ký và hai vị trí viện binh khi đứng giữa. Chưa kiểm bản đồ người xây hoặc góc nhìn người chơi.

### Nền quái thường và tinh anh

[Đối chiếu gói](spawn-fit.json) · [Kiểm tra độc lập](../../tools/m4/audit_spawn_fit.py). So với gói ban đầu, tăng khoảng trống thêm một khối ở 179.954 cột và bổ sung 10.808 cột tại mép bãi. Giữ nguyên cao độ chân, nền chống và mốc đặc biệt của từng cột cũ. Tệp ZIP SHA-256 `7804285346cba1a533bd7a5e9bb19dc436fadddf6f5e9c8920856dc82c0a247a`.

Trong gói trước khi chừa rìa, 32.941 tổ hợp loài và vị trí thiếu nền hoặc khoảng trống. Ví dụ tinh anh Sylvaris 2 đủ chỗ tại 2.503/3.150 ô. Nay 186.235 ô trên 42 vành quanh tâm đều đủ cho năm loài của bãi, tổng cộng 931.175 tổ hợp. Kiểm trực tiếp tất cả các ô lân cận theo cạnh lớn nhất và chiều cao lớn nhất của từng bãi, đối chiếu [kích thước Core](../../tools/m4/SpawnDimensions.java) và [tọa độ Core](../../tools/m4/HuntCells.java). Bãi ít ô nhất là Noctharis 2 với 2.938 ô. Không thay đổi tỷ lệ chọn loài, tọa độ sinh hợp lệ hoặc số lượt thử. Đây là dự toán khi đứng giữa ô tâm. Không đảm bảo đủ nền khi di chuyển tới biên hoặc thêm cây và công trình.

Gói dựng có thêm `spawn-sites.csv`. Xem [cách đọc và 20 bãi cần chừa cao 4 khối](GRADE_GUIDE.md). Đã đối chiếu 210 tổ hợp loài và bãi với kích thước trong JAR. [Kiểm trên bản sao đã tắt](../../tools/m4/spawn_sites.py) bằng `python -B tools/m4/spawn_sites.py THU_MUC_SERVER --floors 1` cho Valthera, bỏ tham số số tầng để kiểm cả bảy. Chỉ dùng bản sao đáng tin cậy đã tắt. Điểm đứng lấy nền gần cao độ thành trong ±8 khối tại tâm bãi. Mỗi ứng viên xét nền trong ±8 khối so với chân ở tâm. Công cụ kiểm các khối nền thông dụng, không mô phỏng tải chunk, biên thế giới tùy chỉnh, sinh vật khác, tỷ lệ xuất hiện hay người chơi xung quanh.

WITNESS có chỗ cho từng loài trên lưới đã đọc. CHECK_CENTER cần kiểm nền tại tâm, CHECK_SPACE cần kiểm khoảng trống theo loài. UNKNOWN cần kiểm chunk hoặc loại nền chưa phân loại. Mã thoát 2 nếu còn bãi chưa xác minh. Trên bản sao phẳng dawnroads đã tắt, 39 bãi UNKNOWN, Draconis 1 và Aetherion 4–5 CHECK_CENTER. Không nghiệm thu map từ kết quả mô phỏng.

### Phân biệt các bản sao thử với địa hình bàn giao

Đọc trực tiếp bản sao đã tắt tại `.runtime_sandbox/m4_dawnroads2/dawnroads/server`. Không chạy lại Paper. Trong 25 vị trí của bảng cổng, hai vị trí đủ nền và khoảng trống, 22 cần chỉnh, một chưa có đủ chunk. Trong 77 đường đi từ thành, 7 có đường liên tục, 55 không đạt điểm xuất phát, 5 cần kiểm đường hoặc cao độ, 10 thiếu dữ liệu. Tầng 4 gặp tường tại X 55, Z 72–74. Với 24 mốc NPC, bảy mốc có đường đến đúng tọa độ, 15 mốc chưa đạt điểm xuất phát và hai mốc cần kiểm đường. Tọa độ NPC là mốc tìm chỗ đứng. Giữ nguyên save thử.

[Đối chiếu địa hình](terrain-overlap.json) · [Công cụ](../../tools/m4/terrain_overlap.py). Cả 21 cặp tầng có UUID riêng nhưng trùng tên block theo từng ô ở chín chunk mẫu mỗi tầng, Y 48–127, gồm ba chunk có ít nhất tám loại block. Không dùng bản này để chứng minh bảy địa hình độc lập. Không suy ra toàn bộ save giống nhau. Công cụ bỏ qua hướng block, entity và các chunk ngoài mẫu. Chạy `python -B tools/m4/terrain_overlap.py THU_MUC_BAN_SAO_DA_TAT`. REVIEW khi có ít nhất hai chunk trùng với từ tám loại block, UNKNOWN khi không đủ ba chunk chung và chưa đủ căn cứ cảnh báo. LIMITED_SAMPLE chỉ cho biết chưa đạt ngưỡng cảnh báo.

**Cập nhật đường Dawnwatch** · [Mở tầng 1](DAWNWATCH_ROUTES.html) · [Cao độ và mốc](DAWNWATCH.md) · [Gói dùng ngoại tuyến](Valthera-Dawnwatch.zip). Ưu tiên bản này cho đường đi tầng 1. Bản cũ bên dưới giữ để đối chiếu.

[Đối chiếu tuyến](dawnwatch-walk.json) · [Đo hành lang](dawnwatch-exposure.tsv) · [Sau restart](dawnwatch-paper.json). 46/46 ca tập trung, 1.845/1.845 hồi quy, 4/4 phép thử bộ tìm đường. Lượt đầu công cụ báo “not loaded” khi kiểm chunk sau restart với getChunkAt(x,z,false). Hai lần tắt đều sạch. Lượt độc lập cùng JAR kiểm isChunkGenerated trước khi yêu cầu tải ở lần khởi động lại, lấy snapshot đủ 464 chunk cả hai lần và đối chiếu lại file vùng đã tắt. 16 bảng V4 không đổi. Không suy ra hành vi tự tải của server. Chưa xác minh bốn điểm chờ bằng địa hình thật.

Chạy [walk_roads.py](../../tools/m4/walk_roads.py) với đường dẫn tuyệt đối tới bản sao server đã tắt. Mặc định kiểm tầng 1, thêm `--full` để xuất từng bước. Mã thoát 2 nếu có tuyến chưa tìm được đường. [Mô phỏng nền sân](../../tools/m4/dawn_grades.py) chỉ áp dụng cho bản thử Dawnwatch này.

**Bản có đường dẫn trong game** · [Mở sổ đường săn](ROUTE_BOOK.html) · [Tải gói bảy tầng kèm đường săn](M4-Builder-Seven-Routes.zip). Giải nén rồi mở ROUTE_BOOK.html. Mặc định là Valthera, đi từ Dawnwatch đến Rừng thông. Dùng nút mũi tên để qua từng mốc, chọn Toàn tầng để xem bố cục. CSV của từng tuyến có X, Z và Y nếu đã biết. Độ dài trong sổ tính qua mốc nguyên, có thể lệch nhẹ với bước đi dừng trong bán kính 1,5 khối.

[Trích tuyến từ Core](../../tools/m4/RouteBook.java) · [Đối chiếu](../../tools/m4/route_book.py) · [Kiểm trang](../../tools/m4/check_routes.cjs) · [Đóng gói](../../tools/m4/builder_routes.py). JAR DB511885…09FD. So sánh số nhịp và hạt với các lượt Paper dùng Player mô phỏng trước đó, gồm 252 tuyến bãi, 196 tuyến sân và 7 tuyến Guardian. Không suy ra đã chạy lại toàn bộ trên cùng JAR. Chrome không kết nối mạng ngoài, kiểm 455 tuyến và 5.981 dòng CSV trong bộ nhớ ở từng chiều rộng 390 và 1.220 px. Gói cũ giữ nguyên.

### Điểm cần kiểm khi dựng Valthera

[455 tuyến đo bề rộng](road-exposure.tsv) · [Mã đo](../../tools/m4/RoadExposure.java) · [Đối chiếu](../../tools/m4/road_exposure.py). Cứ tối đa 0,5 khối dọc mỗi đoạn lấy 9 mẫu ngang tim đường, từ −4 đến +4, cách nhau một khối. Tổng 7.125.480 mẫu có lặp tại nút. Không mẫu nào vào bãi ngoài nơi đi và đến, sân mini boss khác hay vùng Guardian ngoài tuyến Guardian. Đây là phép đo X/Z theo HuntingAtlas của JAR, chưa xét mọi điểm giữa các mẫu hoặc đường tắt.

Riêng tầng 1, có sáu tuyến đi sát đường bao Mộ cổ (bãi 3) trong khoảng phát hiện lớn nhất của loài tại bãi. Chúng gồm 4 → 5, 4 → B1, 5 → 4, 5 → B3, 5 → B4, 6 → B3. Khi dựng hãy chừa khoảng né, kiểm đường nhìn và vị trí quái thật ở đoạn này. Hai tuyến từ thành tới bãi 1 và 2 không có cảnh báo đó. Không thay đổi bãi hay chỉ số dựa trên khoảng cách này.

**Cập nhật Valthera V4.** Cảnh báo trong sổ đường là khoảng cách hình học đo trước bản sửa. Vẫn giữ khoảng né khi dựng. [Kết quả Paper](field-paper.json) xác nhận điều kiện giao chiến chặn quái thường và tinh anh khi quái hoặc mục tiêu ở ngoài bãi gốc tại các điểm đã đo. Chưa kiểm đòn đánh thật trên sáu tuyến.

**Đối chiếu đường với JAR mới.** Chạy `python -B tools/m4/route_book.py --field` và `python -B tools/m4/road_exposure.py --field` từ gốc dự án. Cả 455 tuyến khớp sổ đã giao, giữ nguyên mã JAR gốc trong HTML để truy xuất nguồn. [FieldExposure](../../tools/m4/FieldExposure.java) dùng trực tiếp `sameRoamingField` của JAR 238374C4…B915A8. Trong 11.331 lượt lấy mẫu đường nằm trong khoảng truy đuổi tối đa tính từ biên bãi khác, có 396 lượt trong tầm phát hiện lớn nhất của Mộ cổ (6 tuyến × 66). Tất cả bị chặn cả hai chiều khi so với điểm đại diện trong bãi. Có đoạn đường dùng chung nên đây là lượt đo, không phải số tọa độ riêng. Đây là kiểm tra logic X/Z ngoại tuyến. Các hiệu ứng đã trúng trước khi ra khỏi bãi nằm ngoài phép đo.

Trong TSV, src 0 là thành, dst 7–10 là B1–B4, 11 là Guardian. nearOutline và leashOutline chỉ áp dụng cho Valthera, đo ngoài bãi và sân, ngoài vùng reset. Đây là khoảng cách tới biên đa giác so với bán kính phát hiện và giới hạn đuổi lớn nhất, không phải bằng chứng quái đã tấn công. Tầng 2–7 dùng điều kiện sameHabitat riêng nên hai cột để dấu gạch ngang. Chưa đo độ dốc, vật cản hoặc tầm bắn thực.

[Tra cứu nền đỡ tầng 1–7](UPPER_BUILD.html) · [Dữ liệu dựng](upper-build.json) · [Bộ bàn giao bảy tầng](M4-Builder-Seven.zip)

Valthera mở đầu với sáu NPC và 2.260 ô đỡ ở R13, R25, R26. Gói mới dùng bề rộng 9 khối thay đề xuất 7 khối cho R13. Mở trang HTML trực tiếp, chọn tầng, chọn mốc rồi phóng gần. Nhấp vào hàng cần dựng để tra các dải X. Trong JSON, mỗi dòng `support_z_x1_x2` là [Z, X đầu, X cuối], gồm cả hai đầu. Đếm mỗi ô một lần. `support_by_area` dùng để tìm nhánh bị ảnh hưởng, không cộng các nhánh vì giao nhau. Các đường R đánh số từ 1 theo `roads_xz`. Bốn đường trước đường cuối dẫn tới B1–B4. Đường cuối nối điểm đáp với cổng về.

Đề xuất giữ trục đường rộng ít nhất chín khối bằng ô vuông 9 × 9 quét dọc trục. Chừa bệ bán kính 24 ở điểm đáp, 9 ở cổng về, đệm 5 quanh sân. Drak’Gor cần 8.382 ô nếu đào toàn dải khe rộng 99 theo sơ đồ, gồm nền thành và một phần rìa sân Guardian. Aetherion cần 33.600 ô, gồm cả các góc rẽ và toàn bộ mặt cầu cũ. Khazrund đã dùng bờ nam mở rộng. Bốn tầng khác ngoài Drak’Gor và Aetherion không thiếu nền theo đường bao đề xuất của tầng 2–7. Không diễn giải rễ cây, đường ray, phố và sống núi thành vực.

[Kiểm lưới](../../tools/m4/upper_build.py) đối chiếu JAR của bản dẫn đường, kiểm kết nối bốn hướng chỉ trên vùng đường, bãi và sân sau khi bổ sung nền. [Kiểm trang](../../tools/m4/check_upper_build.cjs) duyệt 292 mục ở 390 và 1.220 px. Chưa xác minh Y trên đường, khả năng di chuyển thực, cổng trên save, tải máy chủ hay hình ảnh client. Không nhập JSON dựng map vào Core.

[Đường đến 28 sân mini boss](ARENA_ROADS.html) · [Trục đường và vùng cần cầu](arena-roads.json) · [Nền đặt boss](MINI_PADS.md)

Mỗi nhánh bắt đầu tại lối bãi 3–6 hoặc nút phố phía đông Noctharis cho B4. Điểm cuối cách tâm 30–32 khối, giữ Y chân bằng Y tâm. Dựng đường đi rộng 9 khối theo trục. Chừa khoảng trống tại chỗ rẽ. Các nhánh tránh đa giác bãi săn, vùng reset của thành và sân khác. Điểm chờ đã tích hợp vào [chỉ dẫn V4](QUEST_ROUTE.md). Nền và đường đi trên map thật vẫn cần xây và kiểm tra.

- Khazrund có 2.691 ô trên lưới X/Z thuộc hình tròn sân Guardian cộng đệm 5 khối nằm ngoài nét bờ ban đầu. Trường `extension` là đa giác mới sau khi thêm đỉnh (−90, 953). Không đổi tâm sân.
- Aetherion cần khoảng 27.177 ô mặt cầu ngoài nét đảo ở độ rộng đường đã chọn. `deck_z_x1_x2` là danh sách [Z, X đầu, X cuối] tính cả hai đầu, gộp phần trùng. Không dùng số này làm số vật liệu thực tế. Chưa tính trụ, lan can và độ dốc.
- `roads` và `links.path` ghi X, Z. `stand` và `boss` ghi X, Y chân, Z. `baseline_gaps` đo theo hình chiếu trước bổ sung, dùng đường bờ đề xuất riêng của Valthera. Lớp nền 2D chưa mô hình hóa khe núi, hầm, vật cản hoặc chênh cao. Cần kiểm thực địa trước khi tích hợp.

Đối chiếu từ thư mục gốc bằng `python -B tools/m4/arena_roads.py` và `node tools/m4/check_arena_roads.cjs`. Dữ liệu bãi và sân khớp JAR m4_rebirth. Chrome 390 và 1.220 px đã kiểm liên kết 7 tầng và đủ 28 cặp tọa độ. Chưa xây world hoặc kiểm đường bằng client.

[Phiếu dựng thử Valthera](VALTHERA_BUILD_BRIEF.md) · [Sơ đồ sửa bờ nam, sân B3 và Bến cảng](valthera-shore.svg) · [Tọa độ V4](valthera-build.json)

**Khi dựng đường vào bãi V4** · [Chọn vị trí đứng](FARM_ROUTE_V4.html#route) rồi mở mục “Chọn điểm đứng và xem vùng sinh quái”. Cả 42 lối vào đều ở ngoài vùng kích hoạt. Nối đường từ hình thoi tới phần trong bãi. [Chi tiết nền và kích thước](SPAWN_SITES.md).

[25 vị trí đặt cổng và điểm đáp](PORTAL_HANDOFF.md) · [Tình trạng khối trong sandbox QA](transit-sites.json)

**Phương án V4** · [Chọn cấp để tra tuyến farm](FARM_ROUTE_V4.html) · [Cách dùng và giới hạn](TERRAIN_V4.md). Dùng sáu đa giác của V4 khi chọn preset. Bản đồ xây dựng cũ ở dưới dùng hình chữ nhật, không xuất chồng lên V4.

[Bản đồ xây dựng](MAP_BUILDER.html) · [Khu săn và model](HUNTING_ATLAS.md) · [Cổng và sân boss tầng cao](SUMMIT.md)

[Model riêng từng tầng và điều kiện nhận thưởng Guardian](GUARDIAN_CONTRIBUTION.md)

[Tra 161 tên tệp BBMODEL](MODEL_INDEX.md) theo từng thế giới, bãi săn và tọa độ sân mặc định. Mỗi tầng giữ 12 loài thường, 6 tinh anh, 4 mini boss và 1 Guardian. Chỉ dùng model đúng mã loài trên đúng thế giới. Kiểm tra bảng với `python -B tools/m4/model_index.py` từ thư mục gốc.

## Tra quái trước khi dựng địa hình

Trong [sổ tay](FIELD_GUIDE.html), chọn loài thường, tinh anh hoặc mini boss để ước tính chia XP cho 1–5 người. Chọn cấp người kết liễu và một cấp chung cho các đồng đội đủ điều kiện. Phần lẻ ở lại với người kết liễu. Mỗi đồng đội có trần riêng theo chênh lệch cấp. Chưa xét phần vượt trần khi vừa đạt cấp 50, phiên không đủ điều kiện và đội có nhiều cấp đồng đội khác nhau. Xem [điều kiện chia XP](PARTY.md).

Ô Ashen Surge dùng cho quái thường và tinh anh. Ví dụ ở Sylvaris, hệ số 100%, Amber Beetle có 5% rơi đá T2. Khi sự kiện hoạt động, 95% lượt trượt được thử thêm với xác suất 2%, cho tổng 6,9%. Antler Alpha tăng từ 25% lên 28,75%. Lượt phụ chỉ cho một viên. Không thay đổi cấu hình game.

Kiểm tra cục bộ bằng `python -B tools/m4/field_guide.py` rồi `node tools/m4/check_field_guide.cjs`. Sổ tay dùng JAR 11E16D8F…1F8A4. Trình duyệt kiểm 616 tình huống chia XP, 154 phép đối chiếu tỉ lệ đá ở cấp mẫu, 35 đội Guardian và 42.550 cặp cấp cho thưởng cơ bản. Đây là phép kiểm dự báo ngoại tuyến.

Chọn Guardian trong [sổ tay](FIELD_GUIDE.html), đổi **Đội vào sân** từ 1 đến 5 người để tra HP, sát thương gốc và số viện binh ở pha 2. [Giới hạn kiểm tra trên Paper](GUARDIAN_FLANKS.md).

[Sổ tay săn quái](FIELD_GUIDE.html) mở offline. Chọn tầng, bãi V4, nhóm và loài rồi kéo thanh xoay để xem hình khối. Mỗi mẫu lấy tọa độ, UV và texture từ BBMODEL đã đối chiếu SHA-256. HP và sát thương quái thường, tinh anh thay đổi khi chọn cấp trong sổ tay V4. Lối vào và cấp quái thường, tinh anh theo V4. Sân boss giữ tọa độ gốc.

Chọn cấp quái và cấp người chơi để xem hệ số chênh lệch cấp, vàng, XP và từng nguyên liệu. Dùng [FieldGuide.java](../../tools/m4/FieldGuide.java) gọi các hàm rơi vật liệu trong JAR sandbox đã khóa, dò ranh giới xác suất bằng đầu vào cố định ngoài server. Không chạy giao dịch hoặc đổi RNG trong game. Chưa tính chia XP, sự kiện hoặc điều kiện nhận thưởng thực tế. Không dùng dải cấp toàn loài để suy ra cấp spawn tại một điểm.

Kiểm lại bằng `python -B tools/m4/field_guide.py` rồi `node tools/m4/check_field_guide.cjs` trên máy có cache M4 và Chrome. Phép đo trình duyệt đối chiếu tỷ lệ với dữ liệu đã xuất, kiểm hai góc có pixel ở 161 mẫu và 42.550 tổ hợp cấp. Không thay thế kiểm duyệt mỹ thuật hay xác minh trên client.

## Đặt đường tới bãi săn

Trong [bản đồ xây dựng](MAP_BUILDER.html), chọn **Toàn tầng** và rê chuột để xem tọa độ khối cùng tên khu. Vòng số 1–6 là mốc chỉ đường trong game. Tọa độ tương ứng nằm ở bảng Khu săn. Khi đổi sân Guardian hoặc mini boss của Valthera, kiểm tra lại các vòng số trước khi dựng đường. Sau đó xuất `valthera-layout.yml`. Trang không tự lưu thay đổi.

[Đối chiếu bản đồ với JAR](hunt-map.json) · [Kiểm tra lại](../../tools/m4/check_map_hunts.cjs). Cả 42 mốc mặc định khớp. Thử đặt Guardian ở X −443, Y 74, Z 24 bằng hàm xử lý nút Đặt mốc, mốc số 5 dịch tới X −56, Z −363. Dùng `Valthera.load` của JAR bên dưới đọc chính YAML xuất thử, xác nhận tâm sân và cả sáu mốc mới. Tọa độ này chỉ phục vụ kiểm tra. Bản đồ bàn giao giữ mặc định. Chạy bằng Node và Java, chưa kiểm hiển thị trình duyệt hay địa hình thật.

Tại Nexus dùng `/ashen tower` tìm cổng. Qua cổng và ra khỏi giao tranh, dùng `/ashen hunt` để tra riêng tầng đang đứng. Hàng bản đồ liệt kê sáu bãi, mỗi bãi có bốn loài thường và một tinh anh. Tỉ lệ tinh anh áp dụng khi hệ thống chọn loài cho bãi, không phải tỉ lệ theo giây. Bốn biểu tượng rìu đánh dấu sân mini boss. Ngôi sao chỉ sân Guardian.

Khi dựng đường, ưu tiên để mốc X/Z trong từng bãi có thể tới được từ đường chính. Core lấy mốc từ vùng săn đang bật, tránh vùng an toàn và các sân riêng. Đổi sáu hình chữ nhật của Valthera thì mở lại server thử để tính lại. Mốc chỉ mô tả vùng trên mặt phẳng, không kiểm độ cao, vách ngăn hoặc địa hình. Khi chọn mốc, người chơi nhận hướng và khoảng cách ngang, không dịch chuyển hay gọi quái. Quái và model phải thuộc chính world đó.

[Bằng chứng bảng săn](huntguide-paper.json) · [Kiểm tra trên Paper](probe/HuntguideProbe.java) · [Đối chiếu](../../tools/m4/audit_huntguide.py)

JAR `6C169E02701F1C59BE64DA4B1290D7AA9BD3E0316D9B0B8C4FC84A87CE4F2552`. Đạt 420/420 ca tập trung và 1.777/1.777 hồi quy. Kiểm tra 161 loài đúng tầng, từ chối ghép sai tầng và kiểm sáu bãi Valthera khi đổi tọa độ. Paper 1.21.4 build 232 dựng 77 bảng tại 77 mốc trên 7 world ở mỗi lượt, trước và sau restart. Mỗi bảng chỉ đánh dấu một khu hiện tại. Đối chiếu 16 bảng SQLite không thấy thay đổi. Chưa thử lệnh và thao tác nhấp với người chơi thật, hiệu ứng chỉ đường, địa hình map xây tay hay xác thực online. Sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.

## Vẽ sáu bãi theo địa hình Valthera

1. Chọn tầng 1 và mở **Valthera · Vẽ sáu bãi săn**. Các ô số ban đầu là bản nháp. Khi chưa áp dụng, bản đồ vẫn giữ hai vành phía Bắc và bốn bãi gốc.
2. Bấm **Vẽ** ở hàng cần chỉnh, chọn hai góc đối diện trên bản đồ hoặc nhập tọa độ. Dùng X/Z từ −1000 tới 999. Tính cả hai đầu, nên X 360…455 dài đúng 96 khối. Mỗi cạnh tối thiểu 96 khối. Các bãi có thể tiếp giáp nhưng không chung khối.
3. Bấm **Áp dụng sáu bãi**. Cả sáu bãi chuyển thành hình chữ nhật, thứ tự loài giữ nguyên. Trình chỉnh kiểm từng bãi còn chỗ cho vòng sinh quái 44 khối ngoài thành, Guardian và mini boss. Nếu lỗi, bản đồ đang áp dụng vẫn giữ nguyên. **Dùng lại bãi mặc định** bỏ cả sáu hình chữ nhật, giữ các mốc NPC và sân boss đã đặt.
4. Kiểm điểm hướng dẫn đầu tiên trong bảng, rồi **Xuất valthera-layout.yml**. Khi dùng bãi tùy chỉnh, tệp có thêm `hunts` và `first_hunt`. Chỉ đưa bản sao vào `plugins/AshenRPG/` của sandbox đã dừng. Chưa kiểm đường đi trên địa hình thật.

[Kết quả](hunt-map.json) · [Mã kiểm tra](probe/HuntMapCheck.java). Lệnh `node tools/m4/check_map_hunts.cjs` đối chiếu 60 mốc gồm 42 mặc định, 6 sau khi dời Guardian, 6 của mẫu chữ nhật và 6 sau khi vẽ lại bãi đầu. Ba lần đọc YAML bằng JAR kiểm 36.000 lượt chọn loài ngoại tuyến trên 8 hướng cách mốc 28 khối, mỗi bố cục đủ 12 loài thường và 6 tinh anh đúng bãi, đúng tầng. Kiểm tra từ chối vượt biên, cạnh ngắn, chồng bãi, thiếu vòng sinh và dời Guardian che vòng sinh. Chưa kiểm thao tác con trỏ trên trình duyệt, quái xuất hiện trên địa hình xây tay hay client.

## Vẽ bãi ở Sylvaris đến Aetherion

Chọn tầng rồi mở **Vẽ sáu bãi săn** trong [bản đồ](MAP_BUILDER.html). Các thao tác hai góc và kiểm tra kích thước giống Valthera. Mỗi tầng giữ bản nháp riêng khi đổi tầng trong cùng trang. Ba cặp bãi 1–2, 3–4, 5–6 giữ thứ tự cấp độ và loài theo số bãi, dù di chuyển tới vị trí khác. Có thể dùng cùng tọa độ ở hai world khác nhau.

**Xuất riêng từng tầng trước khi đóng trang.** Với tầng 2–7, tên tệp và trường `world` phải khớp. Tệp chỉ nhận `world` và `hunts`. Không di chuyển thành, cổng, NPC, sân mini boss, Guardian hay điểm nhiệm vụ bằng tệp này. Cất bản cũ trước khi đặt tệp vào `plugins/AshenRPG/` của sandbox đã tắt. Thiếu tệp thì Core dùng vùng mặc định. Tệp sai cần sửa hoặc đưa ra ngoài thư mục trước khi khởi động lại. Nút dùng lại mặc định trong trang không xóa tệp đã cài.

| Tầng | Tệp |
|---|---|
| 2 · Sylvaris | `floor_02_sylvaris-hunts.yml` |
| 3 · Khazrund | `floor_03_khaz_drumm-hunts.yml` |
| 4 · Drak’Gor | `floor_04_drakgor-hunts.yml` |
| 5 · Noctharis | `floor_05_noctharis-hunts.yml` |
| 6 · Draconis | `floor_06_draconis-hunts.yml` |
| 7 · Aetherion | `floor_07_aetherion-hunts.yml` |

[Đối chiếu sáu tệp](uppermaps-paper.json) · [Xuất thử](../../tools/m4/check_upper_maps.cjs) · [Kiểm trên Paper](probe/UppermapsProbe.java) · [Đối chiếu sau restart](../../tools/m4/audit_uppermaps.py).

JAR `AB6B5BFFC2A67BC71EE238ECDC0A7D4BD8A8CF34C9EE95DAC1D9166B66A873B5`. 423/423 ca tập trung và 1.780/1.780 hồi quy. Trên Paper 1.21.4 build 232, mỗi lần nạp khớp 36 mốc của sáu tệp với hàm tra vùng đang hoạt động, kiểm loài theo world và 77 bảng chỉ dẫn của bảy tầng. Lặp sau restart sạch. Đối chiếu 16 bảng SQLite không có khác biệt. Thử trên localhost không đăng nhập, không lấy được khóa Yggdrasil. Chưa kiểm hình ảnh, thao tác trong Minecraft hay khả năng đi tới bãi trên địa hình thật. RELEASE HOLD.

## Chừa chỗ cho Guardian trước khi dựng mái

[Khoảng trống cho hai viện binh và cách kiểm tra bằng --flanks](GUARDIAN_FLANKS.md)

Trên bản sao đã tắt Paper, chạy `python -B tools/m4/arena_check.py DUONG_DAN_SERVER --floors 7`. Với riêng tầng đầu, dùng `--floors 1`. Công cụ chỉ đọc. Số đo dưới đây là khoảng trống tối thiểu ngay chỗ sinh quái, cần chừa thêm sân chiến đấu. Mốc là khối crying_obsidian ngang mặt sàn. Dành hàng chờ rộng 7 khối theo trục X, cao thoáng 2 khối và ít nhất một ô nền thường ngay cạnh mốc.

| Tầng | Mốc X Y Z trên bản thử | Nền rộng × dài | Chiều cao trống |
|---|---|---|---|
| Valthera | 480 73 472 | 5 × 5 | 6 |
| Sylvaris | 0 71 842 | 9 × 9 | 9 |
| Khazrund | 0 61 852 | 9 × 9 | 11 |
| Drak’Gor | 0 65 842 | 23 × 23 | 11 |
| Noctharis | 0 69 846 | 15 × 15 | 13 |
| Draconis | 0 81 846 | 55 × 55 | 20 |
| Aetherion | 0 109 865 | 57 × 57 | 26 |

**FIX** yêu cầu kiểm tra tọa độ được báo. **UNKNOWN** có thể do thiếu chunk hoặc vật liệu chưa nằm trong danh sách nền đã biết. **OK** chỉ xác nhận có khoảng trống trên bản lưu với kích thước model hiện tại. Khi chạy thật còn phụ thuộc biên world, chunk đang nạp và sinh vật xung quanh. Vị trí ở Valthera thay đổi theo cấu hình map.

[Đối chiếu 7 sân trên Paper](chamber-paper.json) cho thấy bệ lửa giữa sân Valthera khiến điểm sinh dịch sang 474 74 479. Tầng 3 trên địa hình phẳng bị lấp đất từ Y62 đến Y65. Chỉ bản sao thử được dọn. Không tự sửa đất hoặc thay vật liệu trên map xây thật.

## Kiểm tra trước khi đưa map vào sandbox

Mỗi tầng dùng 12 model quái thường, 6 tinh anh, 4 mini boss và 1 Guardian độc quyền. Xem [danh sách theo bãi](HUNTING_ATLAS.md). Không mượn model cùng loại của tầng khác để lấp chỗ trống. Core đối chiếu tên world, loài và model. Mã SHA-256 của từng BBMODEL được khóa trong [manifest](../../src/main/resources/config/mob_models.sha256). Với dữ liệu art Git 8e9c072 có sẵn trên máy, dùng lệnh đầu để so khớp toàn bộ 161 model mà không ghi lại manifest.

Chỉ chạy lệnh kiểm cổng trên **bản sao tin cậy đã dừng Paper**. Thay đường dẫn mẫu bằng thư mục chứa world_nexus và các thư mục tầng. Nếu mới xây Valthera, dùng `--floors 1` và bỏ `--finale`.

```powershell
python -B tools/m4/model_ownership.py --check
python -B tools/m4/portal_check.py "D:\MapCopy\server" --floors 7 --finale
```

Mỗi dòng đầu ghi tọa độ chân ở tâm. Dòng thụt vào ghi tọa độ block cần sửa, block thực tế và block yêu cầu. Kiểm đủ 3 × 3 ở lối vào và một cột ở điểm đáp. Đọc Waystone từ `plugins/AshenRPG/valthera-layout.yml` nếu có. Có thể thêm `--json` để lấy cả UUID. Đối chiếu UUID với cấu hình trước khi nạp world. Công cụ không kiểm border, quyền qua cổng, tính hợp lệ toàn bộ layout hoặc trạng thái nạp chunk lúc chơi.

| Mã thoát | Cách xử lý |
|---|---|
| 0 · OK | Các block được kiểm đều đúng. |
| 1 · FIX | Sửa các block đã chỉ ra trên map xây dựng. |
| 2 · UNKNOWN hoặc lỗi đầu vào | Kiểm lại bản sao và dữ liệu chunk trước khi kết luận. Không tự thay block khi thiếu bằng chứng. |

5/5 [ca thử dữ liệu tổng hợp](../../tools/m4/test_portal_check.py) đạt. Bản thử hồi sinh `.runtime_sandbox/m4_sanctuary3/play/server` có 9/9 điểm đáp OK, 15 lối vào FIX và 1 UNKNOWN. Hai chunk Nexus (−1,−4) và (0,−4) hướng đến Eternal Nexus mới ở bước `initialize_light`. SHA-256 của 114 tệp region, level.dat và uid.dat không đổi sau kiểm tra. Đây là kết quả của bản thử hồi sinh riêng, chưa đánh giá map Đạt đang xây.

## Đạt xây map

[Tháp Vô Tận](COUNCIL.md) · Ở mỗi sân Guardian dành một khối hắc diện thạch khóc ngang mặt sàn. Xem tọa độ khối trong hàng G của [bản đồ](MAP_BUILDER.html). Chừa ít nhất một khối sàn thường bên cạnh cho nhóm chọn trận tiêu chuẩn. Không đặt bục hay bảng tên lên trên hai khối.

[Danh vọng và bàn hiến nạp](REPUTATION.md) · Chừa hai lối đi quanh bục X 0 tại Z −32 ở Nexus.

[Bảy tuyến nhiệm vụ chủng tộc](HERITAGE.md) · Xem H1–H3 màu lam trên bản đồ từng tầng. Các mốc này cố định độc lập với điểm NPC kéo thả.

Mỗi tầng là một thế giới độc lập. Có thể cùng dùng gốc X/Z 0,0. Đặt Nexus ở world_nexus, khu xuất hiện tại (0,100,0). Chừa quảng trường cho bảy cổng, tâm lần lượt từ X −36 đến 36 cách nhau 12 khối, chân ở Y 100, Z 50. Chừa điểm về tại (0,100,44). Không xây đường bộ nối hai tầng. Kiểm kích thước khu săn và sân mini boss trong bản đồ xây dựng trước khi đặt công trình.

| Tầng | Tên thư mục | Dấu hiệu nhận biết khi đi bộ |
|---|---|---|
| 1 | floor_01_valthera | Thành đá Dawnwatch, đồng cỏ và rìa rừng |
| 2 | floor_02_sylvaris | Cầu trên tán cây, đường rễ cổ thụ |
| 3 | floor_03_khaz_drumm | Hầm mỏ, lò nung và sảnh đá |
| 4 | floor_04_drakgor | Nắng sa mạc, hẻm đá và di tích |
| 5 | floor_05_noctharis | Phố sương, nghĩa địa và tháp chuông |
| 6 | floor_06_draconis | Cầu bazan, vách băng và đỉnh bão |
| 7 | floor_07_aetherion | Đảo sao và cầu ánh sáng |

Mỗi tầng sở hữu 23 model, gồm 12 thường, 6 tinh anh, 4 mini boss và 1 Guardian. Tên thư mục map ràng buộc danh sách model. Core kiểm world và loài trước khi sinh quái. Adapter kiểm thêm tên và SHA-256 của BBMODEL. Thiếu model phải kiểm tra lại bộ đúng tầng, không lấy tạm từ tầng khác. Xem [thử nghiệm 161 model](tower-paper.json) và [kiểm tra dịch chuyển](model-portal-paper.json).

## Bảng chỉ đường của Nexus

Dùng `/ashen tower` tại Nexus sau hướng dẫn và chọn lớp, khi ngoài giao tranh. Hàng trên có bảy biểu tượng theo thứ tự từ tây sang đông. Biểu tượng pha lê phía dưới chỉ tới Eternal Nexus. Người chơi chọn biểu tượng để đóng bảng, nhận tọa độ và xem vệt sáng chỉ hướng ngắn. Hướng này là đường thẳng, không dò vật cản. Chừa biển tên và lối đi riêng cho từng cổng. Không cần xây bục tương tác cho lệnh này.

| Cổng | Tâm X | Chân Y | Tâm Z |
|---|---:|---:|---:|
| Valthera | −36 | 100 | 50 |
| Sylvaris | −24 | 100 | 50 |
| Khazrund | −12 | 100 | 50 |
| Drak’Gor | 0 | 100 | 50 |
| Noctharis | 12 | 100 | 50 |
| Draconis | 24 | 100 | 50 |
| Aetherion | 36 | 100 | 50 |
| Eternal Nexus | 0 | 100 | −50 |

Lót đủ 3 × 3 khối vàng tại Y 99 dưới mỗi cổng, giữ thoáng Y 100 và 101. Core nhận bước đi từ ngoài vào mép vùng 3 × 3. Chỉ đặt một khối vàng ở giữa có thể khiến lần bước vào không kích hoạt. Điểm đáp về Nexus tại (0,100,44) chỉ cần một khối vàng dưới chân.

Bảng đọc nhật ký theo đời nhân vật và hiển thị điều kiện đầu tiên còn thiếu. Màu vàng cho biết tiến độ đủ, tuyến đã bật và world đích đã nạp. Bảng không xác nhận an toàn của điểm đáp. Lúc bước vào cổng, Core kiểm lại quyền, world, chunk và nền đáp rồi mới cho đi. Chọn biểu tượng không dịch chuyển, cấp chìa khóa, mở ấn hay tạo chunk.

[Kết quả Paper](directory-paper.json) · [Công cụ đo](probe/DirectoryProbe.java) · [Đối chiếu](../../tools/m4/audit_directory.py)

Ngày 18/12/2026, 308/308 tập trung và 1.716/1.716 hồi quy sau khi sửa khai báo ngoại lệ của phép thử và bỏ việc chọn lớp lần hai trong hồ sơ đã đủ bảy ấn. 565 đầu vào khớp. JAR `29fa474ec020168b757b1cc5006a4a9bc6e828c1bb0e44033c1d1c7e282ebe1f`. Paper 1.21.4 tạo bảng từ bảy hồ sơ thử cấp 50 và một trạng thái giả định đóng cổng. Kiểm tám biểu tượng, tọa độ, thông báo và loại menu. Trạng thái bật hoặc tắt tuyến được truyền trực tiếp vào hàm dựng bảng. SQLite V4 trước và sau đồng nhất từng hàng, gồm 2.296 biên nhận. Server thoát mã 0. Giữ lỗi khóa Yggdrasil do chạy offline. Chưa đo thao tác lệnh, nhấp chuột, vệt sáng, điều kiện nạp world hoặc qua cổng bằng client. RELEASE HOLD.

## Điểm hồi sinh trong thành

Các tọa độ dưới đây là tọa độ chân. Dùng lại điểm đáp khi đi qua cổng. Xây một khối vàng ở Y − 1, giữ hai khối không khí ở Y và Y + 1. Để bảng tên, tường, cây, nước và đồ trang trí cách cột đáp. Chừa lối ra quảng trường.

| World | X | Y | Z |
|---|---:|---:|---:|
| Nexus · dự phòng | 0 | 100 | 44 |
| Valthera · Waystone mặc định | 95 | 66 | 175 |
| Sylvaris | 0 | 70 | 0 |
| Khazrund | 0 | 62 | 0 |
| Drak’Gor | 0 | 66 | 0 |
| Noctharis | 0 | 70 | 0 |
| Draconis | 0 | 80 | 0 |
| Aetherion | 0 | 108 | 0 |
| Eternal Nexus | 0 | 100 | 0 |

Nếu dời Waystone trong cấu hình Valthera, dời nền đáp cùng tọa độ. Dời Waystone không dời tâm vùng bảo vệ. Tâm thành Valthera mặc định tại X 95, Z 175. Sáu thành còn lại tại X 0, Z 0. Trong bán kính 120 khối tính ngang, Core bảo vệ người chơi và chặn sinh vật có lý do NATURAL. Đến 125 khối, Core từ chối yêu cầu chọn mục tiêu mới của quái thù địch. Điều này không chứng minh mọi quái Vanilla đã có mục tiêu đều ngừng truy đuổi. Nexus và Eternal Nexus được bảo vệ toàn world khi bật hệ thống cổng Tháp.

Sau khi dựng xong hãy lưu map trước khi nạp lại. Core chỉ giữ chunk có sẵn với điểm đáp hợp lệ, tối đa một chunk mỗi world cho tính năng này. Không cần đặt giường hoặc sửa trường current_floor của hồ sơ. Nếu nền tại tầng bị hỏng, kiểm tra nền dự phòng Nexus trước khi mở lại khu vực.

### Kết quả kiểm chứng điểm đáp · 18/12/2026

[Sau khởi động lại](sanctuary-restart-paper.json) · [Phép đo](probe/PadProbe.java) · [Đối chiếu](../../tools/m4/audit_pad_restart.py) · [Lượt kiểm sinh quái trước đó](sanctuary-paper.json)

JAR `eaa2c300fe9efd24867aaeab5cb252d2ed4c910d73af8e0140e0c391275f88f4`. 403/403 tập trung, 1.718/1.718 hồi quy, 567 đầu vào khớp. Paper localhost dừng sạch hai lần. Sau lần nạp lại, cả chín điểm đáp trên map phẳng có chunk được Core giữ trước khi công cụ thử đọc block. Tám world ngoài Nexus chọn đúng điểm địa phương cho nhánh đã hoàn tất hướng dẫn và chọn lớp. Khi bị chắn phía trên hoặc sai nền, cả tám chọn nền Nexus. Nếu cả hai điểm đều hỏng, hàm trả về rỗng thay cho tọa độ chưa xác minh. Gameplay cần quản trị viên khôi phục nền an toàn trước khi tiếp tục. Chưa kiểm người chơi thật chết, mất kết nối hay đăng nhập lại trong lúc chờ kiểm trang bị.

Lượt đầu thiếu đối chứng trạng thái chunk ngoài thành Valthera. Khi ghi trạng thái trước phép thử, cả bảy điểm ngoài thành đều chưa nạp. Sau khi công cụ nạp điểm đối chứng, Paper cho phép cả 7 yêu cầu NATURAL ngoài thành, chặn 9 yêu cầu trong vùng an toàn và cho phép 9 yêu cầu CUSTOM. Đây là yêu cầu do công cụ phát, chưa đo chu kỳ sinh tự nhiên. SQLite giữ nguyên từng hàng, gồm 2.296 biên nhận. Giữ lỗi truy vấn khóa Yggdrasil do môi trường offline. RELEASE HOLD.

## Chuẩn bị bản sao Paper thử

1. Khi máy chủ nguồn đã dừng sạch, lấy các bản sao độc lập đã lưu bằng Paper, có uid.dat riêng. Không dùng đường dẫn liên kết, thư mục đang xây, dữ liệu người chơi thật hoặc bản duy nhất. Chỉ dùng nguồn tin cậy. Kiểm tra tên tầng bằng mắt trước khi ghi nhận UUID lần đầu.
2. Đặt level-name=world_nexus trong server.properties của sandbox. Các thư mục tầng nằm cạnh Nexus. Có thể chuẩn bị lần lượt từ tầng 1 đến N. Không dùng đồng thời plugin nạp các tầng này.
3. Khi sandbox tắt, từ gốc dự án chạy `python -B tools/m4/map_pins.py "D:/QA/server" --floors 1`. Thay đường dẫn minh họa bằng thư mục chứa các map. Đổi 1 thành 7 khi đã có đủ. Dán kết quả thay cho khóa gốc `tower-map-uuids: []` trong plugins/AshenRPG/config.yml của bản thử. Giữ lại danh sách đã xác nhận để đối chiếu. Nếu UUID thay đổi bất ngờ, kiểm tra nguồn trước khi thay danh sách.
4. Khi khởi động, đối chiếu từng dòng Tower map ready với UUID đã duyệt. Kiểm tra tách biệt điểm đáp, cổng, tọa độ chân, kết giới, bảo vệ NPC, khu săn và địa hình từng sân. Việc nạp world không bật cổng, cấp quyền tiến độ hoặc tự đặt block.
5. Nếu thiếu dòng hay có lỗi, giữ sandbox đóng với người chơi. Dừng sạch, đối chiếu bản sao. Đặt danh sách về [] khi ngừng tự nạp. Không xóa uid.dat. Khi Paper lỗi giữa chừng, các world nạp trước lỗi có thể còn hoạt động đến lúc dừng.

## Phạm vi đã đo

### Cổng kết truyện · Tọa độ thử

[Hội sáu phe và bốn bục kết truyện](COUNCIL.md) · Giữ khoảng trống ở Z −24 bên Nexus và Z −12 bên Eternal Nexus.

Ở world_nexus đặt cổng riêng tại (0, 100, −50), phía bắc quảng trường. Ở world_eternal_nexus đặt điểm đáp tại (0, 100, 0) và cổng về tại (0, 100, 24). Cả hai cổng dùng nền vàng 3 × 3 ở Y 99. Điểm đáp dùng một khối vàng ở Y 99. Lối về dùng chung điểm (0, 100, 44) với bảy tầng. Thế giới kết truyện không có số tầng và không nhận model quái của tầng 1–7.

Khi có đủ bản sao, thêm `--finale` vào lệnh kiểm tra với `--floors 7`. Thay cả hai khóa gốc `tower-map-uuids` và `eternal-nexus-uuid`. Để thử cổng vào cần bật tiến trình bảy tầng, săn Aetherion và `progression.eternal-nexus-gate` trong sandbox. Mặc định tắt. Cổng về không yêu cầu cờ kết truyện. Giữ hệ thống cổng Dawnwatch hoạt động để có đường về.

[Kết quả Eternal Nexus](eternal-paper.json) · [Công cụ kiểm](../../tools/m4/audit_eternal.py). 262/262 tập trung và 1.690/1.690 hồi quy. JAR `626054189fb08cc6c31c79f2be141970fe4532c1e84ca293600bc52c9323bed2`. Paper trên chín bản đồ phẳng kiểm lại hồ sơ giả lập cấp 50 đời 1, đọc hai lần các bằng chứng nhiệm vụ, Guardian và ấn, từ chối sai phiên và sai đời tại bước kiểm tra đầu. Cả 161 model đều bị từ chối theo quy tắc trong Core tại world_eternal_nexus. Hai điểm đáp chấp nhận nền vàng, từ chối thiếu nền và bị chắn. 329 dòng ledger, ấn và vật phẩm giữ nguyên. Chỉ players.updated_at thay đổi. Chưa kiểm người thật đi xuyên cổng hoặc bốn kết cục mùa.

### Lần nạp bảy tầng trước đó

[Nhật ký đối chiếu](maps-paper.json) · [Công cụ kiểm](../../tools/m4/audit_maps.py). JAR `5af5812dc5983c9bb96c009c389800215e945ed8b0346a3540349310d0233a82`. 260/260 ca tập trung, 1.688/1.688 hồi quy. Paper localhost dùng bản sao map phẳng, Nexus chính và 7 tầng phụ. Không có plugin QA tạo world. UUID trước, lúc nạp và sau khi lưu khớp. Adapter ghi nhận 161 model. Paper dừng mã 0. Bản Nexus thử cảnh báo thiếu datapack file/survey và môi trường offline không lấy được khóa Yggdrasil.

Kiểm tra tệp chỉ xác nhận metadata cơ bản và có region. Không xác minh toàn bộ NBT, mọi chunk, datapack hay nội dung nghệ thuật. Chưa nghiệm thu địa hình do Đạt xây, hình ảnh client, xác thực công khai hoặc tải 100 người. RELEASE HOLD.

### Xem chuyển động ngoại tuyến

Trong [Sổ tay](FIELD_GUIDE.html), chọn động tác dưới hình, bấm Phát hoặc kéo thanh thời gian. Ký hiệu ↻ chỉ đoạn lặp. Khung hình cố định theo từng góc và động tác. Dữ liệu xương và chuyển động lấy từ cùng BBMODEL với hình khối. Trình xem xấp xỉ nội suy tuyến tính và Catmull–Rom, chưa đo độ khớp với BetterModel trên client.

Phép kiểm Chrome ghi nhận 161/161 mẫu có ảnh tấn công khác thời điểm đầu tại ít nhất một mốc 20%, 40%, 60%, 80% hoặc 100%. Trên bản gốc, sáu đoạn của draconis_storm_serpent thiếu toàn bộ đường chuyển động (idle, walk, stagger, hurt, death, skill_1). Có 74 đoạn idle thiếu mốc vị trí Y lúc bắt đầu.

### Bản hiện hành

[Dẫn đường tự động tới 7 điểm đăng ký Guardian](QUEST_ROUTE.md) · [Kiểm tra Paper](trail-paper.json) · [Bản nhấp từng mốc trước đây](beacon-paper.json)

[Gói dựng thử Valthera](Valthera-M4-Builder.zip) · [Phiếu bàn giao](VALTHERA_BUILD_BRIEF.md). Chưa giao ra ngoài.

[Điểm chờ 28 sân và hướng dẫn nhiệm vụ](QUEST_ROUTE.md) · [Rìu và hướng hạt sáng phiên trước](axes-paper.json) · [Kiểm chứng điểm chờ phiên trước](roads-paper.json)

[Kiểm quyền trở lại tầng đã lưu](TOWER_RETURN.md) · [JAR phiên trước và hồ sơ trống](rebirth-paper.json) · [Đối chiếu quyền phiên trước](return-paper.json)

[Tra lại thưởng Guardian bằng /ashen quest](GUARDIAN_RECEIPTS.md) · [Biên nhận phiên trước](receipts-paper.json)

[Kích thước nền 28 mini boss](MINI_PADS.md) · [Bằng chứng sân mini boss](dens-paper.json) · [Phiên đối chiếu viện binh](flanks-paper.json) · [Nền sinh quái tại 42 bãi](SPAWN_SITES.md) và [bằng chứng phiên trước](columns-paper.json). Xem [chỉ đường theo nhiệm vụ](QUEST_ROUTE.md), [chỉ số quái theo cấp](STRENGTH.md) và [dự báo XP trong bảng săn](FARM_JOURNEY.md). Giữ bộ model đã cập nhật 19 đoạn thu động tác trong [Chuyển tiếp giữa các đòn](COMBO.md). [Nhịp cánh tầng 2 và 3](CADENCE.md) lưu kết quả phiên trước.

### Bản chuyển động M4 trước khi chỉnh nhịp cánh

[Bằng chứng Paper](motion-paper.json) · [Tạo chuyển động](../../tools/m4/motion_assets.py) · [Kiểm độc lập](../../tools/m4/audit_motion.py)

Tạo thư mục mới bằng `python -B tools/m4/model_ownership.py --check --export .runtime_sandbox/m4_motion_export`. Lệnh lấy bản gốc từ Git 8e9c0727, thêm đúng sáu động tác và 74 mốc đầu, rồi kiểm SHA từng model theo manifest mới. Dùng trọn bộ cùng JAR khớp báo cáo. Nếu ghép JAR mới với thư mục cũ, plugin từ chối 75 model khác hash. Giữ các bản sandbox lịch sử riêng.

Chrome kiểm được 1.463 đoạn, không còn đoạn rỗng hoặc lệch giá trị đầu cuối vòng lặp. Cả sáu đoạn bổ sung có hình giữa khác hình đầu. Idle và walk của Storm Serpent khớp pixel đầu cuối. Chưa đánh giá tính liên tục về vận tốc.

Paper localhost trước và sau restart nhận đủ 1.463 yêu cầu mỗi lượt qua Visuals.cue trên 161 thực thể đúng tầng. Các yêu cầu nối tiếp trong cùng tick của từng loài để kiểm khả năng nhận tên đoạn. Kiểm riêng nhịp ra chiêu tự nhiên, chuyển động thực tế, trộn hoạt ảnh và hình ảnh client trước khi nghiệm thu. 16 bảng SQLite khớp đầu vào sau cả hai lần dừng. Không kết nối Yggdrasil khi offline. RELEASE HOLD.
