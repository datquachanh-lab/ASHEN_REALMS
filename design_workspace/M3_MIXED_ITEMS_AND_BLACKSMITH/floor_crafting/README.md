# Sổ tay săn nguyên liệu và đá nâng cấp

**Đề xuất mỹ thuật và kinh tế cho M3 · Chưa duyệt thông số · Chưa triển khai M4**

[Mở sổ tay offline](index.html) bằng trình duyệt sau khi tải về. Chọn tầng, mẫu trang bị, nhập số dư hai nguyên liệu tinh luyện, chênh cấp và số lần hạ quái để xem lượng nguyên liệu, xác suất, chi phí và số đá trung bình. Khi đổi tầng, hai số dư trở về 0 vì nguyên liệu khác nhau. Tệp HTML chứa sẵn 21 hình Foundry, không gọi mạng. Hình là sản phẩm tinh luyện và đá hiện hữu. Nguyên liệu thô mới được đặt tên, chưa có model riêng.

## 1. Hai nguồn săn mỗi tầng

Các thế giới, dải cấp và Boss lấy từ [Master Blueprint](../../../MASTER_BLUEPRINT.md) phần thế giới và chiến lợi phẩm. Quái thường, tinh anh và tên bộ dưới đây là phương án thiết kế. Cần đối chiếu catalog mob đã duyệt trước khi gắn ID. Chưa coi tên minh họa là mob đã triển khai.

| Tầng · bộ | Quái thường X → nguyên liệu thô | Quái thường Y → nguyên liệu thô | Sản phẩm A / B trong ví |
|---|---|---|---|
| 1 Valthera · Tiền đồn | Lính gác tro tàn → Vảy thép cháy | Thạch linh rêu → Hạt rêu cổ | Ashen Iron Shard / Mossy Stone Core |
| 2 Sylvaris · Tán ngọc | Hươu cốt rừng sâu → Mảnh gạc hóa thạch | Giáp trùng đầm lầy → Vỏ đồng xanh | Crypt Bone Fragment / Sunken Copper Ingot |
| 3 Khaz Drumm · Lò sâu | Bọ nhựa hang sâu → Túi nhựa hắc ám | Hỏa linh lò rèn → Tim than hồng | Blighted Resin / Ember Cinder |
| 4 Drak’Thar · Vảy rồng | Long tích sương giá → Nanh băng | Thằn lằn hắc thạch → Vảy đá núi lửa | Frostbitten Crystal / Obsidian Plate |
| 5 Fenrir · Nanh bão | Lang thú sấm → Gân tích điện | Thủy thú vực tối → Hạch ngọc sâu | Stormforged Coil / Abyssal Pearl |
| 6 Noctharis · Nhật thực | Bọ hung nhật thực → Cánh đồng nhật thực | Nhện màn đêm → Kén tơ hư ảnh | Solar Brass / Voidtouched Silk |
| 7 Aurelion · Thiên đỉnh | Thiên binh thất lạc → Lông vũ tinh thép | Linh thể thiên quang → Giọt linh quang | Starsteel Alloy / Eternal Aether Heart |

**Chu trình đề xuất.** Mỗi quái thường đủ điều kiện có một lượt nhận 1 X hoặc 1 Y theo loài. Tinh anh cho gói 2 X + 2 Y. Boss cho 4 X + 4 Y. Xác suất gói cùng cấp 100%, sau đó áp dụng hệ số cấp một lần cho cả gói. Phần đá có lượt độc lập. Mỗi hạng quái dùng đúng một bảng, Boss không nhận thêm lượt thường và tinh anh.

Tại Thợ Rèn, 3 X + 1 Y → 1 A và 1 X + 3 Y → 1 B, chỉ dùng nguyên liệu cùng tầng. Đề xuất tinh luyện miễn phí, không RNG, không phân rã ngược. Ví dụ rèn Greatsword T1 ở Valthera cần 4 A + 2 B và 150 vàng. Nếu bắt đầu từ số dư 0, săn 14 vảy thép và 10 hạt rêu. Trừ số A/B đã có trước khi tính lượng thô cần thêm. Thưởng hướng dẫn hiện có 4 A, 2 B và 150 vàng đủ cho Greatsword, không bắt người mới săn lại. Staff, Longbow và Tower Mace lần lượt cần thêm 10, 5, 15 vàng nếu chỉ có khoản thưởng này.

**Công thức theo tầng.** Giữ đủ 18 [công thức gốc](../../../src/main/resources/config/recipes.yml) và các cặp liên tầng. Đề xuất mở thêm lựa chọn A/B địa phương khi đã mở tầng hiện tại và tầng cao nhất của nguyên liệu gốc. Dùng đúng số lượng A, B và vàng của mẫu gốc, không nhân đôi lựa chọn trùng. Ví dụ tại Aurelion, áo Sentinel dùng 4 Starsteel Alloy, 3 Eternal Aether Heart và 160 vàng (15 lông vũ + 13 giọt linh quang khi ví trống). Không rèn thẳng đồ T7. Chỉ số, class, bộ 2/4/6, rarity và mỹ thuật tộc/class hiện tại giữ nguyên. Tên bộ địa phương là nhãn thiết kế trong sổ tay, chưa lưu dấu xuất xứ vào item. Cần duyệt riêng đường thay nguyên liệu vì có thể làm giảm nhu cầu quay lại tầng cũ.

## 2. Đá rơi khi hạ quái

