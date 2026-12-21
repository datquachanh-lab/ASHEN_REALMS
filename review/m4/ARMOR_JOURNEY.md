# M4 · Nâng cả bộ giáp và kiếm từ T1 tới T7

[So sánh thời gian farm ở ba tốc độ đánh và nhịp sinh quái](HUNT_PACE.md)

[Tuyến một kiếm](TOWER_JOURNEY.md) · [24 dòng kết quả](armor-journey.tsv) · [Mô phỏng](../../tools/m4/ArmorJourney.java) · [Chạy lại](../../tools/m4/armor_journey.py)

**Đề xuất cho người xây map.** Đặt bảng hướng dẫn ghép đá gần lò rèn Noctharis. Ở Draconis, cho đường tới cổng đi độc lập với đường vào sân mini boss. Khi đã nâng kiếm T7 và đủ điều kiện mở cổng, người chơi có thể sang Aetherion hoàn thiện giáp bằng đá T6. Không nên buộc đủ bộ T7 mới qua cổng.

## Hành trình qua Core và SQLite V4 · 21/12/2026

[Bằng chứng và mã kiểm tra tệp](loadout-sqlite.json) · [Kịch bản](probe/LoadoutFixture.java) · [Chạy riêng](../../tools/m4/loadout.py) · [Đối chiếu](../../tools/m4/audit_loadout.py)

Một Human Vanguard cấp 1, đã chọn class và hoàn thành cờ hướng dẫn. Không cấp sẵn vàng, đá hay vật phẩm. Dùng JAR m4_guardlevel với SHA-256 F81EF7D15143B57D24F4E23C42AC336196E744B34BF740DD50C38D667B4A88D4. Ưu tiên mốc kiếm của nhiệm vụ rồi nâng áo, quần, mũ, giày. Ghép đá liền bậc khi đủ nguồn và phí. Riêng tầng 6 cho phép để lại các món còn thiếu tới tầng 7. Đóng và mở lại SQLite cuối mỗi tầng.

| Tầng | Lượt hạ | Cấp ra | Lượt nâng | Kiếm / áo / quần / mũ / giày | Vàng còn |
|---|---:|---:|---:|---|---:|
| Valthera | 310 | 8 | 6 | 2 / 2 / 2 / 2 / 2 | 4.395 |
| Sylvaris | 1.262 | 16 | 5 | 3 / 3 / 3 / 3 / 3 | 28.513 |
| Khazrund | 1.647 | 23 | 8 | 4 / 4 / 4 / 4 / 4 | 69.652 |
| Drak’Gor | 1.929 | 30 | 10 | 5 / 5 / 5 / 5 / 5 | 131.143 |
| Noctharis | 1.938 | 37 | 10 | 6 / 6 / 6 / 6 / 6 | 211.225 |
| Draconis | 2.193 | 45 | 19 | 7 / 7 / 6 / 6 / 6 | 265.382 |
| Aetherion | 1.212 | 50 | 10 | 7 / 7 / 7 / 7 / 7 | 342.837 |

Đối chiếu 10.756 dòng sổ giao dịch theo thứ tự ghi, 35 nhiệm vụ, 10.491 lượt hạ, 5 lần rèn, 18 lần ghép, 30 lượt nâng thành công và 38 lượt trượt. Tổng thu 573.887 vàng, chi 231.050. Cả 7 bản lưu khớp ví, XP, dấu ấn, UUID chủ, đời 1, 5 mã vật phẩm, bậc và revision. Không phát hiện giao dịch lặp.

Ở Draconis, cùng một quần giáp trượt liên tục 10 lượt lên T7, kết thúc ở revision 24. Lần nâng đầu tại Aetherion giữ đúng mã món, kích hoạt bảo đảm thành công, lên T7 revision 25 và đưa bộ đếm về 0. Xem trường `carry` trong JSON. Bộ đếm thuộc người chơi theo bậc đích. Mẫu này chưa kiểm đổi món giữa chuỗi.

Giới hạn của mẫu này gồm lượt hạ và xác nhận giao đồ mô phỏng, gọi trực tiếp dịch vụ thay cho thao tác GUI. Chưa đo việc mặc giáp, PDC, di chuyển qua cổng, combat thật hoặc thời gian chơi. Không suy ra tỷ lệ cân bằng từ một lần chạy. Mô phỏng 300 hành trình bên dưới là phép đo riêng.

## Hướng dẫn trong game

Với preset V4, bảng `/ashen hunt` đánh dấu [NV2] bên cạnh quái thường của bước 2 và [NV4] bên cạnh tinh anh, mini boss của bước 4. Nhãn là mục tiêu theo cấu hình, không phải trạng thái nhiệm vụ cá nhân. La bàn nhắc trả nhiệm vụ rèn trước khi săn bước 4. Riêng Draconis có gợi ý tìm đá T6 ở tầng 7.

