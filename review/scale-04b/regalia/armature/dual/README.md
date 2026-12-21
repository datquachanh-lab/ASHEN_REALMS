# M3 • Human Vanguard T1 • Slim và Classic

Xem both.mp4 để đối chiếu cùng thời điểm và góc quay. Đây là bản dựng GPU ngoại tuyến, 360 khung hình, 12 giây. Chưa xác nhận F5 hoặc multiplayer.

## Phạm vi sửa

Classic có biên ngoài cánh tay cách khớp 3,25 pixel khi tính cả áo ngoài. Slim chỉ cần 2,25. Gói sleeve cũ để lộ mép vai và khuỷu Classic. Trong ui/royal/armature/sleeve.py --dual --pack, mở rộng lớp lót phía ngoài 8 voxel (1 pixel mô hình), chỉnh độ dốc của đỉnh giáp vai bên ngoài, giữ nguyên chân nẹp và đường viền vàng dưới y=97 của đỉnh vai. Chỉ atlas humanoid/sentinel/human_vanguard_t1.png thay đổi trong gói. R4Appearance.approvedRegaliaHash cho phép nhận diện gói bổ sung trên localhost. Chưa đổi file pack trên server.

## Kiểm chứng

WideSkin.java dùng R4Roster và R4Pack tạo hai skin Human nam Vanguard với UUID tổng hợp. Slim khớp từng byte với mẫu QA. Reel.java đo lại tay áo gốc với GL_EQUAL, bỏ lòng bàn tay và hai hàng UV cuối. Mỗi khung có hai hướng nhìn. shape_report.py kiểm chứng CSV và hash trong coverage.json.

| Thân | Không giáp | Trước | Sau |
|---|---:|---:|---:|
| Slim | 720/720 | 0/720 | 0/720 |
| Classic | 720/720 | 720/720 | 0/720 |

Các số trên đếm góc lộ ít nhất một pixel trong vùng đo. Không kiểm góc ngoài chuỗi, mọi skin bên thứ ba hoặc chuyển động qua mạng.

352 khung hình so với voxel tham chiếu có 2.430 pixel thiếu, 1.649 dư, 6.786 sai lệch độ sâu trên 16.152.521 pixel thấy được. So với mẫu trước giảm 216 pixel thiếu nhưng tăng 335 pixel dư và 1.244 sai lệch độ sâu. 174 mẫu đối chứng ngoài T1 khớp màu và độ sâu. Xem measurements.json và CSV kèm theo.

Gói .runtime_sandbox/m35_armature/dual/AshenRoyalRegalia.zip  
SHA-256 11b031466aa0abe7c7fe1e55c2eef5c6fd9784e0858466cc74dcd3ca5a1b785c  
SHA-1 74a7fa6d3cbb9142939a10b358f5f9bad9c73baa
Maven offline đạt 1.496/1.496. JAR DABB4F1B1FEC9D12A68FE638EB642F83EFB247C26C4C6EC2776D8AA70C736F66. RELEASE HOLD.
