# Skydive · Townwalk52 · 3/3 PASS trong mẫu hai client

Ngày 22/12/2026, Paper 1.21.4 localhost, SQLite V4. Cả hai vào Nexus ở (0.5, 100, 12.5). B thoát lúc 18:20:09, A lúc 18:20:11. Paper dừng sạch 18:20:47, mã 0. [Mã băm JAR, DB, log và 22 ảnh F2](townwalk52.json). Không kiểm xác thực công khai.

| Ca | Kết quả đối chiếu |
|---|---|
| Tổ đội | B ngắt 18:18:57, vào lại 18:19:06 và rejoin 18:19:11. Ảnh 18:19:13/17 trên B hiện Scale04A 100%, 18:19:20 trên A hiện Scale04B 100%. Cả hai thấy 2/5, A có sao. Lặp lệnh bị từ chối nhưng đội vẫn 2/5. 18:19:25 xác nhận chủ động rời thì không trở lại được. |
| Bang | 18:19:33–37 thấy lời nhắn của B trên A và danh sách Dawnwatch 2/30, A có sao. SQLite xác nhận hai hồ sơ cùng mã bang và A là người lập. |
| Trao đổi | Mã `5621cadd-95df-4821-ad41-d6063785f906`. B xác nhận 18:19:56, A 18:19:58, mỗi bên một lần. F2 lịch sử 18:20:02/06 đúng hai chiều. Vàng A 150 → 120, B 0 → 30 khớp hồ sơ. Đá T3 A 8 → 9, B 2 → 1 xác nhận bằng SQLite, chưa chụp ví. Hai biên nhận DELIVERED cùng mã, ba biên nhận chợ cũ không đổi. |

Kiểm tra lại bản lưu đã đóng bằng `python -B tools/m4/check_social52.py --after-sha256 f80c3a6d98e8522287b8e5d9dd97cefa9edd11dec5b1074b03b8efed14b7bcfd`.

## Đối soát sau restart 52R

Ngày 22/12/2026, cùng JAR 52. Paper sẵn sàng 18:25:24, dừng sạch 18:55:05, mã 0. Không có lượt vào game. DB sau dừng trùng từng byte với bản 52 sau giao dịch, không còn WAL/SHM. Kiểm tra SQLite chỉ đọc đạt, cả hai hồ sơ giữ nguyên đời nhân vật, thành viên Dawnwatch, A có 120 vàng và 9 đá T3, B có 30 vàng và 1 đá. Vẫn đủ 5 biên nhận, không còn lô mở. Ba kiểm thử trình đối soát trong bộ nhớ đạt.

Đối chiếu lại bằng `python -B tools/m4/check_social52.py --after-sha256 f80c3a6d98e8522287b8e5d9dd97cefa9edd11dec5b1074b03b8efed14b7bcfd --restart-sha256 f80c3a6d98e8522287b8e5d9dd97cefa9edd11dec5b1074b03b8efed14b7bcfd` trên máy có hai bản lưu đã đóng.

## Các ca còn chờ

- **52R · Client NOT_RUN.** Nếu mở phiên mới, dùng bản sao sau giao dịch 52 và cùng JAR 52. Hai người chỉ đọc `/ah wallet`, `/ashen guild list` và `/trade history 5621cadd-95df-4821-ad41-d6063785f906`. Không lặp giao dịch và không dùng bản 57 cho ca này.
- **53 · Chưa chạy client.** Dùng bản sao trước khi phục hồi từ mái của Townwalk46 và JAR 53. A vào trước, đứng yên. B vào sau. Chụp F3 hai phía. Hai nhân vật phải ở quảng trường trên nền an toàn, không che mặt nhau. Không dùng bản sau giao dịch để thử spawn vì cả hai đã có vị trí lưu hợp lệ.
- **51 · Đã đóng.** S05–06 giữ PARTIAL, biến thể tuyết NOT_RUN. Không yêu cầu thử lại chỉ dẫn.

## Kịch bản đã chạy trên 52

Chỉ vào khi Paper 52 đã sẵn sàng tại `127.0.0.1:25755`. Hai client thử 1.21.4 dùng cache. Bản sao Townwalk46 sau giao dịch chợ đưa A và B về quảng trường Nexus. Nếu sai nhân vật, vị trí hoặc ví, dừng. Không dùng lệnh quản trị.

1. **Tổ đội.** A gõ `/ashen party create`, `/ashen party invite Scale04B`. B gõ `/ashen party accept Scale04A`. B thoát rồi vào lại trong một phút, gõ `/ashen party list`, `/ashen party rejoin`. Kiểm hai bên 2/5, A có sao, HUD đúng tên. B thử lại lệnh một lần, đội vẫn 2/5. B dùng `/ashen party leave` rồi `/ashen party rejoin`, phải bị từ chối.
2. **Bang hội.** A gõ `/ashen guild create Dawnwatch`, đợi thành công rồi `/ashen guild invite Scale04B`. B gõ `/ashen guild accept`, đợi vào bang rồi `/ashen guild chat Chao Dawnwatch`. A phải thấy tin và `/ashen guild list` có hai tên, A là bang chủ.
3. **Trao đổi.** Đứng cách nhau dưới 8 khối. A có 150 vàng và 8 đá T3, B có 0 vàng và 2 đá. A dùng `/trade Scale04B gold 30 stone_t3 1`. Chỉ khi cùng mã và đúng chiều A đưa 30 vàng nhận 1 đá, mỗi bên xác nhận đúng một lần trong 30 giây. Nếu hết hạn hay kết quả không rõ, dừng, không gửi lại. Hai bên dùng `/trade history`. Kỳ vọng A 120 vàng và 9 đá, B 30 vàng và 1 đá.

Chụp F2 kết quả mỗi phần, ghi giờ, mã giao dịch và lỗi nếu có. Cả hai Disconnect. Codex kiểm [bản lưu](../../tools/m4/check_social52.py) sau khi Paper dừng sạch. Chỉ đánh giá tổ đội và tin nhắn từ bằng chứng client kết hợp log.
