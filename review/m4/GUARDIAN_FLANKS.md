# M4 · Khoảng trống cho viện binh Guardian

## Khi có thực thể đứng chắn tâm sân

[Bốn lượt Paper](clearance-paper.json) · [Kịch bản](probe/ObstructionProbe.java) · [Đối chiếu](../../tools/m4/audit_clearance.py) · [Kiểm thử biên](../../src/test/java/com/ashenrealms/rpg/listeners/GuardianOccupancyTest.java)

`GuardianArena.site` xét tối đa 17 × 17 vị trí ngang ở bảy cao độ. Trước đây Core kiểm từng khối nền và khoảng không trước khi xét sinh vật chắn chỗ. Riêng Aetherion có nền 57 × 57. Bản mới lấy các hộp va chạm của thực thể sống trong vùng tìm một lần cho mỗi lần gọi, bỏ qua vị trí đang bị chắn, rồi kiểm nền và kiểm lại thực thể ngay trước khi trả vị trí. Mỗi viện binh dùng lần tìm mới. Không di dời người hoặc sinh vật.

Thời gian một lần tìm khi có bò đứng giữa sân, đơn vị ms. Mỗi cột gồm lượt đầu và lượt sau khi mở lại Paper. Số liệu không đại diện cho thời gian toàn bộ tick hoặc tải đông người.

| Tầng | Trước | Sau | Tâm thay thế ΔX, ΔZ |
|---|---:|---:|---|
| Valthera | 6,157 / 5,774 | 1,078 / 1,038 | −4, −4 |
| Sylvaris | 26,829 / 14,938 | 1,078 / 0,849 | −6, −6 |
| Khazrund | 8,004 / 7,814 | 0,627 / 1,189 | −6, −6 |
| Drak’Gor | 96,684 / 147,282 | 1,125 / 1,006 | Không có |
| Noctharis | 57,039 / 23,789 | 1,883 / 0,890 | Không có |
| Draconis | 237,881 / 252,828 | 0,859 / 0,839 | Không có |
| Aetherion | 257,686 / 283,401 | 0,898 / 0,891 | Không có |

Cả 14 cặp kết quả giữ nguyên vị trí thay thế hoặc từ chối. Sau khi dọn thực thể thử, cả bảy sân đều chọn lại được tâm. Gọi trực tiếp boss và hai viện binh, kiểm đúng loài, không chung vùng nền, giữ nguyên khoảng cách dư đã đo. Sử dụng cùng bytecode phép đo và Paper 1.21.4 build 232. Cả bốn lượt thoát mã 0, SQLite V4 khớp đủ 16 bảng. Không lấy được khóa Yggdrasil trong sandbox ngoại tuyến.

**Giới hạn còn lại.** Tầng 4–7 vẫn có thể bị chặn nếu có thực thể chiếm tâm. Khi thiếu chỗ, đội được nhắc để trống tâm và đăng ký lại tại tọa độ tập trung. Chưa đo với người chơi thật, chưa xác minh phản hồi chat trong client. Phép thử dùng nền phẳng tạm và gọi hàm tìm chỗ trực tiếp.

JAR mới `518CC200A7E9238737F58E871D3E1D72C5950F420EC4E77B2CC4D6ED17356DD8` đạt 274/274 ca tập trung và 1.886/1.886 hồi quy. JAR đối chiếu là bản cách ly PvP Guardian. RELEASE HOLD.

## Chuyển pha theo quy mô đội

Trong [sổ tay săn quái](FIELD_GUIDE.html), chọn tầng rồi lọc Guardian và chọn số người vào sân. Bảng cập nhật HP và sát thương gốc cho trận thường. Phần thưởng vẫn là số tra cứu theo cấp, chưa tính sự kiện hay chia nhóm.

| Người trong đội | HP | Sát thương gốc | Viện binh khi thức tỉnh thành công |
|---:|---:|---:|---:|
| 1 | ×1 | ×1 | 0 |
| 2 | ×1,65 | ×1,15 | 0 |
| 3 | ×2,30 | ×1,30 | 2 |
| 4 | ×2,95 | ×1,45 | 2 |
| 5 | ×3,60 | ×1,60 | 2 |

[Phép đo](probe/AwakeningProbe.java) · [Hai lượt Paper](awakening-paper.json) · [Đối chiếu](../../tools/m4/audit_awakening.py)

