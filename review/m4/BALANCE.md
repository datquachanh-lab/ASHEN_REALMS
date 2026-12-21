# Valthera · Chỉ số và phần thưởng theo loài

Bản cân bằng thử M4. Bảng được tạo từ valthera.yml và valthera_balance.yml bằng tools/m4/balance.py. Chưa đo thời gian chiến đấu trên client.

## Mật độ quanh người chơi

Mỗi 100 tick, chọn ngẫu nhiên tối đa một người đủ điều kiện mỗi ô 96 × 96 của từng khu. Loại tâm cách tâm đã chọn dưới 36 khối. Thử tối đa tám tọa độ cùng khu ở vành 18–44 khối trước khi quay mật độ và loại quái đúng một lần. Dùng số quái M4 cao nhất trong bán kính 44 của người chơi bị ảnh hưởng.

| Bãi | Thường | Tinh anh |
|---|---:|---:|
|Rừng thông|98%|2%|
|Phế tích vịnh|97%|3%|
|Mộ cổ|96%|4%|
|Bến cảng|96%|4%|
|Rừng tuyết|95%|5%|
|Đèo cổ ngữ|94%|6%|

Tỷ lệ sau khi qua kiểm tra mật độ. Với 0–6 quái ở gần, cơ hội qua lần lượt là 100%, 90%, 80%, 60%, 40%, 20%, 0%. Bốn loài thường chia đều tỷ lệ thường mỗi bãi. Mini boss chỉ xuất hiện tại lãnh địa riêng. Xem [phân khu](HUNTING_ATLAS.md).

## Chỉ số cơ bản

Cột đòn VL / phép dùng 30 sát thương gốc, không chí mạng, xuyên giáp hoặc hiệu ứng. Theo DamageCalculator, số đòn bằng làm tròn lên HP × (150 + DEF hoặc RES) / 4500. ATK là sát thương nền trước giảm trừ. Tốc độ dùng đơn vị thuộc tính Paper. Cấp là khoảng trong khu vực ưu tiên. Chỉ số cơ bản cố định theo loài. Guardian tính cho một người.

| Loài | Vùng hoặc nhóm | Cấp | HP | ATK | DEF | RES | Poise | Tốc độ | Đòn VL / phép |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
|Ash Boar|Đông|1–3|160|14|9|5|72|0.27|6 / 6|
|Ash Cultist|Đông|1–3|115|17|5|12|43|0.26|4 / 5|
|Ashen Wolf|Đông|1–3|130|13|7|6|52|0.34|5 / 5|
|Fallen Militia|Đông|1–3|155|13|12|6|74|0.25|6 / 6|
|Hollow Archer|Đông|1–3|110|16|6|5|39|0.29|4 / 4|
|Moss Crawler|Đông|1–3|170|11|9|8|80|0.27|7 / 6|
|Pebble Golem|Tây|3–6|185|12|15|5|95|0.21|7 / 7|
|Rotting Hound|Tây|3–6|130|14|7|6|50|0.33|5 / 5|
|Rusted Rat|Tây|3–6|100|11|5|6|35|0.36|4 / 4|
|Scavenger Crow|Tây|3–6|105|15|4|10|36|0.32|4 / 4|
|Starving Brigand|Tây|3–6|145|17|8|7|59|0.24|6 / 6|
|Timber Bear|Tây|3–6|175|15|9|8|85|0.22|7 / 7|
|Briar Stalker|ELITE|3–8|330|21|8|9|100|0.36|12 / 12|
|Hollow Sharpshooter|ELITE|3–8|290|25|6|7|85|0.31|11 / 11|
|Mercenary Halberdier|ELITE|3–8|400|22|11|7|140|0.29|15 / 14|
|Moss Sentinel|ELITE|3–8|490|15|13|11|170|0.24|18 / 18|
|Oathbreaker Knight|ELITE|3–8|462|17|15|6|165|0.27|17 / 17|
|Runic Warden Corrupt|ELITE|3–8|380|20|7|14|120|0.33|14 / 14|
|Armored Warbear|MINI_BOSS|8|1750|27|15|9|290|0.27|65 / 62|
|Crimson Executioner|MINI_BOSS|8|1450|37|10|10|230|0.30|52 / 52|
|Gilded Warhound|MINI_BOSS|8|1300|31|8|12|205|0.37|46 / 47|
|Wardstone Colossus|MINI_BOSS|8|1940|25|15|13|315|0.22|72 / 71|
|Fallen Guardian|WORLD_GUARDIAN|8|5320|41|15|14|420|0.27|196 / 194|

Bảng ghi vùng gốc. Cấp sinh thực tế theo khu săn đang chọn trong [sổ tay](VALTHERA.html).

## Phần thưởng mỗi mạng hợp lệ, cùng cấp

