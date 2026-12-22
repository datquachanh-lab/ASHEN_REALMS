# Draconis và Aetherion · Đường lên đỉnh V5

## Dẫn đường tới cổng từ Nexus

Gõ `/ashen tower 1` đến `/ashen tower 7` để tìm cổng tầng cụ thể, `/ashen tower eternal` để đến cổng Hội đồng hoặc `/ashen tower next` để theo la bàn chính tuyến. Không thêm tham số thì lệnh vẫn mở bảng tại Nexus và chỉ đường về khi ở một tầng. Sau khi đủ bảy ấn, `next` hướng đến Eternal Nexus. Nếu Tháp Vô Tận yêu cầu chơi lại một tầng, hãy chọn số tầng đó hoặc nhấn nút dẫn đường trong tin báo chặng. Tự bước qua cổng để kiểm tra quyền vào tầng.

[Townwalk45](direct-tower.json) · 99/99 ca tập trung, 1.996/1.996 hồi quy. [Phép đo Paper](../../../tools/m5/DirectTowerProbe.java) đọc bảy hồ sơ đủ ấn, kiểm 63 lựa chọn và đường từ tâm Nexus tới tám cổng. Các tuyến dừng cách tâm cổng ba khối. [Đối soát](../../../tools/m5/audit_direct_tower.py) xác nhận 16 bảng giữ nguyên dữ liệu. Chưa đo thao tác nhấn nút, hiển thị hạt sáng hay đi qua cổng trên client thật. Sandbox không lấy được khóa Yggdrasil.

## Tra đường từ thành

[Mở bản đồ hành trình](journey.html) · [Tuyến thực đo](hunt-trails.json) · [Chọn đích](../../../tools/m5/HuntTrailProbe.java) · [Kiểm tra địa hình](../../../tools/m5/audit_hunt_trails.py)

Mỗi tầng có 15 lựa chọn từ thành, gồm sáu bãi, bốn điểm chờ mini boss, hai vị trí đăng ký Guardian và ba NPC. Chọn tầng và đích rồi nhấn **Phóng tuyến** để xem đường gần. Dấu ◆ trong bảng quái cho biết loài được tính cho chính tuyến, kể cả khi cấp bãi không trùng cấp nhân vật. Tỷ lệ tinh anh là xác suất chọn loại quái tại bãi, không đảm bảo tỷ lệ trong số quái đang sống. HP, sát thương và phòng thủ là số cơ bản trong cấu hình.

Townwalk35, Paper localhost, `.runtime_sandbox/m4_townwalk35/summit-trails01/fit.log`. Đã đo 42 tuyến chọn bãi trực tiếp, 21 lượt chọn theo nhiệm vụ quái thường, 21 lượt theo tinh anh, 28 điểm chờ mini boss, bảy ô bên Guardian thường và bảy ô giữa Vô Tận. Cả 126 đạt đích và đối chiếu được đường đi trên các cột khối đã lưu. Phép đo theo hạt sáng trên X/Z với vị trí, tiến độ, trạng thái sân và loại trận mô phỏng. Y trong phép đo dùng độ cao đích. Phân tích riêng tìm bước cao hoặc thấp tối đa một khối và khoảng trống trên đầu. Chưa đo vật lý di chuyển, giao chiến hoặc đăng ký trận bằng client.

[Trình tạo HTML](../../../tools/m5/journey_atlas.py) dùng thêm [tuyến NPC](objective-columns.json), chọn ba đích khác nhau từ thành mỗi tầng. [Kiểm tra Node](../../../tools/m5/check_journey.cjs) xác nhận 210 trạng thái chọn đích và phóng tuyến qua DOM mô phỏng, chưa kiểm hiển thị trình duyệt. Không thay Core hoặc thế giới gốc.

## Qua chín thế giới

[Bản đồ từng chặng](circuit.html) · [Tọa độ và SHA-256](circuit.json) · [Probe](../../../tools/m5/TowerCircuitProbe.java) · [Đối chiếu](../../../tools/m5/audit_tower_circuit.py) · [Xuất sơ đồ](../../../tools/m5/circuit_guide.py)

Từ giữa Nexus, đi đến cổng Valthera. Từ điểm đáp Valthera đi tới cổng về. Dùng vị trí đáp Nexus làm đầu chặng tiếp theo, lần lượt tới sáu tầng khác và Eternal Nexus. Tổng cộng 16 chặng, 877 bước ngang tới mép nền kích hoạt. Các bước trong thành chỉ đo đường nối hai cổng, không tính thời gian làm nhiệm vụ hoặc săn quái.

