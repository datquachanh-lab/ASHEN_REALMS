# ASHEN REALMS · Báo cáo tiến độ SCALE-04B

**17/12/2026 · RELEASE HOLD · Nhánh thử `codex/scale-04b-dx-review` · HEAD `bec9192` và thay đổi cục bộ · Mã DX lịch sử `7e80db4` · Mốc gốc `532814d`**

## M4 · Valthera · Đã mở theo quyết định mới của Đạt

[Báo cáo Valthera](review/m4/VALTHERA.md) · Kiểm thử offline đạt. Chưa bật Paper. RELEASE HOLD.

## Mốc dừng lịch sử · Trước M4

Đạt yêu cầu dừng ở M3. Không triển khai M4 trong nhánh thử này. RELEASE HOLD.

**Nghiệm thu lịch sử** · Biên bản `design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_CLOSURE_AND_M4_UNLOCK_AUTHORIZATION.md` tại `9c1a7eda0d6a45f1c2d44b999f1019ed4dd6ccb1` trên `codex/scale-04b-review` ghi nhận Owner đã đóng M3 và RC-19B PASS cho Foundry, SHA-1 `96ddbcc27c53323862be476318cc2402d3f41e7b`. Các ghi chú KS trở về trước phản ánh thời điểm trước nghiệm thu. Kết quả Foundry không chứng nhận Grip07.

## M3 · Grip09 HUD · Paper và client PARTIAL

[Phiên thử Grip09](review/scale-04b/regalia/armature/grip09/client/README.md) · Hai đòn trúng, RES x1 và x2 rõ khi tay về nghỉ. Đã kiểm F5 trước và sau. Thiếu ảnh giữa nhịp vung và khi đi liên tục. Paper đã dừng, Owner tự đóng client.

[So sánh](review/scale-04b/regalia/armature/grip09/comparison.png) · [Phép đo](review/scale-04b/regalia/armature/grip09/measurements.json) · [Bằng chứng Maven và HTTP](review/scale-04b/regalia/armature/grip09/verified.json).

Thay riêng tư thế góc thứ nhất của hai tay trên Greatsword T3 Human Vanguard, tăng tỷ lệ theo trục dài 20% và điều chỉnh góc, khoảng cách. Giữ F5, giáp, hình học, texture, các bậc khác và dữ liệu gameplay. Ở 1080×680 GUI 2, mức hạ tay 100%, số tư thế có toàn bộ phần kiếm trong khung bị vùng thanh nhanh che từ 17/61 xuống 0/61. Mẫu thấp nhất chỉ còn 23 pixel bên ngoài, chưa đủ xác nhận nhìn rõ. Khi đứng, CD + RES cách kiếm 3 px, COMBAT + CD còn chồng 23 px. Chưa kiểm tra khi chạy liên tục.

Gói cục bộ `.runtime_sandbox/m35_armature/grip09_qa/Sentinel-M3-Grip09-HUD-localhost-QA.zip` ghép JAR và pack đúng mã băm. 1.509/1.509 ca Maven đạt, 0 bỏ qua. Đã đối chiếu 463 đầu vào, 588 khóa model, 12 công thức và nội dung HTTP của Grip09, Grip08, Grip07, Grip06 và Slate. Giữ Grip08 làm bản đối chiếu đã chạy.

## M3 · Grip08 HUD · Paper và client PARTIAL

### Kiếm khuất ở pha thấp · Đối chiếu sau phiên

[Kết quả](review/scale-04b/regalia/armature/grip08/hotbar.json) · [Mã đo](ui/royal/armature/hotbar_occlusion.py) · [Ảnh khi đánh trúng](review/scale-04b/regalia/armature/grip08/client/hit1.jpg)

Số liệu cũ 0/61 khung trống chỉ xét hình học trong khung hình trước khi vẽ HUD. Với 1080×680, GUI 2, vùng thanh nhanh x=[358,722), y=[636,680), ở mẫu 20/60 với mức hạ tay tối đa, toàn bộ 164 pixel còn lại nằm tại x=[467,487), y=[663,680). Mẫu này không có pixel nào bên ngoài thanh nhanh.

| Mức hạ tay cố định | Kiếm sắt Vanilla | Grip08 T3 |
|---|---:|---:|
| 0%, 60%, 80% (mỗi mức) | 0/61 | 0/61 |
| 90% | 4/61 | 9/61 |
| 95% | 7/61 | 13/61 |
| 100% | 13/61 | 17/61 |

Hai cột cùng đếm tư thế có toàn bộ hình chiếu nằm trong vùng thanh nhanh hoặc dưới màn hình. Kiếm sắt dùng biến đổi handheld và biên điểm ảnh có alpha từ client 1.21.4 trong cache. Grip08 dùng khối model trong ZIP. Vùng thanh nhanh gồm cả pixel bán trong suốt. Không coi bảng là thời lượng biến mất, không suy ra mức hạ tay thực tế, và chưa loại trừ các nguyên nhân khác. Mốc đối chiếu cho tư thế tiếp theo là giảm số pha bị che mà vẫn giữ khoảng hở chữ Poise và tư thế F5.

### Bản sửa sau phiên thử · Chỉ kiểm tra offline

Sau khi CD kết thúc, ActionBarPublisher trước đây trả về khoảng cách đầy đủ dù RES vẫn hiện. Bản mới giữ cách trình bày gọn cho đến khi hết cả RES và GRC. Không đổi màu hoặc giá trị, không sửa pack. [Đối chiếu hai JAR](review/scale-04b/regalia/armature/grip08/stacks.json) bằng [công cụ đo](ui/royal/armature/check_stack_hud.py) trên 18 cấu hình, 7 dòng HUD. Với kiếm đứng yên ở 1080×680 GUI 2, RES x1 sau hồi chiêu và GRC x2 riêng lẻ chuyển từ chồng 28 px sang hở 12 px. CD cùng RES vẫn chồng 28 px, COMBAT cùng CD chồng 54 px theo mô phỏng. Chưa xử lý pha kiếm khuất khi chém.

[Kết quả Maven và gói localhost](review/scale-04b/regalia/armature/grip08/verified-stacks.json) · 1.508/1.508 ca đạt, không bỏ qua. Bản `.runtime_sandbox/m35_armature/grip08_hud_stacks/Sentinel-M3-Grip08-HUD-stacks-localhost-QA.zip` chưa chạy Paper hay Minecraft. Các ảnh client dưới đây thuộc JAR trước khi sửa.

[Phiên 17/12/2026](review/scale-04b/regalia/armature/grip08/client/README.md) · Đã xác minh kiếm T3 và F5 trên Minecraft 1.21.4. Khi đánh trúng vẫn có khung hình khuất kiếm và chữ RES x1 chạm chắn tay. Dữ liệu offline bên dưới có trước phiên Paper.

### Bản HUD rút gọn khi có CD

[Số đo từ JAR](review/scale-04b/regalia/armature/grip08/compact.json) · [Kiểm thử và mã băm](review/scale-04b/regalia/armature/grip08/verified-hud.json). Bản riêng `.runtime_sandbox/m35_armature/grip08_hud/Sentinel-M3-Grip08-HUD-localhost-QA.zip` giữ nguyên pack Grip08. ActionBarPublisher thu gọn dấu phân cách và khoảng trống sau nhãn tài nguyên khi có CD, áp dụng cả khi chơi không pack. Không đổi dữ liệu, màu tài nguyên, khóa điều tiết hoặc phép tính. Maven offline đạt 1.507/1.507 ca trong 167 bộ. Đã kiểm tra 12 công thức, 588 khóa và 4 gói localhost bằng JAR mới.

HudLineCheck lấy chuỗi từ lớp đóng gói để đo offline. Ở 1080×680 GUI 2, khoảng trống cơ bản giữ 16 px, khi có CD tăng từ −30 lên 10 px, khi có cả COMBAT và CD tăng từ −100 lên −54 px. Tương ứng 13/18, 13/18 và 8/18 cấu hình không giao vùng. Vẫn phải quan sát khi chạy, vung và hiển thị nhiều trạng thái. Chưa chạy Paper hoặc client cho bản này.

### Grip08 trước khi rút gọn HUD

[Khoảng trống HUD Grip08](review/scale-04b/regalia/armature/grip08/hud.json) · [Đối chứng Grip07](review/scale-04b/regalia/armature/grip08/hud-grip07.json) · [Công cụ](ui/royal/armature/hud_clearance.py)

Đo trên 18 tổ hợp của 5 độ phân giải và các mức GUI nguyên hợp lệ. Chiều rộng chữ lấy từ font ASCII trong client 1.21.4 có sẵn. So cạnh phải vùng HUD gồm bóng chữ với mép trái kiếm tay phải đứng yên ở FOV 70°. Số âm cho biết hai vùng giao nhau, chưa chứng minh chữ khó đọc. Cột cuối là mẫu giả định có đồng thời trạng thái combat và hồi chiêu.

| Số tổ hợp không giao vùng | Tài nguyên | Thêm CD 0.9s | Thêm COMBAT 5.0s và CD 0.9s |
|---|---:|---:|---:|
| Grip07 | 8/18 | 8/18 | 7/18 |
| Grip08 | 13/18 | 9/18 | 8/18 |

Ở 1080×680 GUI 2, [ảnh F2 Grip07](review/scale-04b/regalia/armature/grip07/client/first.png) có chữ màu từ x=256 đến 821. Dự tính bề rộng 284 đơn vị GUI, cạnh phải bảo thủ x=826 sau khi tính bóng. Với Grip08, mép kiếm x=842, khoảng trống 16 px so với 17 px của khung mẫu trước đó. Khi thêm CD, ước tính lấn 30 px. Ở 1920×1080 GUI 2, ba khoảng trống là 206, 160 và 90 px. Khi thử client, ưu tiên giữ 1080×680 GUI 2 để đối chiếu màn hình cũ, chụp cả nhịp tay về vị trí nghỉ trong khi CD còn hiện. Không thay đổi thiết lập người chơi, định dạng HUD hoặc logic hồi chiêu.

[Kiểm chứng plugin và pack](review/scale-04b/regalia/armature/grip08/verified.json) · Maven offline đạt 1.504/1.504 ca trong 166 bộ, không bỏ qua ca nào. Đã đối chiếu 462 tệp đầu vào với bản sao biên dịch. R4Appearance.loadRegalia nhận Grip08 theo kích thước, SHA-256 và SHA-1, chặn gói giả cùng kích thước và hai kích thước lân cận. ArchiveLoadCheck dùng lớp từ JAR mới và đối chiếu từng byte qua HTTP 127.0.0.1 cho Grip08, Grip07, Grip06 và Slate. Đã xác minh 12 công thức T1 và 588 khóa ngoại hình. Kiểm tra này chưa xác nhận Minecraft nhận gói hay hiển thị đúng khi chạy.

Bản thử cô lập `.runtime_sandbox/m35_armature/grip08_verified/Sentinel-M3-Grip08-localhost-QA.zip` chứa đúng `plugins/AshenRPG.jar` và `plugins/AshenRPG/AshenRoyalRegalia.zip`. Dùng cùng cặp vì JAR Grip07 từ chối gói mới. Không cài vào production. Chưa thay đổi sandbox Grip07.

[So sánh tư thế](review/scale-04b/regalia/armature/grip08/comparison.png) · [Số đo](review/scale-04b/regalia/armature/grip08/analysis.json) · [Công cụ dựng lại](ui/royal/armature/grip08.py)

Chỉ đổi vị trí và góc xoay ở góc thứ nhất của Human Vanguard Greatsword T3 cho hai tay. So sánh nội dung ZIP xác nhận giữ nguyên F5, hình học, texture, giáp và các mẫu khác. Dựng lại hai lần từ Grip07 cho cùng SHA-256 `66f696d994b573e5ce8966e2046a26aede5b58ba3f73cf59d487bdeaaa0a7a21`. Chạy `python -B ui/royal/armature/grip08.py <Grip07.zip> <thư_mục_mới>` với Python thường, bật assertion.

Mô phỏng 1080×680, FOV 70°, vùng HUD cơ bản theo ảnh first.png ở GUI scale 2. Khoảng cách khi đứng từ chồng 37 px thành hở 17 px. Lấy 61 mẫu tay phải ở mỗi mức hạ tay cố định 0%, 60%, 100% theo phép tịnh tiến Y của glt trong client 1.21.4. Hai mức đầu đều không có khung trống. Ở 100%, số khung trống giảm từ 12 xuống 0 nhưng pha thấp nhất chỉ còn 164 pixel kiếm. Khung vàng biểu thị vùng chữ mẫu. Đây là các tổ hợp thử độc lập, chưa đo đường chuyển động theo tick, rung khi chạy, HUD mở rộng hoặc các tỉ lệ GUI khác trên client. Giữ Grip07 làm mốc đã chạy.

## M3 · Grip07 · 17/12/2026 · Paper và client PARTIAL

[Ảnh và đối soát Grip07](review/scale-04b/regalia/armature/grip07/client/README.md). Greatsword T3 dựng lên ở F5. Chắn tay kiếm chạm chữ Poise ở góc thứ nhất, có khung hình khi đánh không thấy kiếm. Đã xác nhận di chuyển, chưa xác nhận trọn nhịp vung khi chạy. Đã đóng phiên thử.

### Kết quả offline trước phiên Paper

[So sánh 12 dòng vũ khí](review/scale-04b/regalia/armature/grip07/compare.png) · [Hình học](review/scale-04b/regalia/armature/grip07/offline.json) · [JAR, pack và kiểm thử](review/scale-04b/regalia/armature/grip07/verified.json)

1.503/1.503 ca Maven đạt. Đã đối chiếu 12 công thức T1 trong JAR và 588 khóa ngoại hình theo tộc, vũ khí và bậc với bộ chọn, model và texture. Đã so từng byte qua HTTP localhost cho Grip07, Grip06 và Slate. Chỉ thay tư thế góc thứ nhất so với Grip06, giữ F5 và giáp. Paper và Minecraft Grip07 **NOT_RUN**, chưa xác nhận khi vung vũ khí hoặc đổi trang bị trong phiên.

[Giáp và phụ kiện Grip07](review/scale-04b/regalia/armature/grip07/gear.json) · Sáu công thức T1 còn lại khớp 1.176 khóa biểu tượng. Kiểm offline bằng JAR đã đóng gói, 7 tộc × 4 lớp × 2 giới tính × 7 bậc × 4 vị trí giáp. Cả 1.568 mẫu chọn đúng lớp khi revision khớp và từ chối revision cũ. Hai giới tính dùng chung 196 bộ với 392 texture thân và chân. Nhẫn, dây chuyền có biểu tượng riêng, không thêm lớp giáp F5. Phép kiểm chỉ xác minh khóa, tài nguyên và điều kiện chọn lớp trên dữ liệu tổng hợp. Chưa đo chuyển động, thao tác mặc/tháo, đổi bậc trực tiếp, packet hay góc nhìn người chơi khác.

[So sánh 5 thời điểm vung kiếm](review/scale-04b/regalia/armature/grip07/swing.png) · [Giới hạn mô phỏng](review/scale-04b/regalia/armature/grip07/swing.json) · [Hướng dẫn dựng lại](ui/royal/armature/GRIP07.md) · [Đối chiếu byte](review/scale-04b/regalia/armature/grip07/rebuild.json)

Bản bàn giao khớp 461 tệp trong `src` và `pom.xml` của lần đóng gói. Đối chiếu từng testcase trong Surefire XML cho kết quả 1.503 đạt, 0 lỗi, 0 bỏ qua. SHA-256 của hai tệp trong ZIP thử khớp JAR và pack đã kiểm. Pack dựng lại trong thư mục sạch trùng từng byte với Grip07.

Mô phỏng 147 mẫu kiếm × 2 tay × 61 thời điểm, khung 4:3 ở FOV 70°. Không phát hiện hộp bao nào nằm hoàn toàn ngoài khung. Phép đo không chứng minh mọi điểm trên kiếm đều hiện rõ, không bao gồm chuyển động camera khi chạy hoặc đổi đồ. Cần Đạt cho phép kiểm client sau khi xem ảnh. Giữ M3 và RELEASE HOLD.

## M3 · Grip06 · 17/12/2026

[So sánh hai tay, 7 tộc, 3 dòng kiếm, T1–T7](review/scale-04b/regalia/armature/grip06/index.html) · [Human T3](review/scale-04b/regalia/armature/grip06/vanilla.png) · [Hash và QA](review/scale-04b/regalia/armature/grip06/verified.json)

Grip04 → Grip06 chỉ thay góc cầm thứ nhất của 147 kiếm. Giữ F5 và giáp. Kiểm offline 294 tổ hợp, 588 ảnh. Minecraft Grip06 **NOT_RUN**. Chưa xác minh khi vung kiếm.

## KS · M3 · Nguồn nguyên liệu, đá nâng cấp và phiên kiểm Foundry

[Sổ tay bảy tầng](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/floor_crafting/README.md) · [Bảng tính HTML dùng offline](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/floor_crafting/index.html) · [Đối chiếu sau shutdown](review/scale-04b/ks/result.json)

- **Thiết kế M3** gồm 14 nguyên liệu thô, 2 nguồn quái thường mỗi tầng, tinh anh, Boss và lượt nhận đá riêng. Đề xuất tầng 7 rơi đá T6 cho bước T6 → T7. Chờ duyệt tỷ lệ, tên quái và cách cấp vào ví. Chưa triển khai loot M4 hoặc thay đổi cân bằng.
- **Offline** đã kiểm phép tính 7 tầng × 18 công thức, gồm bốn trạng thái số dư cho mỗi cặp. Đã sửa phần chọn chênh cấp tràn trên màn hình hẹp. [Kiểm tra Chrome offline](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/floor_crafting/verify_layout.py) ở 320, 360 và 1280 px đạt 126 lựa chọn mỗi độ rộng, 21 ảnh tải được, không còn tràn ngang ở vùng đã đo. Đá T7 có nhãn chỉ ghép.
- **Paper 1.21.4 · localhost · PARTIAL**. Một client vào bản sao KP ở cổng 25719. Server trả HTTP 200 cho pack Foundry, byte cache khớp ZIP. Client ghi nhận nạp lại tài nguyên. Computer Use ngắt kết nối. Owner hoãn kiểm giao diện. Chưa có F2 hoặc xác nhận hiển thị túi, mẫu rèn và Ghép đá T6. RC-19B vẫn mở.
- **Sau dừng sạch** mã 0, SQLite quick_check đạt. So từng hàng bảy bảng trong result.json với nguồn KP, gồm 9 instance và 74 dòng giao dịch. Chín stack đơn trong playerdata giữ đúng ID, ô, tier, độ bền, revision, material và model. PDC khớp owner, generation 1, template và revision trong DB. Không phát sinh giao dịch. SHA-256 log, DB và playerdata được lưu riêng. Chưa xác nhận đóng cửa sổ client.

**Mốc dừng trước M4 · RELEASE HOLD.**

## KR · M3 · Nguyên liệu và đá trong Lò Rèn

[Ảnh duyệt](ui/royal/smith_supplies.png) · [Hướng dẫn](review/scale-04b/kr/README.md) · [Đối chiếu JAR và pack](review/scale-04b/kr/archive.json) · [Kiểm thử](review/scale-04b/kr/tests.json)

Foundry bổ sung 14 hình nguyên liệu và 7 hình đá. Hai ô xem cho chế tạo và ghép đá, không thay đổi công thức. 18 công thức hiện dùng 11 nguyên liệu. 184/184 tập trung, 1.491/1.491 hồi quy offline. Không khởi động sandbox hay client. Chưa kiểm render hoặc tương tác trong game. RC-19B mở. RELEASE HOLD.

## KQ · M3 · Đối chiếu JAR và ba pack

[Kiểm chứng](review/scale-04b/kq/README.md) · [Kết quả tĩnh](review/scale-04b/kq/verification.json) · [Đăng nhập lại](review/scale-04b/kq/rejoin.json)

Đối chiếu 3.528 đầu vào từ JAR KP với 1.764 mẫu trong Sentinel. Giữ nguyên ba nhánh hình kỹ năng dùng chung vật liệu và đường dự phòng Vanilla. Phiên đăng nhập lại sau nâng bậc kết thúc trước khi xác nhận pack. Bảy bảng SQLite và chín vật phẩm khớp sau shutdown. Kiểm hình ảnh client nhận Sentinel vẫn NOT_RUN, RC-19B mở. RELEASE HOLD.

## KP · M3 · Sentinel trong Lò Rèn và túi đồ

[Phạm vi và hướng dẫn](review/scale-04b/kp/README.md) · [Thử nghiệm offline](review/scale-04b/kp/tests.json) · [Đăng nhập](review/scale-04b/kp/result.json) · [Nâng bậc](review/scale-04b/kp/upgrade.json) · [Pack tùy chọn](ui/royal/AshenRoyalSentinel.zip)

Đã tích hợp 1.176 biến thể trang bị cùng 588 mẫu vũ khí qua pack riêng, giữ Atelier cũ. Offline 181/181 tập trung và 1.488/1.488 hồi quy. Paper 232 localhost, Human Vanguard. Sáu thẻ Lò Rèn khớp sáu món T1. Mũ, nhẫn và dây chuyền lên T2 qua ba giao dịch. Chín instance nguyên vẹn. Kiểm chứng giao thức từ chối pack, chưa nghiệm thu hiển thị trên client nhận Sentinel hay giáp khi mặc. RC-19B còn mở. RELEASE HOLD.

## KM–KO · M3 · Ô 1 sau khi chết và thư viện Sentinel

- KM · Đã sửa trường hợp nhặt lại vũ khí rơi sau khi chết, bonus trở lại nhưng kiếm nằm ngoài ô 1. PaperWeapons chỉ di chuyển stack đang giữ sau khi xác minh receipt, revision và custody. Giữ nguyên nếu ô 1 có đồ thật hoặc con trỏ bận. Offline 281/281 tập trung và 1.485/1.485 hồi quy. [Rơi rồi nhặt](review/scale-04b/km/m3_km_return.json) · [Giữ đồ](review/scale-04b/km/m3_km_hold.json). Paper 232, chết do công cụ đặt HP về 0, đủ 9 instance, 7 món đang trang bị mỗi món −10 độ bền và +1 revision, 2 món cất giữ nguyên. Kiếm về ô 1 trong cả hai mẫu.
- KN · [Paper và playerdata](review/scale-04b/kn/result.json). Lượt đầu dừng ở bảng giới tính trước khi rèn. Trên bản sao đã dừng, bỏ plugin cấp fixture, dùng client giao thức localhost từ chối pack. Seraphim Ranger, High Elf Arcanist và Drakari Warden mỗi người rèn một món T1, cầm ô 8, dùng `/ashen equip`, xác minh đúng ID ở ô 1 và Core nhận đòn thường tương ứng. Chưa đo sát thương đích hay xem đồ họa của ba mẫu. Vanguard có bằng chứng riêng ở KL. Paper báo không lấy được khóa Yggdrasil trong sandbox offline. Không kiểm chứng xác thực online.
- KO · [Giáp và phụ kiện Sentinel](art/atelier_sentinel/README.md). 28 bộ × 7 bậc × 6 món. Đã kiểm tĩnh và xem ảnh mẫu. Chờ duyệt mỹ thuật. Chưa tích hợp trang bị mới vào client, chưa đánh giá hiệu năng.

SQLite V4 và RELEASE HOLD giữ nguyên. Chưa mở M4.

## KL · M3 · Ô 1 dùng chung với đòn thường

Cầm vũ khí thật ở ô 8 hoặc 9, dùng `/ashen equip`. Core chuyển món hợp lệ sang ô 1, chọn ô đó và dùng đòn thường của class khi bấm trái. Đổi món bằng cùng lệnh. Tháo bằng `/ashen unequip weapon`. Túi đầy vẫn đổi được nhờ ô vừa trống, nhưng tháo riêng cần chỗ. Người chơi đã trang bị từ phiên bản cũ có thể dùng lại lệnh để ghim món đang ở ô 8 hoặc 9.

[Đổi và restart](review/scale-04b/kl/result.json) · [Túi đầy](review/scale-04b/kl/full.json) · [Rèn và nâng](review/scale-04b/kk/result.json) · [Quy trình](review/scale-04b/kl/README.md)

JAR `80186F8ED86B6A317F8D9EB9C3F74148B3EF254167766817B4786A5BC1B0963B`. Offline 280/280 tập trung, 1484/1484 hồi quy. Paper 232 localhost, giao thức 769, Human Vanguard. Kiếm T3 giữ ô 1 sau restart với Power 23,76. Sau tháo về 10. Giữ 9 ID, revision, chủ và đời. Rèn độc lập Warhammer T1 → T7, 6 thành công, 5 trượt. Chưa kiểm lại bằng client đồ họa trên JAR KL, các class khác, chết và nhặt lại khi ghim. RELEASE HOLD.

## KJ · M3 · Ngoại hình vũ khí trong Lò Rèn và trên tay

[588 mẫu và hướng dẫn](art/atelier_evolution/README.md) · [Lò Rèn](review/scale-04b/kj/smith.png) · [Búa T7](review/scale-04b/kj/hammer-t7.png) · [Cầm T2](review/scale-04b/kj/held-t2.png) → [Cầm T3](review/scale-04b/kj/held-t3.png) · [Đối soát](review/scale-04b/kj/result.json)

Offline 60/60 tập trung, 1480/1480 hồi quy. Paper 232 localhost, một client 1.21.4 nhận Royal Atelier. Bản sao JW, Human Vanguard. Kiếm cũ ở ô 9 hiện [T2](review/scale-04b/kj/smith-t2.png). Lần [trượt](review/scale-04b/kj/miss.png) giữ T2, revision 1 → 2, Power 20,70. Lần [thành công](review/scale-04b/kj/success.png) hiện [T3](review/scale-04b/kj/smith-t3.png) ngay trong cùng phiên, revision 3, Power 23,76. Không đổi ô sau khi nâng. Mỗi lần dùng 400 vàng và 3 đá T2. Tắt sạch, đủ 9 ID, PDC khớp bản ghi đời 1, kiếm 140/140. Bản gốc không đổi.

Kiểm tra pack bao phủ 588 mã, hai đường chọn model cho từng mã. Client thực chỉ kiểm mẫu trên và thư viện KI. Chưa rèn mới trên KJ, chưa đo mọi tư thế hay kiểm client từ chối pack KJ. Búa T7 chiếm phần lớn cạnh phải ở góc nhìn thứ nhất. Chờ duyệt tỷ lệ. Không triển khai production.

## KG · M3 · Atelier 01 · Vũ khí theo tộc và class

[Ảnh so sánh](art/atelier_t1/preview/all.png) · [Bảy bảng và bốn góc xem mỗi tộc](art/atelier_t1/README.md) · [ZIP nguồn](art/Ashen_Atelier_T1_01.zip)

Bản T1 chờ duyệt. 7 tộc × 4 class × 3 loại. 84 JSON model có UV và texture riêng. Đã kiểm 84 mã và tham chiếu trong ZIP, 84 hình chiếu khác nhau, 77 vật liền khối và 7 cặp song đao. SHA-256 ZIP 683dae24e5cb39b6eea5249cc8f4363a37dbe056c1735b41697eee916c192464. Chưa tích hợp. Đây là 84 ngoại hình của 12 loại, không thêm 84 bộ chỉ số.

## KF · RC-19B · Đối chiếu tài sản

[Kiểm tra tĩnh](review/scale-04b/kf/inventory.py) · [Kết quả](review/scale-04b/kf/result.json)

Đối chiếu JAR KC với pack Compact của KD và cấu hình. Có 24 icon smith cho trang bị và rune, tất cả dùng minecraft:item/generated. Không có định nghĩa trùng trực tiếp 45 model-key hay lớp giáp Sentinel. Không có khóa nào trong 84 đường dẫn suy theo ví dụ hợp đồng cũ. Kiểm riêng 63 định nghĩa Human trong prototype_pack, 59 có elements, 4 dùng handheld. Không suy ra mapping theo tên. Ba ID Drive trong hợp đồng trả 404 với kết nối hiện tại, chưa xác nhận quyền truy cập hoặc nội dung. Chưa kết luận tệp bị xóa. RC-19B còn mở, custom worn armor HOLD. Chưa vào M4.

## KE · M3 · RC-19A · 45 biểu tượng Vanilla

[Ảnh F2](review/scale-04b/ke/vanilla.png) · [Đối chiếu từng ô](review/scale-04b/ke/result.json) · [Bảng thử riêng](review/scale-04b/ke/GalleryQA.java) · [Metadata JV](review/scale-04b/jv/result.json)

- PASS hiển thị mẫu không pack trên Minecraft 1.21.4 và Paper 232, JAR KC. Năm hàng trên là bảng QA chỉ xem. Từ ô 0 có 18 trang bị, 14 nguyên liệu, 7 đá và 6 rune. 45 mã khớp cấu hình, dùng 38 hình Vanilla khác nhau. Không có AIR hoặc ô tím đen. Một số món dùng chung hình, cần đọc tên để phân biệt. Bảng QA lấy tên và vật liệu của registry, không tạo instance, không mô phỏng lore.
- Đối chiếu lại 25 quan sát Paper JV của cùng Warhammer từ revision 0 đến 24. Tên và dòng tier khớp từ T1 tới T7. So sánh byte 485 class dự án giữa JV và KC, chỉ BlacksmithGui và BlacksmithGui$1 khác nhau. Đây là bằng chứng metadata lịch sử, chưa xác nhận trực quan từng tooltip trên KC.
- Tắt sạch, SQLite quick_check đạt, bảy bảng khớp nguồn, giữ 20.150 vàng và chín stack đúng ô, chủ, đời, revision. RC-19B chưa nghiệm thu. M4 chưa mở. RELEASE HOLD.

## KD · M3 · Kiểm tra Ghép đá và Rune trong Minecraft

[Biên bản và SHA-256](review/scale-04b/kd/result.json) · [Chọn T6](review/scale-04b/kd/tier.png) · [Giá ghép](review/scale-04b/kd/price.png) · [Búa T7](review/scale-04b/kd/weapon.png) · [Rune](review/scale-04b/kd/rune.png)

Paper 232 và client Java 1.21.4 trên localhost, JAR KC, Compact, 960×600, GUI scale 2. Sáu hình đá phân biệt được. Mặc định chọn 5 T1 → 1 T2. Đổi sang T6, tooltip xác nhận 5 T6 → 1 T7 với 100 vàng. Tab Rune hiện sáu biểu tượng, búa T7 có 3/3 Ruby, Aegis Diamond báo hết ô. Không xác nhận ghép hay khảm. Shift-click được đo riêng ở KB, không tính lại trên KC.

Sau khi đóng client và Paper (mã 0), SQLite quick_check đạt. So với bản nguồn JW, bảy bảng không đổi, 20.150 vàng và chín stack trong playerdata khớp ô, instance, chủ, đời và revision. Phạm vi RC-19A là các ảnh trên. Chưa duyệt mỹ thuật 3D. RELEASE HOLD.

## KC · M3 · Biểu tượng đá trong Lò Rèn

[Đối chiếu cấu hình và gói tin](review/scale-04b/kc/result.json) · [Tra ID bằng registry Paper](review/scale-04b/kc/StoneIds.java).

Trước đây sáu thẻ Ghép đá cùng dùng AMETHYST_SHARD. BlacksmithGui.renderFusionTab nay lấy placeholder của đá nguồn theo tier từ ItemRegistry. Giữ nguyên dự phòng khi thiếu định nghĩa, tỷ lệ 5:1, giá, điều kiện và thao tác giao dịch. Hai lượt biên dịch đầu dừng do vị trí file và khai báo IOException của test mới. Sau khi sửa, 32/32 tập trung, 1.477/1.477 hồi quy, không bỏ qua test.

