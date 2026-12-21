# Human Vanguard T1 • Nghiên cứu ánh sáng V5

Bản xem trước ngoại tuyến trên GPU. Video 360 khung hình, 30 fps. Chưa kiểm F5 với client đang chơi. Chưa đổi gói chạy trên server.

Nguồn là Human_Male.bbmodel V5, pack projection và skin QA. facets.py mã hóa hướng bề mặt trong kênh alpha của voxel có giáp. Giữ RGB và vùng phủ của hai atlas. facets.glsl dùng hai hướng sáng của game trước khi áp dụng ánh sáng môi trường và sương. Tà áo đã tách theo chân dùng mặt phẳng gần đúng ở phần chuyển đổi.

Pack thử trong .runtime_sandbox/m35_armature/facets/AshenRoyalRegalia.zip  
SHA-256 1b282a82e5d36b11148eb1d32e4c99c41477d8a5e5f15af302e1cd23f8f27365

Đối chiếu measurements.json với projection. 174 ảnh kiểm soát ngoài T1 khớp màu và độ sâu với control. 30 ảnh T1 thay màu, không thay độ sâu. So với hình học voxel trực tiếp trong 352 khung, cả hai bản có cùng tổng sai lệch 2689 pixel thiếu, 1341 dư, 5212 sai độ sâu. Chưa chứng minh hết xuyên giáp hay lệch lúc chơi mạng. Cần xem F5 khi chạy, đổi hướng và vung vũ khí trước khi nhân rộng.
