# Townwalk103 · Đọc hướng đánh của Guardian tầng 2–7

![So sánh số điểm và hình dạng của ba đòn](warden103.svg)

Sơ đồ nhìn từ trên xuống. Mũi tên trắng là hướng ra đòn. Hàng trên mô phỏng cách lấy mẫu cũ, hàng dưới dùng trực tiếp [WardenWarning](../../src/main/java/com/ashenrealms/rpg/listeners/WardenWarning.java). Đây là vị trí phát hạt dự kiến, chưa phải ảnh client.

## Người chơi thấy gì

- Tia thẳng và chùm ba tia có hai mép, đầu và cuối từng đường. Tại Drak’Gor, ba tia trước đây có tổng cộng 33–41 điểm tùy hướng. Nay luôn có 108 điểm trước khi lọc.
- Đòn quét có hai cạnh và cung ngoài. Đòn tròn có viền đỏ cam, chấm vàng cam ở tâm và các vòng bên trong. Vùng địa chấn Khazrund giảm từ 553 xuống 145 điểm cho mỗi nhịp.
- [WardenFight](../../src/main/java/com/ashenrealms/rpg/listeners/WardenFight.java) tính một lần khi vận chiêu và dùng lại cho từng tâm, mỗi sáu tick trong thời gian cảnh báo. Giữ kiểm tra sân và chunk đang nạp. Không sửa tầm, sát thương, trạng thái, số lần trúng hoặc quy tắc chọn người chơi. Valthera dùng nhánh riêng.

## Phạm vi kiểm chứng

[Kiểm thử](../../src/test/java/com/ashenrealms/rpg/listeners/WardenWarningTest.java) đọc 8 chiêu mỗi tầng, xoay 24 hướng tại tọa độ lẻ và đối chiếu từng hạt với Area.covers. Trên lưới bước 0,25 khối, mỗi điểm trúng giáp vùng an toàn có hạt viền cách tối đa 0,55 khối, các điểm trúng còn lại cách một dấu tối đa 2 khối. Ba nhánh quạt đều chạm tới sát đầu mút.

[Bảng 48 chiêu](warden103.csv) do [Warden103](../../tools/m6/Warden103.java) tạo trên classpath kiểm thử. Mỗi cặp chiêu và hướng có trọng số như nhau, một tâm và một nhịp. Tổng 120.388 → 61.920 điểm trước khi lọc, giảm 48,6%. Các nhóm tia hẹp BOLT, FAN và LINE tăng. Chưa đo chi phí mạng, số khung hình hay tần suất chiêu trong trận.

[Kết quả Maven](warden103-offline.json). Chưa kiểm Paper và client trên Core 103. RELEASE HOLD.
