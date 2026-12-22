# Townwalk61 · Hai Vanguard ở Rừng thông

## QA71 · Lượt kế tiếp khi có người trực cả hai client

**Chưa mở sandbox.** Chỉ kết nối khi đã có thông báo chạy, thời hạn, địa chỉ localhost và MOTD kết thúc bằng `Townwalk71 | QA71`. Chưa có kết quả chiến đấu. Công cụ [tiền kiểm](../../tools/m4/qa71_preflight.py) đã đọc [bản nguồn](qa71-source.json) từ QA61K đã tắt và xác minh JAR QA71. Hai nhân vật ở Valthera, Y=66, HP Core 345,95. STA ban đầu A 68 và B 120.

1. Chụp F3, ví và lịch sử theo kịch bản dưới. Lập đội, kiểm tra 2/5. Nếu vị trí hoặc hướng khác bảng, dừng và xác định lại. Khi không giữ được D, tạm gán **Strafe Right** sang một phím trống không xung đột trong Options → Controls → Key Binds. Ghi lại phím cũ. Nếu cần thì gán **Attack/Destroy** của người đánh sang J khi J trống. Không thay Raw Input.
2. Không xoay chuột khi đi. Đi từng nhịp ngắn, không chạy nước rút, kiểm F3 sau nhịp đầu. Nếu X hoặc Z đổi sai chiều hay có gián đoạn điều khiển, dừng. Bố trí người theo dõi B, không để ai AFK ở bãi.

| Người | X/Z ban đầu | Yaw | Cách đi |
|---|---|---:|---|
| A | 46,13 / 34,16 | 90° | W đến X 35,5 rồi đi ngang phải đến Z −25,5. X gần như cố định khi đi ngang. |
| B | 31,18 / −13,71 | 126,75° | Chỉ đi ngang phải. X tăng và Z giảm. Dừng tại X khoảng 39,98 và Z −25,5. |

3. Hai điểm cách nhau khoảng 4,48 khối. Kiểm tra `/ashen hunt party` hai phía. Chỉ thử một quái thường cấp 1–3 khi người thật có thể ngắm, quan sát và rút lui an toàn. Không có mục tiêu phù hợp thì ghi NOT_RUN. Không ép sinh quái, dịch chuyển hoặc bù thưởng.
4. Sau một lần hạ, thu bằng chứng theo bước 3 của kịch bản dưới. Mong đợi 13 XP cho người kết liễu, 12 XP cho đồng đội. Chỉ người kết liễu nhận 10–15 vàng và vật liệu theo lượt rơi, có thể không rơi. Khôi phục đúng các phím đã đổi kể cả khi dừng sớm. Ngắt kết nối cả hai.

Đã rà nền và khoảng trống ở 83 ô của tuyến A, 35 ô của tuyến B, có tính bề rộng người. Chưa đo va chạm động, hướng nhìn khi ngắm và khả năng gửi phím thực tế. Trước khi mở Paper trên bản sao dùng `python -B tools/m4/audit_qa61_hunt.py --session QA71 --preflight`. Sau khi lưu và dừng sạch dùng lại lệnh đó bỏ `--preflight`. Đây là ca chia XP quái thường. Kiểm Guardian tổ đội cần trận riêng.

## Townwalk63 · Kịch bản tham chiếu · Chưa chạy

Dùng JAR 63 và bản sao riêng từ QA61K đã tắt sạch. Không kết nối khi chưa xác nhận đúng MOTD và thời hạn. Giữ nguyên các bản cũ.

