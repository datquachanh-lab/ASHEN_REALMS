# M4 · Khazrund · Ironhearth Hold

[Cổng tầng 4 và mốc xây Sunfang](DRAKGOR.md)

## Dành cho người xây map

Mở [bản đồ](MAP_BUILDER.html), chọn tầng 3 và phóng to thành phố. Xây trong world riêng `floor_03_khaz_drumm`. Chừa vùng an toàn bán kính 120 quanh (0, 62, 0). Mỏ nhiệt, hang pha lê và xưởng máy có đường dẫn riêng từ thành. Xem [sáu khu săn và bốn bãi mini boss](HUNTING_ATLAS.md).

| Điểm | XYZ chân | Nền vàng |
|---|---|---|
| Nexus đi Ironhearth | −12, 100, 50 | 3 × 3 tại Y 99 |
| Đáp ở Ironhearth | 0, 62, 0 | 1 khối tại Y 61 |
| Ironhearth về Nexus | 0, 62, 84 | 3 × 3 tại Y 61 |
| Đáp ở Nexus | 0, 100, 44 | 1 khối tại Y 99 |

Chừa hai ô không khí trên nền và lối đi vòng đến Torin tại Z 92. Người chơi cần hoàn tất tuyến hai tầng trước và gặp Faelar khi đủ cấp 16. Cấp khuyến nghị săn là 17–23. Bật `progression.nexus-ironhearth-gate` trong sandbox đã mở hai tuyến trước và sylvaris-hunts. Mặc định tắt.

## Bằng chứng cổng

[Paper 1.21.4](ironhearth-paper.json) · 238/238 tập trung, 1.666/1.666 hồi quy. [Nhân vật tổng hợp](probe/IronhearthFixture.java) đời 1, cấp 16 có hai ấn. [Probe](probe/IronhearthProbe.java) kiểm hai điểm đáp, hai lượt đọc quyền, chặn sai phiên và sai đời tại bước xét quyền gốc. Hồ sơ hiển thị tầng 3, trường tầng lưu giữ nguyên 1. SQLite V4 chỉ đổi thời điểm cập nhật hồ sơ. Paper dừng sạch.

Chưa có client di chuyển giữa các cổng, chưa nghiệm thu địa hình thật. Phép thử cổng không chứng nhận chiến đấu, nhiệm vụ hoặc trả thưởng tầng 3. RELEASE HOLD.

## Sáu khu săn

Trong sandbox, bật thêm `progression.khazrund-hunts`. Mỗi lượt xét nhóm người đã đủ quyền trong cùng khu. Chừa ít nhất một vành đai có sàn đặc, không dùng magma, cách người chơi 18–44 khối. Không sinh quái thường trong thành, bãi trùm hoặc đấu trường.

| Khu | Cấp | Tỷ lệ tinh anh đã đặt | Thường quan sát | Tinh anh quan sát |
|---|---|---:|---:|---:|
| Mỏ nhiệt | 17–19 | 2% | 236 | 4 |
| Hang pha lê | 17–19 | 3% | 231 | 9 |
| Xưởng bánh răng | 19–21 | 4% | 229 | 11 |
| Kênh xỉ | 19–21 | 4% | 232 | 8 |
| Hầm cổ ngữ | 21–23 | 5% | 234 | 6 |
| Thành máy | 21–23 | 6% | 223 | 17 |

[Lượt thử trên mặt phẳng](msample-paper.json) · 241/241 tập trung và 1.669/1.669 hồi quy. 240 nhóm, 1.440 UUID khác nhau, đủ 18 loài. Mỗi tracker khớp loài được phép tại tọa độ đó. Vị trí người chơi tổng hợp. Các con số là quan sát ngẫu nhiên, chưa chứng nhận cân bằng.

