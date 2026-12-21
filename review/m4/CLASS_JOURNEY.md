# M4 · Nhịp farm theo class từ Valthera đến Aetherion

## Hoàn thiện bộ Sentinel ở tầng 4 · 21/12/2026

[Biên nhận, chỉ số và SHA-256](sentinel-kit.json) · [Kịch bản](probe/SentinelKit.java) · [Chạy trên bản sao](../../tools/m4/sentinel_kit.py) · [Kiểm toán](../../tools/m4/audit_sentinel_kit.py)

Đây là nhánh thử riêng từ bản lưu cuối Drak’Gor của bốn hồ sơ bên dưới. Đã có đủ nguyên liệu rèn nhẫn và dây chuyền. Không cần cấp thêm. Mỗi hồ sơ chi 250 vàng rèn hai món, 400 vàng và bốn đá T1 cho hai lần nâng. Tổng 650 vàng. Dùng ô 8 cho nhẫn và ô 9 cho dây chuyền ở hàng ngay trên hotbar, tương ứng chỉ số 34 và 35. Dùng `/ashen equip ring` và `/ashen equip amulet` khi đã đặt đúng vị trí. Cả hai món cùng bốn mảnh giáp mới đạt mốc sáu món, cộng 12 VIT và 5 CRIT ngoài chỉ số riêng của phụ kiện.

48 lần đối chiếu giữa hồ sơ, số món trong BlacksmithGui.setPreview, EquipmentStatProvider và cấu hình JAR đều khớp. Thử sai ô, tháo nhẫn, đăng ký lại, tạm gỡ hiệu lực cả hai trong công cụ thử, phục hồi lần lượt dây chuyền rồi nhẫn. Sau khi mở lại SQLite, từ chối bằng chứng có 0 hoặc 2 bản. Với một bản, mỗi món có đúng một kế hoạch chuyển revision 0 → 1 theo biên nhận. Lần mở lại tiếp theo không cần chuyển thêm. Cả tám instance đều giữ nguyên. Bảy lượt lên T2, riêng dây chuyền Ranger trượt có commit, giữ T1 và chỉ số T1. Không đổi thưởng bộ vì trượt.

Các thao tác giữ đồ, tháo, giao và áp dụng revision là mô phỏng. Có kiểm tra giao dịch Core và dữ liệu SQLite V4. Chưa chứng minh ItemStack, PDC, thao tác người chơi hoặc thời điểm kích hoạt thực trên Paper.

## Trang bị thực trong SQLite V4 · 21/12/2026

[Kết quả 28 lần mở lại](classkit-sqlite.json) · [Mã thử](probe/ClassKitFixture.java) · [Chạy](../../tools/m4/classkit.py) · [Đối chiếu](../../tools/m4/audit_classkit.py)

Bốn hồ sơ Human riêng, bắt đầu cấp 1 sau bước chọn class, không có vàng, vật liệu hoặc trang bị. BlacksmithGui.starter chọn công thức theo class. Mỗi món T1 đăng ký qua WeaponTransactions.change hoặc registerWorn trước khi nâng. Kiểm mã vật phẩm, lịch sử giao dịch và năm ô trang bị trước rồi sau khi đóng và mở lại SQLite ở mỗi tầng. Đối chiếu WeaponPowerBridge và EquipmentStatProvider với cấu hình trong JAR và hệ số bậc. Kiểm riêng phiên khác không được hưởng sức mạnh vũ khí.

| Class | Vũ khí | Lần nâng cả bộ | Vàng còn | Weapon Power T7 |
|---|---|---:|---:|---:|
| Vanguard | Greatsword | 92 | 306.640 | 42,30 |
| Arcanist | Staff | 83 | 397.738 | 37,60 |
| Ranger | Longbow | 80 | 335.082 | 37,60 |
| Warden | Tower Mace | 80 | 334.257 | 35,25 |

Lượt a2 trên Core F81EF7D15143B57D24F4E23C42AC336196E744B34BF740DD50C38D667B4A88D4. Khớp 28/28 bản lưu với 20 mã trang bị riêng, 44.141 dòng giao dịch, 35 nhiệm vụ mỗi hồ sơ và năm món T7 ở cấp 50. Mỗi bộ Sentinel bốn món áp dụng đúng thưởng mốc 2 và 4, không cộng mốc 6. Lượt a1 chỉ dùng để chẩn đoán vì công cụ kiểm sai tên tệp phụ journal.

Lượt hạ, giao vật phẩm và bằng chứng cầm hoặc mặc là mô phỏng. Chưa kiểm giao diện, ItemStack, PDC, chiến đấu hoặc reconnect trên Paper trong bài này. Mỗi class chỉ có một hành trình được tính, không so sánh sức mạnh class bằng số dư hoặc số lần nâng. Các mô phỏng nhịp farm dưới đây độc lập. RELEASE HOLD.

[Đối chiếu combo và chuỗi năm nhóm trên CombatSkillBridge](COMBO_TRIAL.md)

**Ưu tiên đo giao chiến ở Draconis.** Đây là tầng tốn nhiều phút nhất với cả bốn class theo trung vị từng tầng của hai lộ trình. Sang Aetherion khi đủ điều kiện và hoàn thiện nốt giáp ở đó nhanh hơn trong 345/400 cặp, bằng nhau ở 32 cặp và chậm hơn ở 23 cặp. Chưa nên tăng XP hoặc đổi tỉ lệ rơi. Đợt này chỉ tính sát thương mục tiêu chính của đòn thường.