1. Ngoài giao tranh, mỗi người gõ `/ashen hunt wallet`, chụp F2 rồi chờ ít nhất hai giây trước khi tra `/ashen hunt history`. A dự kiến có 150 vàng và 8 stone_t3, B có 0 vàng và 2 stone_t3. Cả hai cấp 1, XP 0. Ví chỉ liệt kê mã nguyên liệu và đá có số dư dương.
2. Lập đội và dùng tuyến W của QA61K bên dưới. Kiểm tra `/ashen hunt party`. Dừng nếu không điều khiển được hoặc không có quái thường an toàn. Chưa giao chiến thì ghi NOT_RUN.
3. Sau một lần kết liễu, rời giao tranh an toàn. Chụp lại hai lệnh ở bước 1 với cùng khoảng chờ. So mức tăng của ví từng người với phần thưởng cá nhân cùng mã trận. Không coi toàn bộ số dư là phần thưởng mới.
4. Khi cả hai đã thoát và máy chủ đã lưu sạch, đối chiếu bằng `python -B tools/m4/audit_qa61_hunt.py --session QA63`. Công cụ khóa SHA-256 theo JAR 63 và DB nguồn QA61K. Kết quả đối soát không chứng minh người chơi đã nhìn thấy thông báo.

## QA61K · 22/12/2026 · Dừng trước giao chiến

Đã xác minh MOTD QA61K và 0/2 trước khi gửi stop. Paper ghi A/B đăng nhập lúc 21:35:58 và 21:36:07, thoát 21:37:25 và 21:37:28. Dừng 21:37:57, lưu đủ world và hoàn tất I/O 21:37:58, mã 0. Attack/Destroy trong options.txt trở về key.mouse.left. Skydive báo thao tác D bị gián đoạn. Không có bằng chứng kết luận lỗi địa hình hay lỗi gameplay.

| F2 và playerdata | X / Y / Z tại Valthera | Yaw | HP HUD / Core |
|---|---|---:|---|
| A 21:37:18 | 46,130 / 66 / 34,161 | 90° | 346 / 345,95 |
| B 21:37:27 | 31,183 / 66 / −13,715 | 126,75° | 346 / 345,95 |

Hai vị trí khớp ảnh. B còn ngoài bãi. SQLite SHA-256 `2284833e01409126fe8ced3341a7b89f7c283025589b45ed37fb6fa4b729825f`, kiểm toàn vẹn đạt. So 16 bảng với 57 chỉ đổi players.updated_at. Hai Vanguard đời 1, cấp 1, XP 0. A giữ 150 vàng, 8 stone_t3. B giữ 0 vàng, 2 stone_t3. Ba biên nhận cũ không đổi. Không có lệnh tổ đội, bản ghi Kill hay Reconcile kill. **NOT_RUN** cho lập đội, giao chiến, kết liễu, chia XP, vàng, nguyên liệu và xem lịch sử trong game. DB nguồn 57 và 61 giữ đúng hash đã ghi.

### Phương án không dùng D

Chỉ dùng trên bản sao mới từ K và khi người thật xoay được hướng nhìn. Hai người nên kiểm soát riêng hai nhân vật. Lập đội trước khi vào bãi. A đi W hướng Tây đến X≈35,5, xoay Bắc đi W đến Z≈−25,5 rồi dừng tại X≈35,5. B xoay Đông Bắc (yaw khoảng −142°) đi W ngắn đến X≈40,5 Z≈−25,5. Hai điểm cách nhau 5 khối ở Y=66. Kiểm lại /ashen hunt party trên cả hai trước khi đánh. Đã kiểm tra nền và khoảng trống trên bản lưu, chưa chạy tuyến trên client. Dừng nếu mất quyền điều khiển, không quan sát được cả hai hoặc không có mục tiêu an toàn. Không ép spawn. Chỉ tính chia thưởng sau khi đối chiếu giao dịch thực.

### Đối soát ngoại tuyến

**Phân biệt thưởng và nhiệm vụ.** Bản nguồn QA57 chỉ có ba biên nhận chợ. Chưa có bước 1 của nhiệm vụ Valthera. Trong lượt kiểm soát này, không nhận hoặc trả nhiệm vụ. Khi cả hai đủ điều kiện nhận XP và hạ đúng một mục tiêu, dự kiến thêm hai biên nhận gồm thưởng người kết liễu và phần XP đồng đội.