| Tầng | Đá | Thường ×1 | Tinh anh ×1 | Boss đủ điều kiện, 100% cùng cấp | Số quái thường trung bình cho một lần thử / lên bậc |
|---|---|---:|---:|---|---:|
| 1 | T1 | 12% | 45% | The Fallen Guardian ×2 | 16,7 / 19,6 |
| 2 | T2 | 12% | 45% | Ancient Forest Warden ×2 | 25 / 35,6 |
| 3 | T3 | 13% | 48% | The Iron Colossus ×3 | 30,8 / 55,5 |
| 4 | T4 | 14% | 50% | Crimson Dragon Lord ×3 | 35,7 / 86,8 |
| 5 | T5 | 15% | 52% | Ancient Beast King ×4 | 40 / 148 |
| 6 | T6 | 16% | 55% | The Veiled Prophet ×4 | 50 / 277,6 |
| 7 | T6 | 20% | 65% | Celestial Sentinel ×5 | 40 / 222 |

- Đá dùng trực tiếp từ ví. Ví dụ ở Valthera có thể nhận Vảy thép cháy và Đá T1 từ cùng một quái. Lượt đá không thay thế lượt nguyên liệu. Tầng 7 tăng nguồn đá T6 cho lần nâng cuối. Đá T7 không rơi trực tiếp vì hiện chỉ là đầu ra ghép, chưa có bước T8. Cần cảnh báo trước khi chuyển 5 đá T6 sang T7.
- Tỷ lệ trong bảng dành cho nhân vật cùng cấp, không phải tỷ lệ đang chạy. Chênh cấp = cấp nhân vật − cấp quái. Theo Blueprint, +1…+5 nhân 0,70, +6…+10 nhân 0,25, trên +10 nhân 0,05. Đề xuất ưu tiên khoảng −10…−5 nhân 1,10, −4…0 nhân 1 và chặn xác suất tại 100%. Dưới −10 chờ chốt vì điều kiện cấp và chống kéo cấp, sổ tay không tính phần này.
- Công thức dùng [thông số hiện hành](../../../src/main/resources/config/enhancement.yml) và thứ tự kiểm tra trong [TierUpgradeEngine](../../../src/main/java/com/ashenrealms/rpg/crafting/TierUpgradeEngine.java). Với tỷ lệ p và ngưỡng trượt h, lần h+1 được bảo đảm. Từ bộ đếm 0, số lần nâng kỳ vọng bằng tổng (1−p)^j với j từ 0 đến h. Nhân chi phí đá rồi chia xác suất rơi cùng cấp. Không tính vàng kiếm được, tốc độ hạ, ghép 5:1, tồn kho hay các món dùng chung bộ đếm. T6 → T7 trung bình 44,41 đá và khoảng 33.306 vàng, tối đa 88 đá và 66.000 vàng cho một món. Đây là điểm cần đo thời gian thực trước khi chốt tỷ lệ.
- Kiểm mẫu: 50 quái thường + 5 tinh anh + 1 Boss tầng 1 cùng cấp cho kỳ vọng 10,25 đá T1. Nếu chỉ giết 10 quái thường, xác suất không nhận viên nào là 0,88^10 ≈ 27,85%. Bảo hiểm nâng bậc không phải bảo hiểm rơi đá.

## 3. Điều kiện bảo toàn và mốc dừng

- Chia riêng theo người đủ đóng góp hợp lệ, không mặc nhiên trao cho cả party, người AFK hay người đánh cuối. Boss cần lượt tham gia hợp lệ và các điều kiện nhiệm vụ tương ứng. Floor Seal vẫn phụ thuộc chuỗi nhiệm vụ riêng. Không thưởng từ quái triệu hồi phụ, spawn thử, tự giết hay cái chết trùng đã xử lý. Ngưỡng đóng góp cụ thể chưa khóa.
- Đề xuất thưởng trực tiếp vào ví cùng UUID và generation đã ghi nhận khi đủ điều kiện. Hiện thông báo ví sau commit, không vừa rơi stack nhặt được vừa cộng ví. Một mã nhận thưởng bền vững cho mỗi lần chết thực của quái và mỗi đời người nhận, giữ kết quả quay ban đầu để đối soát. Chặn ghi chéo đời, không quay lại khi callback trùng, không thử cấp lại nếu commit mơ hồ. Tinh luyện trừ và cộng cùng transaction. Không khẳng định đã có đường ghi này trong SQLite V4.
- Khi mở M4 cần kiểm người cùng party khác mức đóng góp, trùng event, mất kết nối, ví đầy/tràn, respawn quái, xác nhận lại sau restart và biên chênh cấp. Không sửa RNG nâng bậc, thiết lập production hay schema tại M3.
- [M3-Q04 và P08](../M3_06_OWNER_DECISION_REGISTER.md) giữ chế tạo T1, phần phát thưởng thật thuộc M4. **Dừng trước M4.** Chờ Owner chốt công thức địa phương, xác suất và chính sách thưởng cá nhân. RELEASE HOLD.

## 4. Cách xem và đối chiếu

Chạy `python -B build.py` tại thư mục này với PyYAML để tạo lại sổ tay từ Foundry và YAML. `node verify.cjs` kiểm các phép tính, chuyển tầng, khóa công thức và dữ liệu của 126 tổ hợp bằng DOM tối giản. Mỗi tổ hợp kiểm thêm bốn trạng thái ví gồm đủ cả hai, dư A thiếu B, thiếu A đủ B và ví trống. Không dùng kết quả này thay cho ảnh trình duyệt, gameplay hay đo kinh tế trên server.

Chạy `python -B verify_layout.py` bằng Chrome đã cài hoặc truyền đường dẫn Chrome làm tham số đầu tiên. Kiểm tra HTML trong hồ sơ tạm tại 320, 360 và 1280 px. Mỗi độ rộng kiểm 126 lựa chọn, tên món, độ tràn ngang của các vùng chính và 21 ảnh có chiều rộng nội tại. Bảng đối chiếu cho phép cuộn riêng. Phép đo này chưa xác minh giao diện trong Minecraft.
