# Human Vanguard T1 • Độ che phủ tay áo

Mẫu thử M3. Dùng thân slim, skin QA và tư thế Java 1.21.4. Video vanguard-review.mp4 dựng ngoại tuyến. Ảnh compare.png đánh dấu phần tay áo nền nhìn thấy ở khung 240. Đỏ là vai, xanh lá là khuỷu và xanh lam là cẳng tay. Các màu đánh dấu chỉ có trong ảnh chẩn đoán.

## Phương pháp

ui/royal/armature/sleeve.py đọc gói vented, giữ nguyên mọi voxel có sẵn, lót mép trong bằng màu và hướng bề mặt từ mẫu V5 gần nhất. Thêm 11.185 mẫu trong vùng tay. Trong 6.312 mục của hai gói, chỉ atlas humanoid/sentinel/human_vanguard_t1.png khác nội dung. Không đổi skin, shader, vật phẩm hay hành vi chiến đấu.

Reel.java vẽ đủ nhân vật và giáp rồi vẽ lại riêng hai tay với GL_EQUAL và alpha gốc. Mỗi vùng được gắn màu theo UV. Bỏ mặt đáy bàn tay và hai hàng cuối. Mỗi khung có hai hướng nhìn đối nhau. Thống kê là số pixel cộng dồn, không phải số điểm duy nhất trong không gian.

| Mẫu | Vai | Khuỷu | Cẳng tay | Góc còn lộ |
|---|---:|---:|---:|---:|
| Bỏ giáp đối chứng | 3.447.138 | 1.703.444 | 3.499.803 | 720/720 |
| Vạt ngắn trước khi lót | 30.661 | 18.720 | 45.364 | 697/720 |
| Sau khi lót | 0 | 0 | 0 | 0/720 |

Xem exposure.json và ba CSV. Kiểm hình học riêng trên 352 khung với 15.950.916 pixel tham chiếu có 2.646 pixel thiếu, 1.314 dư và 5.542 sai lệch độ sâu, tăng 330 sai lệch độ sâu so với bản trước. Các phép đối chứng ngoài T1 khớp màu và độ sâu. Chưa xác minh F5, thân classic, người xem thứ hai hoặc độ trễ mạng. Không suy ra hết mọi giao cắt từ phép đo tay áo.

## Bản thử

.runtime_sandbox/m35_armature/sleeve/AshenRoyalRegalia.zip  
SHA-256 f2e45c26a7251fb770bbf6968f598a87c5d27c4dcb9bda0ece17e3543eccef88  
SHA-1 ddcccc4601ad324ecb72e7e444b251fd15e698aa

Plugin QA chỉ thay SHA-1 được phép trong bản sao riêng .runtime_sandbox/m35_armature/sleeve/plugin. Maven offline 1.496/1.496, không bỏ qua ca nào. JAR SHA-256 8A6F834F6EBCB881BCE49799B0A71DCB9476453EAFA54F2BC39E21E2849270FD. NativePackCheck qua localhost xác minh đúng byte của 6 gói, từ chối bản thay một byte. Chưa thay gói trên máy chủ. RELEASE HOLD.
