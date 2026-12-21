# Valthera · Lối vào cho người mới

[Kiểm tra 28 sân mini boss và 7 sân Guardian trên Paper](ARENAS.md)

## Bản thử mới nhất · Dẫn đường trong game

[Kiểm tra sinh quái, tìm đường và tự quay về](NAVIGATION.md) · Trên bản sao thử, đặt Normal và tắt sinh quái tự nhiên riêng cho từng world. Kiểm lại sau khi tải thế giới, kể cả khi server.properties đã đặt Normal.

[Chọn bố cục V4 cho bảy tầng](Town-V4-layouts.zip) · [Bằng chứng, 23 đích và mã băm](towns.json) · [Địa hình chín thế giới](Ashen-9-worlds-Arrival.zip)

Trong tầng đã mở, sau khi chọn lớp và ngoài giao tranh, dùng `/ashen hunt`. Hàng cuối có sổ nhiệm vụ, đe Lò Rèn, đèn về thành và khiên người giữ cổng. Valthera có thêm ngọc lục bảo và rương. Nhấp một đích để theo ánh sáng, nhấp lại để tắt. Từ bãi săn, theo tuyến về thành rồi rẽ vào phố. Nếu đứng ngoài tuyến, quay lại đường săn hoặc tâm thành và chọn lại. Đường chỉ tới tọa độ thiết kế, không kiểm tra NPC còn đứng đó hoặc địa hình vừa bị thay đổi.

**Cấu hình quan trọng.** ZIP địa hình không chọn bố cục săn cho Core. Trên sandbox sạch, đặt bảy tệp trong Town-V4-layouts.zip trực tiếp dưới `plugins/AshenRPG/` trước khi bật Core. Đừng ghi đè cấu hình tùy chỉnh. Đây là bộ chọn địa hình, vẫn cần các tùy chọn sandbox và UUID tạo tại chỗ như bên dưới. Lượt kiểm mốc và NPC trước đây ở m4_arrival01 chưa đặt bảy tệp, không dùng lượt đó để nghiệm thu bãi V4.

- Candidate `FF02A0F8825516189F5C25DB04117360C7D4034730439923CDDE392D78F8C731`. Ngoại tuyến 20/20 ca tập trung, 1.895/1.895 hồi quy gồm đủ 1.892 ca trước đó. [Kiểm thử](../../../src/test/java/com/ashenrealms/rpg/gui/TownWalkTest.java) mô phỏng 161 hành trình từ 7 tâm thành và 42 lối bãi tới các NPC, kiểm tránh cổng về Nexus. [Lưới đường](../../../tools/m5/town_grid.py) chỉ dùng khối đi được ở cao độ thành, chừa thêm một khối quanh cổng.
- [Hai lượt localhost](../../../tools/m5/town_accept.py) trong m4_towncity01 dùng Java 21 và Paper 1.21.4-232. Chín UUID khớp, 25 mốc hợp lệ, kiểm lại điểm đáp sân tập. Lượt hai nạp đủ bảy bố cục V4. [Probe](../../../tools/m5/ResidentProbe.java) kiểm trực tiếp 30 Villager, điểm đáp vàng, 23 nút trong Inventory, tên và tuyến khởi tạo từ tâm thành. Hiện diện mô phỏng. Lỗi lấy khóa Yggdrasil do môi trường offline. Hai lượt đã dừng sạch.
- Chưa đăng nhập client M4, chưa kiểm nhấp, hạt sáng, chuyển đích khi di chuyển hoặc giao dịch trong phiên. Không triển khai production. RELEASE HOLD.

## Hướng dẫn và bằng chứng bản trước

**[Chỉ đường tới 30 NPC và tính nguyên liệu rèn T1](index.html)** · [Vị trí thực trên Paper](residents.json)

Sau khi chọn lớp, gặp Commander Aldric tại (78, 66, 172) để nhận nhiệm vụ. Hỏi Merchant Elena tại (110, 66, 195) để kiểm ví vật liệu. Gặp Master Smith Gareth tại (115, 66, 172). Nhấp phải bình thường cho nhiệm vụ, Shift + nhấp phải để mở Lò Rèn. Không bật thưởng tập luyện trong bản này.

