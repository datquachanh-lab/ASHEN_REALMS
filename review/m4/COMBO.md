# M4 · Chuyển tiếp giữa các đòn quái

[Sổ tay 3D](FIELD_GUIDE.html) · [Khoảng đo từng cặp](../../tools/m4/combo_windows.json) · [Đối chiếu sau restart](combo-paper.json)

## Lịch ra đòn

Bản cadence có 25 đoạn dài hơn tổng thời gian báo đòn, thi triển và hồi thế trên nửa tick. [ComboClock](../../tools/m4/ComboClock.java) chạy các lớp Core của bản đó theo lịch quét 5 tick của ValtheraAgent. Với các quái thường và tinh anh, bài thử dùng mục tiêu cố định ở 12 khoảng cách từ 1 đến 12 khối và cho phép chiêu hỗ trợ. Mini boss dùng bộ chọn riêng ở 100% và 45% HP. Warhound dùng mục tiêu Vanguard. Fallen Guardian dùng đồng hồ riêng ở 50% HP. Mỗi lượt chạy 1.800 tick. Mỗi dòng giữ khoảng cách ngắn nhất quan sát được giữa hai lần bắt đầu đòn.

- 19 đoạn vượt lịch đã đo từ 1 đến 4 tick. Bản mới thu ngắn phần chuyển về tư thế nghỉ, kết thúc trước đòn sau 1 tick. Không đổi thời điểm kích hoạt, chỉ số, hình khối, texture hoặc mã Core.
- 6 đoạn không vượt lịch trong mẫu. Giữ nguyên dữ liệu gốc.
- 3.977 mẫu nội suy tuyến tính trên từng kênh qua mốc kích hoạt cuối khớp trong sai số 0,000001. Tư thế cuối được giữ nguyên. Kết quả áp dụng cho lịch đã thử. Di chuyển, thay mục tiêu, ngắt đòn và các nhánh liên hoàn riêng có thể thay đổi khoảng cách thực tế.

## Kiểm tra bộ dựng hình trong sandbox không có người xem · 21/12/2026

[25 cặp](frames-paper.json) · [11 đòn lặp có đối chứng](replay-paper.json) · [Phép đo chuyển tiếp](probe/FramesProbe.java) · [Phép đo lặp](probe/ReplayProbe.java)

Ở BetterModel 2.2.0, Tracker.lambda$start$20 dừng lịch khi playerCount bằng 0 và không ở chế độ loại bỏ. Hai phép đo mới kiểm tra từng tracker không có người xem, chưa chạy lịch, rồi gọi RenderPipeline.tick hai lần mỗi tick Paper với PacketBundler mới. Không gửi dữ liệu qua mạng. Các mẫu null cũ bên dưới vẫn giữ nguyên. Không thể dùng chúng để kết luận model lỗi.

* 25 cặp trên 2 phiên Paper, 2.150 khung mỗi phiên. Cả 14 cặp đổi tên đều chuyển sang đòn kế ở đúng khung phát tín hiệu. Có dữ liệu trong bộ đệm ở cả hai phần của từng cặp.
* 11 cặp attack → attack cách nhau 20 tick. Mỗi loài dùng ba host riêng, lần lượt chỉ phát ở khung 0, chỉ phát ở khung 40 hoặc phát cả hai lần. 4.356 khung mỗi phiên, kiểm hai phiên. Nhóm đầu ngừng tạo gói sau khung 39, hai nhóm kia sau khung 79. Từ khung 40 đến 131, tên đòn và số phần tử từng bộ đệm của nhóm đánh hai lần khớp nhóm chỉ đánh lần hai ở cả 11 loài. So với nhóm chỉ đánh lần đầu, mỗi loài khác 9 hoặc 12 khung.
* runningAnimation có thể vẫn trả về attack ở khung 131 dù không còn gói mới. Tên đòn không đo được thời điểm kết thúc. Chưa so sánh nội dung biến đổi từng xương, độ mượt, lịch tự nhiên khi có người xem hoặc đồng bộ client.

JAR Core F81EF7D15143B57D24F4E23C42AC336196E744B34BF740DD50C38D667B4A88D4. [Đối chiếu chuyển tiếp](../../tools/m4/audit_frames.py) và [đối chiếu lặp](../../tools/m4/audit_replay.py) xác minh bản gốc 161 model, tín hiệu, thứ tự khung và dữ liệu SQLite trước, giữa, sau mỗi cặp phiên. Các phiên dừng sạch. Lỗi lấy khóa Yggdrasil ở môi trường offline được lưu trong JSON. RELEASE HOLD.

## Bằng chứng và giới hạn

JAR `F9081B2FBC9D20190ED1C0CB6F7DBD1F654D2D81C144994B6B56146487966961`. Chạy `python -B tools/m4/model_ownership.py --check --export .runtime_sandbox/m4_combo_export` để xuất đúng 161 tệp vào thư mục mới. Dùng trọn bộ với JAR trên. Đối chiếu bản cadence bằng `python -B tools/m4/combo_clock.py`, sau đó đọc bằng chứng đã lưu với `python -B tools/m4/audit_combo.py`.

Focused 473/473, hồi quy 1.800/1.800 trên 228 XML. Chrome kiểm 161 mẫu, 1.463 hoạt ảnh, 484 đòn và 42.550 tổ hợp cấp.

[ComboProbe](probe/ComboProbe.java) phát lại lịch 25 cặp trên host đúng tầng. Trước và sau restart, BetterModel nhận 50/50 yêu cầu mỗi lượt. Không có client. Ở mỗi cặp, runningAnimation trả về null trước khi gọi đòn đầu, sau 4 tick, ngay trước đòn sau và sau đó 4 tick. Cả 200 mẫu trống nên trạng thái phát và hòa chuyển động thực tế vẫn UNKNOWN. Chưa chứng minh AI tự lựa chọn các đòn này khi có người chơi. Lỗi lấy khóa Yggdrasil trong cả hai lượt offline. Hai tiến trình thoát mã 0 và dữ liệu 16 bảng SQLite khớp trước, giữa và sau hai lượt.

Để nghiệm thu hình ảnh cần quan sát với người chơi đã nhận pack. Ưu tiên đòn đánh lặp của Moss Sentinel, hai đòn liên tiếp của Pebble Golem và chuyển từ Radiant Pillars sang Solaris Combo của Fallen Guardian. RELEASE HOLD.
