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

Đã xem trực tiếp sáu F2 trên máy thử. Ảnh 17.16.33 xác nhận tọa độ quảng trường, 17.16.39 có hướng dẫn khi chưa lập đội, 17.16.47 có thông báo đủ quyền và ánh sáng. Ảnh 17.18.36 cho thấy tuyến trước quầy. Hai ảnh dưới đây đều hiển thị F3 tại minecraft:floor_01_valthera (95.500, 66.000, 175.500). Ảnh thứ hai còn có thông báo vào lại. Không dùng hai ảnh này để kết luận về chiều về hoặc restart Paper.

| Ảnh gốc ngày 22/12/2026 | Mốc | SHA-256 |
|---|---|---|
| 2026-12-22_17.19.13.png | Ngay sau chuyển cổng | `333E2875BD3A309168D150C143224B8E591AFAAE50E604AE1F01E1EA7CEEBFAB` |
| 2026-12-22_17.19.24.png | Sau đăng nhập lại | `43E6A85FF96717B234A3F96742BBAD049F2D4C3CEDA7258C4B412E1C05B30956` |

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

## Townwalk51 · Chỉ dẫn sát cổng

Ảnh 17.19.13 còn dòng “Trở lại quảng trường để bật đường sáng”. Không biết tick phát dòng này. PaperSkills lấy mẫu mỗi 10 tick. Nếu bước từ Z=46 sang Z=48 mà không lấy mẫu tại Z=47, NexusWalk.next trả -1 vì lưới đường đi loại hai ô cuối. Tại X=-36, Y=100, Z=48, bản sửa hướng về Nam. Từ Z=49 trong vùng chuyển tầng thì dừng chỉ dẫn im lặng. Ở mép ngoài cách tâm hai ô theo X thì nhắc về giữa cổng. Không thay đổi quyền mở cổng, đích đến hay chuyển động.

Kiểm lại bằng client khi B tới quầy và qua cổng. Chụp F2 trước và sau khi bước qua. Không coi dòng chat cũ còn lưu là thông báo vừa phát. Chưa xác nhận đường đi từng tick trong lượt của A.

Townwalk51 đạt 17/17 kiểm thử tập trung và 2.009/2.009 hồi quy, không bỏ qua ca nào. Đối chiếu 699 đầu vào gồm src và pom.xml. Trên bản lưu đã đóng Townwalk46, kiểm tra ba ô ngang và bốn ô dọc từ điểm kết thúc đường sáng đến tâm từng cổng ở Nexus và cửa về từ Eternal Nexus. Cả 108 cột có nền đặc tại Y=99, không khí hoặc tuyết một lớp tại Y=100 và không khí tại Y=101. Kết quả hình học không chứng minh quyền qua cổng hay hiển thị trong game.

## Kết quả Townwalk51

Ngày 22/12/2026, giờ Việt Nam. **6 PASS, 2 PARTIAL** trong phạm vi tám ca. Đã xem 15 ảnh gốc, đối chiếu log Paper đến khi A rời máy chủ lúc 18:00:54 và đọc playerdata sau khi hai người thoát. [Bảng SHA-256](qa12-townwalk51.json) chỉ chứa dấu kiểm và tọa độ. Log được băm từ byte đầu đến hết dòng A rời, gồm ký tự xuống dòng. Tệp gốc giữ tại máy thử. Bản sao dùng đúng JAR Townwalk51. Hai hồ sơ và SQLite nguồn Townwalk47c vẫn khớp mã băm lúc sao chép.

