# M4 · Sylvaris · hướng dẫn xây map và kiểm chứng khu săn

> Khi xây dùng [cao độ và tọa độ V4](GRADE_BOOK.html) và [bản dựng Sylvaris](../m5/sylvaris/01-glade/README.md). Bảng tọa độ và dải cấp dưới đây ghi lại phép thử nền phẳng trước V4. Tâm Trảng đom đóm hiện tại là X 70, Z −228.

**Bản phát triển, RELEASE HOLD.** Xây trong world riêng `floor_02_sylvaris`. [Bản đồ bảy tầng](MAP_BUILDER.html) · [Loài từng khu](HUNTING_ATLAS.md) · [Cổng Nexus](VALTHERA.md). Các tọa độ dưới đây tính theo block. Giữ địa hình gốc của Đạt. Bản thử dùng mặt phẳng riêng.

## Địa hình

Aethelgard ở (0,70,0), cổng về ở (0,70,84). Để đường đi an toàn trong bán kính 125. Cầu treo nối thân cây lớn, đèn xanh ngọc và lá rêu trên nền gỗ sẫm. Chừa lối đi thoáng dưới rễ và bãi đất đặc quanh điểm săn. Máy chủ tìm mặt đứng cách người chơi 18–44 block, chênh cao tối đa 8. Tránh tán lá đặc phủ kín bãi. Tọa độ X,Z trong bảng là điểm mẫu để dựng tuyến đường, quái xuất hiện quanh người đủ điều kiện trong cùng khu.

| Khu | X,Z mẫu | Khoảng cấp đề xuất | Tinh anh cấu hình | Thường / tinh anh quan sát | Nhóm có cả hai / 40 |
|---|---|---|---:|---:|---:|
| Trảng đom đóm | 230,−220 | 9–11 | 2% | 236 / 4 | 3 |
| Tán hoa | 230,220 | 9–11 | 3% | 234 / 6 | 6 |
| Đầm bào tử | −230,−220 | 11–14 | 4% | 232 / 8 | 7 |
| Lạch rễ | −230,220 | 11–14 | 4% | 233 / 7 | 7 |
| Rừng thiêng | −230,−600 | 13–16 | 5% | 230 / 10 | 10 |
| Hốc cây mục | 220,−590 | 13–16 | 6% | 226 / 14 | 13 |

Phạm vi tính từ tâm thành phố. Đông X≥0 ở 140–500 block, tây X<0 ở 140–540. Mỗi bên tách đôi ở Z=0. Phía bắc Z<0 ở 520–860 được ưu tiên nếu chồng ranh, tách đôi ở X=0. Loại trừ thành, bốn lãnh địa và đấu trường.

| Khu dành riêng | Tâm X,Y,Z | Bán kính loại trừ | Gợi ý xây |
|---|---|---:|---|
| Ancient Shellback | −420,70,−620 | 60 | Đường húc dài, lối né hai bên |
| Archdruid Queen | 380,70,−650 | 62 | Khoảng trời trống giữa tán cây |
| Heartwood Hydra | −640,70,120 | 52 | Sàn tròn, vòng di chuyển quanh rễ |
| Verdant Stag Lord | 640,70,140 | 60 | Hành lang rộng xuyên rừng |
| Ancient Forest Warden | 0,72,850 | 48 | Đấu trường riêng ở phía nam |

## Nhiệm vụ Aethelgard

Tọa độ chân NPC theo bản thiết kế 8e9c072. Dựng nền đặc ở Y=69, để trống Y=70–71 và giữ lối đi riêng giữa cổng về ở Z=84 với Faelar ở Z=92. NPC chỉ xuất hiện khi có người ở gần trong world Sylvaris. Không cần đặt sẵn dân làng.

| NPC | X,Y,Z | Điều kiện | Thưởng |
|---|---|---|---|
| Elder Lyra | −32,70,−18 | Có quyền vào Sylvaris, hoàn thành hướng dẫn và đã chọn lớp | 300 vàng |
| Elder Lyra | −32,70,−18 | Hạ tổng cộng 10 Amber Beetle, Bloom Weaver, Blossom Mantis hoặc Canopy Owl sau khi nhận nhiệm vụ. Có 4 Gỗ Cổ Thụ và 2 Tinh Thể Linh Hồn trong ví | 600 vàng, 2 đá T2 |
| Sylvan Forger Theren | 32,70,−18 | Có vật phẩm cùng đời, chứng minh đã rèn T1 rồi nâng thành công T2 và T3 trên cùng instance | 600 vàng, 2 đá T2 |
| Grove Keeper Faelar | 0,70,92 | Sau mốc rèn, hạ 3 tinh anh thuộc Antler Alpha, Canopy Wyvern hoặc Elder Treant và 1 mini boss | 900 vàng và chìa khóa thử thách tầng 2 |