- RC-19A tĩnh. Đã tra model và texture trong client 1.21.4 cho 14 nguyên liệu, 7 đá, 18 trang bị và 6 rune. Giáp chỉ xét nhánh mặc định không trim. Không xác nhận render 3D tùy chỉnh.
- Paper 232, JAR KC. Sáu thẻ ở ô 10–15 lần lượt gửi quartz, lapis_lazuli, emerald, amethyst_cluster, echo_shard và netherite_ingot. Tên ghép đúng từ T1 lên T2 tới T6 lên T7. Không bấm xác nhận. Bảy bảng dữ liệu và chín stack khớp sau shutdown sạch. Chưa kiểm trực quan bản KC. Các ảnh KA và KB thuộc JAR JS. RELEASE HOLD.

## KB · M3 · RC-14 và RC-19A trên client không pack

[Biên bản](review/scale-04b/kb/result.json) · [Plugin quan sát](review/scale-04b/kb/GuardQA.java) · [Bản vẽ T1](review/scale-04b/kb/recipe.png) · [Túi sau Esc](review/scale-04b/kb/inventory.png)

Đạt Shift-click ô 10 trên Minecraft Java 1.21.4. Paper 232 ghi SHIFT_LEFT, MOVE_TO_OTHER_INVENTORY, DENY tại tick 1235. Computer Use nhấp đúp cùng ô, DOUBLE_CLICK bị chặn với action NOTHING. Khi kéo từ búa ô 8 lên thẻ Chỉ số, Core từ chối PICKUP_ALL ngay tại ô 88. Esc đóng bảng với con trỏ rỗng. RC-14 đạt các thao tác này. Không có InventoryDragEvent với stack trên con trỏ trong mẫu đồ họa. [JP](review/scale-04b/jp/result.json) đo riêng sự kiện kéo bằng fixture và giao thức.

Từ chối Compact để kiểm dự phòng. Lò Rèn dùng lưới Vanilla, hiển thị Greatsword T1, chi phí 150 vàng, 4 Shard và 2 Core. Warhammer T7 hiện đúng 150/150, ba Ruby và sức mạnh 47. RC-19A PARTIAL vì mẫu chưa phủ hết vật liệu và tier. Không bấm rèn. Server dừng mã 0. Chín stack khớp trước và sau, bảy bảng được so sánh không đổi, còn 20.150 vàng. Không mở M4. RELEASE HOLD.

## KA · M3 · Kiểm chứng giao diện trực tiếp trên Minecraft 1.21.4

[Đối soát dữ liệu](review/scale-04b/ka/result.json) · Paper 232 localhost, Core JS, Panel JZ, pack Compact thực từ localhost. Client Scale04A offline 960 × 600, GUI scale 2. Một lần đăng nhập. Phần này cập nhật kết quả sau JZ.

- [Hồ sơ](review/scale-04b/ka/profile.png) và [Lò Rèn](review/scale-04b/ka/forge.png) hiện bảng lớn. Không còn lưới Inventory phía dưới hoặc dòng tài nguyên xuyên qua hai bên khi đứng yên. Thanh nhanh Vanilla vẫn mờ ở đáy. Không thấy tooltip búa trong vùng bị che. Chưa đo khung hình đầu.
- RC-13 PASS trong mẫu. [Warhammer](review/scale-04b/ka/warhammer.png) T7 COMMON, 150/150, ba Ruby STR +4, không ô hỏng, sức mạnh 47 khớp bridge sau admission. [Sentinel](review/scale-04b/ka/sentinel.png) hiện đủ 6/6 và ba mốc thưởng.
- RC-14 PARTIAL. Thử nhấp đúp và kéo từ thẻ búa sang ô trống, đóng bằng Esc. [Trước](review/scale-04b/ka/inventory.png) và [sau](review/scale-04b/ka/restored.png) đều thấy tooltip ô 8. Chưa xác minh Shift-click thật hoặc sự kiện kéo có stack trên con trỏ. Không suy từ ảnh này sang nghiệm thu model 3D.
- Paper dừng mã 0. SQLite quick_check đạt. Chín instance khớp playerdata trước và sau về vị trí, số lượng, chủ, đời và revision. Bảy bảng trong biên bản giữ nguyên, vàng 20.150. Không phát sinh giao dịch. RELEASE HOLD.

## JZ · Hồ sơ và Lò Rèn với Warhammer T7 · PARTIAL

Đã đối chiếu 485 lớp JAR JS với thư mục biên dịch, SHA-256 Core `B09A856A2177B042A6BD9EB0F39B014507F156D1045A5232C5E141B1C0E9D174`. [QA Panel](ui/royal/panel-view/README.md) đọc bản lưu JW có chín món. 9 × 36 × 3 = 972 phép kiểm bản sao ở các vị trí trong túi với ba cỡ menu. Kiểm hai biên ngoài và giữ metadata nguồn. Không thay logic Core hay Panel.

- [Thông báo nạp Compact giả lập](review/scale-04b/jz/synthetic.json). Paper 232, Hồ sơ → đóng → Lò Rèn → đóng → Hồ sơ → đóng. Cả ba gói đầu của menu đều chưa ẩn tooltip. Ở gói thứ hai, đủ 12 ô có vật phẩm được gắn cờ ẩn trên bản sao, 54 ô phía trên không đổi. 21 cập nhật kỹ năng trong khi mở bảng vẫn ẩn tooltip. Khi đóng, ô 8 trả đúng Warhammer T7 với metadata ban đầu.
- [Từ chối Compact](review/scale-04b/jz/declined.json). Không thấy cờ ẩn tooltip trong ba bảng. Cả hai phiên thoát sạch. Đối chiếu chín instance, chủ, đời và revision, ledger, số dư vật liệu và trang bị sau lưu. Không rèn hoặc cấp thêm.
- Giao thức 769 gửi trạng thái pack để đo phản hồi server. Không tải pack hoặc chạy client đồ họa. Còn phải đo lúc chuyển cảnh, tooltip trên ô 8, khả năng nhìn thấy túi và tương tác thực. Computer Use và Node REPL cùng báo Transport closed. M3 đang mở, chưa vào M4. RELEASE HOLD.

## M3 · Đối chiếu lịch sử trước phiên đồ họa KA

[Checklist gốc](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md) · [M2.1 và M2.2 đã đóng với ADM-03 PARTIAL](review/m2-close/README.md). M3 đang thực hiện. M4 chưa mở.

Bảng này ghi hành vi quan sát được trên từng bản. Phiên Paper dùng giao thức 769 kiểm được nội dung menu và giao dịch. Chỉ các ảnh chụp trong ứng dụng Minecraft mới xác nhận bố cục thực. Các mốc trước JS là bằng chứng lịch sử của đúng JAR ghi trong từng biên bản.

| RC | Kết quả đã kiểm | Giới hạn |
|---|---|---|
| 01–03 | [Mở Lò Rèn không pack](review/scale-04b/jj/result.json), [rèn Warhammer](review/scale-04b/jv/result.json), [Longbow thiếu tài nguyên](review/scale-04b/jk/result.json) | Mẫu nhân vật và công thức khác kịch bản Greatsword gốc |
| 04–06 | [T1 đến T7, bảo đảm sau chuỗi trượt và chặn vượt trần](review/scale-04b/jv/result.json) | Pity T6, chưa lặp fixture seed T2/T3 |
| 07–08 | [Giày hỏng](review/scale-04b/jm/result.json), [mũ đầy độ bền](review/scale-04b/jl.json) | Mẫu trang bị khác checklist |
| 09–10 | [Khảm, hỏng ô, sửa và lưu](review/scale-04b/jw/result.json), [ba loại rune](review/scale-04b/jx/result.json) | Warhammer, chưa đo trực quan |
| 11–12 | [Ghép đá 5:1 và giới hạn nguồn T6](review/scale-04b/jo/result.json) | Không có nút T7, không gửi yêu cầu giả |
| 13 | [T7, ba Ruby và Sentinel 6/6](review/scale-04b/jw/result.json) | Cần đọc tooltip trên màn hình |
| 14 | [Chặn chuyển đồ](review/scale-04b/jp/result.json) | PARTIAL, thiếu chuột thật và Esc |
| 15–16 | [Khác lớp](review/scale-04b/ju/result.json), [thưởng 2/4](review/scale-04b/jr/result.json), [6/6](review/scale-04b/js/result.json) | Chỉ trong các mẫu đã đo |
| 17–18, 22 | [Chết và rơi đồ](review/scale-04b/jt/m3_jt_drop.json), [giữ đồ](review/scale-04b/jt/m3_jt_keep.json), [restart](review/scale-04b/jt/restart.json) | Core trừ 10 điểm mỗi món, khác 10% ghi ở checklist. Không đổi cân bằng |
| 19A–B | [Ảnh cũ sau đăng nhập](review/scale-04b/ir/rejoin.png), [menu khi từ chối pack](review/scale-04b/jj/result.json) | 19A PARTIAL. 19B chưa nghiệm thu 3D. Không tự tích hợp model |
| 20–21 | [Chờ giao, restart, giao và restart lại](review/scale-04b/jy/result.json) | Shutdown sạch, chưa kết luận cho crash |
| 23 | [Hồ sơ trước và sau thay vũ khí](review/scale-04b/jv/result.json) | Đo dữ liệu trả về từ server |

**Phiên đồ họa tiếp theo** dùng bản sao sau restart JW, Warhammer T7 ba Ruby, chín instance, không rèn lại. Đối chiếu Hồ sơ, thanh kỹ năng, Lò Rèn, tooltip vũ khí và ba mốc thưởng. Kiểm thao tác kéo, Shift, nhấp đúp, Esc trên bản sao, đếm lại vật phẩm sau thoát. Computer Use mất kết nối trước khi mở client. Phiên mới NOT_RUN. Kiểm tra đồ họa không tự cấp phép cho 3D hoặc phát hành.

## JY · M3 · RC-20 và RC-21 · Túi đầy, giao sau đăng nhập và lưu lại

[Bằng chứng ba phiên](review/scale-04b/jy/result.json) · [BagQA chỉ trong phiên rèn](review/scale-04b/jy/BagQA.java). Paper 232, giao thức 769, cùng JAR JS. Ba lần shutdown sạch. Không dùng lệnh giao búa, không sửa SQLite, không rèn lại.

1. Đã cấp 180 vàng và nguyên liệu tầng 2/4 với số lượng 4/2 qua Core trên bản sao. Lấp 25 ô trống bằng đá. Cả 36 ô đều có đồ. Một lần rèn tạo giao dịch 76cd2884-d6d0-4bf6-94ac-4ec10ef89651, COMMITTED_PENDING_DELIVERY. Còn 0 vàng, 0/0 nguyên liệu. Tám instance cũ vẫn nguyên, chưa có búa trong playerdata.
2. Sau restart chỉ AshenRPG, lần đầu quan sát menu có đúng một búa tại ô 1, sáu biểu tượng kỹ năng và đủ 25 đá. Dọn đúng một đá bằng console. Búa chuyển sang ô 8 và thanh kỹ năng phục hồi đủ bảy ô. Khi thoát, cùng giao dịch đã DELIVERED, không có reservation treo.
3. Sau restart tiếp, một búa T1 tại ô 8, revision 0, 150/150. Cả chín instance khớp giữa hai lần lưu cuối, hai kiếm cũ còn nguyên. Ledger, vật liệu, số dư không đổi. Đạt trong mẫu restart sạch, chưa đo cửa sổ crash giữa giao và ACK, chưa xác nhận giao diện bằng mắt. RELEASE HOLD.

## JX và JW · M3 · RC-09, RC-10, RC-13 và RC-18

Hai bản sao độc lập từ JV, cùng JAR JS, chỉ AshenRPG. Các phép đo dùng giao thức 769 trên Paper 232. Không cộng gộp số dư hai nhánh.

- [JX · Ba lựa chọn](review/scale-04b/jx/result.json). Mỗi loại thử một lần. Ruby trượt, sửa ô rồi khảm Emerald và Diamond thành công. Vàng 22.600 → 20.700, revision 24 → 30. Hai lần mở ô, ba lần khảm và một lần sửa. Menu ghi VIT +4, DEF +4 và CRIT +1,5%. Hồ sơ cuối STR 38, VIT 58, DEF 63, CRIT 14%. Ruby thất bại không cộng STR.
- [JW · Giới hạn ô và restart](review/scale-04b/jw/result.json). Công cụ thử dùng chung biến cho chỉ số rune và kích thước gói nén nên cả bốn lần chọn đều là Ruby. Lần đầu trượt, ô hỏng được sửa với 500 vàng, ba lần sau thành công. Công cụ dừng ở cảnh báo hết ô trước khi bấm thêm. Paper thoát sạch. Đã tách hai biến cho JX.
- JW có 8 giao dịch, 22.600 → 20.150 vàng, revision 24 → 32. Sau restart không thêm giao dịch. Cả 9 stack khớp SQLite và playerdata về instance, chủ, đời và revision. STR hiển thị 38 → 51. Xem chỉ số hiện Warhammer T7 COMMON 150/150, 3/3 Ruby mỗi viên STR +4, không ô hỏng, bộ Sentinel 6/6 và thưởng 2/4/6.
- Đã đối chiếu checksum, request key, số dư và PDC lưu cuối phiên. RC-10 dùng Warhammer hỏng ô tự nhiên. RC-13 xác minh nội dung gói tin, còn thiếu đánh giá trực quan trên client. Không suy ra khả năng phục hồi sau crash.

## JV · M3 · RC-04, RC-05, RC-06 và RC-23

[Chuỗi giao dịch và hồ sơ](review/scale-04b/jv/result.json) · [TierQA](review/scale-04b/jv/TierQA.java). Paper 232, JAR JS, thao tác menu bằng giao thức 769. QA cấp tài nguyên qua Core trên bản sao, chọn ô cầm sau khi rèn và đọc Weapon Power. Giữ RNG tự nhiên.

Rèn Warhammer T1 với 180 vàng và 4/2 nguyên liệu tầng 2/4. Tổng 24 lần nâng, 6 thành công và 18 thất bại có commit. T6 trượt 10 lần rồi lên T7 ở lần bảo đảm tiếp theo. Đây là mẫu RC-05 ở T6, không thay thế fixture T2/T3 hay sửa kết luận RT-11 của JAR 04A.12. T7 chặn nâng thêm, còn 22.600 vàng, revision 24, độ bền 150/150. Weapon Power ở T1, T4, T7 lần lượt 20, 30,4 và 47. Đã đối chiếu hồ sơ khi có và khi tháo vũ khí cùng bộ Sentinel. RELEASE HOLD.

## JU · M3 · RC-15 · Vanguard cầm gậy Arcanist

[Đối chiếu trước và sau](review/scale-04b/ju/result.json) · [ClassQA](review/scale-04b/ju/ClassQA.java). Bản sao độc lập JS, Paper 232 và protocol 769. Cấp đúng 160 vàng, 3 nguyên liệu tầng 1 và 2 nguyên liệu tầng 2 qua API Core. Rèn Ashen Staff T1 qua menu một lần. Công cụ QA chuyển ô đang cầm sang ô 8 khi gậy tới và đọc kết quả bridge hiện hành bằng reflection. Không viết ô trang bị hoặc sửa PDC.

- RC-15 PASS trong mẫu này. Hai lần `/ashen equip` đều bị từ chối vì sai lớp. Khi kiếm T3 đang trang bị, giữ 23,76. Sau lệnh tháo kiếm chủ động, giữ mức tay không 10,0. Cả hai lần đều không cộng INT, WIS hay thay đổi các chỉ số hiển thị.
- 9 instance đúng chủ, đời và revision trong playerdata. Tám stack cũ giữ nguyên vị trí. Thêm duy nhất một giao dịch rèn đã giao. Sau shutdown không còn ô WEAPON đã đăng ký, sáu món Sentinel không đổi. Không đo đòn tấn công thực hay đồ họa. RELEASE HOLD.

## JT · M3 · Hao mòn và phục hồi cả bảy ô trang bị

Hai bản sao độc lập từ JS, cùng Paper 232, JAR JS và SQLite V4. [DropQA](review/scale-04b/jt/DropQA.java) gọi setHealth(0) một lần ở mỗi bản, hồi sinh và đưa người chơi tới vật rơi bằng teleport. Không ghi vào stack, SQLite hoặc PDC. Client giao thức 769 thao tác túi. Nguyên nhân chết trong receipt là UNKNOWN, không kiểm đòn đánh chí mạng tự nhiên.

- [Rơi đồ](review/scale-04b/jt/m3_jt_drop.json) · 8/8 mã thực thể và instance trùng giữa đất và sự kiện nhặt. Trước khi mặc lại, STR 23, VIT 20, DEF 17, RES 10. Sau khi mặc lại và đặt đúng phụ kiện, STR 34, VIT 47, DEF 58, RES 21.
- [Giữ đồ](review/scale-04b/jt/m3_jt_keep.json) · Không phát hiện thực thể rơi hay lượt nhặt RPG. Cả hai nhánh đều có một sự kiện chết, một biên nhận tổng và bảy biên nhận theo món khớp checksum. Mỗi món đang trang bị giảm 10 điểm, tăng 1 revision. Nhẫn và dây chuyền còn 90/100, kiếm T3 còn 100/140. Kiếm T2 dự phòng giữ 140/140 và revision 1.
- [Khởi động lại](review/scale-04b/jt/restart.json) · Dùng bản sao sau phục hồi nhánh rơi, chỉ nạp AshenRPG. Tám món giữ đúng ô và PDC, không thêm giao dịch. Hồ sơ, 6/6 và Weapon Power 23,76 khớp. Ba server tắt sạch.

RC-17 đạt phần hao mòn theo quy tắc hiện hành trừ 10 điểm. Checklist cũ ghi 10%, không dùng mẫu này để xác nhận mức phần trăm hay thử đến hỏng mọi món. Chưa kiểm thao tác đồ họa. RELEASE HOLD.

## JS · M3 · Nhẫn, dây chuyền và bộ Sentinel 6/6

[Biên nhận, hồ sơ, số dư, hash, kết quả offline](review/scale-04b/js/result.json) · [Công cụ cấp nguyên liệu trên bản sao](review/scale-04b/js/SentinelQA.java). Kết quả này thay giới hạn phụ kiện trong JB, JQ và JR cho bản JS. SQLite V4, Paper 232, client giao thức 769 trên localhost. RELEASE HOLD.

**Cách sử dụng** Đếm từ trái sang phải ở hàng ngay phía trên hotbar. Đặt nhẫn ở ô 8 rồi dùng `/ashen equip ring`. Đặt dây chuyền ở ô 9 rồi dùng `/ashen equip amulet`. Tôi chọn hai ô kho 34 và 35 do Vanilla không có ô trang sức riêng. Chuyển món ra ngoài để tháo. Đặt lại đúng instance đã đăng ký sẽ kích hoạt lại sau đối soát. Vật phẩm khác vẫn có thể dùng hai ô này.

| Mẫu Human Vanguard cấp 1, kiếm T3 | STR | VIT | DEF | CRIT | RES |
|---|---:|---:|---:|---:|---:|
| Giáp 4/6 | 30 | 33 | 58 | 5% | 16 |
| Thêm nhẫn 5/6 | 34 | 33 | 58 | 8% | 16 |
| Đủ bộ 6/6 | 34 | 47 | 58 | 13% | 21 |

- Lượt cấp tài nguyên dừng trước rèn do kiểm cache ngay sau khi cộng vàng. Xác nhận sau shutdown có 250 vàng và 2 đơn vị mỗi nguyên liệu tầng 04–07. Không cấp lại. Bỏ công cụ QA trên các bản sao tiếp theo. Rèn qua menu hai lần, 120 và 130 vàng, mỗi món một receipt DELIVERED. Không còn số dư fixture.
- RC-16 đạt trong mẫu giao thức Paper cùng JR. Tháo rồi đặt lại dây chuyền trả đúng hai hàng cuối. Sao chép sau shutdown sạch, khởi động lại cùng JAR. Hồ sơ 6/6 khớp trước thoát, HP 346/700, Weapon Power 23,76. Lò Rèn hiện bảy món và cả ba mốc thưởng. Tám instance vật lý khớp, gồm hai kiếm cũ. Không thêm giao dịch khi đăng ký, chuyển ô hay vào lại.
- 179/179 tập trung, 1.476/1.476 hồi quy. Bổ sung 8 biến thể về mở phiên, khôi phục revision và thứ tự nâng cấp với hao mòn khi chết. Lượt đầu có hai lỗi kiểm thử do giả định mọi món mặc đều ngoài túi. Giữ kiểm tra giáp, xác minh riêng phụ kiện không được dùng làm vũ khí. Ba ca đổi tên theo lệnh mới.
- Chưa kiểm giao diện thực bằng client đồ họa, rơi và nhặt lại phụ kiện khi chết trên Paper hay RC-23 đủ T1/T4/T7 trong game. Không kết luận hoàn thành toàn bộ M3.

## JR · M3 · RC-16 và RC-23 · Đối chiếu thưởng bộ Sentinel

[Hồ sơ Paper và phép tính](review/scale-04b/jr/result.json) · [Kết quả offline](review/scale-04b/jr/offline.json). JAR JQ giữ nguyên. Không thay mã chính, công thức hoặc SQLite V4.

Paper 232 localhost, client giao thức 769. Human Vanguard cấp 1, Đại kiếm T3, giáp T1 thường. Tháo mũ, giáp ngực, quần rồi mặc lại theo thứ tự ngược. Cả 42 giá trị làm tròn từ 7 lần chạy `/ashen profile` khớp tính độc lập. Các mốc lặp lại có cùng số liệu.

| Món đang mặc | STR | VIT | AGI | DEF | CRIT | RES |
|---|---:|---:|---:|---:|---:|---:|
| Giày | 23 | 20 | 14 | 22 | 5% | 10 |
| Thêm quần | 23 | 24 | 16 | 41 | 5% | 10 |
| Thêm giáp ngực | 23 | 30 | 16 | 52 | 5% | 10 |
| Thêm mũ | 30 | 33 | 16 | 58 | 5% | 16 |

Sau shutdown mã 0, sáu stack giữ đúng ô, instance, chủ, đời, độ bền và revision. Không có giao dịch mới. Offline đạt 156/156 tập trung và 1.468/1.468 hồi quy. Ca mới đo năm chỉ số và bốn trần tài nguyên khi đổi kiếm T1/T4/T7 trên bộ sáu món, xem trước, tháo kiếm và thử dây chuyền hỏng rồi nguyên vẹn.

RC-16 và RC-23 PARTIAL. Mốc 6 mới xác minh trong Core. Paper chưa hỗ trợ đăng ký nhẫn và dây chuyền, chưa có phép đo trên client đồ họa với bộ sáu món.

## JQ · M3 · RC-13 · Thưởng bộ trong Xem chỉ số

[Bảng chỉ số Paper và kết quả kiểm thử](review/scale-04b/jq/result.json). Thưởng hiện hành lấy từ trang bị có hiệu lực, loại món hỏng, sai chủ hoặc sai đời. Mỗi dòng ghi riêng phần cộng thêm của mốc đó. Không sửa cân bằng.

- Offline 155/155 tập trung, 1.467/1.467 hồi quy, giữ 1.465 ca trước. Hai ca mới kiểm từng mốc với kiếm T7 và loại mũ hỏng. Đã sửa lỗi tham chiếu biến cục bộ ở lần biên dịch test đầu. 485 lớp khớp JAR.
- Paper 232, protocol 769 trên localhost. Đại kiếm T3, Sentinel 4/6. Mốc 2 cộng VIT 4 và DEF 8, mốc 4 cộng STR 6 và RES 6. Mốc 6 ghi chưa đủ. Cả sáu instance giữ nguyên ô, chủ, đời và revision. Không phát sinh giao dịch, server thoát mã 0.
- RC-13 PARTIAL. Còn thiếu mẫu T7 trên client đồ họa với rune và phụ kiện thực tế. Không suy ra RC-16 từ tooltip.

## JP · M3 · RC-14 · Bảo vệ túi đồ tại Lò Rèn

[Biên bản Paper và mã băm](review/scale-04b/jp/result.json) · [Fixture con trỏ](review/scale-04b/jp/GuardQA.java). Paper 232 từ chối Shift, phím số và nhấp đúp tại ô 40. Nhấp đúp có action NOTHING. Kéo bị từ chối tại ô 55–56, ô 40 đã có đồ nên không xuất hiện trong sự kiện kéo. Bốn đá cuội vẫn trên con trỏ ở tick sau, sau đóng menu lưu đúng bốn ở ô 7 (đếm từ 0). Sáu trang bị chỉ đổi lore, ledger không đổi. RC-14 PARTIAL vì dùng protocol 769, chưa kiểm thao tác chuột và Esc bằng client đồ họa.

## JO · M3 · Khảm Ruby, đăng nhập lại và ghép đá

[Menu, giao dịch và dữ liệu hai lượt](review/scale-04b/jo/result.json) · Paper 232, JAR JN, protocol 769 localhost, không có đồ họa. Bản sao dữ liệu, chỉ cấp tài nguyên thử qua API nghiệp vụ. Không sửa SQL, RNG hay PDC.

- RC-09 đạt nhánh thành công. [RubyQA](review/scale-04b/jo/RubyQA.java) cấp 550 vàng. Thao tác menu mở ô 250 vàng và khảm Crimson Ruby 300 vàng một lần với xác suất 75%. PDC và SQLite 5 → 6 → 7. Đại kiếm T3 giữ 110/140, Weapon Power 23,76. Một Ruby gốc STR +4, STR cuối 30,1504 → 34,6304. Sau restart không cộng trùng. Nhánh thất bại và RC-10 sửa ô hỏng chưa kiểm trên Paper.
- RC-11 đạt T1 → T2. [FusionQA](review/scale-04b/jo/FusionQA.java) cấp 5 đá T1 và 100 vàng. Một lần xác nhận, còn 0 đá T1, 1 đá T2 và 0 vàng. Không đổi hàng trang bị. Ledger 25 → 27 → 28, đủ ba checksum và đúng đời 1.
- RC-12 đạt phần hiển thị lựa chọn qua giao thức. Sáu cấp nguồn T1–T6, không có T7 để chọn. Không giả lập thao tác T7. Cả hai phiên tắt sạch, SQLite quick_check đạt. Không suy từ dữ liệu giao thức sang nghiệm thu trực quan.

## JN · M3 · Giá sửa ngay trên thẻ trang bị trong Lò Rèn

[Kiểm thử và nội dung menu](review/scale-04b/jn.json) · Đạt 153/153 tập trung, 1.465/1.465 hồi quy, giữ 1.463 ca cũ. Khớp 485 lớp với JAR. Thẻ vũ khí và giáp trong Lò Rèn hiện trạng thái chọn thay cho lệnh mặc lại. Giữ nguyên cảnh báo đồ hỏng và hướng dẫn trên vật phẩm thật. Giá lấy từ cấu hình hiện hành.

Bản sao m22_cc04, chỉ AshenRPG, Paper 232 localhost, không pack. Cả năm thẻ có giá. Chọn giày ô 14, thẻ và nút sửa đều báo 50 vàng cho 90/110, chỉ giày đổi sang “Đang chọn”. Không bấm trả tiền. Đối chiếu sau thoát, không có giao dịch mới, sáu PDC khớp SQLite và vị trí giữ nguyên. Không chấm hiển thị trực quan từ dữ liệu giao thức. JM kiểm nhánh trả tiền trên JAR trước. RELEASE HOLD.

## JM · M3 · RC-07 sửa giày hỏng và đăng nhập lại

[Biên nhận và đối soát](review/scale-04b/jm/result.json) · PASS trong mẫu Paper 232, giao thức 769 không có đồ họa. [Công cụ QA](review/scale-04b/jm/RepairQA.java) trên bản sao m22_cc04 tạo chín lần chết bằng API Paper với keepInventory, tự hồi sinh và kiểm từng bước xuống 0/110. 45 biên nhận hao mòn từng món khớp 9 lần chết. Chỉ cấp 230 vàng một lần qua CharacterManager.creditGoldAsync cho A đời 1. Cấu hình hiện hành dùng 10 + 110 × 2, chưa phê duyệt cân bằng kinh tế.

Thao tác menu 2 → 14 → 40, giao dịch sửa duy nhất đưa giày 0/110 → 110/110, revision 11 → 12, vàng 230 → 0. AGI 12 → 16, DEF 52,89 → 57,81. Tất cả chỉ số trở về trước khi giày hỏng. SQLite và PDC khớp sáu instance. Khởi động lại trên bản sao không có plugin QA, hồ sơ hiển thị 16 AGI và 58 DEF làm tròn, ledger giữ 89 hàng, giày vẫn 110/110. Cả hai Paper thoát 0. Chưa nghiệm thu giao diện client. Tooltip menu vẫn hướng dẫn trang bị lại món đã mặc.

## JL · M3 · Từ chối sửa trang bị còn nguyên độ bền

[Đối chiếu RC-08](review/scale-04b/jl.json) · PASS hành vi Paper, chưa kiểm trực quan. QARanger đăng nhập bản sao IL bằng giao thức 769, từ chối pack, mở Lò Rèn. Chọn Sửa chữa ở ô 2, mũ Sentinel T1 ở ô 10, xác nhận một lần ở ô 40 sau khi kiểm đúng 120/120. Server trả “Độ bền đã đầy.” Không chuyển yêu cầu đến dịch vụ sửa chữa.

Vàng 50 → 50. Đối chiếu toàn bộ 26 giao dịch, 7 instance, liên kết trang bị, số dư nguyên liệu, pity, đời nhân vật và lịch sử migration không đổi. Inventory NBT chỉ khác lore mũ ô 103, từ nhãn slot cũ sang mô tả chi tiết VIT +3 và DEF +5. Owner, generation 1, revision 0 và instance giữ nguyên. SQLite quick_check đạt, Paper thoát 0. Chưa chứng minh nhánh sửa thành công RC-07.

## M2.1 và M2.2 · Đối chiếu cuối trên SQLite V4

[Báo cáo và dữ liệu](review/m2-close/README.md) · 8/8 giá trị tài nguyên khớp sau restart. Ma trận 37/38 PASS trong phạm vi mẫu. Owner đã duyệt đóng M2.1 và M2.2 với ADM-03 PARTIAL. Chuyển sang M3. RELEASE HOLD.

## JK · Ranger chọn Longbow và xác nhận khi thiếu tài nguyên

[Phiên Paper 232](review/scale-04b/jk/result.json) dùng bản sao IR, Core `e573283`, giao thức 769 trên localhost và từ chối pack. Không mở client đồ họa. Chọn Longbow ô 16 rồi bấm đe ô 40 đúng một lần. Bảng trước và sau, cùng lệnh xem giá, đều báo thiếu 1 Shard, 2 Core và 105 vàng.

Core từ chối vì thiếu nguyên liệu A. Không dùng kết quả này làm bằng chứng riêng cho nhánh chỉ thiếu vàng. Sau thoát, số dư 50 vàng, 2 Shard và 0 Core giữ nguyên. Đối chiếu 26 giao dịch, 7 instance và mũ duy nhất tại ô 8, cùng PDC. Hồ sơ chỉ đổi thời gian cập nhật. Paper dừng sạch. Chưa kiểm trực quan và chưa rèn thành công Longbow trên Paper. RELEASE HOLD.

