# M4 · Bảy tuyến di sản

[Bản đồ xây dựng](MAP_BUILDER.html) · [Bàn giao map](MAP_HANDOFF.md) · [Đối chiếu Paper](heritage-paper.json)

## Xây dựng

Đặt đúng loại khối tại XYZ ghi trên bản đồ. H1 là bục đọc sách trống. Người chơi chọn ô trống, nhấp phải H1 để nhận, thực hiện H2 rồi H3, sau đó trở về H1 nhận danh hiệu trong nhật ký và vàng. Chừa chỗ đứng trong vòng 5 khối. Các tuyến đi, danh hiệu và đồng hồ Ignar là phương án thử. Mốc cấp và vàng lấy từ m4_quests_progression.yml tại 8e9c072.

| Tầng · Tộc | Cấp | Vàng | Công trình |
|---|---:|---:|---|
| 1 · Human | 5 | 400 | Vọng gác có cờ đỏ dựng trên nền, trạm quân nhu có khung cửi |
| 2 · High Elf | 12 | 750 | Vạc nước dưới tán cổ thụ, đèn biển cạnh hồ linh lực |
| 3 · Dwarf | 19 | 1.200 | Kho cổ ngữ có kệ sách chạm khắc, xưởng có bàn rèn |
| 4 · Beastfolk | 26 | 1.800 | Chỉ đặt H1. Dẫn đường tới Cồn bọ cạp, nơi Mammoth Brute sinh tự nhiên |
| 5 · Umbrakin | 33 | 2.500 | Đèn linh hồn ở chân tháp và chuông trên đỉnh cùng XZ, cách nhau 24 khối theo chiều cao |
| 6 · Drakari | 40 | 3.500 | Cầu bazan từ khối magma đến đá nam châm, có đường chạy nối hai đầu, không bắt buộc đứng trên magma |
| 7 · Seraphim | 47 | 5.000 | Khối thạch anh tím trên đảo sao, đèn hiệu ở đầu kia cầu ký ức |

Drakari cần tới H3 trong 600 tick sau khi tương tác H2, khoảng 30 giây khi đạt 20 TPS. Đổi phiên, đổi world, qua đời khác hoặc hết thời gian thì quay lại H2 lấy lửa. H1 chỉ trả vàng khi hoàn tất. Không cấp vật phẩm vật lý mới.

Beastfolk cần tự gây đủ sát thương lên một Mammoth Brute từ đòn đầu tới khi hạ, cùng phiên và mạng sống. Khi có nguồn gây sát thương khác, thiếu bằng chứng hoặc Core báo hồi HP, lần săn không được tính cho nhiệm vụ. Chỉ ghi bằng chứng vào giao dịch nhận chiến lợi phẩm mới. Hồi MP không loại. Chưa kiểm trợ giúp gián tiếp bằng buff, khả năng đứng gần hoặc thao tác thực tế nhiều người.

## Bằng chứng

Bật riêng progression.heritage-quests trong sandbox đã bật cổng Dawnwatch, tiến trình và săn của tầng tương ứng. Mặc định tắt. Cần hoàn tất hướng dẫn, chọn lớp, đúng tộc, đủ cấp và quyền vào tầng cùng đời nhân vật.

JAR `51dee097b298c86d91f3330e6b1271645c0e0f41c749b4f0edd65312e9e4ba5d`. 273/273 tập trung, 1.701/1.701 hồi quy. SQLite cô lập kiểm nhận thưởng đồng thời, mở lại dữ liệu và đọc danh hiệu. Paper localhost ghi nhận 19 khối tạm đúng loại trên map phẳng rồi trả lại trạng thái cũ. Công cụ gọi nhật ký trực tiếp với 7 hồ sơ tổng hợp cấp 50. Hai lần săn mô phỏng nhận 5 vàng mỗi lần, chỉ lần không hồi HP được tính. Tổng cộng 15.150 vàng nhiệm vụ, 10 vàng săn riêng. Giữ nguyên 2.296 dòng ledger, thêm 27 dòng nhiệm vụ và 2 dòng săn.

[Script đối chiếu](../../tools/m4/audit_heritage.py) · [Công cụ đo](probe/HeritageProbe.java). Chưa kiểm nhấp khối từ client, độ khó đường chạy, đòn đánh và hồi máu từ người chơi thật. Danh hiệu hiện là ghi nhận trong nhật ký tại bục. Chưa gắn lên tên, tạo phụ kiện hoặc tự chọn thưởng đá ngoài bảng vàng đã chốt. RELEASE HOLD.
