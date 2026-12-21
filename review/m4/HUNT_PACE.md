# M4 · Thời gian săn và mốc giáp T7

## Quay lại nâng vũ khí mới ở cấp 50

[7,7 triệu lượt quay bằng Core](FIELD_ROLL.md) · [154 mẫu bãi và cấp](field-roll.tsv)

Ở cấp 50, bãi 6 có xác suất gặp đá cao nhất trong sáu bãi thường của từng tầng. Tại tầng tương ứng, mở `/ashen hunt`, xem viên đá tím để tìm đường. Nếu túi nguyên liệu thiếu đá bậc thấp, có thể so giá ở [Chợ Nexus](AUCTION.md) trước khi quay lại bãi. Lệnh tìm không bảo đảm có người đang bán.

| Đá | Tầng | Xác suất gặp đá mỗi lượt ở bãi 6 | Lượt để có 90% cơ hội rơi ít nhất một lần | Tìm tại Nexus |
|---|---|---:|---:|---|
| T1 | Valthera | 0,325% | 708 | `/ah find stone_t1` |
| T2–T5 | Tầng trùng bậc đá | 0,310% | 742 | Ví dụ `/ah find stone_t2` |
| T6 | Draconis | 2,945% | 78 | `/ah find stone_t6` |
| T6 | Aetherion | 6,200% | 36 | `/ah find stone_t6` |

Tỷ lệ tính bằng FieldSources.stonePercent, cấp cố định, mỗi lần chọn quái độc lập theo bãi. Số lượt làm tròn lên từ log(0,1)/log(1−p). Không tính phần thưởng nhiệm vụ hoặc boss. Đây là mốc gặp đá lần đầu, có thể cần nhiều lần nữa để đủ một công thức. Với đá T6, Aetherion có lợi theo số lần hạ nếu đã mở cổng. Thời gian còn phụ thuộc tốc độ đánh và di chuyển.

**Rủi ro cân bằng.** Trong [400 hành trình đổi vũ khí ở cấp 50](REFORGE.md) với ví rỗng và không có lô bán, riêng T5 lên T6 cần trung vị 4.980 lượt hạ. T6 lên T7 chỉ cần trung vị 543 lượt ở Aetherion. Giữ nguyên tỷ lệ hiện hành.

## Từ lúc vào bãi đến khi quái xuất hiện

[Số liệu từng bãi](rhythm-paper.json) · [Đo trên Paper](probe/RhythmProbe.java) · [Kiểm chứng](../../tools/m4/audit_rhythm.py)

Trên nền thử V4, mỗi tầng có sáu bãi. Chia thành ba đợt, mỗi đợt hai bãi cách nhau hơn 100 khối trên mỗi tầng. Mỗi bãi dùng một vị trí người chơi giả lập tại mốc trung tâm. Gọi `spawnHunts` tại nhịp 100 tick trên Paper 1.21.4 build 232, giữ nguyên RNG. Mỗi lần xét đều đối chiếu vùng, khoảng cách 18–44 khối và UUID của Husk. JAR `D99AFB12229528AB65FBF464221ED08F0783F2F69763AC1E0B0219F8DEF81002`.

| Mốc | Kết quả |
|---|---|
| Lần xét đầu | 42/42 bãi có một quái |
| Sau 12 lần xét, tức 1.100 tick kể từ lần đầu | 23 bãi có 6 quái, 17 có 5, 2 có 4 |
| 100 tick sau khi dọn sạch qua hàm thu hồi của Core | 42/42 bãi có một quái trở lại |
| Sau 5 nhịp bổ sung | 8 bãi có 5 quái, 20 có 4, 14 có 3 |
| Để Core tự thu hồi nhóm cuối | 55/55 quái mất khỏi sổ theo dõi và không còn thực thể hợp lệ sau đúng 1.800 tick kể từ lần đầu Core ghi nhận vắng người |

Trung vị 48 khoảng cách giữa các lần ghi kết quả là 4.998,5 ms, P90 là 5.007 ms. Ở 20 TPS, người đến giữa hai lần xét có thể chờ gần 5 giây trước lần xét đầu. Mẫu không đảm bảo sinh thành công nếu địa hình, mật độ, tải chunk hoặc người chơi khác làm thay đổi điều kiện.

Không có client. Bộ đếm vắng người của Core hoạt động suốt phiên vì vị trí giả chỉ được truyền cho hàm sinh quái. Mỗi đợt đo trước khi dọn ngắn hơn ngưỡng 1.800 tick. Đã kiểm tra thu hồi ở world trống, chưa đo thời gian từ khi một người chơi thật rời bãi. Không có thao tác giết hoặc nhận vật phẩm. 16 bảng SQLite giữ nguyên. Bản trình chạy khi đo được lưu ở `.runtime_sandbox/m4_bossbook/rhythm/run_meadow.py` trước khi bổ sung kiểm tra menu.