## JJ · Hồ sơ và Lò Rèn khi từ chối pack trong phiên đăng nhập Paper

Một phiên Scale04A trên bản sao IR qua giao thức 769, localhost, Paper 232, Core `e573283`. Kết nối thử không có giao diện đồ họa. Đã gửi từ chối Compact, nhận dữ liệu từ ba lệnh thật và đóng hai menu. Không phát sự kiện thay cho lệnh, không giao dịch.

- `/ashen profile` gửi show_text khớp ô 40 của `/ashen profile gui`. Ống nhòm xem T3 không có PDC. Sức mạnh 23,76 khớp sau xác minh, STR +7,92 và VIT +3,96. Bản sao này có revision 5, độ bền 110/140, khác mẫu IX.
- `/ashen blacksmith` gợi ý Greatsword T1 tại ô 10 với đúng mã công thức. Không có model ashen trong hai bảng. Hai kiếm thật ở ô 9 và 12 của playerdata, mỗi mã một bản. Cả sáu món giữ nguyên vị trí và PDC sau thoát.
- Đối chiếu 7 instance, 26 giao dịch, trang bị, số dư, tài nguyên và đời nhân vật. Chỉ thời điểm cập nhật hồ sơ thay đổi trong các bảng đã so. Paper thoát mã 0. Lỗi lấy khóa công khai do DNS chỉ cho localhost. Không kiểm xác thực online.
- [Kết quả và hash](review/scale-04b/jj/result.json) · [Giải mã bản ghi](review/scale-04b/jj/decode.py). Bản ghi thô giữ trong sandbox. Chưa xác minh rê chuột, bố cục, thao tác nhấp hoặc pack được chấp nhận. RELEASE HOLD.

## JI · Xem vũ khí đang trang bị từ hồ sơ cá nhân

Gõ `/ashen profile`, mở chat và rê chuột lên tên vũ khí để xem chỉ số tại lúc mở hồ sơ. Lệnh không gắn thao tác khi nhấp. Nếu dùng giao diện cơ bản `/ashen profile gui`, rê lên ống nhòm giữa hai ô chỉ số. Bảng chân dung lớn giữ bố cục cũ. Dùng lại lệnh để lấy trạng thái mới.

- Chỉ hiện khi có bằng chứng vũ khí trong phiên, đúng chủ, đời và revision. Không lấy chỉ số từ vật phẩm đang cầm hoặc dự báo nâng bậc. Không thêm dòng này vào hồ sơ quản trị.
- [Dữ liệu kiểm tra](review/scale-04b/ji/result.json) · [Bộ đo](review/scale-04b/ji/ProfileProbe.java). Offline 151/151 và hồi quy 1.463/1.463. Paper đọc bản sao IX. T2 có sức mạnh 20,7 và độ bền 140/140. T3 có sức mạnh 23,76 và độ bền 130/140. Ô xem không mang PDC, không xuất hiện trước khi trang bị hoặc sau khi tháo trong phép thử.
- Kiểm dữ liệu ItemStack và nội dung chat trên Paper với bộ trang bị tách riêng, mô phỏng bước xác nhận quyền giữ. Chưa kiểm người chơi đăng nhập, lệnh thật hay hình ảnh trên client. RELEASE HOLD.

## JH · Gợi ý bản vẽ theo lớp trong Lò Rèn

Khi chưa chọn món, bản vẽ vũ khí Tầng 1 phù hợp với lớp phát sáng và có dấu ★ trên bảng chỉ số. Rê lên đe để xem tên và giá gợi ý. Khi chọn món khác, ánh sáng chuyển theo lựa chọn. Gợi ý không tự chọn, không giữ chỗ, không trừ phí. Nhân vật chưa chọn lớp không có gợi ý. Mỗi nguyên liệu ghi tầng theo cấu hình, chưa xác nhận quái nào rơi nguyên liệu.

- [Kết quả](review/scale-04b/jh/result.json) · [Bộ đo](review/scale-04b/jh/GuideProbe.java). Offline 139/139 tập trung, 1.462/1.462 hồi quy.
- Paper 1.21.4 trên localhost, menu tách riêng. 190 trạng thái gồm 5 trạng thái lớp × 19 lựa chọn × 2 chế độ model. 3.420 lượt kiểm thẻ, đối chiếu mã thao tác, model, cờ phát sáng và nội dung. SQLite và playerdata khớp trước và sau.
- Chưa kiểm hình ảnh, nhấp chuột hoặc giao dịch qua client ở mốc này. Giá và phần thưởng giữ nguyên. RELEASE HOLD.

## JG · Vũ khí đầu tiên cho cả bảy tộc và bốn lớp

[28/28 ca SQLite V4](review/scale-04b/jg/result.json) · [Mã kiểm thử](src/test/java/com/ashenrealms/rpg/database/FirstWeaponJourneyTest.java) · 138/138 tập trung · 1.461/1.461 hồi quy, không bỏ qua ca cũ.

| Lớp | Vũ khí T1 | Thiếu khi có 150 vàng | Sức mạnh sau trang bị | Chỉ số cộng thêm |
|---|---|---:|---:|---|
| Vanguard | Greatsword | 0 | 18 | STR +6, VIT +3 |
| Arcanist | Staff | 10 | 16 | INT +7, WIS +3 |
| Ranger | Longbow | 5 | 16 | DEX +6, CRIT +3% |
| Warden | Tower Mace | 15 | 15 | WIS +5, VIT +4 |

Mỗi ca bắt đầu với 4 Shard và 2 Core. Trong 21 ca thiếu vàng, giao dịch bị từ chối, không mất nguyên liệu, không tạo vật phẩm hoặc hàng giao dịch. Chỉ dữ liệu thử mới được bù đúng phần thiếu. Cả 28 ca rèn thành công khi đủ chi phí. Gửi lại mã giao dịch không gọi giao lần hai. Sau khi mở lại SQLite, vật phẩm chưa tự trang bị. Trang bị đúng món cho chỉ số trên, tháo ra thì hết bonus.

Callback giao và bằng chứng cầm đồ được mô phỏng. Chưa kiểm túi thật, thao tác GUI hoặc khởi động lại Paper trong lượt này. Nguồn vàng cho ba lớp còn thiếu vẫn chờ quyết định. Không đổi kinh tế hoặc công thức. RELEASE HOLD.

## JF · Bảng chỉ số khi đăng nhập

Khi có nhiều món trong túi cần làm mới, Core đọc lịch sử đã giao một lần cho nhóm đó. Từng món vẫn phải khớp chủ, đời, phiên, ô, revision và biên nhận. Không giữ kết quả qua phiên. Việc trang bị vẫn kiểm riêng.

[SQLite V4 offline](review/scale-04b/jf/result.json) đạt 110/110 tập trung và 1.433/1.433 hồi quy. Hai kiếm hợp lệ dùng một truy vấn lịch sử. Lần đọc mới thấy biên nhận trùng của một kiếm thì chỉ bỏ qua kiếm đó. Chưa đo độ trễ đăng nhập, tải 100 người hoặc hiển thị trên client cho thay đổi này.

Xem [mẫu bảng vũ khí](review/scale-04b/iw/preview.html), [so sánh nâng cấp](review/scale-04b/ja/preview.html) và [dữ liệu hai kiếm đã kiểm trên Paper](review/scale-04b/ix/result.json). HTML là bản xem trước, không phải ảnh chụp trong game.

## JE · Kiểm tra vật phẩm trước và sau khi Lò Rèn giao đồ

- Khi có hai bản cùng mã, sai chủ, sai đời, sai revision hoặc vật phẩm trên con trỏ, trong rương Ender hay khung trên của menu, Lò Rèn giữ giao dịch chờ đối soát. Không giao thêm hoặc xác nhận dựa trên bản mơ hồ.
- Offline đạt 104/104 và hồi quy 1.432/1.432. [Bằng chứng Paper](review/scale-04b/je/result.json) dùng mũ T1 từ bản sao playerdata. Lần đầu thiếu kết nối khi ghi ô chế tạo. Lần sau dùng menu rương trong bộ nhớ, kiểm 15 tình huống và dừng sạch.
- Chỉ kiểm ô trực tiếp. Chưa kiểm vật phẩm lồng, đồ rơi, giao nhận qua client và xác nhận giao dịch thực trong lượt này. RELEASE HOLD.

## JD · Số dư trên nút rèn T1

[Kiểm tra Paper](review/scale-04b/jd/result.json) · [Mã kiểm tra](review/scale-04b/jd/PriceProbe.java) · [Kiểm thử SQLite](src/test/java/com/ashenrealms/rpg/gui/CraftingCostTest.java)

Sau khi chọn mẫu, rê chuột lên nút rèn để xem vàng và hai nguyên liệu đang có, cần và còn thiếu. Dữ liệu được đọc từ một truy vấn SQLite ngoài luồng chính. Chưa lấy được số dư thì giữ giá và ghi rõ tình trạng. Mỗi menu chỉ chờ một truy vấn tại một thời điểm. Đổi mẫu, đổi tab hoặc bắt đầu giao dịch làm kết quả cũ hết hiệu lực. Bấm nút vẫn thực hiện yêu cầu rèn, Core kiểm lại số dư và không giữ chỗ trước.

Offline 99/99 tập trung, 1.431/1.431 hồi quy, gồm đổi A → B → A, chuyển tab và đọc lại sau giao dịch. Paper 108/108 trường hợp trên inventory tách riêng, 18 công thức × 3 trạng thái số dư thử × 2 chế độ model. 53 ô còn lại không đổi khi cập nhật nút xác nhận. DB và playerdata sandbox khớp trước/sau. Chưa quan sát callback với người chơi online hoặc rê chuột trong client. RELEASE HOLD.

## JC · Đối chiếu biên nhận rèn trước giao

[Kết quả SQLite và mã băm](review/scale-04b/jc.json) · [Kiểm thử](src/test/java/com/ashenrealms/rpg/database/GenerationIdentityTest.java)

Lò Rèn kiểm bản ghi CRAFT_T1 với nội dung biên nhận chuẩn và instance T1 mới trước khi giữ lượt giao và trước ACK. Áp dụng cho rèn và nhận lại. Món phải đúng chủ, đời, mẫu, revision, độ hiếm, độ bền đầy theo mẫu, chưa mở ô và chưa khảm. Không tính lại giá bằng công thức hiện tại. Nếu thông tin sai ngay từ đầu, giữ pending để đối soát. Nếu mẫu thay đổi độ bền tối đa giữa lúc trả tiền và nhận đồ, cũng giữ pending. Giao dịch đã giao không cấp lại. Không thay schema hoặc sửa lịch sử.

Offline 93/93 tập trung, 1.428/1.428 hồi quy. Bảy mẫu checksum hợp lệ nhưng sai độ hiếm, bậc, mã công thức, trùng hoặc thiếu trường, hao độ bền hoặc mở ô đều không gọi giao sau khi mở lại DB. Ca công thức Greatsword T1 có một instance, trừ phí một lần và ACK một lần sau khi callback báo chưa giao. Callback thử không chứng minh inventory Paper. Đọc hai bản sao IX/JB cho thấy 9 biên nhận đã giao thuộc 7 instance có đúng định dạng. Không phát lại giao dịch. Paper và client chưa chạy với thay đổi JC. RELEASE HOLD.

## JB · Bảng giáp và giới hạn phụ kiện

[Đối chiếu mũ QARanger](review/scale-04b/jb/result.json) · [Mã kiểm tra](review/scale-04b/jb/ArmorProbe.java)

Bốn món giáp có nhãn tiếng Việt, chỉ số gốc, độ bền RPG, rune và lệnh trang bị theo ô. Khi hỏng, nhãn cảnh báo sửa chữa. Nhãn cũ chỉ được thay tại bước kiểm chứng vật phẩm, giữ tên riêng và ghi chú bổ sung. Lệnh trang bị phụ kiện chưa có trên Paper, nên công thức nhẫn và dây chuyền ghi rõ giới hạn trước khi rèn.

Offline đạt 63/63 tập trung, 1.426/1.426 hồi quy. Đã kiểm đúng ô, sai ô, phiên cũ, revision cũ, tên riêng và ghi chú qua hỏng và sửa. Paper đọc bản sao playerdata IR ô 8 và SQLite chỉ đọc. Mũ T1 revision 0 hiển thị VIT +3, DEF +5, độ bền 120/120. Dữ liệu tùy chỉnh giữ nguyên sau khi đọc lại, cập nhật lần hai không yêu cầu ghi thêm. SHA-256 DB và playerdata khớp nguồn. Chưa kiểm đăng nhập thật và rê chuột với JAR này. Ba ô giáp còn lại chỉ kiểm offline. RELEASE HOLD.

## JA · So sánh trước khi nâng bậc

[Bản xem trước tương tác](review/scale-04b/ja/preview.html) · [Bằng chứng Paper](review/scale-04b/ja/result.json) · [Công cụ kiểm tra](review/scale-04b/ja/TierProbe.java)

Chọn trang bị rồi xem nút nâng bậc. Bảng hiển thị chỉ số gốc trước và sau nếu thành công, tách riêng sức mạnh vũ khí, giữ đơn vị % cho CRIT. Ví dụ đại kiếm Common T2 → T3 có sức mạnh 20,7 → 23,76, STR 6,9 → 7,92 và VIT 3,45 → 3,96. Theo cấu hình thử, phí 400 vàng và 3 đá T2, tỉ lệ cơ bản 70%. Không dự báo xác suất riêng của nhân vật. Bảng báo nếu trang bị vẫn hỏng và dừng ở T7. Không thay đổi công thức, giao dịch hay quy tắc tích lũy số lần trượt.

Offline 54/54 tập trung, 1.424/1.424 hồi quy. Paper 1.21.4 dựng 756 trường hợp trên inventory tách riêng (18 mẫu × 6 độ hiếm × 7 bậc), đối chiếu hai chế độ model. Gồm 648 chuyển bậc và 108 trạng thái tối đa. Bản HTML chứa nội dung đọc lại từ vật phẩm nút xác nhận. Đã kiểm văn bản và tràn ngang của cả 756 lựa chọn ở 500, 725 và 1264 px. Chưa kiểm rê chuột trực tiếp trong Minecraft. Không thực hiện nâng cấp, DB và playerdata thử khớp trước/sau. RELEASE HOLD.

## IZ · Xem trước khi khảm tại Lò Rèn

[Log và SHA-256](review/scale-04b/iz/result.json) · [Mã kiểm tra](review/scale-04b/iz/ForgeProbe.java)

Rê chuột lên một trong sáu rune để xem chỉ số cấp 1. Khi chưa chọn món, hiển thị chỉ số gốc. Khi chọn trang bị, hiển thị giá trị nếu thành công theo độ hiếm. Nút xác nhận phân biệt mở, sửa và khảm. Giá, xác suất và cảnh báo vẫn theo cấu hình. Không thay đổi giao dịch hoặc cân bằng.

Offline 52/52 tập trung, 1.422/1.422 hồi quy. Paper 1.21.4 kiểm 60/60 biểu tượng qua 10 lần dựng menu bằng hàm thật trên inventory tách riêng. Năm trạng thái gồm chưa chọn, mở ô, sửa ô, khảm và lựa chọn cũ sai revision. Hai chế độ bật/tắt model cho cùng nội dung nút. Ví dụ Diamond cấp 1 trên Greatsword Rare có DEF +4,72 và CRIT +1,77% nếu thành công. Chi phí thử 300 vàng, tỷ lệ 75%, thất bại mất phí và hỏng một ô. Đổi revision yêu cầu chọn lại.

Trang bị thử chỉ ở bộ nhớ. DB và playerdata sandbox khớp trước/sau. Chưa kiểm rê chuột trên client, tải pack hay khảm thật. RELEASE HOLD.

## IY · Chỉ số từng rune trên vũ khí

Bảng trong túi và Lò Rèn dùng chung cách đọc cấp và hệ số hiếm với EquipmentStatProvider. Từng dòng ghi ô, loại, cấp và phần cộng riêng. Ví dụ với vũ khí Rare, Ruby cấp 2 cho STR +9,44 và Diamond cấp 1 cho DEF +4,72 cùng CRIT +1,77%. Đây là dữ liệu thử tổng hợp, không phải rune trên hai kiếm IX. Rune chưa biết chỉ hiện “Chưa xác định”. Món hỏng vẫn ghi số ô và cảnh báo, ẩn dòng cộng thêm.

Offline đạt 44/44 tập trung và 1.420/1.420 hồi quy, 0 bỏ qua. Đối chiếu XML giữ đủ 1.419 ca IW. Ca mới WeaponTooltipTest.socketDetailsFollowLevelRarityAndDurabilityWithoutCountingTwice kiểm thay rune, sai revision, hỏng, sửa, tên và ghi chú riêng. RELEASE HOLD.

## IX · Hai đại kiếm đã lưu

[Bảng xem trước](review/scale-04b/ix/preview.html) · [Kết quả và SHA-256](review/scale-04b/ix/result.json) · [Công cụ kiểm tra](review/scale-04b/ix/SavedProbe.java)

Paper 1.21.4 đã đọc bản sao playerdata và SQLite chỉ đọc của SCALE-04A.12. Cả hai nhãn cũ hai dòng đã chuyển thành bảng bảy dòng trong bộ nhớ, giữ nguyên dữ liệu tùy chỉnh sau khi tuần tự hóa và đọc lại. Lần gọi cập nhật tiếp theo không yêu cầu ghi thêm.

| Ô trên thanh nhanh | Bậc | Revision | Sức mạnh | STR | VIT | Độ bền RPG |
|---|---|---|---|---|---|---|
| 8 | T2 | 1 | 20,7 | +6,9 | +3,45 | 140/140 |
| 9 | T3 | 3 | 23,76 | +7,92 | +3,96 | 130/140 |

Hai tệp sao chép vẫn khớp SHA-256 với nguồn sau khi dừng. Không đăng nhập, không cấp vật phẩm. Chưa kiểm tra sự kiện đăng nhập cập nhật nhãn hay ảnh rê chuột trên client. RELEASE HOLD.

[Xem 7 trạng thái](review/scale-04b/iy/preview.html) · [Bằng chứng Paper và SHA-256](review/scale-04b/iy/result.json) · [Mã kiểm tra](review/scale-04b/iy/RuneProbe.java)

Paper 1.21.4 đạt 504/504 lượt ghi và đọc lại ItemStack trong bộ nhớ với JAR từ commit `0c56cbf` (12 mẫu × 6 độ hiếm × 7 trạng thái tổng hợp). Đã kiểm giữ ghi chú và khóa PDC thử, từ chối epoch cũ và không cập nhật thêm sau đọc lại. Trên đại kiếm Rare, nội dung sau sửa khớp trước hỏng, sau bỏ hết rune khớp khi chưa khảm. SHA-256 DB và playerdata sandbox giữ nguyên. Chưa đăng nhập, chưa khảm qua GUI, chưa kiểm rê chuột trên client.

## IW · Bảng chỉ số khi trỏ vào vũ khí

[So sánh T1–T3 trong HTML](review/scale-04b/iw/preview.html) dùng nội dung từ Paper. Vũ khí rèn mới, món đang dùng ở Lò Rèn và vũ khí cũ đủ bằng chứng có loại, lớp, bậc, độ hiếm, sức mạnh, chỉ số gốc, độ bền RPG, số rune trên ô đã mở, ô hỏng và lệnh trang bị hoặc cảnh báo hỏng. Xem trong túi hoặc thanh nhanh khi mở túi. Không cần font riêng. Không cộng rune hay bộ vào chỉ số gốc. Nhãn là dữ liệu hiển thị tại lần xác minh gần nhất.

Khi vào lại, kiểm cả vũ khí revision 0 trong ô 7–35 theo NBT. Dùng đối soát sẵn có, không ghi DB để cập nhật chữ. Nhãn cũ hai dòng đúng mẫu được thay, giữ tên riêng và phần ghi chú thêm. Không thay quyền sở hữu, công thức, PDC hay giao dịch. Lore riêng không đúng mẫu không được tự ghép bảng.

[44/44 tập trung, 1.419/1.419 hồi quy](review/scale-04b/iw/result.json) sau khi sửa fixture sai đời. [Paper](review/scale-04b/iw/TooltipProbe.java) kiểm 12 dòng × 7 bậc Common bằng ItemStack trong bộ nhớ, lưu và đọc lại, không thêm dòng trùng khi làm mới. Chưa thử giao thật, đăng nhập với vũ khí cũ hoặc ảnh tooltip trong client IW. RELEASE HOLD.

## IU · Xem chỉ số trước khi rèn

Bản vẽ và ô đe cùng dùng chỉ số gốc được tính từ mẫu, Tier và độ hiếm của công thức. Sức mạnh vũ khí hiển thị riêng. Chỉ số gốc không dự báo tăng giảm trên nhân vật sau khi đổi món, chưa gồm bộ trang bị và rune. Không đổi giá, quyền sử dụng, công thức hoặc vật phẩm giao.

[32/32 tập trung, 1.415/1.415 hồi quy, 480 lớp](review/scale-04b/iu/result.json). [Paper](review/scale-04b/iu/BlueprintProbe.java) kiểm lore ItemStack của 18 bản vẽ và ô đe trong cả hai chế độ hiển thị. Ví dụ mũ Sentinel VIT +3, DEF +5, giá 100 vàng. Đại kiếm Vanguard sức mạnh 18, STR +6, VIT +3, giá 150 vàng. Core vẫn báo khác lớp khi xem bằng Ranger. Ba tệp người chơi và SQLite giữ nguyên hash. Không đăng nhập, không rèn thật. Chưa kiểm độ vừa màn hình của tooltip hoặc HUD IS trên client. RELEASE HOLD.

## IT · Phạm vi ẩn HUD trên Paper 1.21.4

[117/117 kiểm tra](review/scale-04b/it/result.json) trên đúng Core và plugin IS. [Công cụ QA](review/scale-04b/it/PanelProbe.java) dùng CraftContainer thật và nhân vật trong bộ nhớ. Trạng thái pack được đưa vào bộ theo dõi, không có client hoặc sự kiện tải pack thực.

- Ba pack Compact, Panel, Journal × ba trạng thái chấp nhận, nạp xong, loại bỏ × (sáu loại menu với hai kiểu hiển thị và một lần trở về túi Vanilla). Chỉ bốn tổ hợp yêu cầu ẩn HUD lúc nghỉ, gồm Hồ sơ và Lò Rèn có trang trí với Compact hoặc Panel đã nạp. Khi đóng, cả chín phép kiểm trả về trạng thái bình thường.
- Công cụ chỉ kiểm tra quyết định của AshenGuiHolder.hasOpenPanel. Việc gửi ActionBar đã kiểm offline ở IS. Chưa có ảnh client IS, chưa xác minh nhịp xóa chữ thực tế. Lỗi lấy khóa Yggdrasil trong mạng offline. Paper dừng mã 0, DB và playerdata giữ nguyên hash. RELEASE HOLD.

## IS · Ẩn dòng tài nguyên phía sau bảng lớn

[Ảnh IQ](review/scale-04b/iq/client/smith.png) cho thấy chữ HP và Poise thừa ở hai bên Lò Rèn. Với pack Panel hoặc Compact đã nạp và bảng Hồ sơ hoặc Lò Rèn đang che túi, Core dùng cùng quy tắc hiển thị như khi đọc chat. Chỉ xóa dòng tài nguyên lúc nghỉ. Vẫn ưu tiên cảnh báo, trạng thái chiến đấu, khiên, hồi chiêu và hiệu ứng. Khi đóng bảng, HUD lấy dữ liệu mới nhất theo nhịp cập nhật hiện có. Không đổi thanh nhanh Vanilla, hướng dẫn di chuyển hay số dư.

[Kiểm thử offline](review/scale-04b/is.json) đạt 28/28 tập trung, 1.412/1.412 hồi quy. Đối chiếu 480 lớp trong JAR. Plugin Panel qua kiểm tra 9, 27 và 54 ô. Ca mới kiểm tra bộ phát HUD với trạng thái mở bảng được truyền vào. Chưa đo thời gian chuyển cảnh trên client hoặc xác nhận trực tiếp việc che chữ. Paper và Minecraft IS NOT_RUN. RELEASE HOLD.

## IR · Đăng nhập lại và tháo Ashen Sentinel Helmet T1 · PASS trong mẫu QARanger

Khởi động Paper trên bản sao dữ liệu đã lưu ở IQ. Hash DB, playerdata và hai plugin khớp [bằng chứng IQ](review/scale-04b/iq/client/result.json). Một client 1.21.4 từ cache, một lần đăng nhập. Không dùng lại lệnh trang bị, không rèn mới.

| Trạng thái | DEF | VIT | HP | Poise |
|---|---:|---:|---:|---:|
| [Khi đã đội ở IQ](review/scale-04b/iq/client/after.png) | 15 | 13 | 238/266 | 59/65 |
| [Vào lại sau restart](review/scale-04b/ir/rejoin.png) | 15 | 13 | 238/266 | 59/65 |
| [Sau tháo](review/scale-04b/ir/removed.png) | 10 | 10 | 238/238 | 59/59 |

[Ô đầu](review/scale-04b/ir/head.png) → [ô 8](review/scale-04b/ir/hotbar.png). [Log và đối soát](review/scale-04b/ir/result.json) xác nhận một instance trong mỗi bản playerdata, cùng chủ, đời 1, revision 0 và độ bền SQLite 120/120. Liên kết HELMET vẫn lưu trong player_equipment. Khi mũ rời ô đầu, PaperWeapons.reconcileArmor gọi EquipmentManager.unequip(UUID, slot) để bỏ hiệu lực trong bộ nhớ. Không dùng liên kết DB để kết luận đang mặc.

Client và Paper thoát mã 0. Hướng dẫn Vanilla vẫn che một phần bảng. Chưa kiểm lần đăng nhập tiếp theo khi mũ nằm trong túi. Không kết luận đã sửa lỗi GLFW của IQ. RELEASE HOLD.

## IQ · Hồ sơ và Lò Rèn trên Minecraft 1.21.4 · PARTIAL

- [Paper cô lập](review/scale-04b/iq/result.json) kiểm tra Core IP với plugin Panel. Cả hai chế độ giữ 5 lệnh hướng dẫn và 18 công thức. Ô 88 ẩn tooltip khi dùng bảng trang trí và khôi phục sau đó. Phép đo dùng container thử, không đăng nhập. Yggdrasil không truy cập được trong môi trường offline.
- [Client thật](review/scale-04b/iq/client/result.json) trên localhost, 960×600. [Hồ sơ](review/scale-04b/iq/client/before.png) và [Lò Rèn](review/scale-04b/iq/client/smith.png) không hiện lưới túi hoặc trang sách. Trỏ vùng ô 8 không bật tooltip mũ. [Công thức](review/scale-04b/iq/client/recipe.png) vẫn hiện giá và nguyên liệu. HUD phía sau còn mờ, hướng dẫn di chuyển Vanilla che một phần góc phải.
- [Đội mũ](review/scale-04b/iq/client/helmet.png) rồi dùng `/ashen equip helmet`. [Kết quả](review/scale-04b/iq/client/after.png) DEF 10 → 15, VIT 10 → 13, HP 238/238 → 238/266, Poise 59/59 → 59/65. SQLite giữ nguyên instance, đời 1, revision 0 và 120/120. Playerdata có một ID tương ứng, ô 7 → 103 theo NBT. Không rèn hoặc cấp lại.
- Client thoát lỗi glfw.dll+0x101ab ở menu sau Disconnect. Paper dừng mã 0. Kết nối lại, kiểm cộng trùng sau đăng nhập và tháo mũ NOT_RUN. Chưa kiểm giao dịch mới hoặc gợi ý sau giao chậm trên client. RELEASE HOLD.

## IP · Gợi ý sau giao chậm

**[24/24 tập trung, 1.411/1.411 hồi quy](review/scale-04b/ip.json) · Paper và client IP NOT_RUN · RELEASE HOLD**

Khi mở Lò Rèn hoặc đăng nhập, nhánh đối soát chỉ gợi ý cho mẫu T1 có callback xác minh vật phẩm và mã giao dịch nằm trong danh sách đã xác nhận của cùng lượt. Kiểm chủ, đời, mã giữ giao, toàn vẹn payload và phiên hiện tại. Gộp gợi ý trùng mẫu. Người chơi vẫn tự mặc hoặc cầm và gửi lệnh. Không đổi cơ chế giao, số dư, xác suất hoặc schema. Giữ nguyên future mà luồng đăng nhập chờ.

Ba kiểm tra mới dùng dữ liệu giả lập để kiểm bộ lọc. Chưa xác minh thứ tự hiện tin nhắn khi đăng nhập, click trong chat hoặc giao thật lúc túi đầy. Nếu đợt đối soát kết thúc bằng lỗi, không hiển thị gợi ý của đợt đó. Không gửi lại hoặc cấp đồ để bù. JAR offline khớp 480 lớp. Không dùng kết quả IJ thay bằng chứng IP.

## IO · Gợi ý trang bị sau rèn

**[22/22 tập trung, 1.408/1.408 hồi quy](review/scale-04b/io.json) · Paper và client IO NOT_RUN · RELEASE HOLD**

Khi callback rèn T1 xác nhận đã giao đúng giao dịch, người chơi còn đúng phiên, đúng đời và có quyền hồ sơ sẽ thấy hướng dẫn theo loại món. Nhấn phần lệnh để điền vào chat. Người chơi tự mặc hoặc cầm rồi gửi lệnh. Khi chưa có trang bị đang dùng, Lò Rèn liệt kê bốn lệnh giáp và một lệnh vũ khí. Không thêm lệnh phụ kiện, không đổi chi phí hay vật phẩm.

Không hiển thị gợi ý sau phản hồi chờ giao, replay hoặc lỗi. Chưa thêm nhắc riêng khi giao sau qua đối soát. Dùng chung nội dung có và không có pack. Chưa đo độ rộng tooltip thực tế hoặc thử nhấn gợi ý trong chat. Giữ IJ làm bản đã dùng ở IK.

## IN · Đọc mũ Sentinel từ playerdata trên Paper

**Bộ đọc đạt trong phép đo cô lập · Đăng nhập thật NOT_RUN · RELEASE HOLD** · [Mã kiểm tra](review/scale-04b/in/ResolverProbe.java) · [Log và hash](review/scale-04b/in/result.json)

Paper 232, Core IJ, bản sao IE, không có client. Đọc mũ đã lưu của QARanger bằng bộ giải mã Minecraft. Trong túi RAM của ServerPlayer chưa đăng ký, đặt lần lượt cùng stack ở các chỉ số 7, 39, 9, bỏ khỏi túi, 39 và 7. PaperAssetResolver.locate chỉ dò ô 7–35. Với mũ trên đầu, đọc trực tiếp ô 39. readEquipment trả đúng chủ, đời 1, instance, revision 0 ở cả năm bước có mũ. Khi không có mũ, không nhận được proof. Ô đầu trống không trả nhầm mũ trong túi.

Trong source, reconcileArmor bỏ hiệu lực khi không tìm thấy mũ đã lưu và không có mũ cùng ID gây mơ hồ ở ô đầu. Phép đo không gọi listener này, không đo bonus hoặc xác nhận admission. Epoch 17 là đầu vào thử. Paper dừng mã 0. DB và ba playerdata khớp SHA-256 ban đầu. Lỗi lấy khóa Yggdrasil trong môi trường offline. Không dùng ResolverProbe trên máy chủ thật.

## IM · Mũ đã đăng ký nằm trong túi khi tải lại dữ liệu

