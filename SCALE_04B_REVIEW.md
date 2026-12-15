# ASHEN REALMS · M3-R4-SCALE-04B · Bản rà soát CC-04

**RELEASE HOLD** · Paper 1.21.4 build 232 · Java 21 · SQLite V4 · 15/12/2026

Nhánh `codex/scale-04b-review` kế thừa `04ac647`. Đây là mã nguồn và kết quả QA sandbox phục vụ review. Chưa triển khai production. [Ma trận 38 ca](review/scale-04b/MATRIX.md) · [Kết quả máy đọc](review/scale-04b/results.json) · [SHA-256 của đầu vào](review/scale-04b/inputs.json).

## Tiến độ và phạm vi

- 04A đã được Owner nghiệm thu sandbox có ngoại lệ. Nhánh nâng cấp thất bại có commit chỉ đạt offline. Kiểm thử Paper tự nhiên đã nâng cấp thành công.
- 04B đã có bằng chứng khôi phục nâng cấp, HP, quyền sở hữu, xử lý chết và phục hồi trang bị trong các mẫu riêng. Không suy ra an toàn mọi điểm crash hoặc giao đúng một lần. Không có xác nhận tải 100 người hay xác thực online.
- Trong ma trận kỹ năng có **29 PASS trong mẫu và 9 PARTIAL** tổng hợp qua nhiều phiên. Không phải 38 ca đều chạy trên JAR mới. Giữ nguyên các ngoại lệ của 04A và các giới hạn của từng hàng.
- Vanilla-first, Resource Pack tùy chọn. Không tích hợp Split01 hay BetterModel Player Disguise.

## Thay đổi cần review

Xem [ActiveEffectRegistry](src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java) và [StunOwnerTest](src/test/java/com/ashenrealms/rpg/skills/StunOwnerTest.java). Commit cuối tách riêng bản sửa và báo cáo để tiện so sánh.

Khi Vanguard A thoát sau Shield Bash, B vẫn online. Trước sửa, dấu STUN mất ngay nhưng bộ đếm của B còn 962 ms. Bản sửa giữ dấu STUN đã trúng theo phiên đích người chơi và giữ nguyên hạn. Khóa nguồn phân biệt các dấu đồng thời. Không giữ DOT, callback hay buff khác. Mục tiêu rời phiên vẫn dọn dấu. Không đổi công thức, schema hoặc dữ liệu lịch sử.

| Bằng chứng | Kết quả |
|---|---|
| Offline trước và sau sửa | 2/6 → 6/6. Hồi quy riêng 1.036/1.036 |
| Mã trên nhánh này | 1.035/1.035, 0 lỗi, 0 bỏ qua. Loại FixtureYTest cùng DB và inventory riêng. 439 lớp Core khớp |
| Paper BI hai client loopback | Sau A thoát, tick 384 và 394 cả stunned và immobilized còn true. Tick 419 cả hai false. Sáu stack RPG nguyên vẹn. Hai client và server thoát 0 |
| JAR BH thử cục bộ | SHA-256 `75429FBF065DB82DE4B257E966562380774FD9E90CB877DC90882C37A63A6C28` |

CC-04 còn **PARTIAL**. Chưa chứng minh reconnect trong hạn, thao tác di chuyển thực, nguồn chết hoặc đồng bộ tuyệt đối ở biên chênh khoảng 2 ms. Cần kiểm việc giải trừ với bộ đếm đích, nhiều nguồn và hành vi Heavy Strike. Thử nghiệm Paper gọi API kỹ năng trên máy chủ, không dùng bằng chứng này để chứng nhận input mạng. Không chia sẻ DB, playerdata, tài khoản, log thô hoặc JAR.

## Cách kiểm tra

Trên checkout sạch với JDK 21, Maven và cache dependency có sẵn, chạy `mvn -o -B test`. Dùng thư mục sạch cho từng lượt vì fixture kiểm tra không được tạo trùng. Đối chiếu `review/scale-04b/results.json`. Các hash theo byte Git, checkout Windows có thể đổi xuống dòng. Tài liệu cũ trong nhánh là lịch sử tại thời điểm lập.

Khi giao ChatGPT rà soát, chọn đúng nhánh này và đọc báo cáo cùng ma trận trước. Ưu tiên kiểm đường gọi clearSession, thời hạn và cách xóa hiệu ứng khi đổi phiên. Đánh giá độc lập các hàng PARTIAL, không gộp kết quả offline với Paper.