Ví chỉ được kiểm tra số dư ở bước 2. Không trừ nguyên liệu. Dùng chung ledger V4 với tiền tố riêng `sylvaris/` trong khóa yêu cầu theo UUID và generation. Không thay khóa cũ của Valthera. Không sử dụng chiến thắng Guardian tầng 1 để mở tầng 3.

[Bằng chứng nhiệm vụ](forest-quests-paper.json) · JAR c86575e3b77303f48b78aadb269e80bed46bf8782d2399d841008230d0876ced. 234/234 tập trung và 1.662/1.662 hồi quy. Offline đã nhận thưởng ba bước đầu, kiểm tra nhận lặp, sai đời, sai NPC, mốc T2 chưa đủ và khởi động lại khi đủ 10 lượt hạ. Trên Paper cô lập, ba NPC xuất hiện đúng vị trí trên nền thử, biến mất khi không còn người xem. Gọi dịch vụ với vị trí và lượt hạ giả lập, đối chiếu SQLite sau shutdown. 21 biên nhận mới gồm 1 mốc mở đầu, 10 phần thưởng quái và 10 lượt tiến độ. Vàng tăng từ 3.355 lên 3.828, trong đó 300 vàng nhiệm vụ. Không phát sinh thưởng trùng. Chưa thử nhấp NPC, hạ quái hoặc nhận thưởng mốc rèn bằng client.

## Bốn lãnh địa mini boss

Xây nền đặc ở Y=69. Chừa ít nhất 7 × 7 khối trống cao 6 tại tâm mỗi lãnh địa. Hydra cần tối thiểu 5 × 5 cao 5. Để lối đi từ ngoài vào đến cách tâm 24–30 khối. Điểm sinh kiểm tra từ tâm ra tối đa 6 khối. Cần người đủ điều kiện trong đúng lãnh địa, cách điểm sinh 18–44 khối, chênh cao không quá 12. Người đứng sát tâm có thể chặn sinh. Không đặt NPC hoặc cổng trên bãi sinh.

| Chủ lãnh địa | Bố trí chiến đấu |
|---|---|
| Ancient Shellback | Chừa trục lao 10 khối và lối thoát hai bên. Sóng chấn động, tiếng chuông làm yếu và đòn phá thế ở cự ly gần. |
| Archdruid Queen | Có khoảng bắn 18 khối, chừa khoảng né loạt đạn hình quạt và đòn quét. Có thể đặt vật cản ngoài bãi để cắt tầm nhìn. |
| Heartwood Hydra | Chừa vòng tròn bán kính 8, thêm hành lang tránh đòn thẳng 11 khối. Ba nhịp cắn, bào tử độc và trói rễ. |
| Verdant Stag Lord | Đường lao 10 khối với lối né ngang, đủ rộng để lùi khỏi đòn quét 170 độ. |

Cấp 16, 2.542 HP, 291 Poise, 41 sát thương gốc, 16 phòng thủ, 14 kháng. Hồi riêng từng lãnh địa sau 12.000 tick tính từ lúc sinh, không sinh thêm nếu boss còn tồn tại. Khi hệ số thưởng bằng 1, mỗi lượt hạ hợp lệ cho 504 XP, 163–255 vàng, 10–15 Gỗ Cổ Thụ, 5–8 Tinh Thể Linh Hồn và 3–5 đá T2.

[Bằng chứng mini boss](grove-minis-paper.json) · JAR bc52eb5a439cb1ff1a467e3a02f35933acf17d7c74e905163fe78996ba41eacb. 235/235 tập trung và 1.663/1.663 hồi quy. SQLite thử xác nhận điều kiện bước 4 và chống nhận lại. Paper dùng bốn bãi phẳng và vị trí người xem giả lập. Bốn boss cùng tồn tại, đúng model và cấp. Không sinh khi chưa đủ quyền, sai cao độ hoặc có người đứng ngay tâm. Không sinh lại ngay sau thu hồi. Không khóa cùng số khu ở Valthera. BetterModel nhận 16 yêu cầu kỹ năng và 4 đòn cơ bản qua dịch vụ hiển thị, thời lượng khớp tệp model sau làm tròn tick. Chưa quan sát client, va chạm thực với người chơi, thời gian chờ trọn 600 giây hoặc hạ boss trên Paper.

## Ancient Forest Warden · thử thách thứ năm

Dựng sàn ở Y=71, tâm (0,72,850), bán kính 48. Chừa vùng giữa 25 × 25 khối, cao ít nhất 9 khối. Đặt biển chỉ dẫn cách tâm 8 khối, tránh cản vị trí sinh. Để người chơi có đường lùi khỏi đòn quét 18 khối. Không đặt cổng liên tầng trong đấu trường.