Trên cùng JAR với phép đo vị trí bên dưới, 35 tổ hợp mỗi lượt, đứng giữa rồi lệch +4 theo X sau restart. Dùng danh sách hồ sơ tổng hợp, GuardianTrial.prepare kiểm chìa khóa bằng dịch vụ và SQLite. Tạo thực thể thật trên nền tạm. Gọi trực tiếp đồng hồ kỹ năng với tỷ lệ HP 65% rồi chuyển các lần chạm cho GuardianFight.release hoặc WardenFight.impact. Kiểm số thực thể theo từng bước đến hết chiêu. 14 trường hợp không gọi, 21 trường hợp gọi đúng hai viện binh, đúng loài và không chung vùng nền mỗi lượt. Số liệu trùng nhau sau restart, 16 bảng SQLite giữ nguyên. Không dùng người chơi thật, không qua thao tác đăng ký, không đánh để hạ HP, không đo sát thương sau phòng thủ. Không đảm bảo đủ hai viện binh nếu thiếu nền hoặc chiêu bị ngắt.

## Bố trí sân

Dành một dải nền ngang qua tâm sân theo trục X. Khi boss ở tâm, hai nhóm tọa độ dưới đây tính từ tâm Guardian, **khác mốc đăng ký**. Đây là vị trí ưu tiên trên nền phẳng trống. Chừa thêm đường di chuyển và khoảng đánh. Không dùng kích thước nền sinh để suy ra tầm gây sát thương.

| Tầng | Viện binh mỗi bên | Tâm hai bên theo X | Nền mỗi con | Cao trống | Bề ngang tối thiểu của dải qua tâm |
|---|---|---:|---:|---:|---:|
| Valthera | Fallen Militia | ±5 | 3×3 | 3 | 13 |
| Sylvaris | Amber Beetle | ±6 | 3×3 | 2 | 15 |
| Khazrund | Clockwork Scarab | ±6 | 3×3 | 2 | 15 |
| Drak’Gor | Bone Vulture | ±14 | 5×5 | 2 | 33 |
| Noctharis | Bell Acolyte | ±9 | 3×3 | 3 | 21 |
| Draconis | Ash Cobra | ±29 | 3×3 | 2 | 61 |
| Aetherion | Astral Stag | ±30 | 3×3 | 3 | 63 |

Trên bản sao đã tắt, chạy `python -B tools/m4/arena_check.py DUONG_DAN_SERVER --floors 7 --flanks`. Kiểm tra dự kiến ở lần đặt Guardian đầu tiên. Vẫn cần đo trên map thật khi boss di chuyển. Chỉ dùng chế độ này với bộ quái hiện hành. [Kiểm tra bản sao sau khi hoàn trả nền tạm](flanks-map-check.json) ghi FIX cả bảy sân. Valthera và Drak’Gor thiếu đúng khối đăng ký, các tầng còn lại thiếu nền hoặc vướng đất. Đây là sandbox phẳng, không phải bản đồ của Owner.

## So sánh Paper localhost

[Dữ liệu từng lượt](flanks-paper.json) · [Phép đo](probe/FlanksProbe.java) · [Kiểm chứng](../../tools/m4/audit_flanks.py)

GuardianArena.site trước đây thử lệch 5 khối rồi kiểm thực thể Bukkit gần đó. Bán kính mặc định của vật chủ chưa bao phủ vùng nền dành cho model. Khi Guardian đứng giữa, 6/7 sân có vùng sinh chung khối. Khi đặt Guardian lệch +4 theo X, 7/7 sân có vùng sinh chung khối. Bản mới kiểm vị trí thực tế từng thực thể của trận tại lúc gọi viện binh. Dời điểm bắt đầu tìm kiếm khi cần, loại vị trí chồng vùng hoặc tâm ngoài sân. Nếu không có nền hợp lệ vẫn bỏ qua lần sinh đó. Không sửa ngưỡng chuyển pha, chỉ số hay phần thưởng.

Sau sửa, 0/14 tình huống thử có vùng chung khối. Mỗi lượt có hai viện binh đúng loài. Khoảng cách dư 0 trong JSON nghĩa là hai vùng kề nhau. Không có khối trống xen giữa. Bản thử đặt nền tạm, gọi trực tiếp spawn và summon trên Paper, thu hồi thực thể trong cùng tick và trả lại nền. Không xác nhận chuyển pha trong trận thực, va chạm khi di chuyển hoặc hình ảnh trên client.

JAR mới `11E16D8FAD244CAD467780E868D5FA7F01E618DC4596B837E5B3DB2A9531F8A4`. 481/481 tập trung, 1.808/1.808 hồi quy, 233 XML. 7/7 kiểm thử công cụ đọc map. Hai JAR dùng bytecode phép đo giống nhau. 16 bảng SQLite khớp đầu vào sau bốn lượt Paper. Không lấy được khóa Yggdrasil ở môi trường offline. RELEASE HOLD.
