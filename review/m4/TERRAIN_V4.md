# Bảy địa hình · Tiến trình săn từ cấp 1 tới 50

[Mở bản thiết kế theo cấp](FARM_ROUTE_V4.html) · [So với cấu hình trước đây](V4_SURVEY.md) · [Tra từng loài](FIELD_GUIDE.html)

Mỗi cặp là hai lựa chọn có cùng dải cấp. Người chơi chọn theo nhiệm vụ, vật liệu, độ đông và sở trường. Đến ngưỡng mới thì chuyển sang cặp tiếp theo. Bãi 5–6 dẫn tới giai đoạn làm nhiệm vụ, săn mini boss và chuẩn bị thách đấu Guardian. Lên cấp không tự cấp chìa khóa hoặc mở cổng. Hành trình giữa các thế giới vẫn qua cổng.

| Tầng | 1–2 gần thành | 3–4 trung cấp | 5–6 bãi sâu |
|---|---|---|---|
| Valthera | 1–3 | 4–6 | 7–8 |
| Sylvaris | 9–11 | 12–14 | 15–16 |
| Khazrund | 17–19 | 20–21 | 22–23 |
| Drak’Gor | 24–26 | 27–28 | 29–30 |
| Noctharis | 31–33 | 34–35 | 36–37 |
| Draconis | 38–40 | 41–43 | 44–45 |
| Aetherion | 46–48 | 49 | 50 |

Mỗi bãi giữ bốn loài thường và một tinh anh. Cấp sinh lấy giao của dải bãi và dải loài. Ví dụ hai bãi đầu Valthera có tinh anh cấp 3. Người mới cấp 1 có thể chọn quái thường. Boss có sân và cấp riêng. Giữ 161 model, tọa độ thành, NPC, cổng, 28 sân mini boss và 7 Guardian. Không cấp quyền đi xuyên tầng. Đá Aetherion vẫn T6.

## Nhịp farm cần đo tiếp

[La bàn theo cấp và mô phỏng chuyển bãi](FARM_JOURNEY.md) bổ sung phép đo cả chặng, gồm cả trường hợp nhập tầng sớm một cấp và chi phí nâng bậc. Các phương án XP chỉ được so sánh ngoại tuyến.

Lộ trình dùng XpProgression và áp dụng hệ số chênh cấp của ValtheraLoot trước khi lấy trung bình. Lấy XP cần từ 0 chia XP trung bình rồi làm tròn lên. Cấp 1 khoảng 4 lượt, cấp 4 khoảng 37, cấp 8 khoảng 128–130, cấp 30 khoảng 375–383, cấp 49 khoảng 244. Cấp 50 ngừng nhận XP nhưng vẫn xem được vật liệu. Ước tính cũ ở hệ số cố định 100% là 110–112 lượt tại cấp 8 và 319–325 tại cấp 30.

Với mỗi bãi, công cụ duyệt 10.000 giá trị quay tinh anh và 4 vị trí thường của Zone.roll. Mỗi loài được chia đều trên dải cấp Core cho phép tại tâm bãi V4. Lấy xác suất rơi nhân trung bình số lượng mỗi lần rơi rồi tính theo trọng số loài và cấp. Ở cấp 4, 100 lượt săn tại Mộ cổ cho trung bình 21,44 Mossy Stone Core và 5,76 đá T1. Bến cảng cho 15,92 lõi và 6,54 đá T1. Tỷ lệ chọn loài chưa tính địa hình, giới hạn mật độ hoặc hành vi chọn mục tiêu. Giữ cố định cấp để so sánh, chưa tính tổ đội, sự kiện, nhiệm vụ hay thời gian chạy.

Trong [sổ tay](FIELD_GUIDE.html), chọn bãi V4 để giới hạn cấp quái và tra hệ số từng cặp. 42 bãi, 210 tổ hợp bãi–loài, 100 liên kết bãi–cấp và 1.196 tổ hợp bãi–loài–cấp quái–cấp người chơi được kiểm bằng Chrome. Trong số đó 348 tổ hợp có hệ số 70%. Đây là số tổ hợp, không phải tỷ lệ gặp.