Mỗi cột nguyên liệu quay độc lập. A là mảnh sắt, B là lõi đá. Ô ghi xác suất và số lượng khi trúng. Ví chỉ nhận A, B và đá T1. XP và vàng là ngân sách thiết kế, chưa ghi qua luồng hạ quái.

| Loài | A | B | Đá T1 | XP | Vàng |
|---|---|---|---|---:|---:|
|Ash Boar|40% × 1–2|15% × 1|5% × 1|25|10–15|
|Ash Cultist|35% × 1–2|17% × 1|7% × 1|25|10–15|
|Ashen Wolf|40% × 1–2|16% × 1|4% × 1|25|10–15|
|Fallen Militia|55% × 1–2|10% × 1|5% × 1|25|10–15|
|Hollow Archer|45% × 1–2|10% × 1|6% × 1|25|10–15|
|Moss Crawler|25% × 1–2|22% × 1|3% × 1|25|10–15|
|Pebble Golem|30% × 1–2|25% × 1|5% × 1|25|10–15|
|Rotting Hound|45% × 1–2|12% × 1|4% × 1|25|10–15|
|Rusted Rat|40% × 1–2|14% × 1|3% × 1|25|10–15|
|Scavenger Crow|35% × 1–2|15% × 1|7% × 1|25|10–15|
|Starving Brigand|55% × 1–2|8% × 1|6% × 1|25|10–15|
|Timber Bear|35% × 1–2|16% × 1|5% × 1|25|10–15|
|Briar Stalker|70% × 3–5|65% × 1–3|20% × 1–2|80|29–45|
|Hollow Sharpshooter|85% × 3–5|40% × 1–3|30% × 1–2|80|29–45|
|Mercenary Halberdier|95% × 3–5|35% × 1–3|25% × 1–2|80|29–45|
|Moss Sentinel|65% × 3–5|70% × 1–3|20% × 1–2|80|29–45|
|Oathbreaker Knight|90% × 3–5|40% × 1–3|25% × 1–2|80|29–45|
|Runic Warden Corrupt|75% × 3–5|50% × 1–3|30% × 1–2|80|29–45|
|Armored Warbear|100% × 10–15|100% × 5–8|100% × 3–5|350|115–180|
|Crimson Executioner|100% × 10–15|100% × 5–8|100% × 3–5|350|115–180|
|Gilded Warhound|100% × 10–15|100% × 5–8|100% × 3–5|350|115–180|
|Wardstone Colossus|100% × 10–15|100% × 5–8|100% × 3–5|350|115–180|
|Fallen Guardian|100% × 20–30|100% × 10–15|100% × 8–12|1375|432–675|

Người chơi vượt quái 1–5, 6–10, trên 10 cấp thì nhân xác suất lần lượt với 0,70 / 0,25 / 0,05. Quái cao hơn người chơi 5–10 cấp thì nhân 1,10, tối đa 100%.

## Nhịp chế tạo

Đối chứng lịch sử giả định sáu loài thường xuất hiện đều. Không áp dụng trực tiếp cho sáu khu săn mới. Nhiệm vụ 2 cần 8 mạng đúng mục tiêu, 4 A và 2 B. Tính phân phối chính xác theo số mạng, 50% đạt sau 14 mạng, 90% sau 25 mạng. Sau 20 mạng đạt 81.8%. Không tính tinh anh, thời gian tìm mục tiêu hay chênh cấp.

100 mạng thường chọn đều kỳ vọng 60 A, 15 B, 5 đá. 100 mạng tinh anh kỳ vọng 320 A, 100 B, 37,5 đá. Kiếm Vanguard T1 cần 4 A, 2 B và 150 vàng. Lượt T1 lên T2 cần 2 đá và 200 vàng. Nếu thiếu thưởng nhiệm vụ, riêng hai đá mất trung bình 40 mạng thường chọn đều. Nhiệm vụ 1–2 dự kiến cấp tổng 450 vàng và 2 đá, đủ cho một lượt rèn và một lần thử nâng. Hãy kiểm tiến độ nhận thưởng thật trước khi mở tầng.

## Nhiệm vụ 2 theo khu hiện hành

Giả định ví rỗng, cùng cấp, hạ mọi loài theo đúng tỷ lệ xuất hiện kể cả tinh anh. Chưa tính thời gian tìm quái, sai khác địa hình, cấp hoặc phần thưởng khác.

| Khu | Trung vị số mạng | Số mạng để 90% đạt | Đạt sau 20 mạng |
|---|---:|---:|---:|
|Rừng thông|17|25|73.7%|
|Phế tích vịnh|18|26|70.3%|
|Mộ cổ|Không đạt|Không đạt|0.0%|
|Bến cảng|Không đạt|Không đạt|0.0%|
|Rừng tuyết|17|25|73.3%|
|Đèo cổ ngữ|18|27|66.6%|

Mộ cổ và Bến cảng cho nguyên liệu nhưng không có loài thuộc mục tiêu bước 2. Ưu tiên hai bãi cấp 1–3.
