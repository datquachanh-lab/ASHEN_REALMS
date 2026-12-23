# M4 · Giá của một bộ T7 sau khi qua tháp

## Townwalk96 · Đọc tiến độ trong Lò Rèn

Chọn **Nâng bậc** và chọn món đang trang bị. Nút nâng hiển thị vàng, đá hiện có so với chi phí, số lần trượt và mốc bảo đảm. Bộ đếm thuộc **đời nhân vật và bậc đích**. Ví dụ, sau ba lần trượt từ T1 lên T2 trên kiếm, lượt nâng nhẫn T1 lên T2 tiếp theo cũng được bảo đảm nếu giao dịch đủ điều kiện. Thành công đặt lại bộ đếm T2, giữ bộ đếm T3. Không thay đổi giá, tỷ lệ hay cơ chế tiêu đá.

[UpgradeQuote](../../src/main/java/com/ashenrealms/rpg/database/UpgradeQuote.java) chỉ đọc một ảnh chụp SQLite V4 theo chủ, đời, mã món, mẫu, bậc và revision. Dữ liệu chỉ dùng để xem. Khi người chơi đổi lựa chọn hoặc thực hiện giao dịch, phản hồi cũ không được dùng cho lựa chọn mới. Nếu truy vấn thất bại, giao diện giữ thông tin chi phí và tỷ lệ cơ bản, báo chưa đọc được số dư.

- [Kiểm thử offline](quote96-offline.json) dùng [SQLite V4 và TierUpgradeEngine](../../src/test/java/com/ashenrealms/rpg/gui/UpgradeQuoteTest.java) trên hồ sơ tổng hợp. Ba lần hụt trên kiếm rồi nâng nhẫn thành công tiêu đúng 800 vàng và tám đá T1. Bộ đếm T2 về 0, T3 vẫn 1. Thử cả yêu cầu sai chủ, sai đời, sai bậc, revision cũ và đổi A → B → A.
- [Paper 1.21.4](quote96-paper.json) trên bản sao Summit80 với Core 96. [Công cụ kiểm](../../tools/m6/Quote96Probe.java) dựng dữ liệu giả định cho kiếm và nhẫn, sáu bậc đích, ba trạng thái mỗi bậc. Kiểm từng dòng mô tả sau khi đưa vào inventory và tuần tự hóa ItemStack. Không có người chơi, không giao dịch trên Paper. Máy chủ offline không lấy được khóa công khai Yggdrasil. Đã dừng sạch. Chưa kiểm nhấp chuột, độ dài tooltip trên màn hình và luồng cập nhật khi có người chơi thật.