**Đề xuất thử kế tiếp.** Khi số lượt quá lớn, nên chia thành các mục tiêu ngắn theo nhiệm vụ và bãi, ưu tiên thưởng XP tiến độ có giới hạn theo đời nhân vật. Tránh tăng đồng thời vàng, đá và số lượng quái để bù XP. Đo thời gian di chuyển, tìm mục tiêu, hạ quái thường, số lần phải nghỉ, thời gian chờ tinh anh và XP nhiệm vụ trước khi chốt thưởng. Chưa thay công thức XP, bảng rơi hoặc tiền tệ.

## Bật riêng trên sandbox

[Bảy tệp chọn bố cục](terrain-v4) tương ứng từng world. Core chỉ đọc preset khi tệp đúng tên trong thư mục dữ liệu AshenRPG có đúng hai khóa world và terrain. Trên máy thử dùng bản sao mới và giữ cấu hình cũ riêng. Không trộn với tọa độ chữ nhật. Khi không có tệp, Core dùng bản đồ mặc định. Không chép đè bố cục người xây. Chưa tạo map, không đổi kích thước world border. Khung 2.500 × 2.500 là mặt bằng thiết kế.

Bản V4 dùng chính đa giác từ HTML. Mốc trung tâm dẫn tới bãi, tọa độ vào hiện trong lore. Hai lựa chọn phù hợp cấp nhân vật được đánh dấu trong /ashen hunt. Chấm chỉ hướng X/Z là phương thẳng, không tự tìm đường vượt vịnh, khe vực hay cầu. Mốc trong bản đồ không đảm bảo có nền an toàn. Khi xây, cần chừa chỗ trong vành 18–44 khối và độ cao gần người chơi. Chỉ xét cột trong chunk đã nạp, tìm mặt gần nhất trong ±8 khối rồi kiểm khoảng trống toàn model. Không tự chọn mái xa phía trên.

## Kiểm chứng

- [Giới hạn theo thế giới](probe/WorldcapProbe.java) trên bản 089f377b, 460/460 tập trung, 1.790/1.790 hồi quy. Tổng host trước đây tính gộp mọi thế giới. Nay xét số host trên đúng world cho bãi thường và sân mini boss. Thử 120 host Valthera được tạo trực tiếp, Sylvaris vẫn có 6 host riêng. Xác nhận lại sau dọn. Nền chân Y100, mái Y117, người ở Y80 không kích hoạt tầng xa. Không chứng nhận tải 100 người hay 840 quái.
- [Cấu hình V4](probe/TerrainProbe.java) trên JAR SHA-256 `30b94511e029a6f7bfa332f119d922f166e43515c5c7741373eb7187551488a6`, 462/462 tập trung, 1.792/1.792 hồi quy. Kiểm biên cấp offline trên 210 kết hợp bãi và loài. Probe ban đầu không biên dịch do biến vòng lặp trong lambda, đã sửa riêng probe trước khi khởi động. Hai phiên Paper 1.21.4 dừng sạch. Mỗi phiên 42 điểm với vị trí người chơi tổng hợp, gọi rollHunt tại điểm cách tâm 20 khối trên nền thử. Xác nhận thực thể, model gắn bằng BetterModel, cấp, Y, mốc và lore từ inventory Bukkit. Không mô phỏng đủ mọi loài bằng 84 mẫu. Chưa đo đường chạy, thao tác GUI thật, tải hoặc chuyển động trên client. Lỗi Yggdrasil do mạng cô lập.
- [Nhật ký và mã băm](terrain-paper.json) · [Đối chiếu](../../tools/m4/audit_terrain.py) · [Kiểm giao diện theo 50 cấp](../../tools/m4/check_farm_route.cjs). Không dùng map thật, client hoặc production. RELEASE HOLD.