Nếu cả hai đã nhận nhiệm vụ và đang đếm sói, [kiểm thử SQLite](../../src/test/java/com/ashenrealms/rpg/database/ValtheraHuntShareTest.java) cho thấy có thêm một biên nhận tiến độ riêng của người kết liễu. Sau khi mở lại DB và xử lý lại cùng mã trận, hai bên vẫn chỉ có một dòng lịch sử săn mỗi người, tăng lần lượt 13 và 12 XP trong mẫu sói cấp 1. Khi chặn ghi trang nhiệm vụ trên DB tạm, cả hai phần XP, vàng, ví nguyên liệu và lịch sử đều giữ nguyên. Đây là kết quả ngoại tuyến. Nếu phiên client lệch kịch bản gốc, đối chiếu từng biên nhận trước khi kết luận.

Sau khi đã dừng sạch mới chạy `python -B tools/m4/audit_qa61_hunt.py --session QA61K` trên máy lưu sandbox. Chọn đúng QA61, QA61R hoặc QA61K. Cả ba phiên hiện trả NOT_RUN. Công cụ đối chiếu đúng phạm vi một lần hạ quái thường cấp 1–3 tại bãi 1, hai hồ sơ ban đầu cấp 1, không có giao dịch khác. Sai lệch cần kiểm thủ công. Bảy nhóm kiểm tra bằng dữ liệu trong bộ nhớ không thay thế kết quả client.

## QA61R · 22/12/2026 · PARTIAL

Bản sao mới từ 57, cùng JAR 61. Paper ghi A vào 21:29:57, B vào 21:30:00, A tạo đội và mời lúc 21:30:11/13, B gửi chấp nhận lúc 21:30:16. Hai HUD sau đó có tên đồng đội và 100%. B gọi hunt party lúc 21:30:04, :18 và :55. Thông báo ngoài bãi và một lần vung vào không khí theo Skydive. Log ghi lệnh, không ghi nguyên văn phản hồi. Chưa xác định nguyên nhân điều khiển chuột.

- F2 21:31:42 của B khớp playerdata (37,706 / 66 / 24,008), hướng 126,75° / −3,60°. F2 21:31:47 của A có dòng B đã rời. A lưu tại (46,130 / 66 / 54,232), hướng 90° / 0°. Góc đầu và cuối của từng nhân vật khớp nhau. Ảnh không chứng minh góc nhìn giữ nguyên ở mọi tick.
- B rời 21:31:44, A rời 21:31:48. Stop 21:32:24, lưu đủ world và hoàn tất I/O 21:32:25, mã 0. SQLite integrity_check đạt, không còn WAL/SHM. SHA-256 sau tắt `a0510362c4ce51858f8b7ef7e1c84796a8ab5b45eb21061ae8bdb98ecb26b1d3`. Đối chiếu 16 bảng với 57 chỉ khác hai thời điểm players.updated_at. Hash DB nguồn 57 và 61 vẫn khớp các mốc bên dưới.
- A/B còn sống, mỗi người có 345,95 HP Core, Health Vanilla 20, DeathTime 0. Cùng cấp 1, XP 0. A giữ 150 vàng và 8 stone_t3, B giữ 0 vàng và 2 stone_t3. Ba biên nhận cũ giữ nguyên, không có Kill hay Reconcile kill mới. **NOT_RUN** cho kết liễu, chia XP, vàng, vật liệu và lịch sử sau trận. Không cấp bù.

### Lượt đề xuất dùng hướng nhìn cố định

Dùng một bản sao đầy HP, ưu tiên hai người điều khiển. Kiểm tra F3 của A vẫn hướng Tây (yaw 90°, pitch 0°). Đường đi bộ từ hai vị trí lưu của 57 qua X/Z (46,36), (37,21) đến A (20,66,−26) và B (40,66,−26) có trên bản lưu 61R. Đoạn X=15–41 tại Z=−26 có nền và hai khối trống. Atlas V4 xác nhận hai vị trí và điểm mục tiêu ví dụ (18,5 / 66 / −25,5) cùng bãi. Các điểm chỉ dùng căn hướng, không đảm bảo quái sẽ xuất hiện.