| Ca | Kết quả | Đối chiếu |
|---|---|---|
| S01 | PASS | A vào lúc 17:43:56. F3 17:43:58 khớp bản lưu cuối ở Valthera (96.409,66,175.553). |
| S02 | PASS chiều về | 17:44:47 tại (95.042,66,208.957), hướng Nam. 17:44:59 tại (0.500,100,44.539), khớp UID Nexus trong bản lưu A. Có tuyết lúc tiền kiểm, ảnh không xác định lớp tuyết dưới chân đúng tick đến. Biến thể tuyết và biome NOT_RUN. |
| S03 | PASS | B lưu Y=141, vào Nexus lúc 17:45:06 tại (0.5,100,12.5). F3 17:45:16 khớp. |
| S04 | PASS | B chưa có đội lúc 17:45:21. Log tạo, mời và nhận lúc 17:45:25–30. F2 17:45:36/40/43 cho thấy đội 2/5, A có sao, B thấy Scale04A 100%, A thấy Scale04B 100%. |
| S05 | PARTIAL | 17:58:41 B còn tại X=-21.298, Z=18.105, trước lệnh tower 17:58:42. Không có ảnh tại X≈-35.82, Z≈27.7, điểm sáng ngang hay sau quầy. Chưa phân biệt tự lách với đi theo hướng dẫn. |
| S06 | PARTIAL | B đã tới Valthera (95.500,66,175.648) lúc 18:00:03. Chat còn dòng “Bước về phía Nam qua cổng để kiểm tra điều kiện”. Thiếu mốc Z≈46 và Z=48. Không xác định nhánh nào phát dòng này hoặc có thông báo khác trước đó. |
| S07 | PASS | A ở Nexus lúc 18:00:09, B ở Valthera lúc 18:00:13. Cả hai ảnh đều còn đội 2/5, ghi khác thế giới, không hiện thanh HP đồng đội. |
| S08 | PASS vị trí | B rời 18:00:15, vào 18:00:17. Log, F3 18:00:19, bản lưu .dat_old và .dat khớp UID Valthera và (95.5,66,175.64803178045847). B rời lần cuối 18:00:30. |

**Tổ đội sau reconnect.** Lệnh list 18:00:21 và F2 18:00:22 xác nhận B chưa có đội. B vẫn đời 1, phiên đổi từ 2 sang 3. Trong bản 51, PaperSkills.quit gọi PaperParty.quit và PartyManager.quit tìm đúng phiên rồi gọi leave. Việc B không còn trong đội phù hợp với mã hiện hành. Chưa đo danh sách phía A sau khi B thoát. Không suy ra nhóm đã giải tán, cũng không chấm tính năng giữ đội qua reconnect.

**Kiểm bù** chỉ cần S05–S06 trên bản sao bắt đầu ở Nexus. Ghi hình liên tục kèm F3 từ trước Z=27 đến sau Z=30, rồi từ Z=46 tới sau chuyển. Nếu cần phân biệt hai nhánh phát cùng câu, phải có bằng chứng tick lấy mẫu. Không dùng ảnh sau chuyển để suy ra tick.

## Skydive · Lượt kiểm Townwalk51

Kịch bản gốc dưới đây dùng Paper sandbox Townwalk51 tại `127.0.0.1:25755`, client 1.21.4 từ cache. Cùng địa chỉ từng phục vụ bản 47. Đối chiếu bản đang chạy với SHA-256 trong PROJECT_REVIEW trước khi quy kết quả cho bản 51. Nếu server chưa chạy hoặc khác bản, ghi BLOCKED. Không tự khởi động lại. Không đổi đồ, giao dịch, phá khối, dùng lệnh quản trị hay nhảy từ mái.