[Đối chiếu nhịp đánh của bốn class trên cả bảy tầng](CLASS_JOURNEY.md) · [Sức chịu đòn của Vanguard tại hai bãi đầu tầng 7](ENTRY_RISK.md)

[Mở biểu đồ dưới hai bãi đề xuất](FARM_ROUTE_V4.html#route) · [48 dòng số liệu](hunt-pace.tsv) · [Mô phỏng](../../tools/m4/HuntPace.java) · [Kiểm tra](../../tools/m4/hunt_pace.py)

## Lộ trình đề nghị

Ở Draconis, nâng kiếm trước và dùng đá còn lại cho giáp. Khi đã đạt điều kiện qua cổng, nếu còn thiếu đá T6, cân nhắc sang Aetherion. Tại đó có thể vừa cày cấp vừa kiếm đá. Người chơi cần đủ sức hạ quái tầng 7 khi vẫn mặc một số món T6. Chưa có số đo giao chiến thực tế để xác nhận điều này.

Cả hai cách dùng cùng 100 hạt giống. A hoàn thiện giáp trước từng Guardian. B chỉ dời các món còn thiếu ở tầng 6 sang tầng 7. Ở mốc qua Draconis, 8/100 hành trình B đã đủ giáp T7. Cả 100 đều hoàn thành trước Guardian cuối. Lượt săn thêm dành riêng cho nâng giáp xuất phát từ thiếu đá, không do vàng hay vật liệu T1 trong mẫu này. Không điều chỉnh giá, XP, tỷ lệ rơi hay thời gian sinh quái.

| Giả định hạ một quái thường trung bình | A trung vị / P90 (phút) | B trung vị / P90 (phút) | Trung vị chờ sinh quái của B (phút) |
|---|---:|---:|---:|
| 3 giây | 956 / 1.203 | 897 / 1.028 | 334 |
| 6 giây | 1.237 / 1.598 | 1.140 / 1.332 | 15 |
| 10 giây | 2.037 / 2.635 | 1.870 / 2.187 | 1 |

Ở mốc 6 giây, trung vị Draconis giảm từ 456 xuống 237 phút, Aetherion tăng từ 27 lên 125 phút. Chênh lệch hai trung vị toàn hành trình là 97 phút. Không cộng các trung vị hoặc diễn giải đây là mức tiết kiệm của từng người. Khi dọn quá nhanh, thời gian chờ chiếm tỷ trọng lớn. Cần đo riêng số lần tìm được vị trí hợp lệ và thời gian hạ quái khi có địa hình.

## Giới hạn mô hình

- Dùng [lộ trình kiếm và giáp](ARMOR_JOURNEY.md) và [chỉ số V4](STRENGTH.md) từ JAR SHA-256 `FDC4A2797C63015F5CB8BA70A6C82ECEF86E22E2495395D98039D5350899F75C`. Mỗi trận thường hoặc tinh anh lấy HP ở đúng cấp đã bốc. Thời gian bằng HP chia HP gốc trung bình 12 loài thường của tầng, nhân thời lượng giả định rồi làm tròn lên theo tick. Giả định DPS tăng theo tầng. Không mô phỏng DEF, hiệu ứng, né tránh, hồi phục hay chênh trang bị giữa hai lộ trình.
- Mỗi tầng bắt đầu trống, quy về một ô sinh quái solo liên tục, 20 tick/giây, mỗi 100 tick thử một lần. Đếm cả con đang đánh, áp dụng mật độ và giới hạn từ Core, hạ xong trước nếu trùng tick. Không xóa hàng chờ giữa các bãi. Mọi điểm sinh đều hợp lệ. Chuỗi loài theo mục tiêu nhiệm vụ ở lúc hạ. Chỉ dùng hàng chờ để ước lượng nguồn cung, chưa mô phỏng quái cụ thể còn tồn tại khi chuyển bãi.
- Vẫn tính XP, vàng, đá và nhiệm vụ của boss trong hành trình. Không cộng thời gian chiến đấu với boss, chờ hồi boss, di chuyển, rèn, tử vong hoặc tranh bãi. Không coi là thời gian chơi thực tế.
- `python -B tools/m4/hunt_pace.py` chạy hai lần đối chiếu. Mỗi lần 200 hành trình × 7 tầng × 3 tốc độ. SHA-256 dữ liệu thô LF `1c7ff2f4dad392cba7460743f657694ac5c5c5540a9e9b3e3bf211aeef1bf49d`. P50/P90 lượt hạ khớp bảng cũ cho cả hai chiến lược. TSV dùng floor=8 cho tổng, strategy=0 là A, 1 là B. stoneWait, cashWait, baseWait là tổng số lượt hạ phụ trội trong 100 mẫu.
- Bản đồ HTML sau khi thêm biểu đồ có SHA-256 `e4f34eaaf9ba99d7cb20f0b179b166ea18a6bb9b647229dfad38cf1ff8204532`. Bản ghi strength-paper.json giữ hash bản trước biểu đồ. Không chạy lại Paper hoặc Minecraft. RELEASE HOLD.