Chỉ thử nếu có quái thường đứng riêng về phía X giảm, B an toàn và cả hai cùng bãi. A dùng A/D chỉnh Z, W/S chỉnh X. Ô 1 có tầm 3,2 khối, nửa góc 35° theo skills.yml và PaperSkillScene.contains. Dùng nút đánh sẵn có hoặc gán tạm Attack/Destroy vào một phím trống trong game rồi trả lại. Không cần xoay camera khi quái đã ở trước mặt. B giữ 20–24 khối tới mục tiêu và tự theo dõi nguy hiểm. Không quan sát được cả hai hoặc bị áp sát từ phía sau thì dừng. Nếu không thể bố trí, để người thật điều khiển A, Skydive phụ trách B. Không ép spawn hay đánh bù.

**Đã dừng sạch · PARTIAL · 22/12/2026, giờ Việt Nam.** JAR `6b52799186f000c3163d47707fd927d75a78b89d2c02f78338642140462598da`. Paper ghi A/B vào lúc 19:37:37/42, lập đội 19:37:57, nhận mời 19:38:03, xem danh sách 19:38:05. Skydive xác nhận 2/5. B thoát 19:46:01, A thoát 19:46:02. Đóng bằng stop, lưu đủ world, hoàn tất I/O 19:47:20, mã 0. Không còn WAL/SHM. Lỗi lấy khóa công khai Yggdrasil ở localhost ngoại tuyến, không kiểm xác thực online.

## Kết quả và phạm vi

- **PASS trong mẫu gần → xa → gần.** Giải mã 3.079 khung góc B, kiểm màu vùng quanh A và xem chuỗi khung có chuyển động. Đánh số từ 0. Dải vàng ở 180–181, 555–558, 1334–1336, 1789–1791, 3016–3018 và 3047–3049. Không thấy dải quanh ba lần tay vung ở 807–822, 2418–2433, 2453–2468. F3 ở khung 1030 và 2640 đặt B tại X=46,153, Z≈36,10 ngoài thành, cách mốc A khoảng 18,13 khối. Khác với lần xa của QA57. Phù hợp ngưỡng 16, chưa kiểm đúng điểm biên. Bốn F2 A lúc 19:40:55/57 và 19:41:19/20 không xác nhận được từng nhịp thi triển đồng bộ.
- **PASS thông báo /ashen hunt party.** F2 19:40:29/45 ngoài bãi. F2 19:43:49 và 19:44:09 tại Rừng thông hiển thị đồng đội cùng bãi, trong tầm, hợp cấp. Ảnh 19:44:23 là mốc B muộn hơn. Không suy cự ly cùng tick từ hai ảnh khác giờ. Đây là kiểm tra sơ bộ theo vị trí, chưa chứng minh đủ điều kiện tại thời điểm hạ quái.
- **Chưa xác minh kết liễu.** Skydive báo B bị Ash Boar cấp 2 tấn công và thấy 63 HP. Không có log xác định nguồn từng đòn hay lượng sát thương mỗi bên gây ra. Không có bản ghi Kill hoặc Reconcile kill trong phiên. **NOT_RUN** đối với đối soát phần thưởng sau một lần hạ quái thành công, tia trúng riêng, Guardian, class khác và giới hạn hai vệt đồng thời.

## Đối chiếu sau khi tắt

SQLite kiểm toàn vẹn đạt. So bản nguồn 57 (`137e74b8bfd54d7f380467a306377443c84cc9de50eb8d00eade87ab0331fefc`) với bản 61 (`30f07aa560ed1c3b39d2f9d69fe17b80e40f88973d0376da046d715d7b0ae712`). Trong 16 bảng, chỉ players thay updated_at và character_resources thay hàng của B. Ba biên nhận cũ giữ nguyên, không thêm giao dịch, không thay ví hay generation. Cả hai Vanguard đời 1, cấp 1. Không bù hoặc chỉnh dữ liệu.

| Hồ sơ | HP Core | Poise | XP / vàng / stone_t3 | Vị trí lưu Valthera |
|---|---:|---:|---|---|
| A | 345,95 | 108,996 | 0 / 150 / 8 | 36,014 / 66 / −34,872 |
| B | 345,95 → 32,441 | 108,996 → 31,231 | 0 / 0 / 2 | 31,409 / 67,836 / −47,315 |

