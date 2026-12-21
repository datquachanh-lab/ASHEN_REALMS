# M3 · Giáp Human Vanguard T1 trên khớp nhân vật

[Ảnh thử trên GPU](wear/wear-slim.png) · [Tay Classic](wear/wear-classic.png)

Chỉ bật thử ở localhost offline qua R4Appearance với đúng gói Regalia trong `.runtime_sandbox/m35_armature/integration/`. Không dùng các ItemDisplay bám theo người. Không đưa skin Kai cố định vào gói thật. Mẫu chỉ đổi hai texture Human Vanguard T1 và thêm ba tài nguyên shader. Các trang bị khác vẫn đi qua cùng chương trình armor cutout nên cần kiểm chứng giáp thường trên client.

| Tệp trong integration | SHA-256 |
|---|---|
| AshenRoyalRegalia.zip | 3892b3c9f9d1e7ec6c6f4a82c9d976d7f7a21205b77532a9a235fabb0b2834ab |
| plugin/target/AshenRPG.jar | D18C8721CF69EE3BB3ADE9258F8FC1B187BE2BDF3FA9EF89F994844E3E9B412C |

## Đã đo ngoại tuyến

- integration.py kiểm từng entry của ZIP nền. NativePackCheck nhận đúng byte qua localhost cho cả ba gói và từ chối khi sửa một byte. SHA-1 gói thử là 3f6a95b25d8127be8eccb8ad5b9c763a52e0e71c.
- ShaderRead.java chạy dạng source-file trên classpath cache 1.21.4 với hai đối số là JAR game và ZIP thử, từ thư mục m35_armature. Bộ giải mã hgz đọc hai lớp 1664×832 và 768×384. gmq lấy cả vertex và fragment của ashen:core/armature với NO_OVERLAY và ALPHA_CUTOUT 0.1.
- ArmCheck full và BodyCheck chạy shader lấy từ bước trên, dùng texture trùng byte từ V5-wear-local.zip và skin kiểm thử. Tổng 96 khung hình gồm hai dáng tay, ba góc, 16 tổ hợp. SHA-256 chuỗi pixel khớp mẫu compact cho Slim 307fbe120705a2a936879d3bcaa807869842af43a8bf3d8182e9bd1e978095bd và Classic 40501909c93f898d3666041ea97447ee9ebf2d9fdfc74c2a5afa1793987a9abc. Góc sau có áo choàng che quần.
- plugin/ focused.log đạt 13/13, regression.log đạt 1496/1496, package.log đóng gói offline thành công.

## Chưa nghiệm thu

F5 thực tế chưa chạy. Cần so chuyển động tay, vai, tà khi bước dài, chạy, cúi, đánh và xoay đầu. Kiểm tra cả tháo từng món, giáp sắt thường, từ chối pack và góc gần. Áo choàng còn xòe cố định, chưa có chuyển động vải. Chưa áp dụng cho tộc hay tier khác. RELEASE HOLD.
