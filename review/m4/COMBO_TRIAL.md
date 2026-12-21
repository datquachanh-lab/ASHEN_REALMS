# M4 · Khi nào nên mở giao tranh bằng chiêu cuối?

**Đề xuất giữ nguyên chỉ số.** Nếu đang đi săn liên tiếp, cần xem cả lượng tài nguyên còn lại sau từng nhóm. Trong bài đo Arcanist ở Draconis, mở bằng Meteor Fall hạ ba Ash Cobra trong 4,35 giây ở nhóm đầu. Đến nhóm thứ năm, trung vị là 44,80 giây. Với Warden ở Aetherion, ưu tiên chiêu cuối làm cả năm nhóm chậm hơn 4,50 giây theo chênh lệch hai trung vị.

[So sánh hồi thụ động và nghỉ giữa nhóm](RECOVERY_SERIES.md) · [112 so sánh](combo-summary.tsv) · [1.680 trận riêng](combo-trial.tsv) · [84 so sánh chuỗi](combo-series.tsv) · [2.100 lượt theo nhóm](combo-waves.tsv) · [Mã đo](../../tools/m4/ComboTrial.java) · [Kiểm tra](../../tools/m4/combo_trial.py)

## Draconis, cấp 45, bộ T6

Trung vị giây đánh ba Ash Cobra mỗi nhóm, cộng thời gian giao chiến của năm nhóm rồi lấy trung vị trên năm hạt giống. Loại thời gian nghỉ cố định giữa nhóm. Cột cuối đếm số nhóm có dùng ít nhất một chiêu tốn tài nguyên trong 25 nhóm khi ưu tiên ô 7. Một chuỗi có 5 nhóm.

| Class | Chỉ đòn thường | Combo | Ưu tiên ô 7 | Nhóm đầu → cuối khi ưu tiên ô 7 | Có dùng chiêu |
|---|---:|---:|---:|---:|---:|
| Vanguard | 106,25 | 96,95 | 95,65 | 11,50 → 21,25 | 7/25 |
| Arcanist | 221,60 | 155,40 | 146,95 | 4,35 → 44,80 | 15/25 |
| Ranger | 166,50 | 141,00 | 131,50 | 9,25 → 32,25 | 22/25 |
| Warden | 215,20 | 136,25 | 116,05 | 13,30 → 32,80 | 25/25 |

Vanguard ở hạt giống 0 bắt đầu với 220,12 STA, dùng 169 ở nhóm đầu, dùng thêm 30 ở nhóm hai. Từ nhóm ba chỉ dùng ô 1, giữ 21,12 STA. Không suy ra người chơi thật luôn hết tài nguyên ở cùng thời điểm.

## Kiểm tra chéo bảy tầng

- Với thanh tài nguyên đầy, combo không ô 7 nhanh hơn chỉ đòn thường ở 112/112 so sánh trung vị. Thêm ưu tiên ô 7 nhanh hơn combo ở 102/112. Mỗi so sánh dùng cùng class, tầng, loài và kích cỡ nhóm, 5 hạt giống. Cả bộ 1.680 trận phát sinh 54.097 lượt tung chiêu và đòn thường đã xác nhận, 71.885 báo cáo va chạm.
- Trong chuỗi, ba trường hợp ưu tiên ô 7 chậm hơn theo trung vị. Arcanist tầng 1 tăng từ 44,50 lên 52,75 giây, tầng 3 từ 50,95 lên 62,40. Cả hai cách đều chỉ còn đánh thường ở nhóm cuối trong 5/5 mẫu tại hai tầng này. Warden tầng 7 tăng từ 176,95 lên 181,45, vẫn dùng được Purifying Wave ở nhóm cuối. Cùng hạt giống có thể tiêu thụ số lần quay chí mạng khác nhau. Chưa tách được tác động riêng của từng yếu tố.
- Ở từng tầng, chọn loài thường đầu tiên của bãi 5 và tinh anh của bãi đó, cấp cao nhất của bãi. Mỗi trận riêng có một hoặc ba mục tiêu cùng loài. Ba tinh anh là tình huống thử sát thương, không đại diện xác suất xuất hiện. Các chuỗi chỉ dùng ba quái thường mỗi nhóm. 420 trận mở màn góp mặt ở cả hai bảng, không cộng hai tổng thành số trận độc lập.

## Phương pháp

Nhân vật Human, cấp 8/16/23/30/37/45/50, vũ khí đầu class và bốn món giáp Common cùng tier với tầng. Dùng Greatsword, Staff, Longbow và Tower Mace. Không phụ kiện, rune hay kỹ năng tộc. Mỗi tick thử lần lượt tới khi Core nhận một lệnh. Mode 0 chỉ ô 1. Mode 1 ưu tiên Vanguard 2→3, Arcanist 2→3→4, Ranger 4→2→3, Warden 4, sau đó dùng ô 1. Mode 2 thử ô 7 trước danh sách này mỗi khi có thể. Không mô phỏng phản đòn hoặc vai trò hỗ trợ đồng đội.

Dùng BridgeFixture và KitFixture từ cùng bản dựng với CombatSkillBridge, CastArbiter, WeaponPowerBridge, StatManager, ResourceManager và NonPlayerCombatRegistry. Đầu vào tiếp xúc đứng yên, khoảng cách 1,4 khối, luôn có đường nhìn. Mọi mục tiêu sống đều được đưa vào tập ứng viên. Core chọn giới hạn mục tiêu, tính chiêu nhiều nhịp, Poise, sát thương, chí mạng, hiệu ứng và tài nguyên. Không có AI đánh trả, địa hình, trượt mục tiêu, vật cản, mô phỏng quái bị đẩy khỏi vùng hoặc thao tác client. 20 tick/giây. Đo từ lúc bắt đầu đến khi hết mục tiêu sống. Nếu còn vận chiêu, chờ phân xử xong trước khi chốt chi phí.

Trong một chuỗi giữ nguyên phiên, tài nguyên, hiệu ứng và hồi chiêu. Chờ 300 tick sau khi phân xử, thay mục tiêu bằng ID mới. Cấu hình mặc định và sandbox m4_trail_walk đều tắt progression.passive-recovery. Hoàn tài nguyên từ nội tại vẫn do Core xử lý. mpCost và staCost là tổng trước hoàn. Đối chiếu tổng HP đã trừ với HP từng nhóm, ID tác động không lặp, không còn khoản giữ chỗ, tài nguyên cuối nhóm khớp đầu nhóm sau. Bảng chuỗi ghi trung vị tổng chi phí.

Chạy hai lần với JAR E0E779629071AFAECB4304335BE5913280A6617DE4DD05CDD1BAF283410A6188, hai tệp thô trùng từng byte. Kiểm lại bằng `python -B tools/m4/combo_trial.py` từ gốc worktree. Chưa chạy Paper hoặc Minecraft trong phép đo này. Không lấy các số này thay thời gian thực của [hành trình bảy tầng](CLASS_JOURNEY.md). RELEASE HOLD.