Playerdata A/B có Health lần lượt 20 và 1,8755 trên thang Vanilla, DeathTime=0, không có LastDeathLocation. Thời gian từ lần chết gần nhất tăng ở cả hai, không có ghi nhận chết mới. Cả hai còn sống lúc lưu. Inventory lưu trống trước và sau ở cả hai phía, không dùng để suy ra trạng thái thanh kỹ năng tạm. Log, video và dữ liệu riêng chỉ đối chiếu tại máy.

## Đề xuất thử lại an toàn

Giữ nguyên bản 61. Dùng bản sao mới từ 57 với cùng JAR 61 và hồ sơ đầy HP. Ưu tiên hai người điều khiển độc lập. Không đưa B ít HP vào lại bãi. Nếu chỉ có một người điều khiển hai cửa sổ, dừng ở kiểm tra trạng thái và chờ người hỗ trợ. Khi có hai người, chọn một quái thường đứng riêng sát rìa, cả hai cùng bãi, chừa đường lui về phía Z tăng. B đứng sau A, cách mục tiêu 20–24 khối, giữ khoảng cách dưới 32 khối khi hạ. Chế độ theo vị trí không đòi B đánh trước. Rút nếu có quái thứ hai, mất kiểm soát hoặc HP dưới nửa. Không truy đuổi vào giữa bầy. Chỉ đối soát khi có kết liễu thực tế.

## Kịch bản ban đầu lưu để đối chiếu

## Mốc đầu

Bản sao sau QA57 có hai Vanguard cấp 1, XP 0, A 150 vàng, B 0 vàng. Chụp `/ashen profile` và `/ashen hunt history` mỗi bên để so sánh. Chờ ít nhất 2 giây giữa các lần tra lịch sử. A tạo đội, mời B, B nhận rồi kiểm `/ashen party list`. Nếu hồ sơ, world hoặc số dư khác dự kiến thì dừng và báo.

## Kiểm hai việc riêng

1. **Vệt chém.** A đứng ở X=46,13 Y=66 Z=54,23. B cùng X và Y, đi từ Z=48,23 đến 36,23 rồi về 48,23. B luôn nhìn được A. Xác nhận cả hai ngoài thành. A đánh vào không khí hai lần ở mỗi mốc, chờ hồi giữa các đòn. B dự kiến thấy, không thấy, rồi thấy lại. Lưu riêng khung game hai phía gồm cả tay vung và phần sau đòn. Không cần quay ứng dụng khác.
2. **Đi săn.** Ở đường cũ, `/ashen hunt party` phải báo ngoài bãi. Cùng đi theo mốc X/Z (46,36) → (37,21) → (35,−35) → (20,−50). [Kiểm hình học bản lưu](../../tools/m4/check_qa57_hunt_route.py) tìm được đường Y=66 từ vị trí đã lưu của A và B lần lượt 130 và 136 bước lưới. Các số này không phải thời gian hoặc quãng đường thực đo. Tại Rừng thông, dùng lại lệnh, kiểm tên bãi, chế độ và trạng thái đồng đội. Chỉ đánh khi cả hai cùng bãi, cách nhau 4–8 khối và đủ an toàn. Không ép spawn.

## Một lần hạ quái thường

Cùng đánh một quái thường cấp 1–3. Ưu tiên B gây sát thương trước, A kết liễu. Ghi đúng người thực tế kết liễu. Nếu gặp tinh anh hoặc không an toàn, rút về, ghi chưa chạy. Sau trận kiểm lịch sử, hồ sơ và ví vật liệu hai phía. Cùng mã trận rút gọn, XP cá nhân theo biên nhận, vàng và nguyên liệu nếu có chỉ ở người kết liễu. Không suy ra số XP cố định từ tên quái. Không yêu cầu cả hai cùng nhận vật liệu. Nếu có lệch, không đánh bù.

Ngắt kết nối cả hai. Gửi giờ, vị trí, tên quái, người kết liễu và ảnh game đã lọc. Đối chiếu máy chủ sau khi tắt sạch bằng mã trận đầy đủ, giao dịch gốc, phần XP đội, đời nhân vật và thay đổi số dư. Tách kết luận về hiển thị khỏi kết luận kinh tế.
