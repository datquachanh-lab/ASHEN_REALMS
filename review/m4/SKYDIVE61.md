# Townwalk61 · Hai Vanguard ở Rừng thông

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