**Offline đạt trong mô hình vị trí tổng hợp · Paper NOT_RUN · RELEASE HOLD** · [Phép đo](review/scale-04b/im/BagProbe.java) · [Số liệu](review/scale-04b/im/result.json)

Ba lần mở độc lập cùng bản sao SQLite V4 của IG với Core IJ. Mỗi lần loadFromDatabase đều tìm thấy HELMET. Với vị trí ô 8, wornJoinPlan từ chối bằng lỗi đúng điều kiện, armorPlan nhận diện đúng mũ và không yêu cầu tăng revision. Với vị trí đội, wornJoinPlan khớp mà không cần CAS. Dữ liệu 16 bảng và SHA-256 DB giữ nguyên.

| Vị trí giả định | VIT | DEF | HP hiện tại | Trần HP |
|---|---:|---:|---:|---:|
| Ô 8 | 10 | 10 | 237,5 | 237,5 |
| Đang đội | 13 | 15 | 237,5 | 266 |
| Ô 8 sau mở lại | 10 | 10 | 237,5 | 237,5 |

BagProbe tự gọi unequip trong RAM ở nhánh túi theo điều kiện của PaperWeapons.reconcileArmor. Phép đo xác nhận hành vi Core sau quyết định này. Chưa chứng minh listener thực sự nhận đúng slot, trạng thái GUI hoặc thời điểm cộng và gỡ chỉ số trên client.

Tái lập trong thư mục mới với bản sao fixture.db sau IG và config tương ứng. Dùng JDK 21, JAR IJ đứng đầu classpath trước thư viện Surefire, truyền năm đối số như ArmorProbe của IG. Không dùng dữ liệu thật.

## IK · Nhận Compact trên localhost

**PARTIAL · RELEASE HOLD** · [Hash và nhật ký chọn lọc](review/scale-04b/ik.json)

QARanger đã đăng nhập. Client nhận đúng SHA-1 Compact và ghi nhận nạp lại tài nguyên theo ID gói. Paper bật AshenPanelView, mũ ở ô 8. Computer Use mất kết nối. Hai tiến trình đã kết thúc mà không có log dừng sạch. Khi cả hai đã dừng, WAL có 0 byte, SQLite quick_check trả ok, hash DB và ba tệp playerdata khớp trước phiên. Không dùng kết quả này để kết luận an toàn sau crash.

Chưa có ảnh xác nhận Hồ sơ, Lò Rèn, tooltip hoặc kết quả đội và tháo mũ. Không kiểm chứng reconnect trong lượt này.

## IJ · Giữ bảng hồ sơ khi tên dài 15–16 ký tự

**Offline đạt · Paper và client IJ NOT_RUN · RELEASE HOLD** · [Ảnh tên 16 ký tự](review/scale-04b/ij-name.png) · [Hash và số đo](review/scale-04b/ij.json)

Guide trở về GUI cơ bản khi tên vượt 14 ký tự. Compact giữ đủ tên ASCII 15–16 ký tự bằng khoảng lùi nửa đơn vị. Chỉ bật sau khi nhận đúng sự kiện tải thành công. Giữ cách cũ nếu dùng pack trước đó. Trường quá dài khác, ký tự chưa hỗ trợ hoặc thiếu tộc, giới tính vẫn có thể đưa người chơi về giao diện cơ bản.

- Maven offline 18/18 tập trung và 1.406/1.406 hồi quy, giữ đủ 1.404 ca IF. Đối chiếu 480 lớp trong JAR. PanelCheck đạt ba cỡ 9, 27, 54 với classpath IJ.
- Chỉ royal.json đổi so với Guide. Java2D kiểm 70 hồ sơ chuẩn và 210 mẫu dài trên 14 chân dung, gồm chuỗi 16 chữ W. Không khác pixel ngoài ô tên. 135 cặp kích thước màn hình là kiểm tra hình học Lò Rèn.
- Chưa đo cách client làm tròn khoảng cách ở từng GUI Scale. Phiên IH đã thoát mã 0. Chưa có ảnh trong game của Compact hay xác nhận tooltip khi đóng bảng.

## II · Đồng bộ tooltip trong menu Paper

**Đạt trong phép đo server · Client NOT_RUN · RELEASE HOLD** · [Mã phép đo](review/scale-04b/ii/PanelProbe.java) · [Hash và trích log](review/scale-04b/ii/result.json)

Paper 1.21.4 build 232 nạp đúng JAR IF và AshenPanelView của IH trên bản sao riêng. Hai listener mở và đóng đã đăng ký. Dùng CraftContainer thật, ServerPlayer tạo trong RAM không đăng ký và đầu nhận ghi lại dữ liệu thay cho kết nối mạng. Công cụ gọi trực tiếp constructor PanelSync từ plugin đã nạp. Không kích hoạt listener bằng thao tác người chơi.

| Kiểm tra | Kết quả trên server |
|---|---|
| Cấu trúc | 54 ô trên và 36 ô túi đúng vị trí |
| Gửi đủ 90 ô | Kính ở ô 53 vẫn có tooltip. Bản sao mũ ở ô 88 có cờ ẩn |
| Thay đổi ô | Giày thêm ở ô 89 nhận cờ ẩn. Quét lại không gửi lặp |
| Trả bộ đồng bộ ghi nhận | Cả hai ô hết cờ ẩn. Stack gốc trong RAM không nhận cờ |
| Sau khi dừng | Mã 0, không đăng nhập. Hash SQLite V4 và cả ba tệp playerdata khớp. Dữ liệu 16 bảng không đổi |

Paper chạy localhost, báo lỗi lấy khóa Yggdrasil khi chặn Internet. Chưa kiểm xác thực online. Chưa chứng minh giao diện thật ở tick đầu, rê chuột, Esc, đổi bảng, thoát và vào lại. Cần kiểm các bước đó với client, không đưa PanelProbe vào phiên chơi.

## IH · Phiên QARanger và tooltip vùng che

**Paper IF PARTIAL · Plugin hiển thị mới chỉ thử offline · RELEASE HOLD** · [Đối chiếu](review/scale-04b/ih.json) · [Thiết kế và kiểm tra](ui/royal/panel-view/)

- Bản sao IE, một lượt đăng nhập Minecraft 1.21.4, Paper 232 localhost. Một mũ Sentinel T1 ô 8, đời 1, revision 0. Sau khi dừng Paper mã 0, playerdata vẫn đúng một mũ ở ô đó. Chỉ đổi cách viết màu tên từ `#d4af37` sang `#D4AF37`. Giữ nguyên owner, PDC, 7 instance, 26 giao dịch, 6 hàng nguyên liệu và SQLite V4. Không có liên kết trang bị của QARanger trước hoặc sau phiên.
- Computer Use bị dừng khi ảnh thu được là trò chơi khác. Không rèn lại. Đội mũ, xác nhận lặp, tháo, bonus và reconnect còn NOT_RUN.
- AshenPanelView là plugin tùy chọn riêng cho sandbox, chưa nạp trong phiên trên. Đã kiểm tra đồng bộ đầy đủ và thay đổi từng ô với ba kích thước phần trên 9, 27 và 54. Kiểm tra đầu tiên lỗi vì xóa phần tử trong danh sách cố định. Đổi fixture thành danh sách thiếu một ô ngay khi tạo. Cả ba bố cục đạt trong phép kiểm offline. Lỗi IE chưa được xác nhận hết trên client.

## IG · Chỉ số mũ Sentinel trên bản sao IE

**Đạt trong phép đo offline · Paper và client NOT_RUN · RELEASE HOLD** · [Chương trình kiểm tra](review/scale-04b/ig/ArmorProbe.java) · [Số đo và hash](review/scale-04b/ig/result.json)

Dùng JAR IF, cấu hình IE và bản sao SQLite V4 sau tắt sạch. Tệp playerdata có một mũ ở ô 8, đúng instance của IE. Chương trình dùng chủ, đời, mã vật phẩm và revision lấy từ PDC đã lưu. Vị trí đang mặc là giả định đầu vào. Không sửa playerdata. Đọc lại DB bằng một DatabaseManager mới và kiểm wornJoinPlan với epoch mới, không cần CAS.

| Trạng thái ở cả hai lượt | VIT | DEF | HP hiện tại | Trần HP |
|---|---:|---:|---:|---:|
| Đang mặc theo đầu vào | 13 | 15 | 237,5 | 266 |
| Xác nhận lặp | 13 | 15 | 237,5 | 266 |
| Bỏ hiệu lực trong RAM | 10 | 10 | 237,5 | 237,5 |

So sánh với IE, bản sao chỉ thêm một hàng HELMET trong player_equipment. Tất cả 15 bảng khác khớp từng hàng. Việc bỏ hiệu lực trong RAM không xóa liên kết đã lưu. Lần hai giả định mũ vẫn đang đội. Chưa kiểm đường sự kiện Paper, tháo vật lý, đăng nhập thật hoặc crash.

Để tái lập chỉ dùng thư mục thử mới chứa bản sao DB đã đóng tên `fixture.db` và thư mục config IE. Biên dịch ArmorProbe với Java 21, JAR IF đứng trước các dependency trong classpath Surefire, không đưa target/classes vào. Truyền lần lượt UUID thử, instance, template, revision và generation từ PDC. Công cụ ghi liên kết trang bị vào bản sao. Không chạy với DB gốc hoặc production.

## IF · Xác nhận giáp đã mặc

**[Offline đạt](review/scale-04b/if.json) · Paper NOT_RUN · RELEASE HOLD**

IE xác minh giao mũ. Khi kiểm mã sau đó, `PaperWeapons.armorIds` chỉ biết giáp đã lưu hoặc có trong loadout. `DeathDurability.armorRow` đòi đúng hàng đã lưu, trong khi `WeaponTransactions.change` trước đây chỉ đăng ký WEAPON. Đây là khoảng trống ở lần mặc đầu. Chưa xác định nguyên nhân client IE ngắt.

Mặc đúng ô rồi dùng `/ashen equip helmet`, `chestplate`, `leggings` hoặc `boots` làm đối số sau equip. Lệnh cũ không có đối số giữ đường vũ khí. Khi xác nhận giáp, Paper đọc ô đang mặc, kiểm phiên, chủ và đời. Repository xác minh biên nhận, lịch sử revision, điều kiện sử dụng và kiểm lại ngay trước commit. Chỉ sau commit và đọc lại đúng món mới cập nhật loadout và tính lại chỉ số. Không cấp đồ, không tự chọn món mới khi vào lại. Không đổi SQLite V4.

- [Kiểm thử SQLite](src/test/java/com/ashenrealms/rpg/database/WornRegistrationTest.java) dùng bằng chứng vật lý tổng hợp cho cả bốn ô. Từ chối sai đời, chủ, revision, thiếu delivery, để trong túi và mất custody trước commit. Xác nhận hai lần vẫn chỉ có một món, một receipt giao. [Phân tích đối số](src/test/java/com/ashenrealms/rpg/commands/ArmorCommandTest.java) chỉ chấp nhận ô giáp.
- 121/121 tập trung, 1.404/1.404 hồi quy, đối chiếu đủ 1.399 ca ID. Không thay JAR lịch sử. Chưa chứng minh sự kiện thật, chỉ số HP, DEF, VIT hoặc quyền giữ sau reconnect.
- Đợt Paper tiếp theo dùng bản sao IE, không rèn lại. Đo trước mặc, sau mặc, sau xác nhận hai lần, sau tháo và đăng nhập lại. Kiểm tra đúng instance, revision, ô đang mặc và tiền. Lỗi tooltip IE còn mở.

## IE · Rèn mũ T1 qua giao diện trên Paper

**Rèn và giao đạt trong mẫu · Tooltip vật thật FAIL · Mặc và cộng chỉ số chưa xác minh · RELEASE HOLD**

[Chi phí](review/scale-04b/ie-confirm.png) · [Đã giao](review/scale-04b/ie-delivered.png) · [Tooltip lộ trên bảng](review/scale-04b/ie-hover.png) · [Hash và giao dịch](review/scale-04b/ie.json)

Cùng JAR ID, Guide, Minecraft 1.21.4 và Paper localhost. Bản sao mới, QARanger đời 1. Nhấn đe một lần cho Ashen Sentinel Helmet. Log có một dispatch, cùng mã giao dịch cho delivery và COMMITTED_DELIVERED. SQLite sau shutdown mã 0 kiểm tra toàn vẹn đạt.

| Đối chiếu | Trước | Sau |
|---|---|---|
| Vàng | 150 | 50 |
| Ashen Iron Shard / Mossy Stone Core | 4 / 2 | 2 / 0 |
| Instance / giao dịch của QARanger | 0 / 0 | 1 / 1 DELIVERED |
| Túi lưu trong playerdata | Trống | 1 mũ sắt, ô 8 |
| Trang bị RPG đã mặc | Trống | Trống |

PDC live qua console và NBT sau khi tắt cùng instance với payload và hàng vật phẩm, đúng chủ. Bản lưu xác nhận generation 1, revision 0. DB ghi T1, 120/120. Các hàng của chủ khác trong item_instances, player_equipment, material_balances và item_tx_ledger giữ nguyên. DB và playerdata nguồn giữ nguyên hash.

Ở vị trí ô 8 sau khi giao, tooltip mũ hiện trên phần hướng dẫn mặc dù lưới được che. Không đặt cờ ẩn trên vật thật. Client QARanger ngắt trước khi hoàn tất thao tác đội, chưa xác định nguyên nhân. Không dùng cửa sổ khác thay thế. Lần thử tiếp theo cần dùng bản sao trạng thái IE sau tắt, không rèn lại. Chưa có bằng chứng bonus, reconnect hoặc giao đúng một lần ngoài mẫu này.

## ID · Hướng dẫn khi chưa trang bị

**Đạt phần hiển thị trên QARanger · RELEASE HOLD** · [Guide](ui/royal/README.md) · [Màn hình Rèn](review/scale-04b/id-craft.png) · [Hướng dẫn trang bị](review/scale-04b/id-help.png)

[IC](review/scale-04b/ic.json) dùng lại đúng JAR IB. Nâng và Sửa yêu cầu chọn món từ lưới trống. Hướng dẫn chọn bản vẽ vẫn xuất hiện ở thẻ Chỉ số. [ID](review/scale-04b/id.json) dùng bảng hướng dẫn chung, chỉ cách mặc giáp và cầm vũ khí RPG trước khi gõ `/ashen equip`. Tờ giấy trong lưới là biểu tượng hướng dẫn, không có mã giao dịch.

| Thẻ | Trước | Sau |
|---|---|---|
| Nâng | [Fit](review/scale-04b/ic-upgrade.png) | [Guide](review/scale-04b/id-upgrade.png) |
| Sửa | [Fit](review/scale-04b/ic-repair.png) | [Guide](review/scale-04b/id-repair.png) |
| Rune | [Fit](review/scale-04b/ic-rune.png) | [Guide](review/scale-04b/id-rune.png) |
| Ghép | [Fit](review/scale-04b/ic-fusion.png) | [Guide](review/scale-04b/id-fusion.png) |
| Chỉ số | [Fit](review/scale-04b/ic-stats.png) | [Guide](review/scale-04b/id-stats.png) |

- ID đạt 102/102 ca tập trung và 1.399/1.399 hồi quy, không bỏ qua. Đã so khớp 480 class. Kiểm tĩnh 135 cặp kích thước, 70 hồ sơ, 5 mặt nạ và 14 tên dài.
- Hai phiên Paper localhost độc lập, Minecraft 1.21.4, 960 × 501, GUI scale 2. Client nhận đúng từng byte pack. Sau mỗi phiên, Paper dừng mã 0. SQLite kiểm tra toàn vẹn đạt. QARanger vẫn có 150 vàng. So sánh toàn bảng với bản gốc khớp cả 6 vật phẩm, 25 giao dịch, 6 hàng số dư nguyên liệu và 5 hàng trang bị.
- Chỉ chuyển thẻ và rê chuột. Không nhấn xác nhận, không thử giao dịch hoặc nhân vật đang mặc đồ trong lượt này. Không xác nhận lại màn hình E trên ID. Tooltip vật phẩm thật ở vùng che và các shader khác vẫn cần kiểm tra.

## IB · Bản vẽ Lò rèn

**Đạt trong mẫu Greatsword T1 · RELEASE HOLD** · [Kết quả và SHA](review/scale-04b/ib.json)

[Trước sửa](review/scale-04b/ia-recipe.png) · [Rê lên bản vẽ](review/scale-04b/ib-preview.png) · [Chọn bản vẽ](review/scale-04b/ib-selected.png)

QARanger trên Minecraft 1.21.4, 960 × 501, GUI scale 2, pack Fit và Paper localhost. Bản vẽ hiện yêu cầu Vanguard, Ashen Iron Shard ×4, Mossy Stone Core ×2, 150 vàng. Đã bỏ dòng lệnh chứa mã mẫu và thuộc tính mặc định của vật liệu trên biểu tượng xem trước. Nhấn chọn đổi hướng dẫn và màu tên. Không nhấn đe. Sau khi đóng, 150 vàng giữ nguyên, đối chiếu khớp 6 hàng vật phẩm, 25 giao dịch, 6 số dư nguyên liệu và 5 hàng trang bị. Paper dừng mã 0.

Kiểm thử tập trung 85/85, hồi quy 1.396/1.396, đối chiếu 480 class trong JAR. Chưa kiểm trực tiếp các tab nâng cấp, sửa, rune, ghép và chỉ số trên JAR này. Giới hạn tooltip vật phẩm thật đã ghi ở IA vẫn còn.

## IA · Bảng lớn và mô tả kỹ năng

**Đạt trong mẫu Ranger · RELEASE HOLD** · [Hash và kết quả](review/scale-04b/ia.json)

Minecraft 1.21.4, Paper localhost, 960 × 501, GUI scale 2, pack Fit. Khi rê vào vị trí ô 2 (371,455 trong cửa sổ), Precise Shot không còn che [Hồ sơ](review/scale-04b/ia-profile.png) hoặc [Lò rèn](review/scale-04b/ia-smith.png). [Bản vẽ kiếm](review/scale-04b/ia-recipe.png) vẫn có mô tả. Đóng bảng, nhấn E và rê ô 2 thấy [Precise Shot trở lại](review/scale-04b/ia-inventory.png). Ảnh F2 không ghi con trỏ.

- Offline đạt 83/83 và 1.394/1.394, gồm đủ 1.386 ca cũ. Đối chiếu 480 class với JAR.
- Paper dừng mã 0. SQLite integrity_check ok, tất cả 6 hàng instance và 25 hàng giao dịch giữ nguyên. Không thực hiện rèn.
- Giới hạn còn lại gồm tooltip vật phẩm thật bên dưới bảng, thời điểm trước lần refresh đầu và các client có shader khác. Chưa kiểm lại cửa sổ 960 × 480 sau sửa. Chưa triển khai production.

## HZ · Kiểm tra bảng lớn ở 960 × 480

**PARTIAL · RELEASE HOLD** · [Bằng chứng](review/scale-04b/hz.json) · [Pack Fit](ui/royal/README.md)

| Màn hình | Khung và nội dung | Khi trỏ vào vị trí cũ của ô 2 |
|---|---|---|
| Hồ sơ | [Hiện đầy đủ](review/scale-04b/hz-profile.png) | [FAIL · Precise Shot che chỉ số](review/scale-04b/hz-profile-hover.png) |
| Lò Rèn | [Đủ tiêu đề, ô rèn và viền dưới](review/scale-04b/hz-smith.png) | [FAIL · Precise Shot che hướng dẫn](review/scale-04b/hz-smith-hover.png) |

Ở chiều cao GUI 240, nền HY bắt đầu tại −23 và kết thúc ngoài mép dưới. Fit rút gọn tiêu đề, giữ nguyên các vùng bấm, lót nền và đưa phần nhìn thấy vào khung. Đo tĩnh trên JAR HZ và pack Fit đạt 135 cặp rộng × cao, 70 hồ sơ và 5 mặt nạ menu. Maven offline 26/26 tập trung, 1.386/1.386 hồi quy. Thử thật trên một cửa sổ Minecraft Java 1.21.4 GUI Scale 2, QARanger, Paper 232 localhost. Client nhận đúng từng byte, Paper tắt mã 0. DB nguồn và ba tệp playerdata nguồn giữ nguyên hash, 6 hàng vật phẩm và 25 hàng sổ giao dịch khớp sau tắt. Không rèn, không đổi trang bị.

Lưới đã được che nhưng Minecraft vẫn nhận diện vị trí ô bên dưới. Cần kiểm cả tooltip công thức dài, con trỏ trên các ô có đồ và màn hình E trước khi nghiệm thu. Không che toàn bộ tooltip, không xóa hoặc thay stack thật.

## HY · Bảng lớn không hiện lưới túi đồ

[Hồ sơ](review/scale-04b/hy-profile.png) · [Lò Rèn](review/scale-04b/hy-smith.png) · [Rune](review/scale-04b/hy-runes.png) · [Phím E](review/scale-04b/hy-inventory.png) · [Hash và đối soát](review/scale-04b/hy.json)

Minecraft Java 1.21.4, Paper 232 localhost, QARanger, 960 × 600, GUI Scale 2. Bỏ thử nghiệm giao diện sách. Với [Panel](ui/royal/README.md), hồ sơ giấy cổ nằm giữa màn hình. Lò Rèn giữ vị trí các ô thao tác, thêm hướng dẫn vào vùng lưới cũ. Đã bấm thẻ Rune thấy sáu biểu tượng và tooltip. Phím E vẫn hiện cung và sáu biểu tượng kỹ năng. Không rèn thử, không đổi vật phẩm. HUD phía sau vẫn hiện mờ.

Maven offline đạt 25/25 tập trung và 1.385/1.385 hồi quy. Pack nhận qua localhost trùng từng byte. Paper tắt mã 0, SQLite integrity_check OK, cả 6 dòng vật phẩm và 25 dòng ledger khớp nguồn. DB nguồn và ba playerdata nguồn giữ nguyên hash. Liên kết chat từ /ashen profile tới chỉ số, kỹ năng, tra giá rèn có kiểm thử offline.

Giới hạn: che phần hiển thị, các ô vẫn tồn tại bên dưới và listener vẫn chặn thao tác. Chưa xác minh tooltip khi rê trực tiếp lên mọi ô bị che, độ phân giải khác, pack chồng lớp hoặc từ chối pack trên HY. Không công nhận tương thích mọi shader. RELEASE HOLD.

## HV · Kiểm tra giao diện trong Minecraft 1.21.4

Ngày 16/12/2026, một client QARanger dùng lại qua ba phiên Paper 232 localhost, Java 21. Ảnh F2 dưới đây thuộc phiên cuối, 960 × 600, GUI Scale 2. [Hash từng phiên, pack và ảnh](review/scale-04b/hv.json).

| Mục | Quan sát trực tiếp |
|---|---|
| [Hồ sơ](review/scale-04b/hv-profile.png) | Ranger cấp 1, chân dung Seraphim nam V5, HP 238/238, MP 75/90, STA 85/143, Poise 59/59 và hai bảng chỉ số. |
| [Kỹ năng](review/scale-04b/hv-skills.png) | Sách đã chuyển lên hàng đầu, đọc được đủ số 1–7. Thanh nhanh có bảy biểu tượng riêng. |
| [Lò Rèn](review/scale-04b/hv-smith.png) và [Rune](review/scale-04b/hv-runes.png) | 18 mẫu trang bị, mở được thẻ Rune với sáu biểu tượng. Không thực hiện giao dịch. |
| [Celestial Blessing](review/scale-04b/hv-blessing.png) | MP 75 → 60, khiên tạm +19, hồi chiêu 30 giây. |
| [Rapid Volley](review/scale-04b/hv-volley.png) | STA 85 → 63, thấy hạt xanh khi thi triển. Không đo sát thương hay hiệu ứng trúng mục tiêu. |

**Hai lỗi đã xử lý.** HU có pack trong cache và thanh nhanh đổi hình nhưng menu vẫn cơ bản. Chưa xác minh thời điểm mất tín hiệu tải. HU2 gửi pack sau khi vào game, cả ba menu hiện hình nhưng sách che số 4. HV dùng [Journal](ui/royal/README.md) và chuyển đồng thời ô sách cùng vùng trong suốt.

**Kiểm tra cuối.** Maven offline 48/48 ca tập trung, 1.382/1.382 hồi quy. Hai pack qua kiểm tra bố cục ngoại tuyến. Client nhận đúng từng byte của Journal. Paper tắt mã 0, SQLite integrity_check OK, 6 dòng item_instances và 25 dòng item_tx_ledger giữ nguyên. Hash DB nguồn và ba playerdata nguồn đều khớp.

**Giới hạn.** Chỉ kiểm một chân dung trong game. R4 tắt nên ngoài thế giới vẫn là Steve. Chưa kiểm trực tiếp các lớp khác, mọi hiệu ứng, GUI scale khác, từ chối pack hoặc tải lỗi trên HV. RELEASE HOLD.

## HT · Thời điểm trúng đòn trong bản xem trước

[Ảnh Thiên thạch](ui/royal/draw/demo-ht-contact.png) · [62 lượt đo](review/scale-04b/ht.json) · [Mở bản xem trước sau khi tải](ui/royal/Preview.html)

Đã chạy 31 kỹ năng có và không có mục tiêu bằng BridgeFixture với JAR HS. Mẫu cấp 1 ghi 40 lượt trừ HP và 18 yêu cầu chớp. Thiên thạch thi triển ở tick 18 và trúng ở 34, 54, 74, 94, 114. Năm tên trúng cùng tick 6. Cả 31 cảnh không có mục tiêu đều không phát yêu cầu chớp. Kiểm 2.245 khung thời gian của giao diện gồm cả tạm dừng và chuyển mốc. Ảnh từ Edge ngoại tuyến chỉ hiển thị phần hiệu ứng. Chưa xác minh hạt trong Minecraft, điều kiện phản đòn hay độ trễ mạng. Không đổi plugin và pack.

## HS · Xác nhận trúng đòn

[Đối soát XML và JAR](review/scale-04b/hs.json) · 236/236 tập trung, 1.379/1.379 hồi quy, giữ đủ 1.371 ca HR. 478 class khớp JAR HS. Xác minh lại 588 giá trong bản xem trước. Không đổi pack, cân bằng hay dữ liệu.

PaperSkills.afterHit từng cần lượt dùng chiêu đã đăng ký và CastCue.impact còn hoạt ảnh mở đầu. CombatSkillBridge.claimContactCue nay kiểm báo cáo trừ HP theo lượt dùng chiêu ngay khi nhận kết quả. Cờ giới hạn chớp theo vòng đời Flight, độc lập với xử lý sát thương và quyền hủy đòn Vanilla.

ConfirmedContactTest kiểm đòn tức thời, đạn bay 0,5 giây, Thiên Thạch nhiều mục tiêu kèm sát thương theo thời gian, năm tên và bốn trường hợp báo cáo hết hiệu lực. Dùng đồng hồ và cảnh trong bộ nhớ. Paper và client NOT_RUN. Cần đối chiếu đường nhìn, tàng hình, khoảng cách, hiệu năng và thời điểm người chơi thực thấy chớp. RELEASE HOLD.

## HR · Sổ kỹ năng theo cấp và AGI

[Tra cứu 588 mẫu](ui/royal/Preview.html) · [Kết quả XML và SHA-256](review/scale-04b/hr.json). 181/181 tập trung, 1.371/1.371 hồi quy, giữ đủ 1.342 ca HQ. 478 class khớp JAR HR. Không thay đổi công thức hoặc pack.

28 tổ hợp × 3 cấp (1, 17, 46) × 7 ô. Mỗi trường hợp tạo phiên riêng, dùng SkillHotbar, PaperCastInput, CombatSkillBridge và ResourceManager với cảnh trong bộ nhớ. Đối chiếu giá trong sổ với lượng trừ trên MP và STA, thời điểm hồi, nhịp đánh ô 1 và cửa sổ Elven Focus. Kiểm sai nút, bấm lặp trong tick và thử dùng khi đang hồi. Thử riêng nhịp gốc khi chờ xác nhận AGI. Mẫu Seraphim Ranger dùng Celestial Blessing tiêu hao 15, 22 và 40 MP tương ứng.

Các lượt này không trang bị, không có mục tiêu và truyền sẵn kết quả xác thực vật phẩm. Chưa chứng minh thao tác từ client, PDC, hiệu ứng trúng đích, hoàn phí, chuỗi kết hợp hoặc trang bị thực. Paper và client NOT_RUN. RELEASE HOLD.

## HQ · Lò Rèn trong candidate ngoại tuyến

[Hướng dẫn và preview](ui/royal/README.md) · [Kiểm định](review/scale-04b/hq.json). 152/152 tập trung, 1.342/1.342 hồi quy, đủ 1.338 ca HP. Đối chiếu 477 class với JAR mới. Bộ mở rộng giữ 265 tệp cũ và ánh xạ 25 hình chỉ trên nút GUI. Đã kiểm nhánh chưa tải, lỗi, hai ID gói và phiên kết nối tách biệt bằng unit test. Kiểm chuỗi model đến PNG trên ZIP bằng ForgeProbe. Chưa chạy Paper hay client, chưa duyệt mỹ thuật và chưa phát pack. Không đổi cân bằng hoặc dữ liệu. RELEASE HOLD.

## HP · Lò Rèn ngoại tuyến

[Tra cứu](ui/royal/Preview.html) · [Ảnh và sáu chênh lệch P07](ui/royal/README.md). 228 kiểm tra logic Lò Rèn, 224 lựa chọn trang và 392 lựa chọn kỹ năng qua Node. Kiểm dữ liệu 4 YAML trong JAR HP, 27 định nghĩa model dự phòng trùng JSON Vanilla 1.21.4. Chỉ thay đổi bản thiết kế và kiểm tra ngoại tuyến. Chưa tích hợp atlas Lò Rèn vào game hoặc duyệt giá. RELEASE HOLD.

## HP · Đối chiếu giao diện offline

[HTML độc lập](ui/royal/Preview.html) · [14 chân dung](ui/royal/draw/demo-layout-portraits.png) · [Công cụ đối chiếu](ui/royal/LayoutProbe.java)

Dùng đúng JAR HP và AshenRoyal.zip. 70 hồ sơ ghép trùng ảnh dựng từ chuỗi tiêu đề trong Java2D, 5 mặt nạ để trống ô thao tác. Kiểm logic đổi trang trong DOM mô phỏng. Không đổi mã plugin hay ZIP. Chưa kiểm trên client, RELEASE HOLD.

## HP · Giao diện Hoàng Gia và chuyển động kỹ năng

[Thiết kế và giới hạn](ui/royal/README.md) · [Xem thử](ui/royal/Preview.html) · [Đối chiếu XML](review/scale-04b/hp.json)

Tái sử dụng 14 chân dung V5. Sáu trang dùng font tùy chọn, 4 lớp dùng 31 quỹ đạo kỹ năng. Giữ thanh tài nguyên, điều kiện kích hoạt, hồi chiêu và cân bằng. Các ảnh HP là minh họa, HM là bằng chứng client lịch sử.

Đã khắc phục hai lỗi biên dịch và thu gọn quỹ đạo thiên thạch, mưa tên sau lỗi kiểm tra chiều cao. Lượt cuối đạt 148/148 và 1.338/1.338, gồm đủ 1.335 ca HN. Đối chiếu 475 class với JAR F5759ADCAFDEA1805548514CAE05BCEFE300D923E5EE9B147CB6B59227C78CFE. Kiểm 392 tổ hợp chọn ô bằng Node với DOM mô phỏng. Paper và Minecraft NOT_RUN theo quyết định Owner. Chưa phát hành.