Paper 1.21.4, townwalk33, log `.runtime_sandbox/m4_townwalk33/summit-walk01/fit.log`. Mỗi chiều đã kiểm trạng thái hoạt động, 9 ô vàng và đúng vùng kích hoạt, nạp chunk đích bất đồng bộ không sinh mới, gọi TrainingGate.safeLanding tại điểm đáp. Core từ chối khi sai world hoặc lệch tâm 0,25 khối. Không điểm đáp nào nằm trong vùng kích hoạt. Mỗi lần có 4 ô liền kề đi được. Đối chiếu 949 cột riêng biệt, mỗi cột gồm mặt nền và hai ô trên, khớp ZIP Summit V5 và bản lưu sau khi Paper dừng. Đã khôi phục JAR và DB sandbox.

Phép thử dùng tọa độ liên tiếp. Không đăng nhập, gọi teleport hoặc sử dụng quyền qua tầng. Chưa xác minh chuỗi sự kiện di chuyển thật, va chạm với người chơi hay quái, khóa giao tranh, quyền qua tầng hoặc hình ảnh client trong lượt này. Từng sơ đồ SVG đã được kiểm tọa độ so với log, chưa duyệt hình ảnh trình duyệt.

## Đổi hướng và quay về bãi

[Xem quỹ đạo theo tick](turns.html) · [42 UUID](turns.csv) · [SHA-256](turns.json) · [Đối chiếu](../../../tools/m5/audit_turns.py)

Paper 1.21.4 với cùng JAR townwalk25 bên dưới, lượt `turn02 turns` trên Summit V5. Lượt turn01 bị Windows chặn đổi tên thư mục trước khi chạy Paper. Cả hai lần đều xác minh lại DB sandbox gốc. Lượt turn02 kết thúc sạch.

Sáu quái ở bãi 3 mỗi tầng, tổng cộng 21 loài. Probe gọi ValtheraAgent.navigate ở pha quét của từng UUID, 16 lần cách nhau 5 tick. Mục tiêu giả lập ban đầu cách điểm sinh 10 khối, tiến dần đến 14 khối theo hướng tâm bãi trong 40 tick rồi rẽ ngang 8,8 khối trong 40 tick tiếp. Sau tick 80 chỉ đọc trạng thái, không cấp lệnh di chuyển và không dịch chuyển thực thể.

| Chỉ báo | Cận chiến | Đánh xa | Tổng |
|---|---:|---:|---:|
| Tiến trên 3 khối theo hướng tâm ở tick 40 | 24/24 | 0/18 | 24/42 |
| Dịch trên 1 khối cùng hướng rẽ từ tick 40 đến 80 | 24/24 | 8/18 | 32/42 |
| Ra ngoài 3 khối rồi trở lại trong 3 khối ở cả năm lần đo từ tick 220 đến 240 | 24/24 | 18/18 | 42/42 |

Khoảng cách xa nhất ở năm lần đo cuối là 2,461 khối. Ngưỡng 3 khối dựa trên nhánh không mục tiêu trong ValtheraAgent.tick. Phân nhóm theo valthera_behaviour.yml, Sylvaris, Khazrund và Frontier với frontier_moves.json (FAN và BOLT theo ValtheraBehaviour.Area.ranged). Nhóm đánh xa có thể lùi khi gần hơn 8 khối hoặc di chuyển ngang khi cách 8 đến dưới 13 khối. Không dùng tiêu chí áp sát của cận chiến để kết luận lỗi nhóm này.

Đây là kiểm tra điều hướng với tọa độ thử, không có Player. Core vẫn chạy nhánh không mục tiêu và có thể yêu cầu về bãi trước mỗi lệnh thử. Chưa kiểm trực tiếp nhận diện người chơi, tầm nhìn, truy đuổi tự nhiên, đòn đánh, thoát tầm hoặc mất mục tiêu trong giao tranh.

## Giới hạn tìm đường trên Paper

[252 phép đo ghép theo UUID](range-control.csv) · [SHA-256](range-control.json) · [Đối chiếu](../../../tools/m5/audit_range_control.py)

