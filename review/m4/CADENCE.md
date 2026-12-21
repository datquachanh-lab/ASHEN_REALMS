# Nhịp ra đòn M4 · Paper 1.21.4

[Sổ tay](FIELD_GUIDE.html) · [Kết quả đối chiếu](cadence-paper.json) · [Phép đo](probe/CadenceProbe.java) · [Kiểm log và dữ liệu](../../tools/m4/audit_cadence.py)

## Mốc phóng và mốc chạm

Trong sổ tay, chọn Grove Moth ở Sylvaris hoặc Crystal Bat ở Khaz Drumm, rồi chọn Kỹ năng 1 và bấm ba mốc dưới biểu đồ. Hai mẫu từng có hoạt ảnh dài 19 tick cho đòn có lần phóng cuối ở tick 20. Bản mới dùng 35 tick, gồm 14 tick báo đòn, 9 tick thi triển và 12 tick hồi thế. Mỗi cánh gập theo ba nhịp. Đối chiếu từng tệp với bộ chuyển động trước chỉ thấy hai đoạn skill_1 đổi thời lượng và dữ liệu xương.

| Kiểm trên localhost | Lần đầu | Sau restart |
|---|---|---|
| Phát yêu cầu skill_1 qua BetterModel | 4/4 | 4/4 |
| Mốc Brain trả chỉ số đạn | 14, 17, 20 | 14, 17, 20 |
| Mốc chạm hộp thử cách 6 khối | 18, 21, 24 | 18, 21, 24 |
| Chặn ở khoảng cách 1 khối | 12/12 | 12/12 |
| Ngắt đồng hồ phụ ở tick 13, không phát đạn | 4/4 | 4/4 |

Các phép đo dùng hai mẫu vừa chỉnh và hai mẫu đối chiếu Canopy Wyvern, Crystal Drake. Probe lấy profile qua PaperValthera.behaviour, gắn host đúng tầng, gọi cue trực tiếp, chạy Brain theo tick máy chủ và tạo ValtheraFlight với hộp va chạm tổng hợp. Khoảng cách tường là đầu vào giả lập. Chưa đo hành vi tự chọn người chơi, ValtheraAgent.release, sát thương, hiệu ứng trạng thái hoặc hình ảnh trên client. Hai lượt offline đều có lỗi lấy khóa Yggdrasil. Paper thoát mã 0, 16 bảng trong SQLite khớp đầu vào qua cả hai lần dừng.

## Phạm vi

JAR `E55D14B52D4BD48325FBC6C75927D1FAF8ED51F176710D6E0FB409834CB09287`. Bộ model hiện hành dùng manifest từ cùng JAR. Tạo thư mục mới bằng `python -B tools/m4/model_ownership.py --check --export .runtime_sandbox/m4_cadence_export`. Kết quả cũ trong motion-paper.json chỉ áp dụng cho JAR 5EB8704C và bộ model trước đó.

Chrome đã kiểm 484 đòn có đoạn tương ứng và mốc kích hoạt cuối nằm trong thời lượng hoạt ảnh. Đây là nhịp cơ sở. Các đòn di chuyển, đặt bẫy, thay đổi tốc độ và hồi chiêu riêng có thể cho thời điểm va chạm khác. Còn 25 đoạn dài hơn tổng thời gian báo đòn, thi triển và hồi thế trên 0,5 tick. Cần đo khả năng khởi động đòn tiếp theo trước khi kết luận chồng hình. Không tự cắt đoạn chỉ dựa vào độ dài.

RELEASE HOLD.