## HN · Tooltip chỉ số cơ bản

Mẫu HM cho thấy ô kiếm trong hồ sơ hiển thị thêm “6 Attack Damage” và “1.6 Attack Speed”. HN dùng PAPER với model minecraft:iron_sword trong đúng ô này, giữ nguyên trang bị và công thức. [145 ca tập trung và 1.335 ca hồi quy](review/scale-04b/hn.json) đạt, không bỏ qua. Đối chiếu 473 lớp trong JAR `8F63CEA69C19E0C4B841014BD3C648BAB58511AA1930EF113061DE86CFBD7138`. Chưa xác nhận trực tiếp tooltip mới trên Minecraft. Các ảnh HM bên dưới chụp trước sửa.

## HM · Ảnh trực tiếp từ Minecraft 1.21.4

**PARTIAL** · [Manifest HM](review/scale-04b/hm.json) · Paper 232, JAR HL, không Resource Pack. Một lần kết nối lại trên chính client HJ vào sandbox sao từ hồ sơ Seraphim nam. Hướng dẫn hoàn thành bằng đánh và né, chọn Ranger bằng chuột. Không cấp thêm đồ, không bấm xác nhận giao dịch.

| Mục | Kết quả trong mẫu |
|---|---|
| [Sổ kỹ năng](review/scale-04b/hm-skills.png) | Đúng bảy ô và chủ sở hữu. [Ô 1](review/scale-04b/hm-basic.png) ghi nhịp 0,9 giây tùy AGI. Ô 6 ghi 15 MP, 30 giây, duy trì 5 giây và bán kính 10 khối. |
| [Chiêu tộc](review/scale-04b/hm-cast.png) | Thấy hạt sáng gần HUD. MP 90 → 75, khiên +19, hồi 30 giây. Không suy ra hình sao hoàn chỉnh hoặc xác nhận 30 kỹ năng khác. |
| [Hồ sơ](review/scale-04b/hm-hp.png) | HP 237,5/237,5. Máy chủ ghi MP 90/90, STA 85/142,945 và Poise 58,5/58,5. [Phòng thủ](review/scale-04b/hm-defense.png) hiện CRIT 5 → 11%. [Chỉ số cơ bản](review/scale-04b/hm-stats.png) hiện AGI 14,95 và DEX 16,52 nhưng còn lẫn hai dòng thuộc tính kiếm Vanilla. |
| [Lò Rèn](review/scale-04b/hm-smith.png) | [Số dư 150 vàng](review/scale-04b/hm-gold.png). Cần 155 vàng cho Longbow. Có 4/3 Shard và 2/2 Core. Vẫn thiếu 5 vàng. |

Sáu thẻ đều chuyển được bằng thao tác thật và hiện “Đang xem” trên [Rèn](review/scale-04b/hm-craft.png), [Nâng bậc](review/scale-04b/hm-upgrade.png), [Sửa chữa](review/scale-04b/hm-repair.png), [Khảm](review/scale-04b/hm-rune.png), [Ghép](review/scale-04b/hm-fusion.png), [Xem chỉ số](review/scale-04b/hm-preview.png). Chưa đánh giá nội dung khi có trang bị thật trong phiên này.

**Nhấp đã hủy · UNKNOWN.** GateQA dòng 84 đọc getEnchantmentGlintOverride khi cờ chưa tồn tại, không ghi được TAB_CHECK. Cần kiểm hasEnchantmentGlintOverride trước khi đọc giá trị trong lần đo sau. Lỗi thuộc công cụ đo. Ảnh sáu thẻ không chứng minh xử lý hủy.

**Sau đăng xuất.** Paper thoát 0, client ngắt kết nối, chưa xác nhận thoát ứng dụng. SQLite V4 kiểm tra toàn vẹn đạt. So với HJ chỉ bốn bảng thay đổi gồm players, player_floors, character_resources và material_balances. Nhân vật đời 1 lưu 75 MP, hai túi cũ khớp, túi thử không còn biểu tượng tạm. Không thay đổi ledger hay instance. Lỗi lấy khóa Yggdrasil khi cô lập mạng không cấp bằng chứng xác thực online.

## HL · Mô tả kỹ năng và xử lý nhấp chuột

- Sổ hiển thị tác dụng của cả 31 kỹ năng. Ô 1 ghi nhịp đánh gốc và lưu ý AGI theo BasicAttackRules.cadence. Cơ chế tính không đổi. Sau khi xem hồ sơ trong chat, người chơi thấy cả hai lệnh mở giao diện.
- GuiListener nhường riêng Lò Rèn cho BlacksmithMenuListener. Trước đây cả hai đều nhận nhấp đã hủy, kể cả khi lớp khác yêu cầu hủy. Nay cả hai bỏ qua sự kiện đã hủy. Không có bằng chứng giao dịch bất thường trong lượt HJ.
- [144 ca tập trung và 1.334 ca hồi quy](review/scale-04b/hl.json) đạt, giữ 1.332 ca cũ. Hai ca mới kiểm phân luồng, cờ listener và ánh xạ ô/loại nhấp. Các kiểm tra ngoại tuyến chưa chứng minh thứ tự callback trên Paper. JAR SHA-256 `B9C4BD5CA5893E577D4C3590D097FD54A978499C7F4B3FC10A3582482FF9954A` khớp 473 lớp trong lượt hồi quy.
- Sổ HTML hiện lấy thêm dòng mô tả từ PlayerJournal.purpose trong JAR HL. Các giá trị cũ, màu, biểu tượng và tọa độ giữ nguyên ở độ chính xác của HK. Đã kiểm lại 196 lựa chọn. Paper HL chưa chạy. Kiểm gộp tiếp theo cần thêm nhấp đổi thẻ Lò Rèn, nhấp đã hủy và xác minh không tạo giao dịch khi chỉ xem.

## HK · Sổ kỹ năng xem ngoại tuyến

[Tải tệp HTML](review/scale-04b/skills.html) và mở bằng trình duyệt. Chọn tộc, lớp và ô 1–7, kéo thanh xoay để xem vị trí tín hiệu. Tệp tự chứa, không kết nối server. Thông số trích từ config/skills.yml trong JAR HI. Công cụ cục bộ gọi SkillArt.of, SkillArt.model và CastCue.point trên bản đã đóng gói để lấy tên, biểu tượng, màu và tọa độ (làm tròn 4 chữ số thập phân).

Chạy `node review/scale-04b/check-skills.cjs` từ thư mục gốc. Kiểm tra logic bằng DOM tối thiểu đạt 196 lựa chọn (4 × 7 × 7), đủ 31 mã và 37 góc xoay mỗi lựa chọn, không còn tâm hạt ngoài vùng an toàn. Chưa kiểm giao diện trên trình duyệt thật. Sơ đồ này không thay bằng chứng HJ trong Minecraft.

## HI · Giao diện và tín hiệu thi triển

| Mở trong game | Quan sát | Giới hạn |
|---|---|---|
| `/ashen skills` | Bảy ô theo tộc và lớp, cùng model biểu tượng với thanh nhanh. Rê chuột để xem thông số cơ bản | Sổ chỉ đọc, không kích hoạt kỹ năng |
| Thi triển | [CastCue](src/main/java/com/ashenrealms/rpg/listeners/CastCue.java) phát 6 điểm cho đòn thường, 12 điểm cho các chiêu còn lại | Tín hiệu cục bộ khi bắt đầu, chưa xác minh tác động lên FPS |
| `/ashen profile gui` | [Hồ sơ](src/main/java/com/ashenrealms/rpg/gui/PlayerJournal.java), bốn thanh tài nguyên trong tooltip, hai nhóm chỉ số | Ảnh chụp tại thời điểm mở. Dùng đầu Vanilla chung |
| `/ashen blacksmith` | Sáu thẻ, gợi ý, số dư và thẻ đang chọn | Giữ nguyên phí và quy trình xác nhận |

**[Ngoại tuyến](review/scale-04b/hi.json)** · 137 ca tập trung nằm trong 1.332 ca hồi quy. Đối chiếu 140 XML, đủ 1.329 ca cũ, không lỗi hay bỏ qua. Ba ca mới kiểm 28 tổ hợp tộc/lớp, cách làm tròn và giới hạn tọa độ hạt. Đã khớp 402 đầu vào, 472 lớp, plugin.yml và config/skills.yml với JAR `E4C0E8CBEB6BD55C6833887E3E41F57E23400476708FF2433C1B60B42D3BE47B`.

**[HJ · Paper 1.21.4](review/scale-04b/hj.json) · PARTIAL.** Một client đăng nhập một lần trên localhost. GateQA kiểm 31 mẫu liên kết biểu tượng và nhóm hồi chiêu trên Paper, rồi mô phỏng chọn Seraphim nam. Computer Use mất kết nối trước khi chọn lớp. Chưa mở ba giao diện hoặc thi triển trong bản này. Ảnh HH thuộc phiên bản trước.

**Đối soát sau khi dừng.** Paper thoát mã 0. SQLite kiểm tra toàn vẹn đạt, giữ đủ hàng cũ và hai túi ban đầu. Hồ sơ thử chưa có lớp, 0 vàng và túi trống. Chưa xác nhận đóng client. Lỗi lấy khóa Yggdrasil xuất hiện khi cô lập mạng. Không kiểm xác thực online.

**Còn kiểm trên client.** Tiếp tục từ hồ sơ đã lưu, tránh tạo lại nhân vật. Sau chọn Ranger, kiểm bảy ô kỹ năng và thông số, bốn tài nguyên cùng hai nhóm chỉ số, sáu thẻ Lò Rèn và số dư. Ghi hình lúc dùng kỹ năng tộc, đối chiếu thanh nhanh, MP và hồi chiêu. Chưa duyệt mỹ thuật cuối, chưa triển khai production.

## Mốc DX và các kết quả trước HI

Bản DX đã qua hồi quy ngoại tuyến. Trên Paper, tám tình huống với phiên mô phỏng cho kết quả nhất quán giữa dấu khống chế, thời hạn và quyền né. Các lượt EC, EE và EH đã dùng hai client Minecraft 1.21.4 thật để kiểm Shield Bash trên localhost. [Ma trận 38 ca Vanguard](review/scale-04b/MATRIX.md) giữ **35 PASS và 3 PARTIAL** trên nhiều phiên bản. Con số này không đo phần trăm hoàn thành toàn dự án.

## Cách kiểm tra bản DX

Từ thư mục gốc của bản Git có commit `7e80db4`, chạy `python -B review/scale-04b/dx/verify_review.py` với Python 3. Công cụ [chỉ đọc](review/scale-04b/dx/verify_review.py) đối chiếu SHA-256 của 381 đầu vào Git với manifest, cộng số ca theo từng bộ và kiểm cấu trúc danh sách 446 lớp. Phép kiểm dùng nội dung commit cố định, bỏ qua thay đổi chưa commit.

Có thể thêm `--jar <tệp-JAR-DX>` và `--xml <thư-mục-Surefire-hồi-quy-DX>`. Lần đối soát cục bộ khớp SHA-256 JAR, đủ 446 lớp của Core và 128 XML với 1.177 ca, không lỗi hoặc bỏ qua. Khi thiếu tệp gốc, công cụ báo riêng phần chưa kiểm. GitHub chỉ chứa manifest cho các tệp này. Đây là đối chiếu hiện vật lưu trữ, chưa kiểm lại remap hay tái lập build.

## HG–HH · Phân biệt sáu ô kỹ năng khi không cài pack

**16/12/2026 · [Trước](review/scale-04b/hf-seraphim.png) · [Sau](review/scale-04b/hh-ready.png) · [Đang hồi](review/scale-04b/hh-cast.png) · [Hết hồi](review/scale-04b/hh-recovered.png)**

- `PaperHotbar.create` đặt item model Vanilla riêng cho ô 2–7 và thêm số ô vào tên. Giữ nguyên vật phẩm nền, PDC, quy tắc xác thực, nhóm hồi chiêu, ô 1 và vật phẩm thật. Kỹ năng lạ dùng lại hình tinh thể. Không thay đổi cân bằng, schema hoặc pack.
- [HG ngoại tuyến](review/scale-04b/hg.json) đạt 96/96 tập trung, 1.329/1.329 hồi quy, không bỏ qua ca nào. Đối chiếu 27 đường dẫn định nghĩa, model và chữ ký PNG trong cache 1.21.4. Kiểm tra mỗi tổ hợp trong 28 tổ hợp có sáu biểu tượng khác nhau.
- [HH trên Paper](review/scale-04b/hh.json) đối chiếu 466 lớp Java. GateQA gọi trực tiếp bộ tạo ItemStack và kiểm tra nhận dạng trên 31 mẫu tách khỏi túi người chơi. Bốn đòn thường không gán model mới. 27 kỹ năng còn lại khớp model, tên, số ô và nhóm hồi chiêu.
- **Một nhân vật thật trong sandbox.** GateQA mô phỏng chọn tộc, giới tính và lớp. Client từ cache thực hiện bài tập rồi chọn ô 6 và bấm K, phím dùng vật phẩm trong cấu hình thử. Bảy ô khớp chủ và mã kỹ năng. Với Celestial Blessing, MP từ 90 xuống 75, khiên +19 và ảnh F2 ghi còn 29,7 giây hồi. Sau đó lớp phủ hồi chiêu biến mất. Khi thoát, SQLite lưu 75 MP, không lưu biểu tượng tạm trong túi. Dữ liệu cũ nguyên trạng, client và Paper thoát mã 0.
- **Giới hạn.** Chưa kiểm trực quan mọi tổ hợp hoặc thi triển cả 27 kỹ năng trên bản này. Biểu tượng Vanilla chưa phải mỹ thuật cuối. RELEASE HOLD.

## HF · Kiểm tra menu và thanh kỹ năng trên Paper

**16/12/2026 · PASS trong phạm vi nội dung.** Đóng gói từ 396 đầu vào HE. So sánh 466 lớp trong JAR với lớp đã kiểm thử. [Bằng chứng và mã băm](review/scale-04b/hf.json).

- **Menu dựng trên server.** GateQA gọi trực tiếp phương thức tạo menu bằng reflection trên Paper 1.21.4. Với 7 tộc, mỗi tộc có 4 lớp và hai trạng thái hiển thị giá. Cả 56 mô tả đều khớp ô, mã lớp, tên kỹ năng theo cấu hình trong JAR và giá tại 150 vàng. Có giá 15 dòng, ẩn giá 13 dòng. Đã bỏ màu trước khi so văn bản.
- **Một client localhost.** Nhân vật thử Seraphim nam đánh và né tại Valthera, nhận 150 vàng cùng 4 Shard và 2 Core. Ba lần mở [menu thật](review/scale-04b/hf-menu.png) qua lệnh với quyền Thợ Rèn bật, tắt rồi khôi phục. Cả 12 mô tả khớp bộ dựng trên server. GateQA mô phỏng nhấp chọn tộc, giới tính và lớp Ranger.
- **Sau chọn.** Bảy ItemStack khớp vị trí, mã kỹ năng và chủ trong PDC. [Ảnh ô 6](review/scale-04b/hf-seraphim.png) hiện Celestial Blessing. Giá Longbow thiếu 5 vàng. Sau khi thoát, hồ sơ Ranger đời 1 và ví khớp, túi không lưu biểu tượng tạm. SQLite toàn vẹn, dữ liệu cũ và hai túi có sẵn nguyên trạng. Client và Paper đều thoát mã 0.

Chưa kiểm độ dễ đọc khi rê chuột ở các GUI scale hoặc hiệu ứng chiến đấu 28 tổ hợp. Ảnh cho thấy sáu ô 2–7 có cùng hình tinh thể. RELEASE HOLD.

## HE · Xem trước thanh kỹ năng khi chọn lớp

**16/12/2026 · 28/28 tổ hợp khớp ngoại tuyến.** Menu ghi thao tác chuột mặc định ở ô 1 và 2–7, đánh số bốn kỹ năng lớp, thêm kỹ năng tộc ở ô 6 và giữ tuyệt kỹ ở ô 7. Ví dụ, Ranger Human có Human Resolve giữa Shadow Step và Rain of Arrows. Ranger Seraphim có Celestial Blessing ở cùng vị trí. Mô tả giảm từ 19 xuống 15 dòng khi có giá rèn, còn 13 dòng khi ẩn giá. Giữ vai trò, chỉ số, quyền xem giá và xử lý nhấp chọn.

[Kiểm thử](src/test/java/com/ashenrealms/rpg/gui/ClassHotbarPreviewTest.java) duyệt 7 tộc × 4 lớp, so sánh với SkillHotbar nạp từ skills.yml, kiểm tra đòn thường theo lớp và tên kỹ năng ô 2–7. Một ca riêng kiểm tra menu thiếu thông tin tộc. [Kết quả](review/scale-04b/he.json) gồm 70/70 tập trung và 1.326/1.326 hồi quy, không bỏ qua ca nào. XML ghi số thứ tự từng ca, tên cặp lấy theo thứ tự hai enum trong nguồn.

Chưa kiểm trên Paper bản HE. Ảnh HD thuộc bản trước. Số tổ hợp khớp tên và ô không chứng minh 28 bộ kỹ năng đã được kích hoạt trong game. Không thay đổi chi phí, hồi chiêu hoặc sát thương.

## HD · Quyền xem giá trước khi chọn lớp

**16/12/2026 · PASS trên Paper cho nội dung và quyền khi mở menu.** Một nhân vật Human mới trên localhost hoàn thành bài đánh và né, nhận 150 vàng trong sandbox bật thưởng. Cùng nhân vật mở [menu chọn lớp](review/scale-04b/hd-menu.png) ba lần qua lệnh client. GateQA đọc mô tả ItemStack tại InventoryOpenEvent, tạm thu hồi quyền Thợ Rèn riêng trên nhân vật thử rồi gỡ quyền phủ định trước lần mở cuối.

| Ô | Gợi ý trước khi chọn | Có quyền | Thiếu quyền | Trả quyền |
|---|---|---|---|---|
| 10 | Vanguard · Greatsword | Đủ 150 vàng | Ẩn | Khớp |
| 12 | Arcanist · Staff | Thiếu 10 vàng | Ẩn | Khớp |
| 14 | Ranger · Longbow | Thiếu 5 vàng | Ẩn | Khớp |
| 16 | Warden · Tower Mace | Thiếu 15 vàng | Ẩn | Khớp |

[Đối soát](review/scale-04b/hd.json) xác nhận mỗi ô chỉ mất hai dòng rèn khi thiếu quyền. Các dòng văn bản khác khớp sau khi bỏ mã màu. GateQA mô phỏng nhấp chọn tộc, giới tính và Ranger. [Ảnh sau chọn](review/scale-04b/hd-ranger.png) xác nhận Longbow 150/155, Shard 4/3 và Core 2/2. SQLite sau shutdown lưu Ranger đời 1, 150 vàng, 4 Shard, 2 Core. Các hàng và túi đồ cũ giữ nguyên. Client và server thoát mã 0.

**Giới hạn.** Ảnh menu cho thấy bốn biểu tượng. Chưa có ảnh rê chuột để đánh giá 19 dòng mô tả ở từng GUI scale. Chưa thử đổi quyền trong lúc giữ nguyên menu hoặc rèn Longbow. P07 và RELEASE HOLD giữ nguyên.

## HC · Biết chi phí trước khi chọn lớp

Trong menu chọn lớp, người có quyền dùng Thợ Rèn thấy vũ khí T1 và số vàng đang có so với giá rèn. Ví dụ, Warden thấy «Vàng 150/165 • thiếu 15». Số dư chỉ phản ánh lúc mở menu. Đủ vàng chưa đảm bảo đủ vật liệu. Thợ Rèn vẫn kiểm tra lại khi giao dịch.

- **Nguồn vàng.** Trong `src/main`, `CharacterRepository.finishTraining` dùng dấu thưởng theo đời nhân vật để cấp một lần 150 vàng khi bật `valthera-smith-grant`. Mặc định tắt. `CharacterManager.creditGoldAsync` có thể cộng tiền nhưng không tìm thấy lời gọi từ gameplay. Kiểm tra thêm các điểm ghi vàng và cập nhật cache chưa cho thấy đường kiếm tiếp 5–15 vàng trong Core sau thưởng. Phạm vi này không bao gồm plugin ngoài.
- **Triển khai.** `GuiManager.openClassSelection` lấy số dư đã lưu trong cache và kiểm tra quyền. `ClassSelectionGui.create` thêm hai dòng vào mô tả nếu có gợi ý. `BlacksmithGui.classPreview` dùng cùng bộ lọc công thức và cách tính phần thiếu với lệnh tra giá. Không truy vấn DB mới khi mở menu, không cấp tiền hoặc đổi giá.
- **[Kiểm chứng](review/scale-04b/hc.json).** Lần biên dịch đầu dừng do kiểu danh sách Adventure. Sau khi chỉ định kiểu Component, 41/41 tập trung và 1.297/1.297 hồi quy đạt. Bảy ca mới kiểm tra bốn lớp, ví rỗng, dư vàng và thiếu công thức. Chưa đo độ dài tooltip hoặc điều kiện ẩn theo quyền trong client. Ảnh HB thuộc bản trước HC.
- **P07 chờ duyệt.** Đề xuất thử mức 165 vàng cho khoản thưởng tùy chọn ở sandbox riêng nếu muốn cả bốn lớp rèn được ngay. Mức này để lại 15/10/5/0 vàng lần lượt cho Vanguard/Ranger/Arcanist/Warden. Chưa áp dụng, chưa đổi cân bằng.

## HB · Sau tập luyện, ba lớp đủ nguyên liệu nhưng thiếu vàng

**16/12/2026 · PASS trong phạm vi tra giá.** Trên Paper 1.21.4, cả ba nhân vật Human nam mới đều nhận 150 vàng, 4 Ashen Iron Shard và 2 Mossy Stone Core khi hoàn thành bài tập Valthera. Mỗi công thức dưới đây cần 3 Shard và 2 Core. Kết hợp với HA, lệnh `/ashen blacksmith cost` đã gợi ý đúng vũ khí Tầng 1 cho bốn lớp.

| Ảnh trong game | Món T1 | Giá | Còn thiếu |
|---|---|---:|---:|
| [Ranger](review/scale-04b/hb-ranger.png) | Longbow | 155 | 5 |
| [Arcanist](review/scale-04b/hb-arcanist.png) | Staff | 160 | 10 |
| [Warden](review/scale-04b/hb-warden.png) | Tower Mace | 165 | 15 |

**Cách kiểm tra.** Ba client chạy lần lượt trên localhost. GateQA chuẩn bị điểm xuất phát và mô phỏng thao tác chọn tộc, giới tính, lớp trong GUI. Client thực đi tới Valthera, đánh trúng golem đứng yên, né và tra giá. Tùy chọn thưởng được bật riêng trong sandbox. Không cấp bù, chưa thử rèn ba món trên.

**[Đối soát HB](review/scale-04b/hb.json).** Sau khi ba client và Paper thoát với mã 0, SQLite kiểm tra toàn vẹn thành công. Mỗi nhân vật đời 1 có đúng hai dấu hoàn thành bài tập và nhận thưởng, số dư khớp ảnh. Không phát sinh instance hoặc giao dịch rèn. Túi đã lưu của ba nhân vật mới trống. Các hàng dữ liệu cũ và hai túi có sẵn giữ nguyên.

P07 chờ quyết định về nguồn vàng đầu game. Giữ nguyên giá, thưởng mặc định tắt và RELEASE HOLD.

## GZ–HA · Tra chi phí vũ khí theo lớp

Sau khi chọn lớp, dùng `/ashen blacksmith cost` để xem một vũ khí dùng hai nguyên liệu Tầng 1, số dư và phần còn thiếu. Nếu có nhiều lựa chọn hợp lệ, ưu tiên ít vàng nhất rồi mã công thức. Bỏ qua mã trang bị có nhiều công thức để tránh báo nhầm giá. Lệnh có mã cụ thể vẫn xem được món của lớp khác. Menu rèn ghi rõ lớp sử dụng và số nguyên liệu ngay ở nút xác nhận. Không đổi quyền rèn hay quyền trang bị.

| Lớp | Gợi ý | Giá | Thiếu nếu có 150 vàng |
|---|---|---:|---:|
| Vanguard | Greatsword | 150 | 0 |
| Ranger | Longbow | 155 | 5 |
| Arcanist | Staff | 160 | 10 |
| Warden | Tower Mace | 165 | 15 |

- [GZ ngoại tuyến](review/scale-04b/gz.json) kiểm bốn lớp, hồ sơ chưa chọn lớp, công thức ở tầng cao hơn và công thức trùng. Đạt 31/31 tập trung và 1.290/1.290 hồi quy, 136 XML. 395 đầu vào khớp và 466 lớp Java trong JAR khớp hồi quy.
- [HA trên Paper 232](review/scale-04b/ha.json) chỉ nạp AshenRPG trên bản sao GP. Một Vanguard đã chi hết thưởng. [Lệnh không mã](review/scale-04b/ha-starter.png) báo thiếu 150 vàng, 4 Shard và 2 Core. [Tra cứu Staff](review/scale-04b/ha-other.png) báo khác lớp, thiếu 160 vàng, 3 Shard và 2 Core. Ở 960×600, từ cuối câu hướng dẫn xuống dòng riêng.
- Hai lệnh qua Minecraft 1.21.4 localhost. Không phát giao dịch. Một kiếm đúng ID, WP 18, STR 21,28, VIT 18,4. Dữ liệu SQLite được so sánh chỉ đổi thời gian cập nhật nhân vật. Inventory chỉ khác viết hoa mã màu tên. Client và server thoát mã 0.
- Chưa thử trên Paper với nhân vật ba lớp khác, lời nhắc ngay lúc chọn lớp và tooltip nút rèn mới. Gợi ý không giải quyết chênh lệch vàng. P07 chờ Owner, thưởng thử mặc định tắt, RELEASE HOLD.

## GY · ADM-03 khi đổi phiên ngay trong một tick

**Đạt ngoại tuyến, ADM-03 vẫn PARTIAL.** [Hai biến thể](src/test/java/com/ashenrealms/rpg/skills/ReplacedResourceLifeTest.java) đặt hai Heavy Strike cùng đến hạn ở 550 ms. Khi Core phát kết quả đòn đầu, bộ kiểm thử thay phiên của người còn lại và cho người đó vận Heavy Strike mới ngay trong hàm nhận sự kiện. Thử cả hai thứ tự thay bộ tài nguyên trước và sau khi thoát. Không phụ thuộc thứ tự duyệt người chơi.

- Trước hạn một nano giây chưa có đòn. Đến hạn, đòn đầu trúng, đòn thứ hai của phiên cũ bị vô hiệu. Phiên thay thế chưa chịu hồi chiêu cũ, chỉ giữ chi phí của lần vận mới. Đến hạn mới, thêm đúng một đòn với mã cast mới. Gọi thêm một tick tại cùng thời điểm không gây thêm tác động hay phí.
- [PaperSkills](src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java) đăng ký tick chung và dọn kỹ năng khi thoát. [CastArbiter.advance](src/main/java/com/ashenrealms/rpg/skills/CastArbiter.java) duyệt bản sao danh sách, kiểm lại phiên và token. Không thấy lịch riêng gọi commit cho từng Heavy Strike. GY sử dụng chính vòng duyệt này. Thao tác thay phiên trong hàm nhận sự kiện là giả lập có chủ đích.
- [Kết quả](review/scale-04b/gy.json) 18/18 tập trung, 1.285/1.285 hồi quy. Hai lỗi thiếu bảng trong XML thuộc hai ca của [ResourcePersistenceStabilityTest](src/test/java/com/ashenrealms/rpg/ResourcePersistenceStabilityTest.java) chủ động xóa hoặc đổi tên bảng trên DB tạm. Không lỗi hoặc bỏ qua trong 136 XML. Chỉ thêm kiểm thử. Giữ JAR GW. Chưa thấy sự kiện muộn tự nhiên xuyên phiên trên Paper. Không đổi 35/38 hoặc RELEASE HOLD.

## GW–GX · Kết quả Thợ Rèn và đóng menu sớm

Trước đây mọi giao dịch đã ghi nhận và giao xong đều có thể hiện “Thành công”, kể cả khi nâng cấp trượt hoặc khảm thất bại. Giờ [SmithFeedback](src/main/java/com/ashenrealms/rpg/gui/SmithFeedback.java) đối chiếu mã yêu cầu, trạng thái giao dịch và biến đổi của món đã chọn với kết quả Core trả về. Giao dịch chưa rõ yêu cầu đối soát. Không tự thử lại. Cảnh báo trước về mất phí, mất đá, hỏng ô theo cấu hình và ngưỡng Pity. Không đổi RNG, phí, SQLite V4 hay vòng đời vật phẩm.

| Ca | Đã xác minh | Giới hạn |
|---|---|---|
| [GW ngoại tuyến](review/scale-04b/gw.json) | 30/30 tập trung, 1.283/1.283 hồi quy, 136 XML, không bỏ qua. Giữ đủ 1.278 ca cũ. SQLite thử với RNG xác định cho ba lượt trượt T1, Pity lên T2, sửa đồ, mở ô, hỏng ô, sửa ô và khảm thành công. | Thử thông báo từ kết quả Core. Các nhánh lỗi DB, sai mã, sai món và khảm trượt giữ nguyên ô dùng dữ liệu kiểm thử. |
| [GX Paper 232](review/scale-04b/gx.json) | Bản sao GP, 0 vàng, không đá. Không chọn món → 0 yêu cầu. Chọn Greatsword T1 → giá 200 vàng, 2 đá T1, tỉ lệ cơ bản 85%. Đúng một yêu cầu bị từ chối thiếu đá, trước RNG. [Chat sau khi đóng menu](review/scale-04b/gx-rejected.png) hiển thị cả hai cảnh báo. | GateQA phát sự kiện Bukkit tại ô 1, 40, 10, 40 rồi đóng menu. Một client thật, lệnh và F2 qua Computer Use. Chưa kiểm trượt có tính phí trên Paper. |

Sau khi Core tạm ngưng hiệu lực để kiểm giao dịch, cùng instance trở về revision 0, Weapon Power 18, STR 21,28 và VIT 18,4. Một kiếm trong playerdata. Chỉ khác cách viết hoa mã màu tên. Dữ liệu SQLite đối chiếu chỉ thay thời gian cập nhật người chơi. Cả hai tiến trình thoát mã 0. Đối chiếu 395 đầu vào, 466 lớp Java đóng gói khớp hồi quy. SHA-256 JAR `8E024AD5F650EBED6FD9906818A2C0CE4FE30FFE8B55644069F7FAC3F2101A8B`.

RT-11 nhánh trượt có commit vẫn PAPER NOT_RUN. P05–P07 chưa chốt. RELEASE HOLD.

## GR–GU · Xem trước khi nâng cấp

Trong `/ashen blacksmith`, mở ống nhòm ở hàng trên, chọn món đang trang bị rồi nhấn ống nhòm phía dưới để đọc trong chat. Dòng bên phải là dự báo **nếu nâng cấp thành công**. Không cần đủ vàng để xem.

| Greatsword | T1 hiện tại | T2 dự báo |
|---|---:|---:|
| Sức mạnh vũ khí | 18,00 | 20,70 |
| STR | 21,28 | 22,29 |
| VIT | 18,40 | 18,92 |
| HP tối đa | 383,90 | 389,59 |