Mẫu mới độc lập với lượt townwalk23 bên dưới. Chạy `python -B tools/m5/summit_hunt.py 01 ranges` và `python -B tools/m5/audit_range_control.py 01` trên sandbox Summit với JAR townwalk25 `1c140f07e922200a8c13db711a5d1d12244a151d315b622613a296a9270ef039`. Mã 01 đã dùng, giữ nguyên hồ sơ. Đã xác nhận chín thế giới, 25 điểm chuyển vùng và khôi phục DB ban đầu với SHA-256 `b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee`.

Sáu quái mỗi bãi, 42 bãi. Với từng UUID, giữ nguyên vị trí và đích tại tâm, gọi tìm đường ba lần trong cùng tick. Chỉ probe thử nghiệm đổi FOLLOW_RANGE rồi trả giá trị gốc trong finally. Không thay đổi cấu hình hoặc AI của Core.

| FOLLOW_RANGE | Đường hoàn chỉnh | Đường một phần |
|---|---:|---:|
| 35 ban đầu | 131 | 121 |
| 56 tạm thời | 252 | 0 |
| 35 khôi phục | 131 | 121 |

Cả 252 kết quả sau khôi phục khớp lần đầu theo UUID. Trong 121 đường một phần, 18 đích nằm trong bán kính 35 khối. Kết quả hoàn chỉnh tại 35 trùng điều kiện chi phí lưới ngang dưới 35 ở cả 252 mẫu. Sau khôi phục, Paper nhận cả 121 yêu cầu đi theo đường một phần. Cả 252 quái tiến gần tâm hơn 0,1 khối sau đúng 5 tick.

Không có bằng chứng cần sửa địa hình ở các điểm trên. Giữ nguyên giới hạn hiện hành. ValtheraAgent chọn mục tiêu theo tầm phát hiện, tầm nhìn và giới hạn truy đuổi riêng. Chưa đo đến đích cuối, đuổi người thật, chi phí tăng tầm hoặc cập nhật đường khi mục tiêu đổi hướng. Mẫu này không kiểm nút chat Chợ và bang hội.

## Quái di chuyển trên thế giới V5

[252 UUID](hunt.csv) · [Từng tầng và SHA-256](hunt.json) · [Probe](../../../tools/m5/SummitHuntProbe.java) · [Paper](../../../tools/m5/summit_hunt.py) · [Đối chiếu](../../../tools/m5/audit_summit_hunt.py)

JAR townwalk23 FC33D71C5A5BBC4369DF71693B9D635D6051822C1A2500AC7933D6C5AD95CD05. Paper 1.21.4, chín world trên sandbox Summit, Normal, tắt sinh quái tự nhiên. Kiểm lại 25 điểm chuyển vùng, 55.698 khối và 8.544 vị trí đường. Dùng bản sao dữ liệu plugin. Sau khi dừng sạch đã trả lại thư mục plugin và JAR cũ. DB trước và sau có cùng SHA-256.

Mỗi bãi đặt một vị trí quan sát mô phỏng tại tâm, gọi spawnHunts tới khi đủ sáu thực thể, giữ nguyên RNG. Đối chiếu loài, cấp, tốc độ, sát thương và tracker BetterModel. 42 bãi có 91 loài khác nhau, gồm 10 cá thể tinh anh trên tổng 252. Không dùng tần suất mẫu để thay đổi tỉ lệ sinh.

Ngay khi sinh, chưa có thực thể chạm đất. Sau 5 tick có 40 nhóm sẵn sàng, hai nhóm còn lại cần 6 và 7 tick. Cả 252 tìm được đường về phía tâm với đích cách 12 khối, không có nút vi phạm khoảng trống. Sau 5 tick kể từ yêu cầu đi, mọi thực thể gần tâm hơn ít nhất 0,1 khối. Chưa đo đi hết 12 khối.

| Tầng | Đi xa hơn 3 khối và tự về trong 1,5 khối | Khoảng cách xa nhất tới điểm sinh cuối phép đo |
|---|---:|---:|
| Draconis | 36/36 | 0,377 khối trở xuống |
| Aetherion | 36/36 | 0,355 khối trở xuống |

Theo dõi thêm 160 tick riêng ở hai tầng cuối. Trong thời gian đó công cụ chỉ đọc tọa độ theo cùng UUID. Core tự điều khiển hồi sân khi không có mục tiêu. Các tầng 1–5 chỉ kiểm bước di chuyển ngắn.

