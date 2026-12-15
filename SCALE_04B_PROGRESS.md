# ASHEN REALMS · Báo cáo tiến độ SCALE-04B

**16/12/2026 · RELEASE HOLD · Nhánh `codex/scale-04b-review` · Mốc gốc `532814d`**

Bản DX đã qua hồi quy ngoại tuyến. Trên Paper, tám tình huống với phiên mô phỏng cho kết quả nhất quán giữa dấu khống chế, thời hạn và quyền né. Còn thiếu xác nhận với người chơi Minecraft thật. [Ma trận 38 ca Vanguard](review/scale-04b/MATRIX.md) giữ **31 PASS và 7 PARTIAL** trên nhiều phiên bản. Con số này không đo phần trăm hoàn thành toàn dự án.

## Kết quả mới

| Phép kiểm | Kết quả | Phạm vi |
|---|---:|---|
| DX tập trung | 38/38 | Khóa di chuyển, thanh tẩy, Poise, giảm dần thời lượng và ranh giới phiên |
| DX hồi quy | 1.177/1.177 | Đủ 1.162 ca DG và 15 ca mới, 0 lỗi, 0 bỏ qua |
| DY kiểm bổ sung | 194/194 | 190 ca trùng hồi quy, 4 ca Hunter Trap mới. Tệp kiểm bổ sung nằm ngoài cây Maven |
| Đóng gói DX | 446/446 lớp khớp | Maven offline, bỏ qua test khi đóng gói. Tám lớp khác DG trước và sau khi Paper remap |
| DZ trên Paper 1.21.4 build 232 | 8/8 mẫu, 20 mốc | Java 21, SQLite V4 mới, localhost, không client. Dừng mã 0, kiểm tra SQLite toàn vẹn, không phát sinh hồ sơ hoặc item |

### Lỗi và cách xử lý

Trên DG, Frost Nova và Counter Stance mất dấu khi nguồn rời phiên hoặc mục tiêu dùng Purifying Wave. Sau 100 ms, né vẫn bị khóa tương ứng 1,15 và 0,9 giây. Trong phép đo riêng với Player proxy, listener không hủy bước đi khi thiếu dấu. Chưa có một phiên client nối trọn cả hai quan sát.

DX giữ dấu theo phiên mục tiêu sau khi đòn đã trúng. Thanh tẩy chỉ gỡ các dấu được chọn theo thứ tự, giữ khóa trực tiếp và hiệu ứng còn lại. Thời hạn lấy từ lúc Core chấp nhận khống chế. STAGGER của Counter Stance tiếp tục dùng HARD_CC. Vỡ Poise là khóa độc lập. Không đổi công thức hoặc cấu hình kỹ năng.

Lượt DW đạt 36/37 do ca mới kỳ vọng né được khi Bash hết choáng nhưng bỏ sót 400 ms vỡ Poise. DX giữ nguyên logic DW, sửa kỳ vọng ca mới và thêm đối chứng. Khi còn 15 Poise, né được ngay. Khi về 0, phải chờ đúng phần vỡ Poise còn lại.

### Paper đã và chưa chứng minh điều gì

[SpellQA](review/scale-04b/dx/SpellQA.java) dùng catalog được plugin nạp, đồng hồ thật và tick Paper. Công cụ tạo CombatSkillBridge riêng, phiên, mục tiêu và va chạm mô phỏng. Với Shield Bash, Frost Nova, Counter Stance và Hunter Trap, mỗi kỹ năng có hai mẫu.

- Hai tick sau khi trúng, kết thúc phiên nguồn. Dấu vẫn còn, né bị chặn, không tốn STA. Hết hạn thì dấu mất và né tốn 25 STA.
- Ở mẫu khác, dùng Purifying Wave sau hai tick. Phép tiêu 22 MP, có miễn nhiễm, hết dấu và né tốn 25 STA.

Không có đăng nhập, gói di chuyển, PlayerQuitEvent thật hay đo hình ảnh HUD trong DZ. Chưa xác nhận bản DX hủy bước đi qua listener thực tế. Không dùng kết quả này để nâng CC-04. Xem [20 mốc đo](review/scale-04b/dx/dz.json).

## Các thay đổi khác từ bản chia sẻ trước

Bản nguồn gồm các sửa đổi về biên nhận giáp sau chết, thứ tự nạp tài nguyên và trang bị, giới hạn HP Vanilla, xử lý vật phẩm thật có dấu kỹ năng mâu thuẫn, chuyển phiên và ghi nhận Shield Bash nhiều mục tiêu. Đây là các thay đổi tích lũy trong 17 tệp chính và 16 tệp kiểm thử so với `532814d`. Hồi quy bao phủ cây mã này. DZ chỉ tập trung vào khống chế, không chứng nhận lại tất cả các thay đổi trên client.

## Những ca còn thiếu và thứ tự đề nghị

| Ưu tiên | Ca | Bằng chứng cần thêm |
|---|---|---|
| 1 | CC-04 | Hai người chơi, một người rời rồi vào lại trước hạn. Đo di chuyển, né và HUD cho cả nguồn lẫn đích, kiểm cả thanh tẩy |
| 2 | CC-01, CC-03 | Bash từ người chơi ngắt niệm Evoker, Resolve đúng nguồn, thời điểm hết miễn nhiễm và nhiều nguồn |
| 3 | ADM-01, ADM-03, ADM-04 | Nhấp thật khi chưa sẵn sàng, thoát giữa lúc vận chiêu, callback cũ và quyền điều khiển khi đổi đời nhân vật |
| 4 | DMG-05 | Giữ nút đánh, đo đòn chính và sự kiện quét trên cùng mục tiêu đối chứng |

Trước tích hợp, cần rà tương thích của bên gọi ngoài dự án do đổi tên hai phương thức công khai trong CombatLife. Giữ kết quả SCALE-04A ở mức sandbox có ngoại lệ. Chưa có bằng chứng xác thực online, tải 100 người, an toàn với mọi điểm crash hay giao vật phẩm đúng một lần. Không triển khai production hoặc chuyển đổi DB thật.

## Hồ sơ để rà soát

- [Mã thay đổi và kết quả DX](review/scale-04b/dx/dx.json) · [Hunter Trap](review/scale-04b/dx/HunterTrapDeadlineTest.java) · [Kết quả DY](review/scale-04b/dx/dy.json)
- [Tổng theo từng lớp kiểm thử và SHA-256 XML](review/scale-04b/dx/suites.json) · [Đầu vào Maven](review/scale-04b/dx/inputs.json) · [Lớp đã biên dịch](review/scale-04b/dx/classes.json)
- [Nguồn gốc JAR và SHA-256](review/scale-04b/dx/provenance.json) · [Báo cáo lịch sử](SCALE_04B_REVIEW.md)

JAR DX có SHA-256 `DA0B33490074AE7526355FD519DF4E485C88A3ABD66B2221C67833F0AD6F605B`. Đối chiếu đầu vào bằng byte của Git blob để tránh khác biệt xuống dòng khi checkout Windows. GitHub chỉ lưu mã và bằng chứng đã chọn. JAR, log thô, XML, DB, world, playerdata và thông tin phiên ở lại máy kiểm thử.