[So sánh 64 dòng](class-journey.tsv) · [5.600 lượt qua tầng](class-samples.tsv) · [Phân tích sức chịu đòn khi qua cổng](ENTRY_RISK.md) · [Giả định tốc độ cố định trước đây](HUNT_PACE.md)

## Hoàn thiện giáp trước hay sau khi qua Draconis?

A rèn đủ bộ trước từng Guardian. B nâng vũ khí trước, chỉ dời các món giáp chưa đủ nguyên liệu hoặc vàng ở Draconis sang Aetherion. Cả hai tận dụng ghép đá. Mỗi class dùng cùng 100 hạt giống cho hai phương án. Đơn vị là phút đánh thường và chờ sinh quái. Số tiết kiệm tính từ chênh lệch từng cặp, lấy phần tử thứ 50 sau khi sắp xếp.

| Class Human | Vũ khí | A P50 | B P50 | B P90 | B nhanh hơn | Tiết kiệm P50 |
|---|---|---:|---:|---:|---:|---:|
| Vanguard | Greatsword | 1.844,95 | 1.766,76 | 2.259,98 | 86/100 | 56,53 |
| Arcanist | Staff | 2.090,33 | 2.003,25 | 2.543,03 | 87/100 | 66,80 |
| Ranger | Longbow | 1.585,11 | 1.522,01 | 1.932,42 | 86/100 | 46,52 |
| Warden | Tower Mace | 2.059,15 | 1.972,16 | 2.510,29 | 86/100 | 64,15 |

Ở B, 8/100 mẫu mỗi class hoàn tất giáp T7 khi rời Draconis. Sau Aetherion, cả 100/100 đã đủ bộ theo mô phỏng. Giả định hạ được tất cả mục tiêu. Chưa chứng minh người chơi có thể vượt từng Guardian khi giáp chưa hoàn chỉnh.

## Trung vị từng tầng theo B

| Tầng | Vanguard | Arcanist | Ranger | Warden |
|---|---:|---:|---:|---:|
| 1 · Valthera | 35,53 | 37,97 | 31,11 | 36,90 |
| 2 · Sylvaris | 128,26 | 148,88 | 119,71 | 146,50 |
| 3 · Khazrund | 187,81 | 218,11 | 166,61 | 215,53 |
| 4 · Drak’Gor | 263,75 | 298,27 | 227,54 | 292,33 |
| 5 · Noctharis | 327,23 | 366,53 | 278,36 | 360,72 |
| 6 · Draconis | 453,61 | 523,31 | 386,90 | 516,76 |
| 7 · Aetherion | 343,68 | 377,80 | 286,18 | 371,83 |

Không cộng các trung vị từng tầng. Vanguard mất trung bình khoảng 6,20 giây/quái thường ở Valthera theo mẫu trung vị, 11,57 giây ở Draconis và 16,26 giây ở Aetherion. Giả định cũ 6 giây là kịch bản tham khảo. Kỹ năng diện rộng, combo và nhiều mục tiêu có thể giảm mạnh thời gian. Cần so sánh chúng trước khi kết luận class nào yếu.

## Kiểm chứng và giới hạn

- JAR `E0E779629071AFAECB4304335BE5913280A6617DE4DD05CDD1BAF283410A6188`. [Trình đo](../../tools/m4/ClassJourney.java) dùng [kinh tế nhiệm vụ](../../tools/m4/TowerJourney.java), [giáp](../../tools/m4/ArmorJourney.java) và [đồng hồ sinh quái](../../tools/m4/HuntPace.java). Dùng đúng recipe theo class. Cấp 1–50, trang bị Common, không rune hoặc phụ kiện. Trước khi có vũ khí dùng trạng thái UNEQUIPPED của WeaponPowerBridge.
- Tính lại StatManager và EquipmentStatProvider khi đổi trang bị, cấp hoặc tầng. Áp dụng WeaponPowerBridge.resolve và DamageCalculator cho từng loại quái với HP, DEF, RES ở cấp sinh, lấy hệ số ô 1 từ skills.yml. Quay chí mạng riêng, không thay chuỗi rơi đồ. Làm tròn lên số tick cho mỗi chu kỳ BasicAttackRules.cadence, kể cả khoảng chờ sau đòn cuối. Mỗi lần mô phỏng có 9.215.384 quái thường và tinh anh, 113.311.180 đòn. Tất cả đòn đều trúng. Không dùng chiêu khác, né, khống chế hoặc phản ứng của quái.
- Một ô sinh luôn hoạt động, 20 tick/giây, đủ nền. Không tính thời gian di chuyển, giao nhiệm vụ, rèn, hồi phục, chết, chờ boss hoặc tranh bãi. Lượt hạ có tính mini boss và Guardian cho nhiệm vụ và thưởng, thời gian không tính trận boss. Kiểm tra riêng 1 mini boss/tầng ở tầng 1–6 và 2 ở tầng 7, 1 Guardian/tầng. Bài đối chiếu đầu tiên giả định tầng 7 có một mini boss nên đã dừng. Bản hiện tại đếm trực tiếp và so với ValtheraQuests.
- [Kiểm lại ngoại tuyến](../../tools/m4/class_journey.py) chạy hai lần cho dữ liệu từng lượt giống hệt. Số lượt hạ và lượt săn thêm vì giáp của Vanguard tại P50/P90 khớp từng tầng và tổng của [báo cáo giáp](armor-journey.tsv). Trong bảng tổng hợp, floor 8 là tổng hành trình, mode 0 là A và 1 là B. Không có tầng chơi thứ tám trong phép đo.
- Không chạy Paper, Minecraft hoặc thay đổi thông số gameplay trong lượt này. RELEASE HOLD.