- [GR](review/scale-04b/gr.json) kiểm 22 ca tập trung và 1.278 ca hồi quy, giữ đủ 1.272 ca trước. Sáu ca mới kiểm lựa chọn, chủ sở hữu, đời, revision, thay món, kiếm tạm mất hiệu lực và T7. Dự báo dùng bộ trang bị có hiệu lực. Nâng cấp, sửa và khảm Rune cũng yêu cầu chọn đúng món, không lấy món đầu thay thế.
- [GS](review/scale-04b/gs.json) phát hiện [thanh tài nguyên che một phần dự báo](review/scale-04b/gs-overlap.png). [GT](review/scale-04b/gt.json) dùng lại khoảng đọc hồ sơ 10 giây cho thanh trạng thái lúc nghỉ. [Thanh tài nguyên hiện lại](review/scale-04b/gu-hud.png) sau khi đọc. 20 ca tập trung và 1.278 ca hồi quy đều đạt.
- [GU](review/scale-04b/gu.json) kiểm lại [chat trong Minecraft 1.21.4](review/scale-04b/gu-preview.png) ở 960×600 trên Paper 232 localhost. Hai lần dùng hai bản sao riêng từ GP, một client thật mỗi lần. GateQA phát sự kiện chọn ô 5, 10 và 40 trên GUI thật. Chưa kiểm thao tác chuột thủ công hoặc mọi tỷ lệ giao diện.
- Không thực hiện nâng cấp. Dữ liệu SQLite đối chiếu chỉ đổi thời gian cập nhật của người vào lại. Kiếm T1 giữ cùng instance và revision 0, chỉ đổi cách viết hoa mã màu tên. Chưa xác minh mọi loại giáp trên Paper. P05–P07 và RELEASE HOLD giữ nguyên.

## GO–GP · Từ nhân vật mới đến Greatsword T1

**Đã kiểm một hành trình trong sandbox.** Đề xuất thử nghiệm `progression.valthera-smith-grant` mặc định tắt. Khi bật cùng hướng dẫn Valthera, Core ghi 150 vàng, 4 Ashen Iron Shard, 2 Mossy Stone Core và dấu thưởng theo đời nhân vật trong cùng giao dịch SQLite V4 với hoàn thành hướng dẫn. Mức thử lấy theo một công thức hiện tại, chưa chốt cân bằng. Không có cấp bù tự động cho người đã hoàn thành. Lệnh quản trị đổi cờ không trả thưởng.

- [GO ngoại tuyến](review/scale-04b/go.json) đạt 61/61 tập trung và 1.272/1.272 hồi quy. Kiểm hai yêu cầu liên tiếp, sai phiên và đời, chưa mở tầng, tràn số, lỗi ghi nguyên liệu thứ hai, lỗi ghi nhiệm vụ, restart và bật tắt cờ hướng dẫn. 394 đầu vào và 464 lớp khớp JAR.
- [GP trên Paper 232](review/scale-04b/gp.json) dùng client 1.21.4 từ cache. Nhân vật Human nam mới, số dư 0, vào Nexus, đi Valthera, đánh golem đứng yên và né, chọn Vanguard. [Đủ 150/4/2](review/scale-04b/gp-ready.png), rèn một lần, chọn ô 8 và dùng `/ashen equip`. [Số dư về 0/0/0](review/scale-04b/gp-equipped.png). Weapon Power 18, độ bền 140/140, revision 0. Một giao dịch DELIVERED, một instance và một stack cùng ID ở playerdata, đúng chủ đời 1. Các hàng và hai inventory cũ nguyên vẹn.
- GateQA tạo Nexus thử, đặt điểm vào và mô phỏng năm sự kiện chọn ô trong menu tộc, giới tính, lớp, công thức và nút rèn. Đánh, né, chọn ô 8 và các lệnh dùng client thật. Không cấp bằng SQL, không gọi thẳng engine rèn. Client và Paper thoát mã 0.
- Chưa kiểm click vật lý, restart Paper với kiếm mới hay vòng lặp kiếm tài nguyên dài hạn. Thưởng hướng dẫn không thay thế loot M4. Chưa duyệt mức thưởng production. RELEASE HOLD.

## GM–GN · Xem số nguyên liệu còn thiếu trước khi rèn

Dùng `/ashen blacksmith cost wpn_vanguard_greatsword` hoặc nhập `/ashen blacksmith cost ` rồi nhấn Tab. Người chơi có quyền Thợ Rèn xem được số đang có, số cần và phần thiếu. Lệnh đọc vàng và hai số dư cùng lúc theo UUID và đời nhân vật. Kết quả chỉ có giá trị tại thời điểm đọc. Việc chi tiêu vẫn do giao dịch rèn kiểm tra. Mở GUI như cũ bằng `/ashen blacksmith`.

- [GM ngoại tuyến](review/scale-04b/gm.json) đạt 22/22 tập trung và 1.265/1.265 hồi quy. Đã kiểm ví trống, số dư một phần, tài sản thuộc người khác, sai đời, yêu cầu lặp, đủ và dư. 394 đầu vào khớp, 463 lớp khớp JAR.
- [GN trên Paper 232](review/scale-04b/gn.json) dùng bản sao GJ, đúng một client 1.21.4 từ cache. Tab hoàn thành mã từ `wpn_vanguard_gr`. [Cả hai lần tra cứu](review/scale-04b/gn-cost.png) đều báo thiếu 150 vàng, 4 Ashen Iron Shard, 2 Mossy Stone Core. Mã không tồn tại bị từ chối giữa hai lần. Các bảng SQLite chỉ đổi players.updated_at của người thử, ba inventory giữ nguyên, client và server thoát mã 0.
- Chưa kiểm thao tác rê chuột đọc lệnh trên biểu tượng công thức. Giá trong recipes.yml vẫn là đề xuất. Chưa xác minh đường kiếm đủ cả hai nguyên liệu và vàng bằng gameplay từ nhân vật mới. GN không cấp tài nguyên, không rèn và không thay đổi tỷ lệ rơi. RELEASE HOLD.

## GK–GL · Hồ sơ sau khi chọn lớp

**Đã khắc phục chồng chữ trong mẫu GJ ở 960×600.** Trước đây việc nhường chỗ cho chat phụ thuộc vào gợi ý hướng dẫn. Nhân vật đã chọn lớp không còn gợi ý. Nay lệnh `/ashen profile` có dữ liệu mở khoảng đọc riêng 10 giây cho đúng phiên và thế giới. Cảnh báo, trạng thái chiến đấu và hiệu ứng đang hoạt động vẫn được ưu tiên.

- [GK ngoại tuyến](review/scale-04b/gk.json) đạt 36/36 tập trung và 1.262/1.262 hồi quy, gồm 1.261 ca cũ. Ca mới kiểm tra sai phiên, sai thế giới, xem lại trước hạn và hết hạn. Đối chiếu 392 đầu vào và 462 lớp trong JAR.
- [GL trên Paper 232](review/scale-04b/gl.json) dùng bản sao sau khi GJ thoát, một client 1.21.4 từ cache và riêng AshenRPG. Human nam Vanguard đời 1 vẫn hoàn thành hướng dẫn. [Hồ sơ ở giây 7](review/scale-04b/gl-profile.png) đọc rõ. [HUD ở giây 12](review/scale-04b/gl-restored.png) trở lại với HP 250/346, MP 90/90, STA 85/120 và Poise 65/109. Đây là hai thời điểm quan sát, chưa đo chính xác tick chuyển trên client.
- Ba inventory lưu trên đĩa giữ nguyên. SQLite chỉ thay đổi players.updated_at của nhân vật thử. Client và server cùng thoát mã 0. Chưa mở rộng kết luận sang các GUI scale khác hoặc khi giao chiến. RELEASE HOLD.

## GJ · Nhân vật mới từ Nexus đến Vanguard

**PASS trong mẫu có mô phỏng thao tác chọn ô.** Paper 1.21.4 build 232, JAR GG tại `ea3aa14`, một client 1.21.4 từ cache trên localhost. GateQA đặt điểm vào Nexus và phát ba sự kiện InventoryClickEvent trên đúng menu đang mở cho Human, Nam và Vanguard. Chưa kiểm chuột thật. Client gửi lệnh, đánh trúng golem đứng yên và né bằng F. Cổng cùng hướng dẫn là tùy chọn của sandbox.

| Mốc | Kết quả |
|---|---|
| Trước và sau đòn đánh | Chưa cho chọn lớp tại Nexus. Đến Valthera, [đạt 1/2](review/scale-04b/gj-hit.png) vẫn bị chặn. |
| Sau khi né | [Mở bốn lớp](review/scale-04b/gj-classes.png). Sau khi chọn Vanguard, lệnh chọn lại và trở lại sân tập bị từ chối trong trạng thái đã thử. |
| Sau khi thoát | SQLite thêm đúng một hàng mỗi bảng players, player_floors, character_generations và character_resources. Đời 1, nhiệm vụ floor_01_tutorial hoàn thành. HP 250, MP 90, STA 85, Poise 65. Mọi hàng cũ và hai inventory cũ giữ nguyên. Inventory mới lưu 0 stack sau khi dọn thanh kỹ năng tạm. |

[Đối soát GJ và SHA-256](review/scale-04b/gj.json) · Paper và client thoát mã 0. GJ chưa thử restart. Ảnh hồ sơ cục bộ cho thấy HUD chồng dòng tài nguyên sau khi chọn lớp tại 960×600. Cần kiểm lại khả năng đọc khi không còn gợi ý tập luyện. Không thay đổi ma trận 38 ca hoặc quyền phát hành.

## GG–GI · Từ Nexus đến sân tập Valthera

**Đạt trong mẫu Paper 1.21.4 build 232 trên localhost.** Nhân vật Drakari đời 2 dùng client thật. GateQA tạo Nexus phẳng, đặt nhân vật ở đó và chặn ô phía trên điểm đến. [Lệnh chọn lớp](review/scale-04b/gi-hint.png) chỉ đường. Lần đầu dùng `/ashen valthera` [bị từ chối](review/scale-04b/gi-blocked.png), người chơi vẫn ở Nexus. Sau khi GateQA dỡ vật cản, người chơi gõ lại lệnh. Paper ghi đúng một chuyển thế giới từ Nexus tới Valthera tại (8,5 · −60 · 3,5), client nhận bài tập. [Trình tự và SHA-256](review/scale-04b/gi.json). Hai ảnh F2 ghi bước chỉ dẫn và từ chối. Bằng chứng đến sân tập lấy từ sự kiện chuyển thế giới và log client.

- [GG ngoại tuyến](review/scale-04b/gg.json) đạt 36/36 tập trung, 1.261/1.261 hồi quy, 135 XML, giữ đủ 1.256 ca trước. Đối chiếu 392 đầu vào và 462 lớp. GH dừng trước login do thiếu layers của thế giới thử. Sau khi sửa cấu hình tạo thế giới trong công cụ QA, GI chạy riêng cùng JAR Core.
- Hai lượt Paper và một client thoát mã 0. SQLite V4 toàn vẹn, chỉ thay đổi `players.updated_at`. Inventory NBT hai nhân vật, sáu instance, năm liên kết và 25 giao dịch khớp trước/sau. Lỗi lấy khóa Yggdrasil khi cô lập mạng. Không kiểm xác thực online.
- [Cổng thử](src/main/java/com/ashenrealms/rpg/listeners/TrainingGate.java) chỉ phục vụ Tầng 1 đã mở. Đọc hồ sơ và quyền theo đời nhân vật, kiểm lại phiên, quyền, trạng thái chiến đấu và trang bị trước khi đi. Không cấp tầng hay hoàn thành nhiệm vụ. Yêu cầu cũ hết hạn sau 5 giây. Không có đích dự phòng.
- **Mặc định tắt.** Sandbox bật cả `progression.valthera-training` và `progression.nexus-training-gate`. Cần hai world đã nạp, chunk đích đang nạp và vị trí dành riêng trong `combat.yml` như dưới đây. Tọa độ là ví dụ thử. Đặt lodestone dưới chân và chừa hai ô AIR trong biên. Không đổi điểm hồi sinh.

```yaml
valthera-training-spawn:
  world: floor_01_valthera
  x: 8.5
  y: -60
  z: 3.5
```

GI dùng dịch chuyển Paper giữa hai world đã nạp. Chưa kiểm Multiverse-Core, GUI Tháp, mở tầng cao hơn, lần đăng nhập đầu ở Nexus hoặc toàn tuyến tạo nhân vật đến chọn lớp. GateQA chỉ dùng trong sandbox. RELEASE HOLD.

## GE và GF · Đọc hướng dẫn Valthera ở 960×600

**Đạt trong mẫu có hướng dẫn mới, ngoài giao tranh.** GD cho thấy thanh tài nguyên xuất hiện cùng vị trí với các dòng chat. Khi bật bài tập, [PaperSkills](src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java) báo cho [ActionBarPublisher](src/main/java/com/ashenrealms/rpg/listeners/ActionBarPublisher.java) nhường chỗ cho hướng dẫn trong 10 giây theo từng mạng sống. Chỉ xóa phần hiển thị thuần tài nguyên một lần. Cảnh báo, khiên, trạng thái giao tranh, kỹ năng và hiệu ứng vẫn ưu tiên. HUD lấy số liệu mới khi hiện lại. Không thay đổi các chỉ số hoặc thanh tim Vanilla.

| Kiểm tra | Trước | Sau |
|---|---|---|
| Hồ sơ 0/2 | [GD](review/scale-04b/gd-zero.png) | [GF](review/scale-04b/gf-zero.png) |
| Chọn lớp 1/2 | [GD](review/scale-04b/gd-one.png) | [GF](review/scale-04b/gf-one.png) |
| Trước và sau né | [STA 110](review/scale-04b/gf-restored.png) | [Đã hoàn thành](review/scale-04b/gf-done.png) · [STA 85](review/scale-04b/gf-sta.png) |

[GE ngoại tuyến](review/scale-04b/ge.json) đạt 48/48 tập trung, 1.256/1.256 hồi quy, đủ 1.253 ca GC. Ba ca thêm kiểm thời hạn, ưu tiên và tách phiên. [GF Paper](review/scale-04b/gf.json) dùng JAR khớp 460 lớp, 390 đầu vào và cùng cấu hình GD. Nhân vật thử đánh golem bằng J rồi né bằng F. Quan sát trực tiếp IFRAME trong lúc né. Sau đó SQLite giữ đúng một mục hướng dẫn. Sáu instance, năm liên kết, 25 giao dịch và Inventory NBT của hai nhân vật không đổi. Paper và client thoát mã 0.

Giới hạn gồm các dòng chat cũ khi mở lại lịch sử sau 10 giây, thông báo khác, HUD ưu tiên lúc giao tranh và các GUI scale chưa kiểm. Chưa kiểm restart bản GE. Bài tập vẫn mặc định tắt. RELEASE HOLD.

## GD · Valthera trên Paper sau khi bổ sung hướng dẫn

**Chức năng đạt trong mẫu. Khả năng đọc còn PARTIAL ở 960×600.** [Bằng chứng và SHA-256](review/scale-04b/gd.json) cho GC `33a5271`, 390 đầu vào và 460 lớp khớp hồi quy. Paper 232, client 1.21.4 từ cache, localhost offline, chỉ AshenRPG, bật bài tập riêng. Console đặt vị trí và tạo golem đứng yên. Người chơi thử Drakari đời 2 thao tác qua Computer Use, không đặt cờ hoàn thành bằng lệnh.

| Trạng thái | Quan sát |
|---|---|
| [Trước khi đánh](review/scale-04b/gd-zero.png) | Cả hai lệnh hiện 0/2, menu khóa. Thanh tài nguyên đè lên hướng dẫn trong hồ sơ. |
| [Đánh bằng J ở ô 1](review/scale-04b/gd-one.png) | Golem còn 87,5 HP. Cả hai lệnh hiện 1/2 và nhắc né. Menu khóa, một phần thông báo bị che. |
| [Né bằng F](review/scale-04b/gd-menu.png) | STA 110 → 85, client nhận thông báo hoàn thành rồi mở được menu bốn lớp. Chưa chọn lớp, chưa quan sát khoảng chờ commit 2/2. |
| [Khởi động lại và vào lại](review/scale-04b/gd-restart.png) | Hồ sơ báo đã hoàn thành, không còn chỉ dẫn 0/2 hay 1/2. Menu mở lại, STA vẫn 85. |

Hai lần dừng sạch, Paper và client đều thoát mã 0. SQLite toàn vẹn, một mục `floor_01_tutorial`, 6 instance, 5 liên kết, 25 giao dịch và Inventory NBT của hai hồ sơ khớp ban đầu. Golem không bị giết để tránh sinh chiến lợi phẩm. Lỗi lấy khóa công khai Yggdrasil trong môi trường chặn mạng, chưa kiểm xác thực online. Ở mốc GD chưa nghiệm thu đường đến Valthera từ Nexus. GI bổ sung mẫu lệnh thử. RELEASE HOLD.

## GC · Hướng dẫn Valthera theo tiến độ

Khi bật `progression.valthera-training`, người chơi đủ điều kiện có thể xem lại bài tập bằng `/ashen profile` hoặc khi chưa mở được `/ashen class`. Ngoài Valthera có chỉ dẫn đến Tầng 1. Trong vùng tập, 0/2 nhắc cả hai thao tác, 1/2 chỉ nhắc bước còn lại, 2/2 chờ xác nhận lưu. Lệnh xem không ghi tiến độ, không mở khóa lớp, không di chuyển người chơi. Bài tập vẫn mặc định tắt.

**[Ngoại tuyến](review/scale-04b/gc.json)** đạt 28/28 tập trung và 1.253/1.253 hồi quy, 134 XML. Đã đối chiếu 390 đầu vào và giữ đủ 1.250 ca FY. [Ba ca mới](src/test/java/com/ashenrealms/rpg/listeners/ValtheraTrainingTest.java) kiểm hai thứ tự đánh và né, đọc lặp, cách ly đời nhân vật, mạng sống, thế giới và phiên. Ở mốc GC chưa kiểm Paper. GD bên trên đã xem hai lệnh ở 0/2 và 1/2, quan sát mở menu sau thông báo lưu và kiểm hồ sơ sau đăng nhập lại. FM chỉ chứng minh bài tập gốc. Chưa có tuyến tự đi từ Nexus đến Valthera được xác minh.

## GB · Iron Wall và hồi MP khi vào lại nhanh

**Đạt trong mẫu Paper 1.21.4 build 232, cùng JVM, hồi thụ động bật trong sandbox.** Hai client từ cache kết nối nối tiếp bằng cùng nhân vật. Plugin QA chọn ô 4 và phát một sự kiện Bukkit `RIGHT_CLICK_AIR`. Có tiêu hao thực qua Core, chưa chứng minh thao tác phím K. Lượt GA trước đó gặp GLFW ở menu và chưa đăng nhập.

| Mốc kể từ lúc trừ 22 MP | Quan sát |
|---|---|
| 1,225 s | Phiên 2 giữ 68/90 MP như cuối phiên 1 và còn cờ giao tranh |
| 2,597 s | Lần hồi MP đầu tiên. Tốc độ 1,950 MP/s trong khoảng 2,7–5,8 s |
| 6,047 s | Lần đầu thấy hết giao tranh. Tốc độ 5,400 MP/s trong khoảng 6,2–8,7 s |
| 18,047 s | Lần đầu thấy hồi chiêu bằng 0. Sai lệch so với hạn 18 s dưới 2 ms tại mỗi lần đọc thời gian còn lại |

[Ảnh khi giao tranh](review/scale-04b/gb.png) hiện MP 72/90, COMBAT 1,4 s và CD 13,4 s. [Ảnh sau giao tranh](review/scale-04b/gb-full.png) hiện MP 90/90 và CD 7,6 s. Mốc trên là thời điểm lấy mẫu, có khoảng trống khi đổi phiên.

[Manifest GB](review/scale-04b/gb.json) và [dữ liệu](review/scale-04b/gb.tsv) dùng tick, nano giây tương đối, loại bản ghi. Dòng wall ghi phiên và nano giây hồi chiêu còn lại. Chạy `python -B review/scale-04b/verify_gb.py` với Python 3.10+ để kiểm 1.175 mẫu tài nguyên, 446 mẫu hồi chiêu và hash ảnh. Đối chiếu riêng tại máy thử cho thấy SQLite toàn vẹn, 6 instance, 5 liên kết trang bị, 25 giao dịch và Inventory NBT của hai nhân vật khớp trước/sau. Paper và cả hai client thoát mã 0. Chưa kiểm qua restart. Giữ 35/38 và RELEASE HOLD.

## FY và FZ · Giữ thời hạn khi vào lại sau trúng đòn

**Đạt trong mẫu Paper 1.21.4 build 232, cùng JVM.** Dùng lại công cụ và nguồn sát thương của FX trên bản sao độc lập, bật riêng hồi thụ động. Hai client 1.21.4 từ cache vào nối tiếp với cùng nhân vật, cùng đời. Một đòn trừ 2,887253 HP và 4 Poise. Thời gian sau đây tính bằng giây kể từ khi Core báo đòn trúng.

| Phiên đo | Mẫu đầu phiên mới | Cờ tắt trong phiên mới | Hồi Poise đầu | Hồi HP đầu |
|---|---:|---:|---:|---:|
| [FX trước sửa](review/scale-04b/fx.tsv) | 1,300 | Đã tắt lúc vào | 1,300 | 1,300 |
| [FZ sau sửa](review/scale-04b/fz.tsv) | 1,391 | 6,017 | 4,068 | 6,066 |

[Ảnh F2 sau khi vào lại](review/scale-04b/fz.png) còn COMBAT. Mẫu 841 và 861 khớp HP 544,956747 và Poise 178,058. Không cộng bù khi vắng mặt. Các mốc trên là lần đầu quan sát theo nhịp server. [Đối chiếu FZ](review/scale-04b/fz.json) gồm 894 mẫu. Paper và hai client đóng mã 0. SQLite V4 kiểm tra toàn vẹn đạt, 6 instance, 5 liên kết, 25 giao dịch và hai túi NBT khớp trước và sau.

[Kiểm thử FY](review/scale-04b/fy.json) đạt 73/73 tập trung và 1.250/1.250 hồi quy, đủ 1.242 ca cũ. Đối chiếu 390 đầu vào, 134 XML hồi quy và 460 lớp trong JAR. [RecoveryPulses](src/main/java/com/ashenrealms/rpg/listeners/RecoveryPulses.java) giữ tạm thời hạn theo UUID, đời nhân vật và phiên. Khi được phép chơi lại, bộ hồi trừ thời gian đã qua và CombatLife dùng mốc cũ. Không giữ đối tượng người chơi, vật phẩm hay số dư qua bước này. Xóa khi chết, bỏ qua khi khác đời. Dọn mốc hết hạn mỗi 20 tick.

Chạy `python -B review/scale-04b/verify_fz.py` để kiểm hai TSV và hash ảnh. Công cụ không kiểm lại DB hoặc playerdata riêng. Tại mốc FZ chưa thử Iron Wall vào lại nhanh. GB đã bổ sung mẫu cùng JVM. Không thay đổi công thức, mặc định vẫn tắt. Không nâng kết quả CC-04.

## FX · Vào lại sau 1,30 giây làm mất thời hạn hồi

**Tái hiện trên Paper với FT, hồi thụ động chỉ bật trong sandbox.** [Mốc và hash](review/scale-04b/fx.json) · [925 mẫu và các sự kiện](review/scale-04b/fx.tsv). Dùng hai client cache riêng, cùng nhân vật đời 1, chỉ vào phiên 2 sau khi Paper ghi nhận phiên 1 đã rời. Lệnh damage dùng nguồn mob_attack từ golem đứng yên. Đo theo thời gian đơn điệu trên server.

| Tick | Sự kiện | HP | Poise | Cờ |
|---|---|---|---|---|
| 864 | Core ghi nhận một đòn, trừ 2,887253 HP và 4 Poise | 544,956747 | 178,058 | Xem mẫu kế tiếp |
| 872 | Mẫu cuối phiên 1 | 544,956747 | 178,058 | Bật |
| 890 | Mẫu đầu phiên 2 sau đòn 1,300222 giây | 544,987848 | 178,144127 | Tắt |

Hai lần hồi đầu xuất hiện trước 6 giây cho HP và 4 giây cho Poise của [§3.1](design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/08_PROGRESSION_AND_RESOURCE_MODEL.md). Lượng cộng nhỏ khớp nhịp mới. Không thấy cộng dồn cả thời gian vắng mặt. CombatLife.quit xóa trạng thái phiên, PaperSkills.retire loại đồng hồ hồi. Khi publish lại, RecoveryPulses khởi tạo đồng hồ không còn thời hạn cũ. FU cách nhau hơn 19 giây nên không phát hiện được trường hợp này.

**Hướng sửa** · Giữ thời hạn gốc theo UUID và đời nhân vật trong cùng tiến trình. Chỉ chuyển phần thời gian còn lại sau xác minh phiên mới. Không chuyển hiệu ứng, quyền sử dụng, snapshot hoặc tích lũy hồi ngoại tuyến. Phân biệt thoát với chết, đổi đời và đổi thế giới. Chưa xác minh đường dùng Iron Wall rồi vào lại nhanh.

FX đóng sạch Paper và cả hai client. SQLite V4, 6 instance, 5 liên kết, 25 giao dịch và hai Inventory giữ nguyên ngoài cập nhật thời gian và tài nguyên. FV và FW trước đó đều gặp glfw.dll+0x101ab khi đưa client đang chơi ra trước. Chưa thi triển kỹ năng, không có lượt vào thứ hai, Paper dừng mã 0 và đã kiểm lại dữ liệu. Không tính hai lượt đó là bằng chứng gameplay.

## FU · Đổi giáp ngực và đăng nhập lại trên Paper

**Đạt trong mẫu đo.** Một server Paper 1.21.4 build 232, hai lượt vào nối tiếp từ cache 1.21.4 trên localhost. JAR FT từ `f605737` khớp 458 lớp của bản hồi quy. Bật hồi thụ động riêng cho bản sao. Cùng bộ đo với FS.

| Tick | Thao tác | HP hiện tại / trần | Poise hiện tại / trần |
|---|---|---|---|
| 590 | Trước tháo | 547,844 / 547,844 | 182,058 / 182,058 |
| 591 | [Tháo giáp T1](review/scale-04b/fu-off.png) | 484,594 / 484,594 | 162,132 / 162,132 |
| 1.003 | [Mặc lại](review/scale-04b/fu-on.png) | 484,594 / 547,844 | 162,132 / 182,058 |
| 1.004 | Nhịp hồi tiếp theo | 485,113 / 547,844 | 163,568 / 182,058 |

Ảnh F2 minh họa vị trí giáp sau thao tác. Số đo lấy từ [1.432 mẫu Core](review/scale-04b/fu.tsv). Iron Wall tiêu 22 MP. Khi ngắt ở cuối phiên 1, mẫu 1.396 còn cờ giao tranh và 68 MP. Sau khoảng cách 19,123 giây giữa hai mẫu, lần hồi đầu phiên 2 cộng 0,00664038 lên 68,00664038. Tổng hồi đúng 22 lên 90. Chưa đo lần vào lại trước khi cờ 6 giây hết hạn hoặc ép phiên cũ trên Paper.

Sau khi đóng sạch, SQLite V4 kiểm tra toàn vẹn đạt. Sáu instance, năm liên kết trang bị, 25 giao dịch và Inventory của hai playerdata khớp bản gốc. Chỉ thay giá trị tài nguyên hồi và thời gian cập nhật. Không thử production.

Chạy `python -B review/scale-04b/verify_fu.py` từ thư mục gốc để đối chiếu [hash ảnh và TSV](review/scale-04b/fu.json), các khoảng tick, trần, số dư và lần hồi. Công cụ không đọc DB, log hoặc playerdata riêng.

## FT · Hồi tài nguyên khi đổi trần và đăng nhập lại

**Đạt ngoại tuyến. Kết quả Paper ở FU.** [Kết quả và SHA-256](review/scale-04b/ft.json) · [Bốn ca bổ sung](src/test/java/com/ashenrealms/rpg/listeners/RecoveryPulsesTest.java). Cùng bộ 10 ca của lớp này trên mã FR có hai lỗi. Sau sửa đạt 57/57 tập trung và 1.242/1.242 hồi quy, đủ 1.238 ca FR, không bỏ qua. Đã so 390 đầu vào và 134 tệp XML hồi quy.

| Ca | Bằng chứng |
|---|---|
| Tăng trần HP từ 100 lên 200, cách hai nhịp 3 giây | Trước sửa 40 → 58. Sau sửa giữ 40 tại nhịp phát hiện, sau một giây đạt 46. MP vẫn hồi. |
| Giảm trần MP trong giao tranh | Giữ trễ 2,5 giây và tốc độ trong giao tranh. HP không tăng. |
| Ép điều kiện đầu vào luôn đúng với phiên 14 sau khi phiên 15 đã nhận tài nguyên | Trước sửa 40 → 43. Sau sửa giữ 40 đến khi phiên 15 thực sự hồi. PaperSkills còn kiểm phiên phía ngoài nên chưa có bằng chứng người chơi khai thác được. |
| Đăng nhập lại qua SQLite fixture | Không cộng thời gian vắng mặt. Thông báo né và kết thúc phiên cũ không can thiệp phiên mới. |

[RecoveryPulses](src/main/java/com/ashenrealms/rpg/listeners/RecoveryPulses.java) bỏ phần hồi của riêng thanh có trần khác giữa hai lần quan sát. Có thể bỏ lỡ một khoảng hồi hợp lệ nếu trần thay đổi ngay đầu khoảng. Không phát hiện đổi rồi trả về đúng trần cũ giữa hai lần đo. [ResourceManager](src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java) đối chiếu phiên kết nối của bản ghi đã xác minh quyền sở hữu, tách khỏi bộ đếm nội bộ. Đường khởi tạo khác vẫn dựa vào kiểm tra phiên của bên gọi.

Chưa thay đổi chính sách xóa cờ khi thoát. Cần kiểm trên Paper khi thay trang bị và vào lại lúc còn thời gian giao tranh. Không chuyển kết quả FS sang FT. Hồi thụ động mặc định tắt. RELEASE HOLD.

## FS · Kiểm lại cờ giao tranh trên Paper 1.21.4

**Đạt trong hai lần thi triển trên một client localhost.** Dùng JAR FR khớp 458 lớp hồi quy, cùng công cụ đo FQ, bật hồi thụ động riêng trong sandbox. Đọc 2.584 mẫu liên tiếp từ tick 190 đến 2.773. Không có đòn trúng đích trong chuỗi đo.

| Kỹ năng | Tiêu hao | Tick đầu bật → đầu tắt | Thời lượng | Hồi quan sát |
|---|---|---|---|---|
| [Iron Wall](review/scale-04b/fs-wall.png) | 22 MP tại 488 | 489 → 609 | 5,997 giây | 1,95 MP/s trong giao tranh, 5,40 sau đó |
| [Heavy Strike](review/scale-04b/fs-strike.png) | 26 STA tại 2.481 | 2.493 → 2.613 | 6,000 giây | 11,15 STA/s |

