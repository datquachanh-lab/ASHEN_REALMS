# Nexus và cổng Valthera · QA12

## Kết quả trước khi sửa

Skydive đã xác nhận QA01–08 trên hai client. Người bán ngoại tuyến nhận 150 vàng và còn 8 đá T3. Người mua còn 0 vàng và có 2 đá T3. Hai bên thấy lịch sử tương ứng với một lô. QA09–10 đạt với đội 2/5, A là trưởng nhóm. QA11 mở được bảng bảy tầng. QA12 bị chặn do người chơi đứng trên mái đồng hồ Y=141. Chưa có bằng chứng chuyển thế giới.

## Bản sửa Townwalk47

Paper 1.21.4 build 232 chọn mặt trên của đồng hồ ở Y=140 dù điểm gốc của Nexus đặt tại Y=100. Bản đồ khởi tạo mới chuyển điểm xuất hiện sang Z=12. Trên bản lưu cũ, plugin kiểm tra thế giới, vùng đĩa vàng, vật liệu và khoảng trống khi đăng nhập. Đá lát được phép có một lớp tuyết mỏng. Không thay đổi khối của đồng hồ hay ghi đè vị trí người chơi ở tầng khác.

JAR thử có SHA-256 `3655f1265d5951acf19a6055e7cc458bf94333f5c1a5a305646065cb661d4d0a`. Đã đối chiếu 696 tệp trong src với bản đóng gói, 5 XML kiểm thử tập trung (24 ca), 284 XML hồi quy (2.000 ca), 0 lỗi và 0 bỏ qua. Dữ liệu đầu vào lấy từ bản sao sau khi Paper dừng sạch. Hai hồ sơ đều lưu ở Y=141. Trạng thái khởi động Paper chỉ xác nhận nạp plugin và bản đồ.

## Kiểm tra trước khi tạo bản đồ mới

Chạy `python -B tools/m5/test_nexus_spawn.py -v` tại thư mục dự án. Hai bài kiểm tra đã đạt. Trên ZIP chín thế giới, cột cũ bị chắn ở (0, 140, 0), cột mới có gạch đá ở Y=99 và không khí từ Y=100 đến Y=319. Kiểm tra cũng từ chối nền bị thiếu và vật cản ở độ cao 100, 101, 140 hoặc 319. SHA-256 của ZIP vẫn là `74f08091191f0e225c9bde226aef158527ce23520f8c072af13db075c9074c41`.

ColdMapProbe đã biên dịch với kiểm tra riêng cho Nexus. Khi mở thế giới đã lưu, điểm đứng có thể có một lớp tuyết. Các cổng phụ vẫn kiểm nền vàng và khoảng trống hai khối để giữ trần mỏ Khazrund. Chưa chạy lại quy trình tạo mới cả chín thế giới trên Paper.

## Đăng nhập lại trên Paper

Ngày 22/12 lúc 17:16:24, log của sandbox Townwalk47c ghi nhận A vào world_nexus tại (0.5, 100, 12.5) từ vị trí lưu (-7.26, 141, 1.85). Đây là bằng chứng phục hồi một người chơi cũ. Log nhận lệnh tổ đội lúc 17:16:38 và bảng cổng lúc 17:16:41. Hai dòng lệnh không chứng minh nội dung hiển thị hoặc chuyển thế giới.

## QA12 chiều đi và đăng nhập lại · PASS trong mẫu A

Skydive xác nhận trên client 1.21.4 rằng A thấy quảng trường, thông báo chưa có tổ đội, điều kiện Valthera và hướng dẫn ánh sáng. Người dùng hỗ trợ đi bộ, không dùng dịch chuyển quản trị. Ảnh do Skydive báo cáo ngày 22/12 gồm tuyến lúc 17.18.36, ngay sau chuyển lúc 17.19.13 và sau đăng nhập lại lúc 17.19.24. Không có ảnh ngay trước cổng. Vị trí cuối quan sát trước chuyển gần (-35.067, 100, 46.101).

