# Townwalk101 · Né combo Nhật Thực

## Townwalk102

[Kết quả Paper](eclipse102-paper.json) · Core 101 trên Paper 1.21.4 build 232, bản sao sân Valthera tại (480, 74, 480). Dùng cache Summit80 và thay Core trên bản sao, không cập nhật Summit100.

[Plugin thử](../../tools/m6/Eclipse102Probe.java) dùng một Guardian thật trong sân đã đăng ký. Thành viên, hướng nhìn và điểm đáp là dữ liệu thử. Gọi trực tiếp hàm vẽ cảnh báo trên luồng thế giới, sau đó thu hồi Guardian. [Bộ quan sát JDK 21](../../tools/m6/Eclipse102Watch.java) đọc tọa độ ở lệnh trả về sau World.spawnParticle qua bộ nhớ chia sẻ cục bộ. [Đối chiếu](../../tools/m6/check_eclipse102.py) dùng góc quét và khoảng cách tới hai tâm, không gọi lại mã hình học của Core.

| Phép đo | Kết quả |
|---|---|
| 3 hướng (+X, −Z, chéo −0,6 và +0,8) × 4 khoảng cách (0, 2, 5 và 6,5) | 12 × 103 điểm quét và 12 × 32 điểm viền |
| Tâm đáp lệch lên 0,08 và xa thêm 0,16 khối ở tầm tối đa | 3 × 32 điểm viền |
| Tổng | 1.716 điểm đúng vị trí trong sai số 10⁻⁸ khối |

Lần đầu bộ quan sát từ chối vì Paper đổi offset từ 81 sang 82. Lần thứ hai javap kế thừa tùy chọn JVM của máy chủ, phải chạy bộ quan sát riêng. Lần cuối tách môi trường, kiểm javap trước khi đo, chạy tự động thành công. Hai tệp tọa độ có cùng SHA-256. Đọc lại bằng `python -B tools/m6/check_eclipse102.py --report-only`. Dùng `--run` trên Windows với cache QA, thư mục m4_eclipse102c chưa tồn tại và localhost 25755 trống.

Đây là kết quả phát hạt phía máy chủ. Chưa chạy trận tự nhiên, vật lý cú nhảy, sát thương, nhận gói trên client hoặc kiểm độ rõ. Cảnh báo khóa Yggdrasil của sandbox offline vẫn còn. Không dùng thời gian khi gắn debugger để đánh giá tải.

## Townwalk101 offline

![Hai nhát quét và giới hạn tiếp đất ở ba khoảng cách](eclipse101.svg)

Mũi tên trắng là vị trí xuất phát của Guardian. Sơ đồ nhìn từ trên xuống, hướng nhảy lên trên. Màu san hô đánh dấu hai nhát quét, xanh ngọc đánh dấu vùng tiếp đất dự kiến. Trong game cả hai cảnh báo vẫn dùng hạt đỏ. Đây là [sơ đồ offline](../../tools/m6/Eclipse101.java) từ các điểm lấy mẫu trước khi lọc theo sân và chunk.

## Thay đổi

[GuardianFight](../../src/main/java/com/ashenrealms/rpg/listeners/GuardianFight.java) trước đây tô cả hành lang của nhát thứ ba theo FallenGuardian.covers. Khi xử lý sát thương thật, đòn này lại chỉ xét EclipseLeap.covers sau khi đáp thành công. Ví dụ khi nhảy 2 khối, điểm cách gốc 6 khối thẳng phía trước nằm ngoài cả hai nhát quét và vùng tiếp đất, nhưng từng bị tô đỏ.

[EclipseWarning](../../src/main/java/com/ashenrealms/rpg/listeners/EclipseWarning.java) chỉ lấy hai nhát quét cho lưới. Vành 32 hạt đi theo giao của hai đĩa bán kính 2,25 từ tâm đáp và 6,5 từ gốc. Dùng tâm dự kiến khi vận chiêu, tâm thực khi đáp. Đòn bị chặn giữa đường vẫn không gây sát thương đáp. Giữ nguyên chuyển động, sát thương, điều kiện độ cao, thời gian và hiệu ứng trang trí dạng cột sau khi đáp. Cột trang trí có thể vượt ra ngoài đường viền.

## Phạm vi

[Kiểm thử](../../src/test/java/com/ashenrealms/rpg/listeners/EclipseWarningTest.java) đối chiếu hai nhát quét tại 12.576 điểm, kiểm 671 khoảng cách từ 0 đến 6,70 và loại tọa độ bất hợp lệ. [Kết quả Maven](eclipse101-offline.json). Chưa kiểm độ rõ trên Paper hoặc client. Summit100 giữ Core 97. RELEASE HOLD.