Heavy Strike bật cờ sau tiêu hao 0,562 giây. Hai ảnh F2 hiện COMBAT riêng với cooldown. [Dữ liệu theo tick](review/scale-04b/fs.tsv) dùng cùng cột với FQ. [Tóm tắt và SHA-256](review/scale-04b/fs.json) dùng LF cho TSV trong Git. Tốc độ tính theo chênh lệch số dư và thời gian giữa các lần hồi, bỏ lần chạm trần. Bốn tài nguyên đầy trước khi thoát. Paper và client trả mã 0. SQLite V4 kiểm tra toàn vẹn đạt, 6 instance và 25 giao dịch không đổi. Inventory giải mã từ cả hai playerdata khớp trước và sau.

**Phần còn thiếu** · Antigravity đối chiếu lại DX 7e80db4. CC-04 chưa có cùng trục thời gian cho READY phiên mới, phím F thật và né trước hạn choáng cũ 1,2 giây. Lượt né thật diễn ra sau hạn. DMG-05 còn thiếu giữ chuột nhiều tick, ADM-03 thiếu callback tự nhiên qua phiên. FS không thay đổi ba kết luận này. Chưa kiểm tải hay triển khai production.

## FR · Đồng bộ cờ giao tranh khi thi triển kỹ năng

**Đạt ngoại tuyến. Kết quả Paper tiếp theo nằm ở FS.** Ở FQ, bộ hồi nhận sự kiện thi triển nhưng CombatLife chỉ nhận cờ qua đường sát thương. [CombatSkillBridge.committed](src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java) nay đặt cờ cho người thi triển khi xác nhận lần đầu kỹ năng ngoài ô 1 và bộ hồi đang bật. Không đổi công thức hay mặc định của server.

[53/53 tập trung, 1.238/1.238 hồi quy](review/scale-04b/fr.json). Đã đối chiếu 390 đầu vào và 134 XML hồi quy, đủ 1.233 ca FO. Năm ca thêm trong [RecoveryBridgeTest](src/test/java/com/ashenrealms/rpg/skills/RecoveryBridgeTest.java) kiểm thời điểm đặt cờ, phạm vi người dùng, callback lặp trước hết hạn, hủy lúc đang thi triển, đánh thường hụt và cấu hình tắt.

FS đã đối chiếu cả hai kỹ năng. Bảng FQ dưới đây giữ kết quả trước sửa.

## FQ · Bốn tài nguyên của Vanguard trên Paper

**Đạt trong mẫu hồi tài nguyên, còn lệch cờ giao tranh.** Cùng JAR FO và bản remap FP. Một client Minecraft 1.21.4 thật trên localhost, Paper 232, SQLite V4 mới sao chép. Plugin QA chỉ đọc, ghi 1.098 tick liên tiếp (177–1274). Dùng lệnh damage với nguồn mob_attack từ golem đứng yên, sau đó người chơi né, dùng Iron Wall rồi Heavy Strike. Không đo AI hay sát thương gây ra bởi Heavy Strike.

| Sự kiện | Mức trừ | Giây đến lần cộng đầu | Tốc độ quan sát mỗi giây |
|---|---:|---:|---:|
| Nhận đòn · HP | 17,324 | 6,018 | 16,436 sau giao tranh |
| Nhận đòn · Poise | 24 | 4,015 | 21,850 trong giao tranh |
| Né · STA | 25 | 1,266 | 11,150 trong giao tranh |
| [Iron Wall](review/scale-04b/fq-wall.png) · MP | 22 | 2,513 | [1,950 ban đầu](review/scale-04b/fq-mana.png), sau đó 5,400 |
| [Heavy Strike](review/scale-04b/fq-strike.png) · STA | 26 | 1,127 | 11,150 |

Độ trễ tính từ lúc trừ, gồm cả 0,55 giây thi triển Heavy Strike theo cấu hình. Chưa đo riêng thời điểm quyết toán. Tốc độ lấy chênh lệch giữa các lần cộng, bỏ lần chạm trần. HP giữ nguyên trong cả 120 mẫu có cờ giao tranh (524–643). Khi chỉ thi triển hai kỹ năng, bộ hồi áp dụng nhịp giao tranh nhưng CombatLife.tagged vẫn false. Ảnh HUD có thể ưu tiên cooldown nên dùng trực tiếp cờ Core để kết luận.

[Chỉ số và hash](review/scale-04b/fq.json) · [Dòng thời gian](review/scale-04b/fq.tsv) · [Ảnh đầy bốn thanh](review/scale-04b/fq-full.png). TSV gồm tick, nano giây tương đối, loại sự kiện. Với sample, cột sau là đời nhân vật, phiên, sống, chờ xác minh, giao tranh và từng cặp hiện tại/tối đa HP, MP, STA, Poise. Với consume/restore là loại, lượng, số dư. Với hit là HP trừ, Poise trừ, trúng đích.

Sau thoát sạch, SQLite lưu HP 547,844, MP 90, STA 126, Poise 182,058. Ngoài các giá trị hồi, chỉ đổi thời điểm cập nhật hồ sơ và tài nguyên. Hai túi NBT khớp trước và sau. Phiên này không kiểm reconnect giữa nhịp, Poise vỡ hoặc tải đông người.

## FP · Hồi STA sau né ngoài giao tranh trên Paper

**PASS trong mẫu một người chơi.** [Bằng chứng và SHA-256](review/scale-04b/fp.json) cho mã `4c15d02`. Đối chiếu 390 đầu vào với Git, 458 lớp plugin với bản hồi quy FO. Paper 232 trên localhost, client Minecraft 1.21.4 từ cache, không dùng pack riêng. Chỉ bật hồi trong sandbox. Nhân vật Drakari đời 2 chưa có lớp, dùng phím F ba lần riêng biệt.

| Lần né | Ảnh F2 | Kết quả đọc từ HUD |
|---|---|---|
| 1 | [Trước né](review/scale-04b/fp-start.png) · [Sau né](review/scale-04b/fp-dodge.png) | 110 → 85/110 STA, còn 0,1 giây i-frame ở ảnh sau |
| 3 | [Đang hồi](review/scale-04b/fp-partial.png) · [Đã đầy](review/scale-04b/fp-full.png) | 87 → 110/110 STA |

Hai cặp ảnh thuộc hai lần né khác nhau. Không suy tốc độ hay mốc 1,2 giây từ thời gian ảnh. HP, MP và Poise đầy trong ảnh nên chưa kiểm được khả năng hồi ba tài nguyên này. Chưa đo hồi khi giao tranh, reconnect giữa nhịp hay tải 100 người.

Sau khi client và Paper thoát mã 0, SQLite V4 lưu 110 STA. So toàn bộ hàng chỉ khác `updated_at` của hồ sơ và tài nguyên người thử. Túi đồ NBT hai nhân vật khớp ban đầu, sáu instance RPG và 25 giao dịch không đổi. Xác thực online ngoài phạm vi. **RELEASE HOLD.**

## FO · Tích hợp hồi tài nguyên, mặc định tắt

[RecoveryPulses](src/main/java/com/ashenrealms/rpg/listeners/RecoveryPulses.java) dùng nhịp hiện có của PaperSkills khi bật riêng `progression.passive-recovery` trong sandbox. Chỉ áp dụng cho người chơi đã vào phiên, đã chọn tộc, sống trong world do Core quản lý, ở Survival hoặc Adventure. ResourceManager kiểm lại đối tượng tài nguyên, đời, phiên, trần và giá trị hiện tại trước khi ghi. Không thay SQLite V4.

- Đòn trúng làm giảm HP hoặc Poise và kỹ năng đã thực thi ngoài ô 1 mở cửa sổ giao tranh. Thời gian chờ tính từ nhịp nhận sự kiện. Đang giữ chi phí thì bỏ qua hồi pool đó. Hoàn toàn bộ chi phí không mở thời gian chờ tiêu hao. Tách riêng né thành công với chi phí STA kỹ năng.
- [Kiểm tra SQLite](src/test/java/com/ashenrealms/rpg/listeners/RecoveryPulsesTest.java) và [cầu nối kỹ năng](src/test/java/com/ashenrealms/rpg/skills/RecoveryBridgeTest.java) bổ sung 9 ca. [48/48 tập trung, 1.233/1.233 hồi quy](review/scale-04b/fo.json). Khớp 390 đầu vào và giữ đủ 1.224 ca FN. Không bỏ qua ca nào.
- Chưa xác minh trên Paper ở mốc FO. Cần đo nhịp thật sau né, khi đổi trần, lúc tick chậm, cảnh thoát vào lại và hiệu năng. Chưa duyệt hệ số cho production. RELEASE HOLD.

## FN · Hồi tài nguyên thụ động, mới kiểm phần tính

FM ghi nhận STA vẫn ở 85/110 sau restart. Mã FL chưa có vòng hồi tài nguyên thụ động. [Đặc tả M2.2 §3.1](design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/08_PROGRESSION_AND_RESOURCE_MODEL.md) nêu các tốc độ dự kiến. Chưa xác nhận phê duyệt bật các hệ số này trong gameplay.

[Bộ tính](src/main/java/com/ashenrealms/rpg/resources/PassiveRecovery.java) tách khoảng thời gian trong và ngoài giao tranh tại mốc 6 giây. Mỗi lần tính gắn với phiên, thế giới, lần sống và đời nhân vật. Không hồi khi vừa vào, HP bằng 0 hoặc dữ liệu không đầy đủ. Không cộng vượt trần. Khi choáng, PoiseManager tiếp tục chịu trách nhiệm nạp lại Poise. Chưa gắn bộ tính vào server hoặc ghi DB.

[15 ca mới](src/test/java/com/ashenrealms/rpg/resources/PassiveRecoveryTest.java) gồm tình huống mô phỏng đánh ở giây 0, né ở giây 3 với 85/110 STA. Đến giây 4,2 chưa hồi, từ đó đến giây 6 được 19,35, giây kế tiếp chỉ cộng 5,65 còn thiếu. Đây là kết quả tính ngoại tuyến. [34/34 tập trung và 1.224/1.224 hồi quy](review/scale-04b/fn.json), giữ đủ tên và số lượt của 1.209 ca cũ, 132 XML, 387 đầu vào khớp hai bản sao kiểm thử.

Trước khi thử trên Paper cần nối sự kiện sát thương và né đã được chấp nhận, phân biệt giữ trước chi phí với chi phí kỹ năng thực, hủy đồng hồ khi mất quyền chơi, kiểm lại quyền trước khi hồi từng tài nguyên. Cần đo riêng ngưỡng trễ, tick chậm, thay đổi trần, Poise vỡ, thoát vào lại và số lần đánh dấu lưu khi tài nguyên đầy. Đề xuất giữ tính năng mặc định tắt.

## FM · Hoàn thành Valthera và mở lại menu chọn lớp

**Đạt trên một client Minecraft 1.21.4 thật, Paper 232 localhost offline.** Bật bài tập riêng trong sandbox. [Bản ghi và SHA-256](review/scale-04b/fm.json) cho bản FL `bed7d79` đã đối chiếu 385 đầu vào và 451 lớp với lượt hồi quy. Giữ mặc định tắt.

- Nhân vật Drakari đời 2 chưa chọn lớp. Kiểm bằng lệnh quản trị mở menu, bị từ chối cả trước và sau khi đánh trúng golem thử (100 → 87,5 HP). Né bằng F đưa STA từ 110 xuống 85. [Thông báo hoàn thành](review/scale-04b/fm-complete.png) xuất hiện sau lần né. Không đặt cờ bằng lệnh quản trị.
- Người chơi gọi `/ashen class` [trước](review/scale-04b/fm-class.png) và [sau restart](review/scale-04b/fm-rejoin.png). Cả hai ảnh có bốn lựa chọn. Chưa chọn lớp. SQLite V4 giữ một mục `floor_01_tutorial`, cờ hoàn thành và 85 STA. Sáu instance RPG, năm dòng trang bị, 25 giao dịch và sáu stack RPG trong playerdata đều khớp ban đầu.
- **Chênh lệch Vanilla** sau khi vào lại có thêm bốn thỏi sắt ở ô 9 theo NBT. Log ghi dọn golem trước shutdown rồi nhận Acquire Hardware khi vào lại. Chưa truy được nguồn từng thỏi. Không kết luận toàn bộ túi bất biến. Ảnh 960×600 có chữ chat cũ chồng thanh tài nguyên.
- Ba lượt Paper đều thoát mã 0. Lượt giữa dừng trước đăng nhập do công cụ đọc nhầm log cũ, DB và playerdata giữ nguyên từng byte. Lượt cuối chờ log riêng. Hai lượt client thoát mã 0. Không kiểm xác thực online, tải nhiều người hoặc production.

## FL · Bài tập Valthera thử nghiệm, mặc định tắt

Blueprint quy định phải hoàn thành hướng dẫn Tầng 1 trước khi chọn Class. Hai thao tác dưới đây là đề xuất thử nghiệm. Chỉ bật `progression.valthera-training` trong bản sao thử. Giữ nguyên quy tắc chọn Class, chi phí né, sát thương, phần thưởng và SQLite V4.

- Trong `floor_01_valthera`, nhân vật có tộc, chưa có lớp và chưa hoàn thành hướng dẫn dùng kiếm ô 1 đánh trúng quái thường và né thành công, thứ tự tùy ý. Chỉ tính đòn có báo cáo Core gây mất HP và lần né đã được Core chấp nhận. Không tính PvP, boss hay chỉ bấm phím.
- Tiến độ dở dang gắn với phiên, thế giới và lần sống. Khi đủ cả hai bước, kiểm lại đời nhân vật và phiên rồi dùng giao dịch FI. Chỉ thông báo thành công sau khi lưu. Không tự chọn Class. Nếu ghi lỗi, không tự thử lại trong cùng lần sống.
- [Bài tập](src/main/java/com/ashenrealms/rpg/listeners/ValtheraTraining.java) và [kiểm thử SQLite](src/test/java/com/ashenrealms/rpg/database/ValtheraProgressTest.java). Lần biên dịch test đầu gọi nhầm hằng nội bộ. Đã sửa fixture. [38/38 tập trung, 1.209/1.209 hồi quy](review/scale-04b/fl.json), khớp đủ 1.191 ca FI và thêm 18 ca. Chưa kiểm Paper tại mốc FL. Cần dùng đầu vào thật, kiểm khóa trước khi đủ bước, mở Class sau đó và kiểm qua restart.

## FJ và FK · Kiểm tra tiến độ hướng dẫn trên Paper

