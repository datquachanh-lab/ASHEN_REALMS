# Townwalk101 · Né combo Nhật Thực

![Hai nhát quét và giới hạn tiếp đất ở ba khoảng cách](eclipse101.svg)

Mũi tên trắng là vị trí xuất phát của Guardian. Sơ đồ nhìn từ trên xuống, hướng nhảy lên trên. Màu san hô đánh dấu hai nhát quét, xanh ngọc đánh dấu vùng tiếp đất dự kiến. Trong game cả hai cảnh báo vẫn dùng hạt đỏ. Đây là [sơ đồ offline](../../tools/m6/Eclipse101.java) từ các điểm lấy mẫu trước khi lọc theo sân và chunk.

## Thay đổi

[GuardianFight](../../src/main/java/com/ashenrealms/rpg/listeners/GuardianFight.java) trước đây tô cả hành lang của nhát thứ ba theo FallenGuardian.covers. Khi xử lý sát thương thật, đòn này lại chỉ xét EclipseLeap.covers sau khi đáp thành công. Ví dụ khi nhảy 2 khối, điểm cách gốc 6 khối thẳng phía trước nằm ngoài cả hai nhát quét và vùng tiếp đất, nhưng từng bị tô đỏ.

[EclipseWarning](../../src/main/java/com/ashenrealms/rpg/listeners/EclipseWarning.java) chỉ lấy hai nhát quét cho lưới. Vành 32 hạt đi theo giao của hai đĩa bán kính 2,25 từ tâm đáp và 6,5 từ gốc. Dùng tâm dự kiến khi vận chiêu, tâm thực khi đáp. Đòn bị chặn giữa đường vẫn không gây sát thương đáp. Giữ nguyên chuyển động, sát thương, điều kiện độ cao, thời gian và hiệu ứng trang trí dạng cột sau khi đáp. Cột trang trí có thể vượt ra ngoài đường viền.

## Phạm vi

[Kiểm thử](../../src/test/java/com/ashenrealms/rpg/listeners/EclipseWarningTest.java) đối chiếu hai nhát quét tại 12.576 điểm, kiểm 671 khoảng cách từ 0 đến 6,70 và loại tọa độ bất hợp lệ. [Kết quả Maven](eclipse101-offline.json). Chưa kiểm độ rõ trên Paper hoặc client. Summit100 giữ Core 97. RELEASE HOLD.
