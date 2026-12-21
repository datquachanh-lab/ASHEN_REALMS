# Khazrund · Lò khai thác số 06

[Mở bản đồ bóc mái](index.html) · [Bộ ZIP](Khazrund-Atlas.zip) · [36 region](Khazrund-Regions.zip) · [529 mảnh Sponge v3](Khazrund-Frame.zip)

![Mạch quặng cuối đường ray](mine.png)

So với [bản 04](../frame04/index.html), đá phủ thấp dọc tuyến từ sân tới gương lò. Chín vị trí có cột gỗ, giằng chéo và đèn treo. Mạch đồng và sắt lộ ở hai vách, đá vụn nằm ngoài khổ ray. Đầu cuối có vết cắt bậc và mạch vàng. Các khối quặng chỉ thể hiện cảnh quan, chưa kiểm thử thu hoạch.

Từ [sân giao quặng](entry.png) (0,62,0), nhìn về bắc. Bên phải là lò Dain, bên trái là hội quán Borin. Đi giữa hai đường ray tới [gương khai thác](mine.png) ở cuối lò ngang. Đường đôi chạy từ Z −26 tới −134. Xe chứa quặng bằng khối tĩnh, không có vận chuyển tự động. [Cầu ray](canopy.png) ở phía tây là tuyến riêng. Giếng trời rọi xuống sân, các khu săn và điểm làm việc mở ra thành hang lớn. Bản đồ nhìn từ trên hiển thị lớp địa hình trước khi đắp vòm đá.

## Các khu khai thác

| Khu | Cấp | X, Z | Host thử | Tinh anh quan sát |
|---|---|---|---:|---:|
| [Mỏ nhiệt](zone1.png) | 17–19 | 211, −55 | 50/50 | 1 |
| [Hang pha lê](zone2.png) | 17–19 | −232, 28 | 50/50 | 4 |
| [Xưởng bánh răng](zone3.png) | 20–21 | −374, −206 | 50/50 | 2 |
| [Kênh xỉ](zone4.png) | 20–21 | 371, 216 | 50/50 | 3 |
| [Hầm cổ ngữ](zone5.png) | 22–23 | −682, −236 | 50/50 | 4 |
| [Thành máy](zone6.png) | 22–23 | 178, −672 | 50/50 | 5 |

Tham khảo cách tách nhiệm vụ và rèn trong [Dwarven Mines của Hypixel](https://hypixel.net/threads/skyblock-patch-0-11-dwarven-mines.3749492/) ngày 21/12/2026 theo máy phát triển. Khazrund dùng trục nhận quặng làm đường định hướng giữa hai dịch vụ. Công trình và khối tự dựng. Không nhập bản đồ hay tài sản bên thứ ba.

## Kiểm tra

- [Đối chiếu khối](verified.json) gồm 24.964 chunk và 737.500.000 ô. [Các mảnh](tiles.json) đã được đọc ngược sau xuất. 153.210 ô bảo vệ không bị chắn.
- [Paper localhost](paper.json) kiểm 154.725 điểm trên 1.083 chunk, không sai lệch. [Mẫu sinh quái](spawns.tsv) có thêm 30 lần chỉ định loài bên cạnh 300 lần thử với người xem mô phỏng. [75 tuyến, sân Guardian và sáu bãi](khazrund-qa.json) khớp sau lưu. Đọc lại bản lưu cho thấy 218/218 khối ray đúng loại, lối X 4…6, Y 62…64, Z −133…−26 thông suốt. Nhật ký tại `.runtime_sandbox/m4_khazrund_frame06/paper.log`. Máy chủ đã lưu và dừng.
- Lỗi lấy khóa Yggdrasil trong sandbox offline. Không kiểm xác thực, client hay tải. Ảnh Vista xấp xỉ vật liệu và ánh sáng. Cần đánh giá độ tối bằng client trước duyệt mỹ thuật.
- Dùng một định dạng trong world trống floor_03_khaz_drumm. Region không kèm level.dat hoặc Core. Với schematic đặt từng mảnh theo min_xyz, offset bằng 0. Không ghi đè save thật. RELEASE HOLD.

SHA-256 bộ Atlas `64C1850865EFDDC1F488874C435F4319F96151D96CE6390D57B49E925F46609D`.