**Đạt trong phạm vi lệnh quản trị và cửa sổ chọn Class.** [Mã FI](https://github.com/datquachanh-lab/ASHEN_REALMS/commit/5f7e363610b71f84a89e96b56eeb222ac068e3d3) khớp 382 đầu vào sau khi chuẩn hóa xuống dòng văn bản. Đóng gói offline một lần, không chạy lại test. 446 lớp khớp bản hồi quy FI. Chỉ CharacterRepository khác DX. [Mã băm và các lần chạy](review/scale-04b/fj-fk.json).

- **FJ, nhân vật offline.** Lượt đầu dừng trước khi ghi vì stdout mất dấu tiếng Việt. SQLite và playerdata khớp từng byte. Dùng log UTF-8 của Paper để kiểm hai lượt sau. Lệnh quản trị bật hướng dẫn đổi cờ 0 → 1 và thêm đúng một `floor_01_tutorial`. Sau restart, hồ sơ vẫn báo hoàn thành. Tắt cờ đưa danh sách về rỗng. Đối chiếu DB sau mỗi lần dừng sạch.
- **FK, nhân vật online.** Một client 1.21.4 từ cache, Drakari đời 2 cấp 1, chưa chọn lớp. `admin openclass` bị từ chối, mở được sau `admin tutorial true`, rồi bị từ chối khi tắt cờ sau khi đóng GUI. Client nhận hai thông báo yêu cầu hoàn thành hướng dẫn. Sau thoát, chỉ `players.updated_at` khác trong các hàng SQLite. Stack thật giữ nguyên, không còn biểu tượng tạm.
- Cả bốn lượt Paper kết thúc mã 0, SQLite V4 toàn vẹn. Môi trường chỉ localhost, không lấy được khóa xác thực online. Không kiểm xác thực công cộng, thao tác chọn lớp, tự hoàn thành nhiệm vụ bằng gameplay hay dữ liệu hỏng trên Paper. Ca dữ liệu hỏng chỉ có bằng chứng offline.

![Bốn lựa chọn Class trên client thử](review/scale-04b/fk-class.png)

## FI · Bảo toàn nhiệm vụ khi mở khóa Class

**Ứng viên FI đạt kiểm thử offline.** Các kết quả Paper dưới đây vẫn thuộc bản DX hoặc phiên bản lịch sử được ghi ở từng mục.

Trên mã DX, [CharacterRepository.updateTutorialCompleted](src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java) có thể ghi cờ hoàn thành dù hàng tiến độ tầng không tồn tại. Bộ tách chuỗi bằng biểu thức chính quy làm mất nhiệm vụ phụ có dấu ngoặc kép và loại cả các mục trùng không liên quan. Hàm cũng có thể commit giao dịch của bên gọi. Lỗi tái hiện trên dữ liệu tổng hợp, chưa có bằng chứng mất dữ liệu người chơi thật.

FI kiểm JSON nghiêm ngặt bằng Gson có sẵn, giữ thứ tự và số lần xuất hiện của nhiệm vụ khác. Chỉ cập nhật khóa `floor_01_tutorial`. Thiếu hàng, dữ liệu sai cấu trúc hoặc ghi 0 hàng đều dẫn tới rollback. Hàm từ chối chạy trong giao dịch đã mở. Không đổi điều kiện chọn Class, SQLite V4 hoặc cơ chế kiểm generation. Không tự sửa dữ liệu lịch sử.

| Kiểm tra | Kết quả |
|---|---|
| Tái hiện trên DX | 5 ca cũ đạt. 12 ca mới phát hiện 11 failure và 1 error do assertion trong tác vụ bất đồng bộ |
| FI tập trung | 17/17, sau đó 19/19 khi thêm ca ghi bị bỏ qua và mã hướng dẫn trùng |
| FI hồi quy Maven offline | 1.191/1.191, đủ 1.177 ca DX theo tên lớp, tên ca và số lần chạy. Không lỗi hoặc bỏ qua |

[Xem 14 ca mới](src/test/java/com/ashenrealms/rpg/database/TutorialProgressTest.java) và [bảng kiểm FI](review/scale-04b/fi.json). FJ và FK bổ sung bằng chứng Paper sau mốc FI. Tại mốc FI, chỉ lệnh quản trị gọi hàm hoàn thành hướng dẫn. Còn thiếu luồng chơi Tầng 1 tự mở khóa Class. Cần chốt điều kiện hoàn thành trước khi nối gameplay.

## Kết quả DX

| Phép kiểm | Kết quả | Phạm vi |
|---|---:|---|
| DX tập trung | 38/38 | Khóa di chuyển, thanh tẩy, Poise, giảm dần thời lượng và ranh giới phiên |
| DX hồi quy | 1.177/1.177 | Đủ 1.162 ca DG và 15 ca mới, 0 lỗi, 0 bỏ qua |
| DY kiểm bổ sung | 194/194 | 190 ca trùng hồi quy, 4 ca Hunter Trap mới. Tệp kiểm bổ sung nằm ngoài cây Maven |
| Đóng gói DX | 446/446 lớp khớp | Maven offline, bỏ qua test khi đóng gói. Tám lớp khác DG trước và sau khi Paper remap |
| DZ trên Paper 1.21.4 build 232 | 8/8 mẫu, 20 mốc | Java 21, SQLite V4 mới, localhost, không client. Dừng mã 0, kiểm tra SQLite toàn vẹn, không phát sinh hồ sơ hoặc item |

### Lỗi và cách xử lý

Trên DG, Frost Nova và Counter Stance mất dấu khi nguồn rời phiên hoặc mục tiêu dùng Purifying Wave. Sau 100 ms, né vẫn bị khóa tương ứng 1,15 và 0,9 giây. Trong phép đo riêng với Player proxy, listener không hủy bước đi khi thiếu dấu. Chưa có một phiên client nối trọn cả hai quan sát.

DX giữ dấu theo phiên mục tiêu sau khi đòn đã trúng. Thanh tẩy chỉ gỡ các dấu được chọn theo thứ tự, giữ khóa trực tiếp và hiệu ứng còn lại. Thời hạn lấy từ lúc Core chấp nhận khống chế. STAGGER của Counter Stance tiếp tục dùng HARD_CC. Vỡ Poise là khóa độc lập. Không đổi công thức hoặc cấu hình kỹ năng.

Lượt DW đạt 36/37 do ca mới kỳ vọng né được khi Bash hết choáng nhưng bỏ sót 400 ms vỡ Poise. DX giữ nguyên logic DW, sửa kỳ vọng ca mới và thêm đối chứng. Khi còn 15 Poise, né được ngay. Khi về 0, phải chờ đúng phần vỡ Poise còn lại.

### Paper đã và chưa chứng minh điều gì

[SpellQA](review/scale-04b/dx/SpellQA.java) dùng catalog được plugin nạp, đồng hồ thật và tick Paper. Công cụ tạo CombatSkillBridge riêng, phiên, mục tiêu và va chạm mô phỏng. Với Shield Bash, Frost Nova, Counter Stance và Hunter Trap, mỗi kỹ năng có hai mẫu.

- Hai tick sau khi trúng, kết thúc phiên nguồn. Dấu vẫn còn, né bị chặn, không tốn STA. Hết hạn thì dấu mất và né tốn 25 STA.
- Ở mẫu khác, dùng Purifying Wave sau hai tick. Phép tiêu 22 MP, có miễn nhiễm, hết dấu và né tốn 25 STA.

Không có đăng nhập, gói di chuyển, PlayerQuitEvent thật hay đo hình ảnh HUD trong DZ. EC bổ sung bằng chứng di chuyển thực tế cho Shield Bash. Ba kỹ năng còn lại chỉ có kết quả DZ trong nhóm phép đo này. Xem [20 mốc đo](review/scale-04b/dx/dz.json).

## FG và FH · Kiếm gỗ Vanilla bên cạnh kiếm hướng dẫn cũ

**Đạt trong hai mẫu DX trên Paper. Vị trí kiếm Vanilla thay đổi ở FH.** Hai sandbox độc lập dùng bản sao SQLite V4 đã dừng sạch và tệp playerdata lưu khi đang online. Đối chiếu SHA-256 trước khi mở. Hồ sơ Drakari đời 2 chưa chọn lớp. Mỗi mẫu có một client thật từ cache. Không can thiệp PDC.

| Ca | JOIN → READY | Khi thoát và sau shutdown |
|---|---|---|
| FG | Dùng bản lưu FD có kiếm hướng dẫn và Dragon Roar. Tick 161 thấy mã kiếm cũ. Tick 191 thấy mã mới. Cấp một kiếm gỗ Vanilla bằng lệnh game sau READY. | Tick 221 giảm từ 3 stack xuống 1. Kiếm Vanilla vẫn ở chỉ số 1. |
| FH | Dùng bản lưu FG có cả hai kiếm và Dragon Roar. Tick 163 có mã FG. Tick 193 có mã mới. Không cấp thêm. | Tick 203 giảm từ 3 stack xuống 1. Kiếm Vanilla ở chỉ số 9. |

Ở mỗi mẫu, bản lưu online sau READY có đúng hai kỹ năng cùng mã cấp mới và một kiếm Vanilla. Bản lưu sau thoát và sau shutdown chỉ còn kiếm Vanilla, số lượng 1. Không gắn mã instance hay revision cho kiếm hướng dẫn. Số lượng và dữ liệu của sáu instance RPG, năm hàng trang bị và 25 giao dịch không đổi.

Kiểm tra đầu tiên ở FH yêu cầu giữ nguyên vị trí đã thất bại. Đối chiếu lại cùng dữ liệu cho thấy chỉ trường `Slot` đổi từ 1 sang 9. [SkillHotbar.sync](src/main/java/com/ashenrealms/rpg/listeners/SkillHotbar.java) dành bảy ô đầu cho kỹ năng và chuyển đồ thật vào túi theo thứ tự 9–35 rồi 7–8. Ca `evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss` cũng kiểm thứ tự này. Không sửa Core hay chạy lại để đổi kết quả.

Cả hai lần Paper và client thoát mã 0. Phạm vi là phục hồi từ ảnh chụp dữ liệu, chưa chứng minh chịu crash hoặc mọi trạng thái trung gian. Không thay đổi kết luận lịch sử VF-01.

## FF · ADM-03 khi Paper nhận lại token cũ

**Đạt trong phép thử phát lại do QA đặt lịch. ADM-03 tổng thể vẫn PARTIAL.** Hai client từ cache lần lượt vào cùng một hồ sơ trong sandbox DX. Công cụ QA gọi đường nhập Heavy Strike của server, không đo phím vật lý.

| Mốc | Kết quả |
|---|---|
| Tick 350 | Phiên 1 bắt đầu với 120 STA, giữ 26. Khi thoát, token chuyển INVALIDATED lúc còn 535,26 ms. |
| Tick 357 và 361 | Phiên 2 vào trước hạn cũ 171,51 ms. Lần đầu quan sát READY đã quá hạn 48,57 ms. STA 120, mục tiêu 100 HP, không còn lượt vận cũ. Bắt đầu Heavy Strike mới, STA 94. |
| Tick 364 | Sau hạn cũ 143,41 ms, Bukkit scheduler gọi commit, dodge thành công và stagger gây gián đoạn với token cũ. Token mới vẫn đúng đối tượng trong WINDUP. STA 94 trước và sau, HP 100, hồi chiêu 0. |
| Tick 374–385 | Một ImpactId thuộc lượt mới. HP xuống 58,26 một lần, hồi chiêu giảm liên tục, STA vẫn 94. |

Trong DX, `PaperSkills.tick` gọi `CombatSkillBridge.advance`. `CastArbiter.advance` duyệt các lượt còn hoạt động. Khi thoát, bộ quan sát của `CombatLife.retire` gọi `clearSession` và `finish` kiểm đúng token theo phiên trước khi quyết toán. Nhánh gián đoạn ở `CombatHits` gọi `Defense.committed` rồi `SkillExecutor.incoming` ngay trong đường xử lý đòn. Chưa tìm thấy lịch hẹn riêng cho từng token trong các đường này. Chỉ callback FF do QA đặt lịch mang token cũ sang phiên mới.

Paper và hai client thoát mã 0. SQLite V4 toàn vẹn, 6 instance, 5 hàng trang bị và 25 giao dịch giữ nguyên. Sáu stack thật trong playerdata khớp trước và sau, không còn icon tạm. Không dùng mẫu này để kết luận về crash hoặc callback tự nhiên. [22 mốc đo trên Paper](review/scale-04b/dx/ff.json).

## FD và FE · Kiếm hướng dẫn qua đăng nhập lại và restart sạch

**Đã xác minh trên DX với client thật.** Ở cả ba lần đăng nhập, Core cấp một kiếm hướng dẫn tạm cho phiên hiện hành. Khi thoát, Core dọn kiếm trước khi Paper lưu túi. Lần đăng nhập tiếp theo có mã cấp khác. Kết quả này chỉ áp dụng cho mẫu Drakari đời 2 chưa chọn lớp, chưa hoàn thành hướng dẫn. Không suy ngược kết quả của VF-01.

| Phiên | Tick vào / sẵn sàng được lấy mẫu / thoát | Số kiếm khi vào → sẵn sàng → đầu sự kiện thoát → cuối sự kiện thoát | Playerdata khi online → đã thoát |
|---|---|---|---|
| FD lần 1 | 159 / 189 / 195 | 0 → 1 → 1 → 0 | 1 → 0 |
| FD lần 2 | 392 / 422 / 427 | 0 → 1 → 1 → 0 | 1 → 0 |
| FE sau restart | 159 / 189 / 199 | 0 → 1 → 1 → 0 | 1 → 0 |

- Hai lần vào FD dùng cùng UUID thử qua hai client lần lượt. FE khởi động lại từ bản sao sau khi FD dừng sạch. Hash DB và hai tệp playerdata đầu FE khớp cuối FD. Epoch trở về 1 khi khởi động lại, generation vẫn là 2.
- Công cụ quan sát đọc PDC khi online và hai mức ưu tiên LOWEST, MONITOR của PlayerQuitEvent. Mỗi phiên được lưu bằng `save-all flush` khi online, sau đó ngắt qua lệnh kick trong sandbox. Đã đọc NBT của cả sáu bản lưu. Chưa kiểm rớt mạng đột ngột hoặc crash.
- Mỗi bản lưu online chứa một `tutorial_blade` bằng gỗ ở ô 1 và biểu tượng Dragon Roar ở ô 6. Cùng chủ, cùng đời, cùng mã cấp trong một phiên. Ba mã cấp khác nhau. Không có instance hay revision RPG trên hai biểu tượng. Bản lưu sau thoát có túi trống như ban đầu.
- SQLite V4 toàn vẹn. Không đổi sáu instance, năm hàng trang bị, 25 giao dịch và sáu stack thật của nhân vật đối chứng. Paper và cả ba tiến trình client thoát mã 0. Không thay đổi kết quả của ma trận Vanguard.

SHA-256 tệp kê cục bộ FD `E88E43EFE0E5A85B98059EF6FAB63113D3EECD67BB8A51E4994B1A84D60771AC` và FE `655A5E24E63C158719B53559B6A67A711B8C43E6A7F537A4C3D7BDA62EB1ED9F`.

## FC · CC-04 khi phiên mới sẵn sàng trước hạn cũ

**Đã xác minh đường xử lý của Core trên Paper DX.** Hai client Vanilla từ cache vào lần lượt cùng nhân vật thử. Khi client sau bắt đầu đăng nhập, công cụ QA kích hoạt Shield Bash qua PaperSkills trên phiên trước. Sau cú đánh trúng golem, công cụ dùng `CombatSkillBridge.trackedControl` với thời lượng của chính đòn này để áp choáng lên người đang thử. Nguồn và đích của hiệu ứng thử trùng nhau. Đây là tình huống cô lập vòng đời mục tiêu, không chứng minh luồng chọn đối thủ PvP.

| Tick | Thời gian còn lại theo hạn cũ | Quan sát |
|---|---:|---|
| 355 | 1.199,41 ms | Phiên 1. Dấu choáng, bộ đếm và dữ liệu HUD khớp đến nano giây. Né bị chặn, STA giữ 102. |
| 355 | 1.148,32 ms | Sau khi thoát, phiên cũ không còn hiện hành và dấu choáng đã bị xóa. |
| 362 | 850,79 ms | PlayerJoinEvent với đối tượng người chơi mới. |
| 366 | 656,15 ms | Phiên 2 lần đầu thấy READY. Dấu choáng, bộ đếm và dữ liệu HUD đều 0. Không khóa di chuyển. |
| 366 | 655,78 ms | CombatLife.dodge thành công, STA 102 → 77. |
| 368–373 | 556,88 → 335,12 ms | Cả năm PlayerMoveEvent do đặt vận tốc đều không bị hủy. |

31 mẫu cuối tick 366–396 qua hạn cũ không tái khóa hay trừ thêm STA. Paper và hai client thoát mã 0. SQLite V4 toàn vẹn, sáu stack thật khớp NBT. Sáu instance, năm hàng trang bị, 25 giao dịch và generation giữ nguyên.

**CC-04 PARTIAL.** Cần đo thao tác thật trong phần thời gian còn lại của một lần choáng PvP. Phép thử hai người trước đây chỉ xác nhận né bằng phím sau hạn. SHA-256 tệp kê FC `FD942525A4628C89B4E5E5B1FCE590795E142146E77E4B0EC6C7D69060848BBD`.

## FA và FB · Chuột trái trên client thật

Hai bản sao dùng chuột trái để đánh. FA kéo ngang 18 pixel, FB kéo xuống 278 pixel. Thời gian gọi công cụ tương ứng 78 và 91 ms, chưa xác định được thời gian Minecraft nhận nút đang giữ.

| Lượt | Kết quả Paper |
|---|---|
| FA · tick 413 | Hủy đòn chính Vanilla. Ba tác động cùng cast, ba mục tiêu. Đến tick 493 HP còn 220,00 / 233,33 / 233,33 / 250,00. Lần đọc receipt ở tick 414 đã muộn. |
| FB · tick 419 | Ngắm xuống 34°, một tác động khớp một receipt ngay trong tick. Đòn Vanilla bị hủy. Đến tick 499 HP còn 220,00 / 250,00 / 250,00 / 250,00. |

Công cụ chuyển golem đi sau khi đánh để quan sát thao tác trên khối phía sau. Cả hai lượt không ghi nhận sự kiện bắt đầu hoặc dừng đào. Chưa chứng minh giữ đánh qua nhiều tick trên cùng đích. **DMG-05 PARTIAL.**

FB ghi nhầm nhãn cuối `FA_COMPLETE` nên bộ điều khiển chờ hết thời hạn rồi gửi stop. Đã đối chiếu riêng sự kiện FB, mã thoát 0 của cả client và Paper, SQLite V4 toàn vẹn. Sáu stack thật, sáu instance, năm hàng trang bị và 25 giao dịch không đổi trong cả hai lượt.

SHA-256 tệp kê FA `1CCCB474FCA30BC6680BB3FCF00F285EDBC499A88E5667AD0220862885A5949F` và FB `0147B491EC7E5FF73826A77E468ECCA700FE278F49B6349B0F6CAA2AB0BE495D`.

## Paper DX · Kết quả bổ sung cho ba ca còn mở

| Ca | Bằng chứng đã đối chiếu | Giới hạn |
|---|---|---|
| CC-04 · thử hai client | Paper ghi B thoát và vào lại trong cùng giây. Ảnh sau khi vào lại cho thấy 297/321 HP, 48/83 Poise. Sau né, STA từ 110 xuống 85. SQLite integrity_check đạt. | Antigravity báo bấm Join tại +622 ms. Ảnh lưu sau khoảng 10 và 43 giây. Lượt PvP này chưa đo READY, dấu choáng, timer và phím né trước hạn 1,2 giây. |
| ADM-03 · EV | Hai client cache dùng lần lượt cùng danh tính thử. Khi client sau bắt đầu đăng nhập, công cụ QA gọi PaperSkills.input trên phiên trước rồi ngắt phiên đó. Tick 400 Heavy Strike giữ 26 STA, token bị vô hiệu khi còn 522,95 ms. Tick 408 PlayerJoinEvent còn 139,62 ms. Tick 412 lần đầu quan sát READY sau hạn 99,19 ms. | 25 mẫu cuối tick 412–436 cho thấy phiên 2 giữ 120 STA, golem 100 HP, không đòn chờ hay hiệu ứng. Không thấy callback gameplay cũ chạy trên phiên mới. Biến oldPlayer trong log chỉ so với con trỏ hiện hành, dùng epoch để nhận diện phiên. |
| DMG-05 · EZ | Hai lượt Paper Player.attack trên người chơi thật, đứng yên, hồi đòn 100%, cùng khoảng cách 2,15 và đội hình bốn golem mới mỗi lượt. Kiếm sắt Vanilla tạm ở ô trống gây một đòn chính và hai đòn quét tự nhiên, HP còn 244/249/249/250, hao 1. Ô Vanguard hủy đòn chính Vanilla, 0 quét phụ, một cast với ba receipt khớp ba đích. HP còn 220,00/233,33/233,33/250,00 đến tick +50. | Không phát sự kiện quét giả trong EZ. Đòn được khởi phát qua API. Còn thiếu giữ phím thật liên tục. |

EV và EZ thoát sạch. Đối chiếu NBT và SQLite cho thấy sáu stack thật, sáu instance, năm hàng trang bị, 25 giao dịch và các đời nhân vật đều giữ nguyên. Không còn kiếm đối chứng trong túi. Không suy ra toàn bộ DB bất biến vì dữ liệu phiên có cập nhật.

SHA-256 các tệp kê bằng chứng cục bộ

- CC-04 · `1FF02D2C2E9C3A77FAFCFF78E41A0D32621B1DF361ACD162991E865043898817`
- EV · `4287D0F421B813EC9C7B708B1FEDE5A387444AA0C9A22E5D56304ABFD321EE40`
- EZ · `FDDAA804F8BE5853C1FAAFEFD0621A9B8E9234EC53F0FB7AD6778A0E5BAF18D6`

## EX · CC-04 khi hai lần choáng có thời hạn chồng nhau

[StunEpochOverlapTest](review/scale-04b/dx/StunEpochOverlapTest.java) dùng đồng hồ mô phỏng. Mục tiêu thoát sau 1 ns, 500 ms hoặc 900 ms kể từ lúc bị Shield Bash, rồi vào lại cùng UUID và đổi phiên. Dấu choáng và bộ đếm của phiên mới đều bằng 0 trước khi người thứ hai đánh trúng.

Cả ba lần, lượt choáng mới kéo dài 1,2 giây. Tại hạn cũ, gọi lại thao tác dọn phiên cũ không xóa choáng mới. Né vẫn bị chặn đến trước hạn mới 1 ns, thành công đúng hạn và trừ 25 STA. **18/18 offline** gồm 15 ca DX đã có và ba ca bổ sung ngoài cây Maven chính. Đã đối chiếu XML và 446 lớp ứng dụng. Phép thử không đo phím thật hoặc thời gian kết nối Paper.

SHA-256 bộ kê bằng chứng cục bộ EX `8D89D3AD603688FFB8C7EF78D57F902051DE4F54587F1868A1D8379F65FB04A6`.

## EW · ADM-03 với hai lượt dùng cùng kỹ năng

[WindupEpochReplayTest](review/scale-04b/dx/WindupEpochReplayTest.java) kiểm tra Heavy Strike trên cùng UUID qua hai phiên. Phiên cũ thoát sau 1 ns, 275 ms hoặc 549.999.999 ns. Phiên mới vận chiêu ngay. Đúng lúc đòn cũ đến hạn, bài thử gửi lại stagger, dodge và commit của token cũ, rồi lặp lại sau khi đòn mới kết thúc.

Cả ba ca giữ đúng token mới, chỉ trừ 26 STA, ghi một lần trúng và giữ đúng hồi chiêu. **17/17 offline**, gồm 14 ca đã có trong 1.177 ca DX và ba ca mới. Đã đối chiếu XML và 446 lớp ứng dụng. Tệp bổ sung nằm ngoài cây Maven chính. Callback do bài thử chủ động gọi. **ADM-03 vẫn PARTIAL trên Paper.**

SHA-256 bộ kê bằng chứng cục bộ EW `8EBF3056C5E040CA5618EE8978521F2E9919C039DE96C04F8E30C02C19EB547B`.

## CC-01 · Shield Bash và Evoker

**PASS trong mẫu DX.** Hai phiên Paper riêng, mỗi phiên một client 1.21.4 đăng nhập localhost. Công cụ gọi PaperSkills.input trên nhân vật đang online. Mỗi phiên đối chứng không đánh ghi 3 Vex. Khi Evoker đang niệm, một Bash trúng cả Evoker đó và một Evoker đứng yên. SUMMON_VEX bị hủy tại thời điểm phát phép, không có Vex và chỉ thêm một tầng Resolve. Không suy ra AI ngừng ngay lúc trúng.

EJ đo DEF 57,81 và giáp đích 0. Mỗi đích mất 25,675125 HP theo HitReport, 35 Poise và nhận hạn choáng 1,2 giây. Tick 270 Resolve bằng 0, tick 280 sự kiện chuyển từ chưa hủy sang đã hủy, tick 281 Resolve bằng 1. STA 120 → 102. Cả hai lượt bảo toàn sáu stack thật, trang bị, đời nhân vật và lịch sử giao dịch. Không kiểm phím người chơi hay mọi phép khác. [Mốc quan sát và mã băm EI–EJ](review/scale-04b/dx/ei-ej.json).

## ES · ADM-04 đạt trong phạm vi ma trận 28

**PASS theo mẫu ghép ER, ES và phép đo hồi chiêu AO.** Trên một bản sao Paper DX, nhân vật đời 2 đăng nhập bằng client thật. Cùng UUID với đời 1. Công cụ đọc kiếm thật ở ô lưu số 9, revision 5 qua PaperAssetResolver.readUnique. Một bản sao SQLite V4 riêng giữ lịch sử đời 1. Không chép giao dịch vào hồ sơ đời 2, không sửa PDC hoặc tạo biên nhận.

| Tick | Phép kiểm | Kết quả |
|---|---|---|
| 179 | Đời 2 sau khi sẵn sàng | Trang bị RPG trống, Weapon Power 10 |
| 182 | Đối chứng đời 1 qua DeathDurability.plan và recheck | Cùng kế hoạch, không cần tăng revision. 10 bằng chứng riêng gồm 1 chế tạo, 2 nâng cấp, 7 dòng hao mòn. Số dòng không phải số lần chết |
| 182 | Gửi yêu cầu đời 1 tới DatabaseManager.forGeneration của đời 2 | Bị từ chối trước khi hàm xử lý được gọi |
| 183 | Gọi recheck với kế hoạch cũ bên trong phạm vi hợp lệ của đời 2 | Inactive owner. Cùng vật phẩm, không kích hoạt trang bị |
| 198 | Đọc lại sau 15 tick | Weapon Power vẫn 10, không hit hoặc cấp khiên. Sáu stack thật giữ nguyên sau khi rời phiên |

Đối chiếu từng ID giao dịch, chủ, đời, hành động, khóa yêu cầu, trạng thái DELIVERED, không có lần giao đang giữ và SHA-256 payload. Bản sao đời 1 giữ nguyên tất cả các hàng. Đời 2 không thêm instance, trang bị, giao dịch hoặc hao mòn. Hai DB toàn vẹn, Paper và client thoát mã 0.

ER đã kiểm đòn thật và biểu tượng cũ. AO đo riêng Human Resolve bằng đồng hồ kiểm soát, XML 1/1. Đời mới còn 23 giây ở giây thứ nhất và 1 ns ngay trước hạn. Đúng hạn 24 giây, chỉ đời mới dùng được. Không cộng AO vào hồi quy DX.

Phạm vi gồm kiểm tra trực tiếp hai lớp bảo vệ bằng API trên Paper. Không tái hiện callback muộn tự nhiên, reset khi còn tài sản hoặc hồi chiêu qua restart. ADM-03 và RELEASE HOLD giữ nguyên.

SHA-256 bảng kiểm chứng ES `CBF8A51B7635EA9B489EAD42832672EF3CC0DA1C04A8C7CF1A4391AA4534A788`.

## ER · Cùng UUID, khác đời nhân vật trên DX

**Trước ES** · ER xác minh quyền trang bị và đòn đánh trên client thật. ES bổ sung phần biên nhận cũ ở trên. DB EB đời 2 không có lịch sử vật phẩm. Ca ngoại tuyến int07ForeignGenerationScopeCannotReadOrAdmit dùng UUID khác nên không thay được phép kiểm này.

- Ghép bản sao SQLite V4 của EB, nơi Core đã reset hợp lệ lúc chưa có tài sản và tạo đời 2, với nguyên playerdata CI đời 1 của cùng UUID. Đây là tình huống chéo đời có chủ đích. Không chứng minh reset bình thường sẽ mang đồ cũ sang đời mới.
- EQ dừng trước khi thử trang bị vì điều kiện đo cũ yêu cầu PENDING. ER đo riêng từng trạng thái. Tick 172, trong lúc tạo mục tiêu, từ lúc đọc LOADING đến lần kiểm lại đã chuyển sang có tài nguyên. Tick 173 đã READY, bảy biểu tượng đời 1 được thay thế.
- Tick 185, công cụ chuyển tạm kiếm cũ vào ô trống, gọi PaperWeapons.command trên người chơi thật rồi trả đúng ô. Server từ chối do sai đời và client báo “Vật phẩm không thuộc nhân vật hoặc đời hiện tại.” Công cụ thử lại từng biểu tượng lưu lúc join qua PlayerInteractEvent rồi trả từng ô mới. Cả bảy bị chặn, không cast, không hồi chiêu, STA 120 và MP 90 không đổi. Biểu tượng khác cả đời lẫn mã phát hành. EB đã tách hai yếu tố trên người chơi mô phỏng.
- Tick 541, nhấn J trên Minecraft 1.21.4 với ô mới. Một basic_vanguard gây 9,8208 sát thương, HP golem từ 250 xuống 240,1792. Đòn Vanilla bị hủy. Tick 557 vẫn chỉ một hit. Bốn mẫu đều không có trang bị RPG hiệu lực, Weapon Power 10. Client hiện hồi chiêu và một Resolve.
- Sau khi thoát, sáu stack thật khớp nguyên dữ liệu, không lưu biểu tượng tạm. DB không phát sinh instance, giao dịch, trang bị hay hao mòn. Paper và client thoát mã 0. Không thay đổi JAR, PDC nguồn hoặc schema.

SHA-256 của hashes.json cục bộ, EQ rồi ER

    721B7CC6428BFBC0B69DA1F18F89165861AF809CFC051B7B039346DEE49A3E94
    31989AB6FD9D7EA31865577ABAE1E38419E2C382350CC5920F1D83E4C76B1543

## ET · ADM-01 đạt trong phạm vi PENDING

**PASS theo mẫu ET và EP.** Một client Minecraft 1.21.4 thật trên Paper 232, DX. Công cụ QA đặt tác vụ chờ tối đa 95 giây trong hàng đợi DB của sandbox trước khi nạp hồ sơ. Không giữ khóa kết nối, không sửa deadline hoặc kết quả xác minh. Bảy ô dùng biểu tượng từ bản lưu cũ nguyên trạng. Golem bật AI, tốc độ đi đặt bằng 0 để giữ đích trong tầm.

| Ô | Kỹ năng | Tick nhận phím | Tick kiểm lại |
|---|---|---:|---:|
| 1 | Basic Vanguard | 479 | 484 |
| 2 | Shield Bash | 573 | 578 |
| 3 | Heavy Strike | 649 | 654 |
| 4 | Iron Wall | 727 | 732 |
| 5 | Counter Stance | 854 | 859 |
| 6 | Human Resolve | 978 | 983 |
| 7 | Unbreakable | 1054 | 1059 |

- Công cụ chọn ô. Computer Use nhấn J một lần và K sáu lần. Paper chặn một đòn cận chiến và ba sự kiện cho mỗi lần nhấn K (AT, ENTITY, RIGHT_CLICK_AIR). Tổng cộng 19 sự kiện từ bảy thao tác. Cả lúc nhận và sau năm tick, chưa có tài nguyên được kích hoạt, giữ chỗ, vận chiêu, hồi chiêu, hiệu ứng, khiên hay hit. Không thấy đổi mục tiêu. Golem giữ 250 HP.
- Tick 1059, Paper chặn phóng bóng tuyết qua API, rồi công cụ giải phóng hàng đợi. Tick 1060 có phiếu xác minh, tick 1063 sẵn sàng. Các lần nhấn thật thuộc LOADING. EP kiểm thêm TICKET qua API. Không suy ra đã giữ phiếu quá 200 tick.
- Paper và client thoát mã 0. Sáu stack thật nguyên vẹn. SQLite V4 toàn vẹn, chỉ players.updated_at thay đổi. SHA-256 bảng kiểm chứng ET `AD1C4982DF49AD0A63BA64B102A0AE309482EAE2C49EE7AA6F4AEAF5CF10B584`.

## EP · Bảy ô kỹ năng trước khi xác minh trang bị

Một client Minecraft 1.21.4 thật đăng nhập Paper 232 với DX. Bản sao dùng nguyên tệp người chơi lưu trước đó, gồm bảy biểu tượng của phiên cũ và sáu vật phẩm thật khớp bản hiện hành. Không sửa PDC. Công cụ EP chuyển ô, phát PlayerInteractEvent qua Bukkit, gọi Player.attack và Player.launchProjectile với bóng tuyết. Không thay đổi thời gian chờ.

| Tick | Trạng thái | Kết quả |
|---|---|---|
| 167 | LOADING, chưa có phiếu xác minh | Từ chối cả 7 ô, hủy đòn cận chiến và lần phóng đạn |
| 168 | TICKET, đã có phiếu, tiếp tục chờ | Từ chối cả 7 ô, hủy đòn cận chiến và lần phóng đạn |
| 183 | READY | Không còn biểu tượng phiên cũ. HP 345,95, MP 90, STA 120. Golem giữ 250 HP |

Ở mỗi mốc chờ, kiểm trước và sau từng thao tác. Không có tài nguyên được kích hoạt, giữ chỗ, vận chiêu, hồi chiêu, hiệu ứng bản thân, khiên hoặc hit. Cả hai quả bóng đều không hợp lệ ngay sau khi Paper hủy. Golem tắt AI, không nhận mục tiêu. Chưa đo độc lập hiệu ứng khiêu khích trên AI đang chạy. Không suy ra chi phí bằng cách so số dư trước và sau khi đăng nhập.

**Trước ET** · EP chỉ thử qua API. Paper và client thoát mã 0. SQLite V4 toàn vẹn, mọi bảng ngoài hồ sơ và tài nguyên không đổi, đủ sáu stack thật, không lưu biểu tượng tạm sau thoát. SHA-256 bảng kiểm chứng EP `9E7566CB0BE2884D4CB07972999102AE125F1A14486C47B84322CBF18FAA8754`.

## DMG-05 · Đánh thường Vanguard trên DX

Paper 232, Minecraft 1.21.4, một client thật, ba golem trước mặt và một phía sau. Mỗi lượt dùng bản sao riêng.

| Lượt | Đầu vào | Kết quả |
|---|---|---|
| EM | Chuột, trong khi phím đánh là J | Không có đòn đánh. Bốn mục tiêu giữ 250 HP. |
| EN | Nhấn J một lần | Tick 464, một cast, ba đích khác nhau, ENTITY_ATTACK bị hủy. Phép đo cuối tick bắt đầu ở 465 nên không phát sự kiện quét thử. |
| EO | Nhấn J một lần, phát thêm ba sự kiện ENTITY_SWEEP_ATTACK qua Bukkit ở MONITOR của đòn chính | Tick 438, một cast, ba đích. Cả ba sự kiện thử bị hủy, gồm hai lần trên cùng đích phụ và một lần trên đích phụ còn lại. |

EN và EO đều ghi nhận 220,00 / 233,33 / 233,33 / 250,00 HP sau đòn chính, ổn định đến tick +70. Mỗi phiên dừng sạch. Sáu stack thật, trang bị và lịch sử giao dịch không đổi. SQLite V4 toàn vẹn.

**Lịch sử EM–EO trước EZ, FA và FB** · Sự kiện quét do công cụ gửi chỉ kiểm phản ứng listener và số lần Core gây sát thương. Chưa quan sát quét tự nhiên hoặc giữ phím liên tục. Không cộng thêm ca PASS.

SHA-256 của hashes.json cục bộ, theo thứ tự EM, EN, EO

    65FD10113755B8A4CBB03CA0BACED3AC46E04380E825B3B47FEED3ED96F576FD
    4A9DA852ADDCB35BC2D46EDA1A995484B01FE8251AF25E4C088B9A506F402CC0
    5CDFFF0484B58243D641191FC00BA67B93077E41C999DB4E3A6C9BD965D0C17A

## EU · CC-03 đạt trong phạm vi quan sát thời hạn

**PASS theo ma trận 28, kết hợp EK, EL và EU.** Yêu cầu gốc là quan sát trước, đúng và sau hạn, nhiều nguồn trong 12 giây, tách di chuyển, AI và phát phép. Báo cáo trước còn đặt thêm mục tiêu đánh trúng đúng nano giây hết miễn. Mục tiêu bổ sung này vẫn chưa được xác minh trên Paper.

EU dùng hai client thật trên Paper 232 với DX. Công cụ gọi PaperSkills.input để hai Vanguard luân phiên Shield Bash cùng golem. Bốn lần đầu cách nhau tổng cộng 10,223 giây. Không đặt lại hồi chiêu hoặc thay đồng hồ. Mỗi lần tiêu 18 STA. Năm lần dùng có năm mã riêng.

| Lượt | Hiệu lực | Mẫu trước (ns) | Đúng hạn (ns) | Mẫu sau (ns) | Số lần chặn / cho đi |
|---|---|---:|---:|---:|---:|
| A | Choáng 1,2 giây | −100 | 0 | +200 | 24 / 3 |
| B | Choáng 0,6 giây | −100 | 0 | +100 | 10 / 108 |
| A | Choáng 0,3 giây | −100 | 0 | +31.700 | 4 / 25 |
| B | Không choáng, miễn 3 giây | −100 | 0 | +400 | 0 / 109 |
| A | Choáng 1,2 giây | −100 | 0 | +100 | 22 / 13 |

- Luồng chính lấy đối tượng CombatClock.Deadline bất biến từ trạng thái golem. Luồng đo riêng dùng System.nanoTime thực tế làm đối số cho isActiveAt. Cả năm bộ ba đều là còn hiệu lực → hết → hết. Mốc 0 nghĩa là đồng hồ trả về đúng thời điểm bắt đầu cộng thời lượng. Không gán thời gian tính sẵn cho phép đo.
- Mẫu cuối tick thông thường quanh hạn miễn cách −50,1079 ms và +0,6932 ms. Không suy ra Paper xử lý chuyển động ở độ chính xác nano giây. Cả 318 cặp sự kiện di chuyển khớp trạng thái, AI bật. EK kiểm riêng ngắt phép. Bốn tick trước va chạm đầu chưa có trạng thái mục tiêu, được giữ riêng khi kiểm log.
- Paper và hai client dừng mã 0. Không đổi sáu stack thật, trang bị hay lịch sử giao dịch. SQLite V4 toàn vẹn. SHA-256 bảng kiểm chứng EU `868BBA8E3CB66C4337E649B347EECDA646E340682C06A4AD1AB623860C3CDD0C`.

[Chi tiết năm lần đo và số sự kiện](review/scale-04b/dx/eu.json)

## EK và EL · Hai người dùng Shield Bash trên DX

Hai client thật kết nối Paper 232. Công cụ thử gọi PaperSkills.input cho hai Vanguard, không đo thao tác phím. Đấu trường Normal tắt spawn tự nhiên. SQLite V4 và sáu stack thật được đối chiếu sau khi dừng sạch.

- EK · Đối chứng tạo ba Vex. Khi A ngắt phép, choáng 0,6 giây đã hết lúc nhận sự kiện SUMMON_VEX nhưng phép vẫn bị hủy. Không sinh Vex, chỉ A nhận một Resolve. Trên mục tiêu đứng yên, bốn lượt B/A/B/A giảm Poise từ 250 xuống 110.
- EL · Trên cùng golem có AI và đường đi, A/B/A/B/A gây choáng 1,2 → 0,6 → 0,3 → 0 → 1,2 giây. 60/60 sự kiện di chuyển trong hạn bị hủy, 258/258 ngoài hạn được đi. Mỗi lần tốn 18 STA. Có đường đi ngay cả lúc danh sách goal rỗng nên dùng trạng thái đường đi và sự kiện di chuyển để đối chiếu.
- **Trước EU** · Mốc gần nhất trước và sau khi hết miễn là −49,6615 ms và +0,6124 ms. Chỉ bộ kiểm ngoại tuyến TwoSourceBoundaryABTest (7/7, nằm trong 1.177) đo đúng hạn và ±1 ns. Không kết luận toàn bộ AI ngừng hoạt động.

SHA-256 của hai bảng kiểm chứng cục bộ hashes.json, EK rồi EL

    E0208F3C78508AAA2D7BEE63F0631508346271FFD1118BA9423A70315BAF106E
    0E287D0757F28CAC2C3CA362EB76920136B2FC98F22F58568A99795A5DE290E6

## Hai client thật trên Paper · CC-04 vẫn PARTIAL

[Trích xuất các mốc và mã băm bằng chứng EA–EH](review/scale-04b/dx/ea-eh.json). Cả ba lượt hoàn tất dùng cùng DX, Paper 1.21.4 build 232, client chạy từ cache, xác thực offline trên localhost. Công cụ QA gọi Shield Bash qua PaperSkills.input và chủ động ngắt kết nối. Không đo thời gian người chơi tự bấm phím.

| Lượt | Kết quả quan sát | Giới hạn |
|---|---|---|
| EC · nguồn rời | Tick 367 còn 837 ms choáng. Né bị từ chối, STA giữ 110. Tick 368 hủy di chuyển. Tick 394 hết choáng, né thành công và STA còn 85. Tick 395 cho di chuyển. | Hai lần đặt vận tốc 0,21 và ghi PlayerMoveEvent. Né qua CombatLife.dodge. Chưa kiểm phím thật. |
| EE · mục tiêu rời | Phiên cũ hết hiệu lực trong tick 444. Tick 445 còn gần 972 ms theo hạn cũ nhưng dấu và trạng thái phiên đã được dọn. Vào lại cùng đời nhân vật 2, epoch 2 → 3, không còn khóa. Né và di chuyển thành công. | Đăng nhập lại sau hạn 13,83 giây. Chưa chứng minh tình huống vào trước hạn. |
| EH · HUD mục tiêu | Bốn ảnh F2 cho thấy trước đòn, STUN 0.7s khi nguồn đã rời, COMBAT 2.0s, rồi không còn hai trạng thái này. Poise 65 → 30, HP hiển thị 250 → 214. | Khung hình và tick lấy mẫu riêng. Không suy sát thương chính xác từ số làm tròn trên HUD. |

Trong từng lượt EC, EE, EH, hai client và Paper thoát mã 0. SQLite V4 toàn vẹn. Sáu vật phẩm thật trong playerdata, sáu instance, năm hàng trang bị, 25 giao dịch và lịch sử hao mòn không đổi. ED gặp lỗi GLFW sau khi mục tiêu thoát và công cụ đo nhận nhầm trạng thái online theo UUID. EE sửa riêng công cụ đo. EF sai nhãn trước đăng nhập, EG hết thời gian chờ trước khi đánh. Ba lượt này không tính đạt.

### ADM-04 · kiểm tra đổi đời

EA đạt 11/11 ngoại tuyến với SQLite tổng hợp, trong đó một ca mới kiểm chuyển đời. EB dùng ItemStack đọc từ dữ liệu đã lưu, Player và túi mô phỏng trên Paper. Khi tạo đời 2, kiếm đời 1 bị từ chối, WP cơ bản 10. Cả bảy biểu tượng cũ bị chặn và bảy biểu tượng mới khớp. Reset diễn ra trước khi đưa bản sao kiếm vào túi thử. ER sau đó bổ sung đòn đánh từ client thật ở đời mới.

## Các thay đổi khác từ bản chia sẻ trước

Bản nguồn gồm các sửa đổi về biên nhận giáp sau chết, thứ tự nạp tài nguyên và trang bị, giới hạn HP Vanilla, xử lý vật phẩm thật có dấu kỹ năng mâu thuẫn, chuyển phiên và ghi nhận Shield Bash nhiều mục tiêu. Đây là các thay đổi tích lũy trong 17 tệp chính và 16 tệp kiểm thử so với `532814d`. Hồi quy bao phủ cây mã này. DZ chỉ tập trung vào khống chế, không chứng nhận lại tất cả các thay đổi trên client.

## Những ca còn thiếu và thứ tự đề nghị

| Ưu tiên | Ca | Bằng chứng cần thêm |
|---|---|---|
| 1 | CC-04 | Đo đồng thời READY, dấu choáng và phím né trước hạn trong PvP. Kiểm di chuyển, thanh tẩy và callback cũ trên DX |
| 2 | ADM-03 | Callback cũ khi đổi phiên giữa lúc vận chiêu |
| 3 | DMG-05 | Giữ phím đánh liên tục trên client. Đối chứng quét tự nhiên đã có ở EZ |

Trước tích hợp, cần rà tương thích của bên gọi ngoài dự án do đổi tên hai phương thức công khai trong CombatLife. Giữ kết quả SCALE-04A ở mức sandbox có ngoại lệ. Chưa có bằng chứng xác thực online, tải 100 người, an toàn với mọi điểm crash hay giao vật phẩm đúng một lần. Không triển khai production hoặc chuyển đổi DB thật.

## EY · Tương thích CombatLife khi nâng từ DG lên DX

**Đã kiểm tra trong dự án.** Trong 446 lớp AshenRPG, 8 lớp khác byte. Đối chiếu `javap -public -s` trên 8 lớp đó cho thấy hai phương thức công khai bị thay thế. [Bằng chứng chữ ký và điểm gọi](review/scale-04b/dx/combat-api.json) gồm SHA-256 của cả hai JAR và bản DX do Paper remap.

| Bên gọi cũ | Bên gọi DX | Cách chuyển |
|---|---|---|
| `acceptSkillStun(key, input)` | `acceptSkillControl(key, input)` | Chỉ dùng HARD_CC hoặc ROOT. Giữ kết quả null khi hiệu ứng không được nhận. |
| `syncSkillStun(key, remaining)` | `syncSkillControl(key, hard, root)` | Đọc riêng hai hạn còn hiệu lực của cùng phiên mục tiêu như `CombatSkillBridge.syncControl`. Không mặc định truyền null cho ROOT khi còn trói. |

Ở DG có ba lệnh gọi hai phương thức cũ. DX gom đồng bộ vào một hàm dùng chung. Trong cả DX và bản remap, `trackedControl` gọi phương thức nhận tại offset 157, `syncControl` gọi đồng bộ tại 18. Không tìm thấy hai tên cũ trong bytecode DX. Chỉ hai tệp Java trong nhánh rà soát chứa các tên trực tiếp, gồm lớp khai báo và bridge.

**Plugin bên ngoài vẫn UNKNOWN.** Nhánh này không chứa JAR bên thứ ba để đối chiếu. Binary liên kết chữ ký cũ có thể phát sinh `NoSuchMethodError`. Trước khi tích hợp, kiểm tra cả tham chiếu bytecode và cách tra phương thức qua reflection trong từng plugin sử dụng CombatLife. Biên dịch lại bên gọi bị ảnh hưởng và thử đồng thời choáng, trói, thanh tẩy và đổi phiên trên bản sao. Chưa xác nhận tương thích ngoài dự án.

## Hồ sơ để rà soát

- [Mã thay đổi và kết quả DX](review/scale-04b/dx/dx.json) · [Hunter Trap](review/scale-04b/dx/HunterTrapDeadlineTest.java) · [Kết quả DY](review/scale-04b/dx/dy.json)
- [Tổng theo từng lớp kiểm thử và SHA-256 XML](review/scale-04b/dx/suites.json) · [Đầu vào Maven](review/scale-04b/dx/inputs.json) · [Lớp đã biên dịch](review/scale-04b/dx/classes.json)
- [Nguồn gốc JAR và SHA-256](review/scale-04b/dx/provenance.json) · [Báo cáo lịch sử](SCALE_04B_REVIEW.md)

JAR DX có SHA-256 `DA0B33490074AE7526355FD519DF4E485C88A3ABD66B2221C67833F0AD6F605B`. Đối chiếu đầu vào bằng byte của Git blob để tránh khác biệt xuống dòng khi checkout Windows. GitHub chỉ lưu mã và bằng chứng đã chọn. JAR, log thô, XML, DB, world, playerdata và thông tin phiên ở lại máy kiểm thử.
