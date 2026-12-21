# Tầng 1 · Valthera · Đường ra khỏi Dawnwatch

[Mở sổ đường](DAWNWATCH_ROUTES.html) · [Độ cao bốn sân](dawnwatch-grades.csv)

Dùng tuyến trong sổ này thay phần đường cũ của Valthera. Nhấn **Theo tuyến** để xem đường đang chọn. Các cặp dưới đây là X, Z. Điểm vào thành là X 95, Y chân 66, Z 175.

- Ra phía Bắc qua (98, 175), (98, 163), (95, 150) rồi (95, 60). Đường này tránh trụ ngay sau điểm xuất hiện. Rẽ trái qua (45, 52) tới Rừng thông hoặc đi vòng phía đông qua (205, 50), (205, 71) tới Phế tích vịnh.
- Ra phía Nam qua (103, 196), (103, 230), (95, 290). Tránh ô kích hoạt cổng về Nexus quanh (95, 212).
- Tới Guardian qua (95, 370), (184, 402), (336, 402), (480, 370), (480, 417), cuối cùng (480, 472) ở Y chân 74. Đoạn Z 402 vòng ngoài sân B4. Đường thử tại Z 370 đi vào sân nên đã loại.

## Mốc dựng

| Cấp | Lối vào | X, Z | Bước ô vuông từ thành |
|---|---|---|---:|
| 1–3 | Rừng thông | 37, 21 | 218 |
| 1–3 | Phế tích vịnh | 235, 59 | 304 |
| 4–6 | Mộ cổ | −200, 56 | 520 |
| 4–6 | Bến cảng | −67, 452 | 455 |
| 7–8 | Rừng tuyết | −373, −143 | 792 |
| 7–8 | Đèo cổ ngữ | 40, −429 | 927 |

## Bốn điểm chờ cần nâng nền

| Sân | X, Z điểm chờ | Y chân trên bản thử | Y chân thiết kế | Nâng | Tâm sân X, Z |
|---|---|---:|---:|---:|---|
| B1 | −294, −293 | 66 | 72 | 6 | −280, −320 |
| B2 | 312, −294 | 66 | 72 | 6 | 340, −280 |
| B3 | −322, 234 | 66 | 70 | 4 | −340, 260 |
| B4 | 231, 332 | 66 | 72 | 6 | 260, 320 |

Core kiểm chênh lệch độ cao tối đa 2 khối ở điểm chờ. Cả bốn vị trí trên nền thử đều nằm ngoài ngưỡng. Trong CSV, tính khoảng cách ngang đến **tâm sân** theo đường thẳng. Chọn hàng đầu tiên của sân có bán kính lớn hơn hoặc bằng khoảng cách này. Dựng mặt nền tại top_block_y. Bên ngoài vòng cuối, giữ nền hiện hữu. Các vòng chỉ gợi ý độ dốc, có thể trang trí riêng từng sân. Giữ khoảng trống trên đường lên, không dời điểm chờ hoặc tâm boss.

## Phạm vi kiểm tra

JAR C97152A6A5B73C9A2366D3063D88982B970CF176B262DDF4FEB1E182D6A20DC0. Đã kiểm 455 tuyến, 32 tuyến Valthera thay đổi. 7.135.434 mẫu ngang dọc đường, không thấy bãi hoặc sân ngoài mục tiêu và điểm xuất phát tại các mẫu. Hai chiều rộng 390 và 1.220 px đều kiểm đủ 455 tuyến, 6.112 dòng dữ liệu xuất CSV.

Đọc 464 chunk Valthera đã lưu sau restart Paper. Tìm đường qua từng mốc trong phạm vi 4 khối tính từ đoạn nối, di chuyển bốn hướng, mỗi lần lên hoặc xuống tối đa một khối, kiểm tra khoảng trống trên đầu. Bước ô vuông khác độ dài đường chéo trong sổ. Chỉ dùng danh sách nền và khoảng trống xác định trước. Chưa đo bằng người chơi thật, tốc độ chạy, va chạm thực thể hoặc đòn đánh.

Trên bản lưu thử, 6 lối vào bãi và điểm tập kết Guardian có đường liên tục theo phép đo này. Bốn sân mini boss chỉ đạt độ cao yêu cầu trong mô phỏng thêm nền theo CSV. Chưa dựng vào world. Đo lại sau khi làm địa hình và trang trí.

RELEASE HOLD.