Đối chiếu độc lập lúc 17:19:19, playerdata ghi minecraft:floor_01_valthera tại (95.5, 66, 175.5), UUID thế giới khớp uid.dat của Valthera. Paper ghi lần vào lại lúc 17:19:21 đúng thế giới và tọa độ trên. Chưa kiểm B hay nhân vật hoàn toàn mới trong lượt này.

### Vướng cạnh quầy · cần kiểm thêm

Trên bản lưu Townwalk46, ván gỗ tại (-37, 100, 28) kết thúc ở X=-36. Hàng bí ngô bắt đầu từ Z=29. Với chiều rộng người chơi mặc định 0,6, tại X=-35,820 mép trái bằng -36,120 và khi Z=27,700 mép trước chạm Z=28. Đi thẳng theo +Z sẽ vướng 0,12 khối theo chiều ngang. Dịch nhẹ về +X tới -35,5 trước Z=27,7 rồi đi về Nam sẽ chừa 0,2 khối.

Đối chiếu NexusWalk.next của bản 47 ở ô (-36,27) cho điểm hướng tới (-35.5,33.5). Tâm làn trống nhưng đoạn nối từ người chơi đứng lệch ngay sát quầy có thể cắt góc. Không có bản ghi từng tick để kết luận người chơi đi đúng theo hạt sáng hay thuật toán dẫn đường sai. Không di dời quầy trong lượt kiểm tra này.

### Townwalk49 · Chỉ dẫn khi đứng lệch tâm

NexusWalk kiểm tra các ô bên cạnh ở phía người chơi đang lệch trong đoạn đường thẳng sắp hiển thị. Nếu người chơi lệch hơn 0,19 khối và phía đó có ô bị chặn, điểm sáng đầu tiên đưa hướng dẫn về giữa làn theo chiều ngang. Mục tiêu cuối, thời gian dẫn đường, độ rộng người chơi và công trình không đổi. Đây là gợi ý bằng hạt sáng, người chơi vẫn tự di chuyển.

Đối chiếu tĩnh trên world_nexus đã dừng của Townwalk46. Với X=-35,820 và Z từ 18,700 đến 27,700 cách nhau một khối, dùng điểm đích từ NexusWalk.next và điểm rẽ từ NexusWalk.align. Lấy mẫu cách nhau tối đa 0,001 khối, xét thân rộng 0,6 tại Y=100 và 101. Cột hàng rào đứng riêng, tuyết mỏng một lớp. Kết quả chỉ áp dụng cho mười đoạn tiếp cận này.

| Z bắt đầu | Đoạn thẳng cũ | Đường sáng mới |
|---|---|---|
| 18,700 đến 24,700 | 7 đoạn thông | 7 đoạn thông |
| 25,700 đến 27,700 | 3 đoạn chạm ván (-37,100,28) | 3 đoạn thông |

Kiểm lại trên client bằng cách đi sát mép quầy, dừng trước Z=27,7 rồi đi theo điểm sáng ngang. Kiểm cả trường hợp ở giữa làn để phát hiện chỉ dẫn thừa. Chưa có kết quả client cho bản 49.

## Chiều về Nexus

Bản lưu Townwalk46 có đúng một lớp tuyết trên bệ vàng tại (0, 100, 44). TrainingGate trước đây yêu cầu không khí ở chân nên có thể từ chối chiều về. Townwalk48 cho phép một lớp tuyết duy nhất ở tọa độ này, vẫn kiểm thế giới, khối vàng dưới chân, không khí trên đầu, biên giới và chunk đã nạp. Không sửa thế giới hay nới điều kiện ở bãi tập.