[Phép đo](../../../tools/m5/ResidentProbe.java) trên [sandbox](../../../tools/m5/residents.py) dùng điểm quan sát mô phỏng với Villager thật. Lượt đầu kỳ vọng sai 31 NPC trong fit.log. Valthera.java loại npc_world_01_waystone khi tạo danh sách cư dân vì đây là điểm đáp. Lượt tiếp theo trong residents.log kiểm riêng khối vàng và hai ô trống, xác minh 7 NPC Nexus, 5 NPC Valthera, 3 NPC ở mỗi tầng còn lại đúng tọa độ. Gọi lại refresh giữ nguyên UUID, sau khi rời xa không còn thực thể nào trong 30 NPC. Chưa thử thao tác nhấp trên client.

[Bản tra cứu](../../../tools/m5/resident_guide.py) dùng vị trí đã đo, địa hình lưu trên đĩa và bốn công thức khớp giữa JAR và mã nguồn. [Kiểm tra Chrome ngoại tuyến](../../../tools/m5/check_guide.py) ở chiều rộng 390 và 1280 px bao gồm cả 30 đích, đường đi ngang tránh ô cổng và trường hợp thiếu một vàng hoặc vừa đủ theo từng lớp.

[Địa hình 9 world](Ashen-9-worlds-Arrival.zip) · [Đối chiếu SHA-256](manifest.json) · [Bằng chứng Paper và đường đi](arrival.json) · [Bản gốc](../nexus04/COLD_START.md)

Tại Nexus, đi tới cổng Tầng 1 ở **−36, 100, 50**. Người đang học đáp tại **98, 66, 175** trên đá nam châm. Người đã hoàn thành hướng dẫn và chọn lớp đáp trên khối vàng ở **95, 66, 175**. Đi về phía bắc qua **37, 66, 21** tới Rừng thông **20, 66, −50**. Dùng kiếm tập đánh trúng quái thường và né bằng F trong cùng một mạng. Chờ lưu xong trước khi chọn lớp.

## Dành cho sandbox mới

Bản gốc có nền vàng tại cả hai vị trí. PracticePad gọi TrainingGate.safeLanding yêu cầu LODESTONE và hai ô AIR. Thiếu cấu hình riêng hoặc nền sai sẽ chặn người mới khi yêu cầu hoàn thành hướng dẫn trước khi chọn lớp. Chỉ một khối trong chunk (6,10) của Valthera thay đổi. 259/260 tệp region giữ nguyên SHA-256. ZIP không kèm dữ liệu người chơi, plugin, cấu hình hay UUID. Không giải nén đè lên save.

Dùng bộ cài thử [arrival.py](../../../tools/m5/arrival.py) trên bản sao mới, theo quy trình khởi tạo [cold_maps.py](../../../tools/m5/cold_maps.py). Tạo UUID tại chỗ rồi mới ghim và bật Core. Bản thử giữ cấu hình Dawnwatch, encounter và kỹ năng của M4. Trong plugins/AshenRPG/config.yml bật cả progression.valthera-training và progression.nexus-training-gate. Thêm dòng sau tại gốc plugins/AshenRPG/combat.yml của sandbox.

```yaml
valthera-training-spawn: {world: floor_01_valthera, x: 98.5, y: 66, z: 175.5}
```

## Phạm vi kiểm chứng

- SHA-256 ZIP `5f09660c3dd6791c0824991bd4426559058f88fb5b591cc52bf87fa0c4403542`. Core `cea2b0d9b3c05758cdc7ec1dd1d51a62a6dd644a8020acd119701fe93bd611a5`.
- Java 21, Paper 1.21.4-232 trên localhost. Hai lần khởi động và dừng sạch tại `.runtime_sandbox/m4_arrival01`. Chín UUID khớp, 25 mốc mỗi lượt. Có lỗi lấy khóa Yggdrasil do cô lập mạng.
- [Probe](../../../tools/m5/ColdMapProbe.java) sau restart xác nhận trainingGateEnabled, gọi trainingPad và PracticePad.landing thật với chunk đã nạp, nhận đúng tọa độ và từ chối chunk (5,10). [Đối chiếu region sau khi tắt](../../../tools/m5/arrival_report.py) có 78 tuyến Valthera cùng đường tập 303 bước, không cần lên bậc.
- Chưa kiểm bằng client việc đi qua cổng, tải chunk bất đồng bộ khi có người chơi, combat, né hay mở khóa lớp trên bản đồ này. Không dùng kết quả mô phỏng [First Lesson](../../m4/PORTAL_HANDOFF.md) để thay thế. RELEASE HOLD.