Mỗi thành viên cần chìa khóa tầng 2 của đúng đời nhân vật. Đứng cách tâm tối đa 10 khối, giữ Shift và nhấp phải vào mặt trên của nền bằng ô trống 8 hoặc 9. Đợi 200 tick để chốt nhóm 1–5 người. Máy chủ kiểm tra biên nhận, đời nhân vật, phiên, world và tư cách tham gia. Khi Guardian chết, chỉ người còn khớp danh sách và đang hiện diện mới được xét thưởng. Từng người có giao dịch riêng.

| Số người theo cấu hình | HP | Hệ số sát thương |
|---:|---:|---:|
| 1 | 8.398 | 1,00 |
| 2 | 13.857 | 1,15 |
| 3 | 19.315 | 1,30 |
| 4 | 24.774 | 1,45 |
| 5 | 30.233 | 1,60 |

Ba pha dùng tám hoạt ảnh gốc. Mở đầu với chuỗi đánh, đập khiên và đâm gai. Từ 65% HP, đánh thức hạt giống, tạo lốc và dựng cột rễ. Nhóm 3–5 có thể gặp hai Amber Beetle và tối đa ba vùng cột rễ. Từ 30% HP có thêm quét hình quạt và chuỗi phá thế. Hình dạng, nhịp tác động và hệ số riêng của đòn là thông số thử, chưa đo cân bằng bằng người chơi.

Ở hệ số 1, phần thưởng cá nhân gồm 1.980 XP, 612–956 vàng, 20–30 Gỗ Cổ Thụ, 10–15 Tinh Thể Linh Hồn và 8–12 đá T2. Quay lại gặp Faelar để nhận 1.500 vàng, Ấn Sylvaris và Verdant Seed qua nhật ký. Nếu dưới cấp 16, giữ bằng chứng và gặp lại Faelar khi đủ cấp. Ghi quyền vào tầng 3 không tự dịch chuyển nhân vật.

[Bằng chứng Warden](warden-paper.json) · JAR 29dffa13bbcf4451a11456cebbb2c855198befd2ae9c84b0ba4529bb4d6a7085. 237/237 tập trung, 1.665/1.665 hồi quy. Offline kiểm tra chuyển pha, hủy đòn, chặn nhận thưởng Warden qua luồng quái thường, nhận lại cùng giao dịch, lưu bằng chứng trước cấp 16 và mở quyền sau restart. Paper kiểm tra 5 cấu hình HP bằng dữ liệu thử, giảm đúng 290 HP mỗi cấu hình, đồng bộ thanh máu thực thể, BetterModel nhận 8 lệnh hoạt ảnh, gọi đúng 2 quái Sylvaris và thu hồi. Chưa kiểm chứng trận đánh thật, việc nhận thưởng nhóm trên Paper hoặc chất lượng hiển thị trên client.

## Kiểm chứng

- [Mẫu Paper](fsample-paper.json) · 233 kiểm thử tập trung và 1.661 hồi quy đạt. 240 nhóm với vị trí người xem giả lập, 1.440 thực thể Paper thật. 1.391 thường và 49 tinh anh, 46 nhóm hỗn hợp. Đủ 18 loài đi săn. Kiểm model của từng tracker, UUID duy nhất, cấp và khu vực. Đối chiếu SHA-256 của 23 tệp Sylvaris. Không dùng kết quả này để dự đoán mật độ trên địa hình thật hoặc tải 100 người.
- [Lượt kiểm tra trước khi đổi tên nguyên liệu](forest-paper.json) · kiểm điều kiện xuất hiện, vùng cấm và quyết toán một ca Antler Alpha với người nhận thử. Cộng 115 XP, 42 vàng, 5 mat_floor_03, 1 stone_t2. Gọi lại cùng mã không thưởng thêm. Chưa đo hạ quái bằng client. Tên hiện tại của mat_floor_03 và mat_floor_04 là Gỗ Cổ Thụ và Tinh Thể Linh Hồn, giữ mã và chi phí rèn.
- [Kiểm tách model bảy world trước đó](tower-paper.json) · mỗi tầng 23 model. Từ chối gắn model sai tầng. Kiểm trên server, chưa nghiệm thu góc nhìn client.
- Bật thử bằng các cờ progression của Valthera, cổng Dawnwatch, cổng Sylvaris và sylvaris-hunts. Mặc định tắt. Chưa nghiệm thu toàn tuyến bằng người chơi. Đã kiểm tra quyền và điểm đáp [Ironhearth Hold](KHAZRUND.md) trên Paper cô lập.