Kiểm tra tĩnh trên bản lưu đã dừng bằng `python -B tools/m4/portal_check.py <server> --floors 7 --finale --weathered` đạt 25/25 vị trí. Bỏ cờ để giữ kiểm tra nghiêm ngặt cho map mới. Sáu ca kiểm tra bệ cổng, năm ca đường đi và hai ca spawn đều đạt. Java đạt 24/24 tập trung và 2.002/2.002 hồi quy. Chưa kiểm chiều về bằng client với Townwalk48. Khi có bản thử mới, từ Dawnwatch đi qua cổng (95, 66, 212) và đối chiếu UUID của Nexus, vị trí (0.5, 100, 44.5) cùng lớp tuyết còn nguyên.

## Lượt tiếp theo trên bản có cả sửa chiều về và HUD

Chỉ thực hiện khi được báo sandbox mới đã sẵn sàng. Giữ nguyên nhân vật A ở Dawnwatch và B ở bản lưu mái đồng hồ, dùng hai client thử từ cache.

1. A mở F3, kiểm tra vị trí (95.5, 66, 175.5) tại Valthera. Gõ `/ashen tower` một lần. Đi thẳng hướng Nam, giữ X gần 95,5 và Y=66. Tâm cổng ở Z=212, cách điểm xuất phát 37 khối. Tuyến tĩnh trong bản lưu cũ không có bậc. Nếu thấy thông báo từ chối, chụp F2 và dừng.
2. Kiểm tra A về đúng world_nexus gần (0.5, 100, 44.5). Chụp vị trí và nền bệ. Không phá tuyết. Nếu tuyết đã tan, chỉ ghi nhận chiều về bình thường.
3. B đăng nhập, kiểm tra ra quảng trường ở (0.5, 100, 12.5). Hai người dùng `/ashen party list`. Nếu chưa có đội, A dùng `/ashen party create`, `/ashen party invite Scale04B` và B dùng `/ashen party accept Scale04A`. Kiểm tra A thấy Scale04B và B thấy Scale04A trên thanh HP.
4. B mở hướng dẫn Valthera rồi thử đi qua đoạn quầy đã ghi ở trên. Nếu B chuyển tầng, kiểm tra thanh HP của A không tiếp tục hiển thị B ở khác thế giới. Ghi riêng từng quan sát. Không mua bán hoặc đổi vật phẩm.

## Quy trình gốc QA12

Chỉ dùng client thử 1.21.4 từ cache và bản sao Paper localhost. Không dùng lệnh quản trị, không nhảy từ mái, không thay đổi kho đồ. Giữ ảnh F2 kèm tọa độ F3 và giờ cho từng mốc.

1. Dùng Scale04A đăng nhập lại. Bản lưu cũ ở gần (-7.26, 141, 1.85). Trước khi di chuyển, kiểm tra vị trí mới (0.5, 100, 12.5) tại quảng trường và đồng hồ vẫn ở trên. Nếu còn trên mái, dừng và báo SPAWN-01.
2. Khi chưa lập đội, gõ /ashen party list. Cần thấy “Bạn chưa có tổ đội” kèm hướng dẫn lập và nhận lời mời.
3. Mở /ashen tower, chọn Valthera. Kiểm tra đường sáng. Nếu thiếu, ghi riêng lỗi dẫn đường. Có thể đi theo các mốc X/Z (0,12) → (0,18) → (-36,18) → (-36,47). Đã kiểm tra nền và khoảng trống tĩnh trên bản lưu cũ ở Y=100.
4. Bước về phía Nam (+Z) tới cổng (-36,100,50). Chụp trước và sau khi qua. Đối chiếu log hoặc bằng chứng thế giới đích floor_01_valthera và vị trí Dawnwatch gần (95,66,175). Riêng nhãn overworld trên F3 không chứng minh đã chuyển thế giới.
5. Nếu còn phiên thử, đăng nhập lại tại Valthera để xác minh người chơi không bị kéo ngược về Nexus. Scale04B là mẫu bổ sung ở giữa mái. Không tạo giao dịch mới.

QA12 chỉ đạt khi thực sự chuyển đúng thế giới. Ghi lại nguyên văn thông báo từ chối hoặc lỗi nếu có. Giữ RELEASE HOLD.