**Đích xa.** Một lần gọi tìm đường tới tận tâm thành công ở 144/252 vị trí. Trong 108 vị trí còn lại, 86 ở ngoài bán kính 35 và 22 ở trong. [Đối chiếu tâm từ JAR](../../../tools/m5/summit_distances.py) cho thấy cả 108 đều cần tối thiểu 35 đơn vị đường trên lưới ngang khi tính bước chéo bằng √2 và bước thẳng bằng 1. Cả 144 mẫu thành công đều dưới 35 theo cách tính này. Kết quả phù hợp với giới hạn tìm đường, chưa chứng minh nguyên nhân nội bộ hoặc có địa hình chắn. Chưa đo khóa mục tiêu người thật, truy đuổi, giao tranh, client hoặc tải đồng thời.

## Đường săn

[Mở bản đồ tương tác](walk.html) · [Kết quả từng đường](routes.json) · [Đọc khối](../../../tools/m5/summit_routes.py) · [Kiểm giao diện](../../../tools/m5/check_summit_routes.py)

Mỗi tầng có 65 tuyến trên bản đồ từ thành hoặc tâm bãi đến cửa bãi, điểm chờ mini boss và điểm tập kết Guardian. Sáu đoạn từ cửa bãi vào tâm, ba đường NPC và lối về cổng được kiểm riêng. Tổng độ dài 75 đoạn có phần trùng nhau là 76.470 bước khối ở Draconis và 71.737 ở Aetherion.

Đọc region sau khi Paper lưu lần hai. Chỉ đi ngang từng khối, chênh cao tối đa một khối, kiểm khoảng trống cả khi đi ngược. Bộ kiểm cũ không nhận một số vật liệu lát đường V5. Chỉ bổ sung đúng vị trí đã có phép đo Paper về mặt sàn và khoảng trống ở cả hai lần chạy, sau đó đối chiếu lại loại khối và không khí khi đọc region. Các tuyến đi qua 304 vị trí như vậy ở tầng 6 và 34 ở tầng 7. Giữ nguyên địa hình.

Từ sáu bãi và bốn điểm chờ mỗi tầng có thêm lựa chọn về thành hoặc qua thành tới Guardian. Tổng cộng 170 tuyến. Đã đối chiếu SHA-256 dãy tọa độ từng đoạn, thử chọn tuyến và tua đến đích trong Chrome ngoại tuyến ở chiều rộng 390 và 1.280 px. Đây là đường có thể đi theo mô hình khối, chưa tính thực thể chắn lối, giao tranh, điều khiển hoặc thời gian chạy của người chơi.

## Chọn sao Guardian từ xa

Trong `/ashen hunt`, chọn sao một lần ở bãi săn hoặc điểm chờ mini boss. Từ ngoài tuyến Guardian, ánh sáng dẫn về thành rồi chuyển sang đường đăng ký. Nếu đã ở trên tuyến Guardian, chỉ dẫn đi thẳng. Chọn lại sao để dừng. Vị trí ngoài mạng đường vẫn có thể cần đi bộ về đường chính. Chỉ dẫn không tự đăng ký hay mở Vô Tận.

- [24/24 tập trung và 1.911/1.911 hồi quy](guardian-offline.json). JAR `1b3b476bc4e0f9538f859de570a4c6d72840cbfa6784c3526d5518a1b029b151`. [Kiểm thử](../../../src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryFieldGuardianTest.java) đi qua thành và tránh cổng Nexus ở cả bảy tầng.
- [40 đường qua mốc Core ở V5](guardian-paths.json). [Công cụ đối chiếu](../../../tools/m5/field_guardian_check.py) đọc mốc từ JAR rồi tìm đường giữa các mốc trên region đã lưu của Draconis và Aetherion. Đích thường là ô bên, Vô Tận là ô giữa. Chỉ dẫn trong game có thể chọn nhánh khác với sơ đồ.
- [140 kết quả trên Paper 1.21.4](guardian-paper.json) tại sandbox Arrival `m4_towncity01/walk12/fit.log`. [StarProbe](../../../tools/m5/StarProbe.java) đọc mô tả sao trong 70 menu thật, lấy mẫu X/Z mô phỏng với Y của điểm đích và hai chế độ chỉ đường. Cả 70 đích thường có nền bên hợp lệ, 70 đích Vô Tận là crying obsidian. Máy chủ dừng sạch, dữ liệu logic SQLite giữ nguyên và JAR thử đã được tháo. Chưa kiểm đăng ký thật, callback nhấp sao, hiển thị hạt sáng hoặc client.