[Biên bản Paper](mission-paper.json) · [Kiểm tra](../../tools/m4/audit_mission.py) · [Probe](probe/MissionProbe.java). JAR 2D2E594CA6ED5259A19EEAA7ABEFC653C886EC0B09F0228CB8F886AFF2B98DBA. Focused 466/466, hồi quy 1.796/1.796 trong 228 XML. Paper 1.21.4 build 232 kiểm 56 trường hợp trước và 56 sau restart. Mỗi tầng có 8 lượt hiển thị nhãn quái thường (loài có thể lặp giữa các bãi), 3 tinh anh và 4 mini boss. Hai lần thoát sạch. Cả hai log có lỗi lấy khóa công khai Yggdrasil trong môi trường offline. Không nghiệm thu xác thực online, thao tác nhấp hoặc hiển thị client. Phép đo kinh tế bên dưới độc lập với lượt kiểm giao diện.

## Kết quả ngoại tuyến

Mỗi phương án dùng 100 hành trình, giữ XP hiện tại. Số lượt hạ tính cả quái thường, tinh anh, mini boss và Guardian. P50 và P90 lần lượt là mẫu thứ 50 và 90 sau khi sắp tăng dần. Cột phụ trội chỉ đếm số lượt cần thêm để nâng giáp sau khi đã đủ cấp, đủ chìa và đạt mốc rèn bằng kiếm, trước khi hạ Guardian.

| Lộ trình | Draconis P50 / P90 | Aetherion P50 / P90 | Bảy tầng P50 / P90 | Phụ trội cả tuyến P50 / P90 |
|---|---:|---:|---:|---:|
| 0 · Đủ bốn món trước mỗi Guardian | 4.054 / 6.757 | 239 / 1.020 | 11.373 / 14.284 | 1.833 / 4.956 |
| 1 · Mang phần còn thiếu ở tầng 6 sang tầng 7 | 2.228 / 2.277 | 1.226 / 2.603 | 10.689 / 12.237 | 141 / 1.682 |
| 2 · Như 0, xen một mini boss sau mỗi 40 lượt phụ trội thông thường | 2.888 / 3.658 | 695 / 1.091 | 10.750 / 11.097 | 697 / 1.640 |

- Bốn tầng đầu không cần lượt phụ trội trong mẫu. Noctharis có 11/100 lượt cần săn thêm. Draconis chỉ có 8/100 lượt đủ tài nguyên hoàn thiện cả bộ ngay trước Guardian. Phương án 1 còn 51/100 lượt phải săn thêm tại Aetherion.
- Với phương án 0, riêng giáp từ T6 lên T7 có trung vị 23 lần nâng, 184 đá T6 và 138.000 vàng tính cả phí ghép. Toàn tuyến, giáp có trung vị 63 lần nâng và 200.000 vàng kể cả rèn ban đầu. Không tính chi phí kiếm trong các cột chi phí giáp. Tất cả lượt phụ trội của mẫu này xuất phát từ thiếu đá trực tiếp hoặc thiếu đá bậc dưới để ghép. Người chơi còn chi cho phụ kiện, sửa đồ hoặc giao dịch có thể thiếu vàng sớm hơn.
- Phương án 2 yêu cầu tổng cộng 1.802 mini boss phụ ở Draconis trong 100 lượt. Không suy thời lượng chơi từ số lượt hạ. Tranh sân, thời gian hồi sinh, số lần chết và khả năng thắng mini boss chưa được đo.

## Cách kiểm

Chạy `python -B tools/m4/armor_journey.py` từ gốc worktree. Hai lần độc lập cùng SHA-256 dữ liệu thô chuẩn hóa LF `ce46306ae3d00f9619508acad3bc04bb5b9f0446e1c8f43fde157b54984b8a61`. Mỗi lần có 300 hành trình, 2.100 bản ghi tầng. Dòng floor=8 trong TSV tổng hợp cả tuyến, không có thế giới thứ tám.

Mô phỏng dùng JAR m4_compass của phân tích một kiếm và cùng preset V4. Đọc recipes.yml cho bốn món Ashen. Tổng rèn T1 riêng giáp là 500 vàng, 11 mat_floor_01 và 9 mat_floor_02. Thêm Greatsword thành 650 vàng, 15 và 11 nguyên liệu. Chi phí, xác suất, pity và ghép lấy từ cấu hình. Chỉ ghép đủ số thiếu từ đá bậc liền trước khi còn đủ phí và tiền nâng.

BlacksmithGui.renderUpgradeTab gọi renderEquippedItems trên loadout. TierUpgradeEngine.upgrade lấy số lần thất bại theo chủ và bậc đích, đặt lại khi thành công. Mô phỏng nâng kiếm trước, sau đó áo, quần, mũ và giày, xong từng món mới sang món sau. Phương án 1 mang cả số lần trượt của món dở dang qua cổng. Kiểm cùng tổng lượt nâng và lượng đá tiêu hao theo từng hạt giống. Cả 300 hành trình kết thúc với một kiếm và bốn món T7 trong mô phỏng.

Giả định có thể trang bị hợp lệ, thanh toán và nhận thưởng thành công. Phép tính không gọi giao dịch thật, không chứng minh đồng bộ vật phẩm trên client hay khả năng hoàn thành trận đấu với bộ giáp chưa đủ. Không đổi tỷ lệ rơi, công thức XP, schema hay bản đồ. RELEASE HOLD.
