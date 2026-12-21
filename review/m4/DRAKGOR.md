# M4 · Drak'Gor · Sunfang

[Bản đồ tương tác](MAP_BUILDER.html) · [Khu săn, chỉ số và danh sách loài](HUNTING_ATLAS.md#4--drakgor--cấp-2430) · [Tầng trước](KHAZRUND.md)

[Tuyến tầng 5–7 và kết quả mới](SUMMIT.md) · Cổng 5 đã có trong bản thử tiếp theo. Chừa sân chờ 9 × 9 tại (0, 66, 842) cho nhóm đăng ký Primal Behemoth. Mặt sàn ở Y 65.

## Mốc xây dựng

Dùng world riêng `floor_04_drakgor`. Lấy Sunfang làm tâm sa mạc, bán kính an toàn 120 khối. Phía đông có cồn cát và hóa thạch, phía tây là khe xương và trại săn, phía bắc là đất tế và vách máu. Dành trục phía nam cho Primal Behemoth. Giữ đường đến cổng về thông thoáng.

| Mốc | XYZ chân | Yêu cầu |
|---|---|---|
| Cổng đi tại world_nexus | 0, 100, 50 | Nền vàng 3 × 3 |
| Đáp tại Sunfang | 0, 66, 0 | Một khối vàng |
| Cổng về | 0, 66, 84 | Nền vàng 3 × 3 |
| Đáp tại Nexus | 0, 100, 44 | Một khối vàng |
| Chieftain Krag | −32, 66, −18 | Chừa vị trí đối thoại |
| Bonecrafter Zul | 32, 66, −18 | Chừa vị trí rèn |
| Bloodhorn Sentinel | 0, 66, 92 | Chừa lối vào đấu trường |

Nền ở Y−1, chừa trống ít nhất hai khối từ Y chân ở các cổng và điểm đáp. Các vị trí NPC là mốc quy hoạch.

| Bãi riêng | XYZ | Bán kính và địa hình |
|---|---|---|
| Bone Leviathan | −420, 66, −620 | 52 · vòng né chấn động |
| Dread Scorpion | 380, 66, −650 | 60 · trục lao và lối thoát ngang |
| Sabretooth Alpha | −640, 66, 120 | 56 · khoảng bật nhảy và lối chéo |
| Warlord Chieftain | 640, 66, 140 | 48 · chừa khoảng lùi khi bị kéo |
| Primal Behemoth | 0, 66, 860 | 55 · đấu trường độc lập |

## Phạm vi đã kiểm

[Cổng Sunfang trên Paper](sunfang-paper.json) · 250/250 ca tập trung và 1.678/1.678 ca hồi quy. Nhân vật thử cấp 23 có đủ ba ấn. Kiểm tra quyền từ chối sai phiên hoặc sai đời. Hai world phẳng có UID riêng. Cờ `progression.nexus-sunfang-gate` mặc định tắt, cần các tuyến trước và khu săn Sylvaris, Khazrund. Chưa kiểm bằng client hoặc trên bản đồ Đạt xây.

Chỉ dùng 23 model gốc Drak'Gor. Khi thiếu hoặc sai model phải từ chối, không dùng tạm loài tầng khác. [Bằng chứng tách tầng](tower-paper.json). Kết quả cổng chưa xác nhận chiến đấu, nhiệm vụ hoặc Guardian tầng 4.

## Khu săn và nhiệm vụ sau khi mở cổng

Trong sandbox, bật thêm `progression.drakgor-hunts` sau khi đã bật chuỗi cổng và khu săn trước. Mặc định tắt. [Kết quả Paper](desert-paper.json) · 253/253 ca tập trung và 1.681/1.681 ca hồi quy. JAR `aaea9ee54f5ef253aaeabaaf1ef27655281293c948d9e51a67d42d3625ef9bd3`.

| Khu | Xác suất tinh anh theo cấu hình | Tinh anh quan sát trên 240 quái |
|---|---:|---:|
| Cồn bọ cạp | 2% | 6 |
| Đồi hóa thạch | 3% | 9 |
| Khe xương | 4% | 7 |
| Trại săn | 4% | 8 |
| Đất tế | 5% | 17 |
| Vách máu | 6% | 17 |

240 nhóm thử, mỗi nhóm sáu thực thể. Vị trí người quan sát do công cụ thử cung cấp. Đã kiểm UUID, khu, cấp và model gắn với từng thực thể. Không dùng mẫu này để chứng nhận tải hoặc khả năng hiển thị trên client.

| Loại | Ancient Beastbone | Primal Essence | Đá T4 |
|---|---|---|---|
| Thường | 40% × 1–2 | 15% × 1 | 5% × 1 |
| Tinh anh | 80% × 3–5 | 50% × 1–3 | 25% × 1–2 |
| Mini boss | 100% × 10–15 | 100% × 5–8 | 100% × 3–5 |

Tỷ lệ cơ sở trước điều chỉnh chênh cấp. Mỗi cột được xét riêng. Vật liệu vào ví bằng mã mat_floor_07, mat_floor_08 và stone_t4.

Ba NPC xuất hiện đúng XYZ trên nền phẳng và được thu hồi khi vắng người. Công cụ thử gọi dịch vụ nhiệm vụ với 14 lượt Bone Vulture và một lượt Bone Leviathan giả lập, gửi lại từng lượt. Hai bước đầu hoàn tất. Đối chiếu 15 biên nhận thưởng, 14 dấu tiến độ và hai phần thưởng nhiệm vụ với số dư cuối. Chưa có thao tác người chơi, hạ quái trực tiếp hay chiến thắng Primal Behemoth trong phép thử.

[Bốn bãi mini boss trên Paper](desert-minis-paper.json) · Có đúng một thực thể cấp 30 tại mỗi bãi. Khi thiếu điều kiện hoặc đang hồi, không sinh thêm. Bộ đếm của bãi tầng 4 không khóa bãi tầng 1. BetterModel nhận đủ 20 tín hiệu tấn công, thời lượng khớp BBMODEL trong sai số làm tròn nửa tick. Chưa kiểm va chạm bằng client.

## Chuỗi thử thách

1. Gặp Chieftain Krag để bắt đầu. Nhận 600 vàng.
2. Hạ tổng cộng 14 Bone Vulture, Desert Raptor, Dune Hyena hoặc Dune Mantis. Có ít nhất 4 Ancient Beastbone và 2 Primal Essence. Quay về gặp Krag để nhận 1.200 vàng và 2 đá T4.
3. Gặp Bonecrafter Zul sau khi nâng cùng một vũ khí tới T5. Cần biên nhận nâng bậc của chính vật phẩm thuộc đời hiện tại. Nhận 1.200 vàng và 2 đá T4.
4. Hạ tổng cộng 4 Mammoth Brute, Sand Basilisk hoặc Sand Golem và 1 mini boss sau bước 3. Gặp Bloodhorn Sentinel để nhận 1.800 vàng và chìa khóa.
5. Đến đấu trường, hạ Primal Behemoth rồi gặp lại Bloodhorn Sentinel để nhận 3.000 vàng, Ấn tầng 4 và Ember Core. Khi đủ cấp 30, gặp Sentinel để xác minh quyền tới tầng 5. Quyền đã ghi nhận không tự bật cổng.

## Primal Behemoth

[Bằng chứng Guardian](behemoth-paper.json) · JAR `33ad6cb60356179a15db1db9f84b6aacc87d84768e55bd9d126a868ac01bda19`. 255/255 ca tập trung, 1.683/1.683 hồi quy. Ca SQLite tổng hợp đi từ chuỗi ba ấn qua T5, kiểm từ chối vào thử thách trước khi có chìa khóa, chống nhận lại thưởng, xác minh cấp 30 và quyền tới tầng 5 sau restart. Cổng 5 chưa mở trong bản này.

Paper kiểm riêng 5 cấu hình nhóm từ 1 đến 5 người, HP từ 20.976 tới 75.514. Gây 290 sát thương trực tiếp qua Core cho từng cấu hình và đối chiếu tỷ lệ HP hiển thị. BetterModel nhận đủ 8 tín hiệu của boss. Hai quái viện trợ đều là Bone Vulture bản địa. Chưa có người chơi thật đánh boss, chưa xác minh mức khó, chuyển giai đoạn hoặc hiển thị từ client trên Paper.

Khi xây, chừa khoảng trống cao ít nhất 11 khối ở tâm và hai bên vị trí gọi viện trợ. Đặt vật trang trí lớn ngoài đường lao và vùng né quét đuôi.

[Bảng hoạt ảnh tầng 4–7](frontier-offline.json) · 71 clip chiến đấu mỗi tầng. Bảng rơi đồ gốc tầng 7 ghi đá T7, nhiệm vụ và Lò Rèn yêu cầu đá T6 để lên T7. Bản cấu hình thử tầng 7 dùng đá T6, chưa mở khu săn này.