| Ca | Thao tác của Skydive | Bằng chứng để chấm PASS |
|---|---|---|
| S01 | Scale04A vào trước, mở F3, chụp F2 trước khi đi. | Vẫn ở floor_01_valthera gần (96.409, 66, 175.553), vị trí lưu khi Paper dừng lúc 17:41:42. Mốc (95.5, 66, 175.5) thuộc lần đăng nhập lúc 17:19:21. |
| S02 | A đi về Nam theo +Z, giữ X gần 95,5. Chụp tại Z≈209 rồi bước vào cổng (95,66,212). | Về Nexus gần (0.5,100,44.5), đứng an toàn. Chụp F3 và bệ. Nếu không chứng minh có tuyết, ghi riêng biến thể tuyết NOT_RUN. |
| S03 | Scale04B đăng nhập, chụp F3 trước khi đi. | B từ bản lưu mái Y=141 xuất hiện ở quảng trường (0.5,100,12.5). Nếu còn trên mái, dừng B. |
| S04 | Khi cùng Nexus, cả hai gõ `/ashen party list`. Nếu đều chưa có đội, A gõ `/ashen party create`, `/ashen party invite Scale04B`, B gõ `/ashen party accept Scale04A`. | Danh sách hai phía 2/5, A trưởng nhóm. Sau hai giây, ảnh HUD A đọc đủ Scale04B và ảnh HUD B đọc đủ Scale04A kèm % HP. Nếu đã có đội đúng thì bỏ qua bước tạo. |
| S05 | B mở `/ashen tower`, chọn Valthera, đến (-36,100,18). Đi về Nam tại X≈-35,82. Dừng trước Z=27,7, chụp điểm sáng, theo hướng ngang về X≈-35,50 rồi đi tiếp. | Ánh sáng hướng về giữa làn, người chơi đi qua Z=30 không cần nhảy. Nếu tự lách mà không thấy chỉ dẫn, chỉ xác nhận đi được. |
| S06 | B chụp F3 tại Z≈46, đi qua cổng (-36,100,50), chụp F3 ngay khi tới. So sánh chat trước và sau. | Tới Dawnwatch (95.5,66,175.5). Ghi riêng nếu có dòng mới yêu cầu về quảng trường. Nếu chưa thấy mốc Z=48 thì chưa chứng minh nhánh bỏ qua ô cuối. |
| S07 | A đứng yên ở Nexus. Sau khi B qua cổng, đợi hai giây rồi chụp cả hai HUD và xem lại danh sách đội. | Không còn thanh HP đồng đội khác thế giới. Hai người vẫn cùng tổ đội. |
| S08 | B ngắt kết nối bình thường rồi đăng nhập lại một lần. Chụp F3. | Đúng Valthera tại vị trí đã thoát, không bị kéo về Nexus. Không suy ra tổ đội vẫn tồn tại từ riêng ảnh F3. |

Mỗi ca trả một dòng `mã | người chơi | giờ | world và XYZ | quan sát thực tế | tên ảnh F2 | ngoại lệ`. Nếu cổng từ chối, giữ nguyên thông báo và dừng các bước phụ thuộc. Kết thúc bằng Disconnect bình thường. Codex đối chiếu log, ảnh và bản lưu. Thiếu bằng chứng từng phần ghi PARTIAL, trái kỳ vọng khi đủ điều kiện ghi FAIL, thiếu điều kiện ghi BLOCKED, chưa chạy ghi NOT_RUN.

## Quy trình gốc QA12

Chỉ dùng client thử 1.21.4 từ cache và bản sao Paper localhost. Không dùng lệnh quản trị, không nhảy từ mái, không thay đổi kho đồ. Giữ ảnh F2 kèm tọa độ F3 và giờ cho từng mốc.

1. Dùng Scale04A đăng nhập lại. Bản lưu cũ ở gần (-7.26, 141, 1.85). Trước khi di chuyển, kiểm tra vị trí mới (0.5, 100, 12.5) tại quảng trường và đồng hồ vẫn ở trên. Nếu còn trên mái, dừng và báo SPAWN-01.
2. Khi chưa lập đội, gõ /ashen party list. Cần thấy “Bạn chưa có tổ đội” kèm hướng dẫn lập và nhận lời mời.
3. Mở /ashen tower, chọn Valthera. Kiểm tra đường sáng. Nếu thiếu, ghi riêng lỗi dẫn đường. Có thể đi theo các mốc X/Z (0,12) → (0,18) → (-36,18) → (-36,47). Đã kiểm tra nền và khoảng trống tĩnh trên bản lưu cũ ở Y=100.
4. Bước về phía Nam (+Z) tới cổng (-36,100,50). Chụp trước và sau khi qua. Đối chiếu log hoặc bằng chứng thế giới đích floor_01_valthera và vị trí Dawnwatch gần (95,66,175). Riêng nhãn overworld trên F3 không chứng minh đã chuyển thế giới.
5. Nếu còn phiên thử, đăng nhập lại tại Valthera để xác minh người chơi không bị kéo ngược về Nexus. Scale04B là mẫu bổ sung ở giữa mái. Không tạo giao dịch mới.

QA12 chỉ đạt khi thực sự chuyển đúng thế giới. Ghi lại nguyên văn thông báo từ chối hoặc lỗi nếu có. Giữ RELEASE HOLD.
