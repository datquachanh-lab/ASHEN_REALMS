# Đổi sang Greatsword ở cấp 50 khi chợ trống

## Tìm đá tại sân mini boss

Trong `/ashen hunt`, viên đá tím chỉ đường săn quái thông thường. Bốn rìu vàng hiển thị tỉ lệ nhận đá cho một lượt hạ solo đủ điều kiện theo cấp người chơi, chưa tính sự kiện. Đọc trạng thái sân và chọn rìu để tìm lối tiếp cận. Không hiểu tỉ lệ này là cơ hội boss xuất hiện.

Ở cấp 50, bốn sân mỗi tầng đều có cùng tỉ lệ trong dữ liệu hiện tại. Tầng 1–5 rơi đá cùng bậc với tầng ở mức 5%. Draconis và Aetherion cùng cho đá T6 với tỉ lệ tương ứng 70% và 100%. [Danh sách 28 sân](mini-stones-50.tsv).

**Kiểm tra townwalk22.** 74/74 tập trung và 1.932/1.932 hồi quy, không bỏ qua. [MiniStoneTest](../../src/test/java/com/ashenrealms/rpg/world/valthera/MiniStoneTest.java) kiểm hai phía ngưỡng quay hợp lệ của 28 loài × 50 cấp. [Đối chiếu văn bản](../../tools/m4/mini_hints.py) kiểm 1.400 nhãn. Các thay đổi Core chỉ đọc dữ liệu trong FieldSources và HuntDirectory.

[Bằng chứng Paper](mini-hints-paper.json) · [Probe](probe/MiniHintProbe.java) · [Trình chạy](../../tools/m4/mini_live.py) · [Đối chiếu](../../tools/m4/audit_mini_live.py)

JAR D58D80DC6070D36DAFBA1951AAB64C17B2E24928F7399E02127A53E032778F80. Paper 1.21.4, bản đồ V4, 700 bảng với 2.800 ô rìu và đường đi từ thành. Đọc lore thực của ItemStack. Mô phỏng vị trí, cấp và hai trạng thái có boss hoặc còn 300 tick. So khớp đủ 56 nhãn cấp 50 với bảng offline. Dừng sạch, DB sau thử cùng SHA-256 với bản đầu. Chưa kiểm client, giao tranh hoặc ghi vật phẩm vào ví. Log tại `.runtime_sandbox/m4_townwalk22/paper-01/fresh/fit.log`. RELEASE HOLD.

## Khi có thể xen kẽ mini boss

Trong 400 cặp cùng kết quả nâng, cách xen kẽ mini boss giảm số lượt hạ trong cả 400 cặp. **Chưa có cơ sở nói thời gian chơi giảm một nửa.** Nếu sân đang hồi hoặc tranh chấp, tiếp tục săn ngoài bãi. Trong `/ashen hunt`, xem rìu vàng để đối chiếu cơ hội rơi đá theo cấp và tình trạng từng sân. Hướng dẫn dành cho người đủ sức hạ solo.

| Chế độ | Trung vị toàn tuyến | P90 | Trung vị riêng T5 → T6 | Số mini boss | Đá từ mini boss | Đá từ tinh anh | Viên ghép |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Bãi thường lẫn tinh anh | 13.278 | 22.567 | 4.980 | 0 | 0 | 11.966 | 0 |
| 1 · Như 0 và ghép | 13.278 | 22.567 | 4.980 | 0 | 0 | 11.965 | 4 |
| 2 · Xen mini boss | 6.846 | 11.410 | 2.419 | 71.022 | 24.402 | 5.642 | 0 |
| 3 · Xen mini boss và ghép | 6.840 | 11.389 | 2.419 | 70.860 | 24.220 | 5.628 | 253 |

Bốn cột cuối cộng trên 400 hành trình mỗi chế độ. Sau 40 quái ở bãi, nếu còn cần săn tại bậc đó, giả sử có thể hạ một mini boss chọn đều trong bốn sân. Phép thử dùng RNG riêng cho mini boss, giữ cùng chuỗi quay bãi và nâng. Ghép từ đá bậc liền dưới dư sau khi nâng, chỉ khi đủ bù toàn bộ phần thiếu và phí của lần thử tiếp. Không nhập thêm đá, không chủ động săn riêng để ghép. Bốn viên ghép ở chế độ 1 chỉ giúp bốn hành trình. Không suy ra ghép vô dụng cho người có đá dự trữ.

Đối chiếu 9.600 bước, trong đó 2.400 bước đối chứng khớp đủ chín cột cũ. Không đo thời gian hồi sân, di chuyển, chết hoặc phí sửa. Không can thiệp xác suất. [Bảng đầy đủ](reforge-mix.tsv) · [Mô phỏng](probe/ReforgeMix.java) · [Chạy](../../tools/m4/reforge_mix.py) · [Đối chiếu](../../tools/m4/audit_reforge_mix.py)

## Mốc so sánh chỉ săn tại bãi

Số quái phải hạ trong 400 hành trình mô phỏng. Mỗi hàng nâng bậc chỉ tính phần tăng thêm. T1 đã nằm trong hàng nâng đầu tiên. Phân vị toàn tuyến tính riêng theo từng hành trình.

| Mốc | Trung vị | P90 | Cao nhất trong mẫu |
|---|---:|---:|---:|
| Có kiếm T1 | 224 | 500 | 1427 |
| T1 → T2 gồm cả rèn T1 | 501 | 1123 | 2197 |
| T2 → T3 | 981 | 2537 | 7837 |
| T3 → T4 | 1541 | 4125 | 11036 |
| T4 → T5 | 2619 | 7066 | 12180 |
| T5 → T6 | 4980 | 14193 | 21919 |
| T6 → T7 | 543 | 1286 | 1615 |
| Từ ví trống đến T7 | 13278 | 22567 | 32469 |

**Điểm nghẽn.** Người chơi đã mở Aetherion vẫn phải săn đá T1–T5 dưới hệ số chênh cấp. Đừng dùng kết quả hành trình đầu game để suy ra chi phí đổi vũ khí cuối game. Nên so sánh với phương án dùng nguyên liệu dự trữ hoặc mua tại Chợ Nexus trước khi quyết định chỉnh tỉ lệ.

Giả định Vanguard cấp 50 đã mở bảy tầng, bắt đầu với 0 vàng, 0 vật liệu, 0 đá và chưa tích lũy bảo hiểm nâng cấp. Chọn bãi 6 ở các tầng 1–5 rồi sang tầng 7 lấy đá T6. Mang số dư sang bước kế. Không mua, ghép, làm nhiệm vụ, nhận thưởng sự kiện hoặc hạ boss. Quay loài, cấp và vật liệu bằng Core, tính vàng theo ValtheraLoot, mô phỏng trừ chi phí và quay nâng theo cấu hình. Giả định luôn hạ được quái và được ghi nhận. Không phải số đo thời gian chơi, giao dịch SQLite hay Paper.

[400 hành trình](reforge.tsv) · [Mã mô phỏng](probe/ReforgeSurvey.java) · [Đối chiếu](../../tools/m4/audit_reforge.py) · [Tỷ lệ theo cấp](FIELD_ROLL.md)

Bản townwalk21. Hai lượt 01–02 dừng khi biên dịch công cụ, lượt 03 có đủ 2.400 bước. SHA-256 TSV 19ecb705ae53b3225ba88ac906fb83759952279b1b7de12b1e9ab9ceb45cf185