## Tải riêng từng tầng

Mỗi ZIP giữ đúng 36 tệp region của tầng tương ứng trong gói chín thế giới. Giải nén vào sandbox mới, giữ đường dẫn `floor_…/region/`. Không chép đè map đang chơi. Tệp chỉ chứa địa hình. Muốn thử hành trình qua cổng, dùng bộ chín thế giới cùng cấu hình NPC.

| Tầng | SHA-256 ZIP |
|---|---|
| [06 · Draconis](floor_06_draconis-V5.zip) | `213c59d31b4fad3dc96af5ae812f02b881ab7d242701331898edee634d36d802` |
| [07 · Aetherion](floor_07_aetherion-V5.zip) | `f72771b1ea700731960a15c4ab644f0d78cf01586d17a57a4cf61371f20edc37` |

[Xem 40 ảnh trước và sau](index.html) · [Địa hình chín thế giới](Ashen-9-worlds-Summit.zip) · [Cấu hình bảy tầng](../arrival01/Town-V4-layouts.zip) · [Danh sách region](manifest.json) · [Bằng chứng Paper](paper.json)

V5 bổ sung năm cổng kiến trúc mỗi tầng. Ba cổng dẫn đến sân Guardian, hai cổng đánh dấu tuyến bãi sâu và đường mini boss. Đây là các mốc đi bộ. Cổng dịch chuyển giữa các thế giới vẫn do Core quản lý. Tầng 1–5 và hai Nexus giữ nguyên region từ bản Arrival.

| Tuyến | Draconis · Drakari (X, Y, Z) | Aetherion · Seraphim (X, Y, Z) |
|---|---|---|
| Điểm đầu | Lò rèn (167, 80, 327) | Tinh bàn (9, 108, 530) |
| Giữa đường | Mắt canh đèo (87, 80, 613) | Cửa sao (6, 108, 613) |
| Gần Guardian | Hàm rồng (19, 80, 752) | Cánh nhật quang (2, 108, 752) |
| Bãi sâu | Lò trong khe núi (152, 80, −558) | Tinh bàn phương bắc (−156, 108, −558) |
| Nhánh mini boss | Đèo băng (−463, 80, −493) | Cửa sao phía đông (323, 108, −408) |

## Thử nghiệm trên bản sao trống

Chỉ dùng ZIP region trong thư mục thử mới. Không giải nén đè thế giới đang chơi. Bản này giữ bố cục săn V4 và điểm huấn luyện Valthera (98.5, 66, 175.5). Đặt bảy tệp cấu hình V4 trực tiếp trong `plugins/AshenRPG/` trước khi bật Core. Xem [hướng dẫn Arrival](../arrival01/README.md) và [quy trình tạo UUID mới](../nexus04/COLD_START.md). Không chép UUID sandbox sang thế giới khác.

Quy trình đã chạy bằng `tools/m5/trail_paper.py --localhost` tại `.runtime_sandbox/m4_summit05`, Java 21, Paper 1.21.4 build 232, 127.0.0.1. Lượt đầu tạo metadata thế giới từ 260 region với ColdMapProbe. Lượt hai nạp lại bằng AshenRPG và kiểm đúng UUID, điểm tập kết, bố cục và đích huấn luyện. Cả hai lượt đều dừng sạch. Chế độ Normal và tắt sinh quái tự nhiên được kiểm lại ở cả hai tầng.

| Phạm vi | Chunk sửa | Khối đổi vật liệu | Vị trí kiểm mặt đường và khoảng trống |
|---|---:|---:|---:|
| Draconis | 58 | 37.529 | 4.727 |
| Aetherion | 57 | 18.169 | 3.817 |

Cả hai lượt Paper khớp toàn bộ bảng. Sau lần tắt cuối, đọc lại region cũng khớp vật liệu và khoảng trống. Dữ liệu 25 điểm chuyển vùng được kiểm ở mỗi lần lưu. Xem [trích log](observations.txt). Lỗi lấy khóa Yggdrasil xảy ra do sandbox giới hạn mạng. Chưa kiểm xác thực công khai, dịch chuyển bởi người chơi, chiến đấu, hiệu năng đông người hoặc hình ảnh Minecraft V5. Ảnh là bản dựng từ khối với ánh sáng mô phỏng.

**RELEASE HOLD.**