| Loại | Hợp Kim Hắc Luyện | Lõi Cổ Ngữ | Đá T3 |
|---|---|---|---|
| Thường | 40% × 1–2 | 15% × 1 | 5% × 1 |
| Tinh anh | 80% × 3–5 | 50% × 1–3 | 25% × 1–2 |
| Mini boss | 100% × 10–15 | 100% × 5–8 | 100% × 3–5 |

Ba lần quay độc lập trước hệ số chênh cấp. Giữ mã mat_floor_05, mat_floor_06 và stone_t3. Lần quyết toán Clockwork Valkyrie cấp 19 với mã hạ quái tổng hợp ghi 170 XP, 83 vàng, 3 hợp kim và 2 lõi. Gửi lại cùng mã không cấp thêm. Chưa kiểm người chơi thực chiến.

## Bốn bãi mini boss

| Mini boss cấp 23 | XYZ chân | Bán kính | Chừa khoảng trống |
|---|---|---:|---|
| Clockwork Sovereign | −420, 62, −620 | 48 | Đường kéo móc 15 khối và vòng né cánh quạt |
| Crystal Wyrm | 380, 62, −650 | 52 | Trục gai pha lê 13 khối, vòng né địa chấn |
| Forge Scorpion | −640, 62, 120 | 52 | Trục đâm 9 khối, hai lối thoát khỏi cú quét đuôi |
| Furnace Behemoth | 640, 62, 140 | 60 | Hành lang lao dài 11 khối, lối thoát ngang cách tâm hơn 8 khối |

Cả bốn cùng có 4.014 HP, công 56, giáp 22, kháng 20 và Poise 322 theo dữ liệu tầng. Không dùng chung model. Mỗi bãi có thời gian hồi riêng. Thời gian chiêu ghép với chuyển động trong tệp gốc, hệ số sát thương và hiệu ứng mới là đề xuất cân bằng.

[Lượt kiểm bốn bãi](mine-minis-paper.json) · 243/243 tập trung, 1.671/1.671 hồi quy. Lần đầu 241/242 vì phép kiểm bộ hiệu ứng chỉ lấy mẫu Valthera. Đã kiểm riêng tập cũ và đòn móc của Khazrund, gồm trường hợp né. Trên Paper, bốn UUID riêng, 20/20 tín hiệu hoạt ảnh được nhận và khớp thời lượng. Loại vị trí không đủ quyền, sai độ cao hoặc sát điểm sinh. Không sinh trùng khi có boss hoặc ngay sau khi thu hồi. Chưa đo sau toàn bộ thời gian hồi hoặc hiệu ứng trên người chơi.

## Sàn dưới mái

[Lượt kiểm tra hang](cavern-paper.json) · 245/245 tập trung, 1.673/1.673 hồi quy. Mỗi điểm thử có trần đá Y 80, người quan sát mô phỏng ở Y 66. Cả 1.440 quái trong 240 nhóm xuất hiện ở Y 66, đủ 18 loài. Không con nào xuất hiện trên mái. Công cụ kiểm ban đầu gọi sai phương thức đọc Y và lần đầu chạy gặp trần có sẵn ở khu thứ hai, dừng sau 40 nhóm. Lượt đầy đủ dùng địa hình mới sinh từ level.dat của bản sao, giữ nguyên JAR.

Ở Sylvaris và Khazrund, cột đã nạp được xét từ Y người chơi trong phạm vi ±8. Chọn sàn đặc gần nhất có ô trống, sau đó kiểm tra đủ diện tích theo model. Nếu thiếu chỗ thì bỏ lượt. Bản đồ nhiều tầng hầm nên cách nhau hơn 8 khối theo chiều đứng. Chưa thử hai phòng chồng nhau trên map thật.

## Nhiệm vụ Ironhearth Hold

