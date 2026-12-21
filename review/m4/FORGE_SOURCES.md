# Nguyên liệu Lò Rèn · Các bãi săn đầu tầng

Mẫu lấy từ tâm thành ở cấp khởi điểm từng tầng. Tỉ lệ theo mỗi lần hạ đúng loài trong điều kiện mẫu, chưa tính sự kiện. Khi đổi cấp hoặc vị trí, dùng `/ashen hunt mat_floor_01` với mã tương ứng để tính lại. Xem [hướng dẫn Lò Rèn](QUEST_ROUTE.md).

| Mã | Tên | Thế giới | Cấp mẫu | Quái và cấp ở bãi | Tỉ lệ | Lối vào từ thành |
|---|---|---|---:|---|---:|---|
| mat_floor_01 | Ashen Iron Shard | floor_01_valthera | 1 | Fallen Militia · Cấp 1–3 | 55% | Bãi 2 · Lối vào · Phế tích vịnh · X 235  Z 59 · Đông Bắc ~182 khối |
| mat_floor_02 | Mossy Stone Core | floor_01_valthera | 1 | Moss Crawler · Cấp 1–3 | 22% | Bãi 1 · Lối vào · Rừng thông · X 37  Z 21 · Bắc ~165 khối |
| mat_floor_03 | Gỗ Cổ Thụ | floor_02_sylvaris | 9 | Bloom Weaver · Cấp 9–11 | 40% | Bãi 2 · Lối vào · Tán hoa · X 160  Z -46 · Đông ~166 khối |
| mat_floor_04 | Tinh Thể Linh Hồn | floor_02_sylvaris | 9 | Bloom Weaver · Cấp 9–11 | 15% | Bãi 2 · Lối vào · Tán hoa · X 160  Z -46 · Đông ~166 khối |
| mat_floor_05 | Hợp Kim Hắc Luyện | floor_03_khaz_drumm | 17 | Basalt Crab · Cấp 17–19 | 40% | Bãi 1 · Lối vào · Mỏ nhiệt · X 146  Z -51 · Đông ~155 khối |
| mat_floor_06 | Lõi Cổ Ngữ | floor_03_khaz_drumm | 17 | Basalt Crab · Cấp 17–19 | 15% | Bãi 1 · Lối vào · Mỏ nhiệt · X 146  Z -51 · Đông ~155 khối |
| mat_floor_07 | Ancient Beastbone | floor_04_drakgor | 24 | Bone Vulture · Cấp 24–26 | 40% | Bãi 1 · Lối vào · Cồn bọ cạp · X -148  Z 78 · Tây Nam ~167 khối |
| mat_floor_08 | Primal Essence | floor_04_drakgor | 24 | Bone Vulture · Cấp 24–26 | 15% | Bãi 1 · Lối vào · Cồn bọ cạp · X -148  Z 78 · Tây Nam ~167 khối |
| mat_floor_09 | Grave Metal | floor_05_noctharis | 31 | Bell Acolyte · Cấp 31–33 | 40% | Bãi 1 · Lối vào · Nghĩa địa chuông · X 149  Z -39 · Đông ~154 khối |
| mat_floor_10 | Soul Fragment | floor_05_noctharis | 31 | Bell Acolyte · Cấp 31–33 | 15% | Bãi 1 · Lối vào · Nghĩa địa chuông · X 149  Z -39 · Đông ~154 khối |
| mat_floor_11 | Draconic Scale | floor_06_draconis | 38 | Ash Cobra · Cấp 38–40 | 40% | Bãi 1 · Lối vào · Sườn dung nham · X 100  Z 129 · Đông Nam ~163 khối |
| mat_floor_12 | Elemental Heart | floor_06_draconis | 38 | Ash Cobra · Cấp 38–40 | 15% | Bãi 1 · Lối vào · Sườn dung nham · X 100  Z 129 · Đông Nam ~163 khối |
| mat_floor_13 | Astral Alloy | floor_07_aetherion | 46 | Astral Stag · Cấp 46–48 | 40% | Bãi 1 · Lối vào · Đảo sao · X -162  Z -40 · Tây ~167 khối |
| mat_floor_14 | Divine Essence | floor_07_aetherion | 46 | Astral Stag · Cấp 46–48 | 15% | Bãi 1 · Lối vào · Đảo sao · X -162  Z -40 · Tây ~167 khối |

Đối chiếu offline 14 mã × cấp 1–50 tại tâm thành với dữ liệu FieldSources, kiểm tên quái, khoảng cấp, bãi và khả năng tạo tuyến. Các mức thấp hơn cấp mở tầng chỉ dùng để kiểm hàm chọn bãi. Chưa đo tần suất rơi thực hay thao tác trong client.

[Kịch bản](probe/ForgeSourceSurvey.java) · [Bộ kiểm](../../tools/m4/forge_sources.py)
