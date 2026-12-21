# Kiểm tra sân boss trên bảy bản đồ

## Điểm đăng ký trong /ashen hunt

[Hướng dẫn rời sân để nhận ấn](../../m4/QUEST_ROUTE.md#nhận-ấn-sau-guardian--v4) · [Kiểm tra trên địa hình của bảy tầng](guardian-return.json) · [Paper bản sau khi sửa đường về, 70 trường hợp chọn nền và 7 NPC](return-paper.json)

Chọn ngôi sao Guardian để theo đường sáng. Khi sân trống, đi tới một trong bốn ô nền thường hai bên và gõ `/ashen hunt join`. Muốn khởi tạo nhóm Vô Tận khi chế độ đã mở, chủ động đứng trên ô tím giữa trước khi gõ lệnh. Nếu đã có nhóm Vô Tận đang chờ, đường sáng sẽ chỉ vào ô giữa. Kiểm tra lại thông báo của sân trước khi đăng ký vì nhóm có thể thay đổi sau khi kết thúc dẫn đường.

Đã kiểm 35 ô và khoảng trống hai khối phía trên trong ZIP Arrival. [Bản sửa dẫn đường](signup-offline.json) đạt 30/30 tập trung và 1.896/1.896 hồi quy ngoại tuyến, kể cả đổi chế độ khi đang đi. [Ca kiểm tra](../../../src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryPadTest.java) chạy trên bảy tuyến V4. Chưa xác minh hiệu ứng đường sáng bằng client. Kết quả Paper dưới đây thuộc bản trước khi sửa chỉ đường.

## Kiểm tra thực thể và nền trên Paper

Paper 1.21.4 · Normal · tắt sinh quái tự nhiên · không có người chơi. Core `ff02a0f8825516189f5c25db04117360c7d4034730439923cdde392d78f8c731`.

**28 sân mini boss.** Với mỗi sân, đầu vào quan sát tổng hợp bị từ chối khi chưa đủ điều kiện hoặc quá gần. Từ vị trí chờ, Core gọi đúng một thực thể. Lần quét tiếp theo giữ cùng UUID. Đã kiểm tra dọn thực thể trước khi chuyển sân.

**7 sân Guardian.** Tọa độ dưới đây là X/Y/Z tại chân. Năm vị trí đăng ký trải từ X−2 đến X+2. Ô giữa có hắc diện thạch khóc dành cho chế độ vô tận, bốn ô bên có nền thường. Dùng năm dân làng làm vật cản. Gọi trực tiếp các phương thức chọn vị trí, sinh Guardian, gọi viện binh và dọn sân. Cả hai viện binh cùng Y/Z với Guardian.

| Bản đồ | Tâm Guardian | Điểm đăng ký giữa | X của hai viện binh |
|---|---|---|---|
| Valthera | 480/74/480 | 480/74/472 | 475, 485 |
| Sylvaris | 0/72/850 | 0/72/842 | −6, 6 |
| Khazrund | 0/62/860 | 0/62/852 | −6, 6 |
| Drak’Gor | 0/66/860 | 0/66/842 | −14, 14 |
| Noctharis | 0/70/860 | 0/70/846 | −9, 9 |
| Draconis | 0/82/880 | 0/82/846 | −29, 29 |
| Aetherion | 0/110/900 | 0/110/865 | −30, 30 |

49 UUID riêng biệt, đúng vị trí, liên kết model và tracker BetterModel phía máy chủ. Sau đó kiểm lại 9 thế giới và 25 điểm đến. Chưa xác minh hiển thị, xuyên hình khi hoạt ảnh chạy, đăng ký đội thật, điều chỉnh theo quân số, giao chiến, phần thưởng hoặc mở tầng. RELEASE HOLD.

[UUID, cấp, tọa độ, SHA-256](arenas.json) · [Phép đo Paper](../../../tools/m5/ArenaMapProbe.java) · [Đối chiếu log ngoại tuyến](../../../tools/m5/arena_live_report.py). Log gốc tại `.runtime_sandbox/m4_towncity01/fit.log`.
