# M4 · Chuyển bãi và nhịp săn V4

[Xem tiếp mô phỏng xuyên bảy tầng có tích lũy, ghép đá và 35 bước nhiệm vụ](TOWER_JOURNEY.md)

[Quy hoạch](FARM_ROUTE_V4.html) · [Dữ liệu 28 trường hợp](farm-journey.tsv) · [Phép tính](../../tools/m4/FarmJourney.java) · [Chạy lại ngoại tuyến](../../tools/m4/farm_journey.py)

## Hướng dẫn trong game

Ở preset V4, bảng `/ashen hunt` hiển thị hệ số thưởng theo cấp và số lượt hạ ước tính để lên cấp tiếp theo khi săn solo. Từng loài được làm tròn XP trước khi tính trung bình theo xác suất xuất hiện. Ước tính dùng XP còn thiếu, ẩn ở cấp 50. Chia nhóm, thời gian di chuyển và tranh bãi có thể làm nhịp thực tế khác đi.

[Kết quả Paper](forecast-paper.json) · [Probe](probe/ForecastProbe.java) · [Đối chiếu](../../tools/m4/audit_forecast.py). JAR SHA-256 `242CE9E17096B6381F6CC92EBCE8A7657CE5F7E1C5F9F33702AEA1586BB7E238`. Đạt 475/475 ca tập trung và 1.802/1.802 ca hồi quy toàn dự án. Hai lượt Paper trước và sau restart đều khớp 100/100 cặp bãi và cấp đề xuất trong ItemMeta. SHA-256 của DB giữ nguyên. Chưa kiểm lệnh từ client, giao diện thực tế hay tốc độ lên cấp khi chơi. Paper offline báo lỗi lấy khóa Yggdrasil. RELEASE HOLD.

Sáu ngưỡng mở tầng lần lượt là 8, 16, 23, 30, 37 và 45 sau khi đủ điều kiện nhiệm vụ. Bãi đầu của tầng kế tiếp bắt đầu cao hơn một cấp. Khi người chơi vừa tới, la bàn ở ô trung tâm của `/ashen hunt` gợi ý lối vào bãi 1 hoặc 2 gần hơn theo X/Z và cảnh báo tinh anh. Khi tới cách lối vào tối đa 8 khối hoặc đã nằm trong bãi được chọn, la bàn chỉ vào tâm. Ưu tiên bãi người chơi đang đứng nếu nó thuộc cặp được đề xuất. Không tìm đường qua vật cản. Người quá cấp nhận chỉ dẫn về cặp cuối và thông báo tra cổng từ Nexus.

Lượng XP còn thiếu lấy từ hồ sơ tại lúc mở bảng. Khi nhấp, Core kiểm lại điều kiện nhân vật, phiên, thế giới và cấp rồi tính hướng từ vị trí hiện tại. Không tự dịch chuyển, tự mở cổng hoặc ghi dữ liệu. Bản đồ mặc định chưa dùng preset V4 giữ cách hiển thị cũ.

## Kết quả mô phỏng

Số lượt hạ quái trung vị để vừa đạt cấp đích vừa đủ chi phí nâng một món tới mốc nhiệm vụ. Cột hiện tại dùng XP gốc. Ba cột còn lại chỉ thay XP trong bộ mô phỏng, lấy giá trị lớn hơn giữa XP gốc và XP cần lên cấp chia cho số lượt mục tiêu, làm tròn lên. Dừng hỗ trợ khi đạt cấp đích. XP gốc vẫn tích lũy trong lúc tìm vàng và đá sau đó.

| Tầng | Cấp đầu → đích | Hiện tại | 40 lượt/cấp | 80 lượt/cấp | 120 lượt/cấp |
|---|---:|---:|---:|---:|---:|
| Valthera | 1 → 8 | 315 | 198 | 286 | 315 |
| Sylvaris | 8 → 16 | 1.296 | 320 | 624 | 868 |
| Khazrund | 16 → 23 | 1.712 | 280 | 556 | 823 |
| Drak’Gor | 23 → 30 | 1.999 | 280 | 559 | 830 |
| Noctharis | 30 → 37 | 2.022 | 280 | 560 | 831 |
| Draconis | 37 → 45 | 2.275 | 760 | 788 | 952 |
| Aetherion | 45 → 50 | 1.246 | 200 | 400 | 591 |

**Draconis là điểm cần kiểm tra trước khi tăng XP.** Ở phương án 80 lượt, 280/500 hành trình thiếu đá T6 khi đạt cấp 45, trong đó 186 cũng thiếu vàng. Trung vị đạt cấp là 640 lượt, đủ cả hai mục tiêu là 788 và phân vị 90 là 1.678. Tăng tốc lên 40 lượt/cấp chỉ giảm trung vị kết hợp còn 760, trong khi phân vị 90 tăng lên 1.730. Ưu tiên đo thêm lộ trình có mini boss, đá ghép và tiền mang sang trước khi điều chỉnh phần thưởng. Không tăng tỷ lệ rơi từ kết quả này.

Mỗi tầng bắt đầu riêng ở cấp ghi trong bảng, 0 XP, 500 hạt giống ghép cặp giữa 4 phương án. Tổng 14.000 hành trình, chạy lại cùng hạt giống cho tệp trùng SHA-256. Mỗi lượt chọn đều một trong hai bãi đúng dải, sau đó dùng quy tắc chọn loài, cấp, hệ số chênh cấp, vàng và nguyên liệu của Core. Giả định người chơi hạ mọi loài đã chọn. Tính trợ cấp hai nhiệm vụ đầu và trừ giá Greatsword ở tầng 1, giả định đủ nguyên liệu chế tạo ban đầu. Chi phí nâng bao gồm xác suất thất bại và bảo hiểm. Tầng 7 giả định đã có T7, chỉ tính XP.

Kết quả là chi phí săn theo số lượt, chưa phải thời gian thực hoặc bằng chứng hoàn thành chuỗi nhiệm vụ. Chưa tính di chuyển, nhiệm vụ bắt buộc ngoài săn bãi, chết, tiêu hao khác, mini boss, Guardian, tổ đội, sự kiện, tiền mang sang, mua bán hay ghép đá. Chưa áp dụng bất kỳ hệ số XP thử nào vào Core.

## Kiểm chứng giới hạn

[JAR và log](compass-paper.json) · [Probe Paper](probe/CompassProbe.java) · [Đối chiếu](../../tools/m4/audit_compass.py)

JAR SHA-256 `2ddac7e1c617e94b1b9efa9675dabde8d55c07da95af8a6eb8ace731a55e78df`. 465/465 tập trung, 1.795/1.795 hồi quy, 228 XML. Paper 1.21.4 mở và dừng sạch hai lượt. Mỗi lượt kiểm 50 cấp và 6 điểm chuyển tầng bằng Inventory Bukkit với vị trí, cấp và XP tổng hợp, đối chiếu lối vào, chuyển hướng vào tâm, cảnh báo, XP còn thiếu và trần cấp. Lỗi khóa Yggdrasil trong môi trường offline. Chưa có thao tác nhấp thật, hiệu ứng chỉ hướng, nhân vật qua cổng hoặc đo tốc độ săn trên client. RELEASE HOLD.
