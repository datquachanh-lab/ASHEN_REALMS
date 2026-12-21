# M4 · Độ khó theo cấp quái trong V4

[Sổ tay theo cấp](FIELD_GUIDE.html) · [Tuyến săn](FARM_ROUTE_V4.html) · [Kết quả và SHA-256](strength-paper.json) · [Mã đối chiếu](../../tools/m4/audit_strength.py) · [Đo trên Paper](probe/StrengthProbe.java)

Trong bản thử V4, HP của quái thường và tinh anh đi từ 90% đến 110% giá trị gốc theo cấp quái từ đầu đến cuối mỗi tầng. Sát thương nền đi từ 92% đến 108%. Nội suy tuyến tính, làm tròn một lần khi tạo quái. Không đổi theo cấp người đến sau. Phòng thủ, kháng, Poise, tốc độ, XP, vàng và vật liệu giữ quy tắc cũ. Mini boss, Guardian, quân tiếp viện trong trận Guardian và bố cục cũ không dùng mức tăng này.

## HP và sát thương nền trung bình

Mỗi ô ghi HP / ATK. Hai bãi trong mỗi cặp có trọng số ngang nhau, trong bãi tính theo xác suất chọn loài và các cấp hợp lệ. Bảng dự báo một lần tạo quái thành công, chưa tính mật độ, địa hình, kỹ năng hoặc giảm trừ của người chơi.

| Tầng | Bãi 1–2 | Bãi 3–4 | Bãi 5–6 |
|---|---:|---:|---:|
| Valthera | 134,13 / 13,31 | 146,67 / 14,01 | 176,55 / 15,76 |
| Sylvaris | 215 / 17,90 | 240,16 / 19,69 | 263,76 / 21,02 |
| Khazrund | 341,12 / 24,98 | 380,54 / 26,98 | 415,43 / 28,21 |
| Drak’Gor | 539,80 / 33,42 | 601,44 / 36,14 | 657,24 / 38,44 |
| Noctharis | 852,67 / 45,90 | 950,34 / 49,40 | 1038,06 / 52,79 |
| Draconis | 1341,05 / 62,07 | 1499,36 / 66,84 | 1645,70 / 71,20 |
| Aetherion | 2169,72 / 86,42 | 2451,64 / 94,64 | 2633,16 / 98,36 |

## Phạm vi kiểm tra

JAR `FDC4A2797C63015F5CB8BA70A6C82ECEF86E22E2495395D98039D5350899F75C`. Đạt 476/476 tập trung, 1.803/1.803 hồi quy. Kiểm toàn bộ 210 cặp loài và bãi. Cả 21 cặp bãi tăng dần theo trung bình. Từng loài vẫn có thể yếu máu hoặc đánh mạnh hơn loài ở bãi kế tiếp.

Paper 1.21.4 build 232, hai lượt trước và sau restart. Mỗi lượt gọi trực tiếp PaperValthera.spawnHost cho một loài thường và một tinh anh ở mỗi mốc trên nền thử tạm, kiểm HP trong Core, HP vật lý giới hạn 1.024, sát thương của Husk và thông số AI. Gỡ từng thực thể sau khi đo. Khớp sổ tay 84/84 mỗi lượt. Đối chiếu đủ 16 bảng SQLite trước và sau. Có lỗi lấy khóa Yggdrasil trong môi trường offline.

Chưa đo nhịp xuất hiện tự nhiên, thời gian hạ quái, sát thương đến người chơi hoặc cân bằng đội hình trên bản đồ thật. Chưa mở client. RELEASE HOLD.
