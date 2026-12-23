# Townwalk103 · Đọc hướng đánh của Guardian tầng 2–7

## Townwalk104 · Kiểm tọa độ trên Paper

[Kết quả](warden104-paper.json) · [Thiết lập sân](../../tools/m6/Warden104Probe.java) · [Điểm đo](../../tools/m6/Warden104Watch.java) · [Đối chiếu](../../tools/m6/check_warden104.py)

Core 103, Paper 1.21.4 build 232, bản sao cục bộ với công cụ QA. Mỗi tầng dùng Guardian của chính tầng đó, được tạo và thu hồi qua API của sân. Thành viên và trạng thái vận chiêu được đặt trước. Gọi trực tiếp hàm cảnh báo cho tám chiêu mỗi tầng, mỗi lần một tâm. Bộ quan sát JDI qua bộ nhớ chia sẻ ghi vị trí tại lệnh gọi World.spawnParticle và kiểm hàm warn trả về đủ 96 lần.

| Sân | Ở giữa, hướng chéo | Sát mép, hướng ra ngoài | Điểm ngoài sân bị loại |
|---|---:|---:|---:|
| Sylvaris | 523 | 180 | 343 |
| Khazrund | 581 | 256 | 325 |
| Drak’Gor | 345 | 104 | 241 |
| Noctharis | 402 | 133 | 269 |
| Draconis | 369 | 129 | 240 |
| Aetherion | 360 | 106 | 254 |
| **Tổng** | **2.580** | **908** | **1.672** |

Đã đối chiếu 3.488 tọa độ với hình học từng chiêu. Tại mép sân, xoay lại tập điểm giữa sân, dịch tâm tới cách biên 1,25 khối và loại điểm vượt bán kính. Tất cả điểm còn lại khớp theo thứ tự, sai số dưới 10⁻⁸ khối. Các chunk đang nạp. Không đo độ trễ dưới debugger, sát thương, nhiều cột cùng lúc, trận tự nhiên hay hình ảnh client.

## Sơ đồ và kiểm thử offline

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