Sổ nhiệm vụ đã có [nhắc đá trước khi qua cổng](QUEST_ROUTE.md#trước-khi-qua-cổng). Chi phí và tỷ lệ rơi trong phép đo dưới đây giữ nguyên.

**Cập nhật sau phép đo.** Đã thêm [cảnh báo giữ đá khi ghép](QUEST_ROUTE.md) vào Lò Rèn. Chưa đo được mức giảm thời gian săn do người chơi đọc cảnh báo.

[Hành trình xuất phát](ARSENAL.md) · [Chi phí và biên nhận](arsenal-costs.json) · [Ghép đá và săn bổ sung](arsenal-finish.json)

**Kết quả ngoại tuyến.** Bốn nhân vật Human cấp 50 đều kết thúc với bảy món T7 đúng slot, hai vũ khí dự phòng T1, đủ chín instance đúng chủ và generation 1. Mỗi hồ sơ bắt đầu từ bản sao SQLite V4 sau khi đã hoàn thành bảy tầng. Nhân vật đã có vũ khí chính T7. Đo riêng trường hợp trì hoãn rèn giáp và phụ kiện tới cuối hành trình. Đây là một mẫu mỗi lớp, không đại diện cho tốc độ chơi thực hoặc khác biệt sức mạnh giữa lớp.

## 1. Tiêu đá sẵn có

Mỗi hồ sơ rèn bốn món giáp hết 500 vàng, nhẫn và bùa hết 250 vàng. Nâng luân phiên từng món, mỗi vòng thử một lần cho mỗi món đủ điều kiện, giữ lại 630 vàng cho sửa chữa. Chưa ghép đá hoặc săn thêm. Mọi nhân vật đều dừng do thiếu đá trước khi chạm mức vàng dự phòng.

| Lớp | Vàng ban đầu | Nâng giáp | Nâng phụ kiện | Vàng còn | Món chưa T7 |
|---|---:|---:|---:|---:|---|
| Vanguard | 563.155 | 102.100 | 56.800 | 403.505 | Mũ T4, áo T5 |
| Arcanist | 507.216 | 156.900 | 65.900 | 283.666 | Bùa T6 |
| Ranger | 549.500 | 190.000 | 53.900 | 304.850 | Giày và bùa T5 |
| Warden | 494.189 | 141.600 | 43.300 | 308.539 | Quần và nhẫn T5 |

Tổng cộng 310 lượt nâng, gồm cả lần hụt. Đính chính Townwalk96 theo TierUpgradeEngine và PityRepository. Mỗi món có lịch sử revision riêng, nhưng số lần trượt dùng chung theo đời nhân vật và bậc đích. Giữ nguyên số liệu đo cũ.

## 2. Hai nhánh sửa chữa từ cùng trạng thái

Mỗi nhân vật tách thành hai bản sao, mỗi bản gửi ba yêu cầu tử trận riêng, mô phỏng đủ bằng chứng đang giữ bảy món, giữ túi đồ. Dùng DeathDurability và EquipmentRepairService thực, không kích hoạt listener Paper hoặc trừ XP. Mỗi yêu cầu tử trận và sửa chữa được gửi lại bằng chính token hoặc mã giao dịch đó để kiểm tra xử lý lặp.

| Lịch sửa | Hao mòn cộng dồn | Lần sửa tính phí | Phí mỗi món mỗi lần | Tổng vàng mỗi nhân vật |
|---|---:|---:|---:|---:|
| Ngay sau mỗi lần chết | 210 | 21 | 30 | 630 |
| Một lần sau ba lần chết | 210 | 7 | 70 | 490 |

Mỗi lần mất 10 điểm trên mỗi món, gồm cả nhẫn và bùa đang đeo. Hai vũ khí dự phòng giữ nguyên. Phí cơ bản 10 vàng mỗi thao tác cộng 2 vàng mỗi điểm hồi. Chênh 140 vàng do tiết kiệm 14 khoản phí cơ bản. Cả tám bản sao khôi phục đầy độ bền, giữ slot sau mở lại, đúng 24 biên nhận tử trận cha, 168 biên nhận con và 112 giao dịch sửa. Không suy rộng sang mất kết nối, vật rơi hay PDC thật.

## 3. Hoàn tất bảy món

Chỉ tiếp tục nhánh sửa một lần. Ưu tiên hoàn thành bậc thấp trước, ghép đệ quy 5 lấy 1 với phí 100 vàng khi có thể. Chỉ săn khi tổng số đá có thể ghép vẫn chưa đủ. Chọn bãi bằng FieldSources từ tâm thành ở cấp 50, đá T6 săn tại Aetherion. Mỗi lượt hạ là một lần chọn quái ngẫu nhiên trong bãi và quyết toán qua ValtheraLoot. Không cấp bù. Không tính thời gian di chuyển hoặc chi phí chiến đấu ngoài ba lần tử trận đã thử.

| Lớp | Lượt hạ thêm | Vàng săn | Ghép | Lượt nâng | Vàng nâng | Vàng cuối |
|---|---:|---:|---:|---:|---:|---:|
| Vanguard | 5.744 | 14.647 | 26 | 25 | 114.000 | 301.062 |
| Arcanist | 507 | 56.680 | 20 | 5 | 30.000 | 307.856 |
| Ranger | 4.041 | 43.873 | 44 | 8 | 36.000 | 307.833 |
| Warden | 2.249 | 74.088 | 27 | 12 | 63.000 | 316.437 |

**Điểm nghẽn.** 11.119 trong 12.541 lượt hạ thêm (88,7%) diễn ra ở tầng 4–5 để kiếm đá T4–T5. Bãi 6 của hai tầng có xác suất dự báo 0,31% mỗi lượt hạ ở cấp 50. Khi cao hơn quái ít nhất 11 cấp, hệ số loot trong valthera.yml chỉ còn 0,05. Bãi 6 Aetherion dự báo 6,2% cho đá T6. Các tỷ lệ là ước tính theo cơ cấu quái, không phải tần số quan sát. Tổng tiền còn 1.233.188 vàng trên 2.486.248 vàng nhận từ đầu, khoảng 49,6%. Chưa tính những mục chi khác như Rune hay giao dịch người chơi.

**Đề xuất trước khi đổi cân bằng.** Thêm cảnh báo tại Lò Rèn khi nguyên liệu ghép vẫn cần cho món đang đeo. Gợi ý ưu tiên mốc vũ khí nhiệm vụ, sau đó nâng giáp và phụ kiện còn thiếu trước khi rời tầng. So sánh với lối trì hoãn trên cùng bộ mẫu trước khi chốt P05–P08. Chưa đổi công thức, tỷ lệ hoặc giá.

## Bằng chứng

- [Cấp trang bị và sửa](probe/ArsenalCosts.java) · [Tạo nhánh](../../tools/m4/arsenal_costs.py) · [Đối chiếu từng liên kết receipt, số dư và revision](../../tools/m4/audit_costs.py)
- [Hoàn tất T7](probe/ArsenalFinish.java) · [Bản sao sau sửa](../../tools/m4/arsenal_finish.py) · [Đối chiếu chi phí và ledger](../../tools/m4/audit_finish.py)
- Tại `.runtime_sandbox/m4_townwalk09`, hai lượt thăm dò costs-01 và finish-01 dừng vì hàm row() của fixture dùng UUID khởi tạo ngẫu nhiên. Đã giữ log, dùng UUID của hồ sơ đã sao chép trong công cụ đo rồi tạo nhánh độc lập costs-02 và finish-02. Đọc lại database ở chế độ bất biến sau đóng. Kiểm SHA-256 của bản gốc, toàn bộ ledger cũ, số dư, revision, owner, slot và instance. Kết quả không chứng minh người chơi đã thực sự đánh quái hoặc có thể thao tác GUI trên client.

**RELEASE HOLD.**