| Bước | NPC và tọa độ | Mục tiêu | Thưởng |
|---|---|---|---|
| 1 | Borin (−32, 62, −18) | Nhận nhiệm vụ sau khi đủ quyền tầng 3 | 450 vàng |
| 2 | Borin | Sau bước 1 hạ tổng 12 Basalt Crab, Clockwork Scarab, Crystal Bat hoặc Ember Salamander. Ví có 4 hợp kim và 2 lõi, không trừ khi trình | 900 vàng, 2 đá T3 |
| 3 | Dain (32, 62, −18) | Một vật phẩm cùng đời nhân vật, có chứng từ rèn T1 và nâng thành công theo thứ tự đến T4 | 900 vàng, 2 đá T3 |
| 4 | Torin (0, 62, 92) | Sau bước 3 hạ 3 Clockwork Valkyrie, Crystal Drake hoặc Magma Elemental và 1 trong 4 mini boss | 1.350 vàng, chìa khóa thử thách tầng 3 |
| 5 | Torin | Có biên nhận chiến thắng Iron Colossus | 2.250 vàng, Ấn Khazrund và Tidal Crown |

Khi đạt cấp 23 và đủ chứng từ, gặp Torin để ghi nhận quyền tầng 4. Quyền này không tự chuyển nhân vật sang world khác.

[Kiểm tra NPC và sổ nhiệm vụ](mine-quests-paper.json) · 246/246 tập trung, 1.674/1.674 hồi quy. Paper có ba NPC đúng tọa độ trên sàn thử. Dùng nhân vật tổng hợp và gọi dịch vụ, không giả lập click thành công. Bước đầu cộng 450 vàng, 12 lần hạ Basalt Crab tổng hợp thêm 287 vàng. Đối chiếu 25 chứng từ mới, hash payload, số dư và chống trả trùng. Các bước nâng cấp, nhận chìa khóa và kiểm sau restart ở lượt này chỉ có bằng chứng offline.

## Iron Colossus · khu Nam

Giữ tâm (0, 62, 860), bán kính 52. Chừa sàn phẳng đặc ở Y 61, tối thiểu cả vùng 25 × 25 quanh tâm để còn chỗ cho hai Clockwork Scarab. Chiều cao thông thủy theo model trong [bản đồ](MAP_BUILDER.html). Dành làn né tia thủy lực dài 16 khối, khoảng trống để thoát khỏi vùng nổ bán kính 12. Tránh dựng trụ trên đường từ cổng vào tâm.

Trong phạm vi 10 khối từ tâm, cúi và nhấp phải mặt trên của khối bằng tay trống ở ô 8 hoặc 9. Mỗi thành viên phải có chìa khóa đúng đời. HP theo quy mô 1–5 người lần lượt là 13.262, 21.882, 30.503, 39.123 và 47.743. Chuyển pha ở 65% và 30% HP. Dùng riêng tám chiêu của khazdrumm_iron_colossus. Tại hệ số 1, mỗi người đủ điều kiện nhận 2.915 XP, 864–1.350 vàng, 20–30 hợp kim, 10–15 lõi và 8–12 đá T3.

[Kiểm tra Iron Colossus](titan-paper.json) · 248/248 tập trung, 1.676/1.676 hồi quy. Lần đầu sai kỳ vọng XP vì nhân vật thử cấp 16 thấp hơn boss 7 cấp. Đã tách kiểm XP gốc và 3.207 XP sau hệ số 1,1. Offline kiểm đủ chuỗi từ hai tầng trước, T4, khóa, chiến thắng, không thưởng trùng, tách ấn và xét cấp 23 sau restart.

Paper 1.21.4 trên địa hình phẳng riêng, năm cấu hình quy mô nhóm. Mỗi cấu hình trừ 290 HP qua dịch vụ sát thương và đối chiếu thanh máu quy đổi. Hai quái hỗ trợ đúng model tầng 3. Tám tín hiệu được chấp nhận và thời lượng khớp BBMODEL. Chưa có người chơi vào trận, chịu đòn, kết thúc trận hoặc nhìn hoạt ảnh trên client. Chưa đo tải nhiều người.
