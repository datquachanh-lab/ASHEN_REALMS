# Valthera và sáu tầng trên · Khoảng cách giữa các nhóm quái

**Giữ lối đi ngắn giữa các nhóm ở Valthera.** Chưa có cơ sở buộc người chơi chờ 15 giây. Trong cả 56 cặp dùng kỹ năng ở cấu hình hiện tại (tắt hồi thụ động), kéo dài nghỉ từ 2 lên 15 giây không tiết kiệm đủ thời gian giao chiến để bù 52 giây chờ thêm. Khi thử bật hồi, chỉ Arcanist ở tầng 5–7 có 5 cặp vượt ngưỡng này. Nên giữ chỗ nghỉ tùy chọn ngoài đường đánh chính ở các tầng đó. Chưa đổi bản đồ, config hay chỉ số.

## Tầng 1 · Bãi 5, cấp 8

Mỗi chuỗi đánh 5 nhóm, mỗi nhóm 3 valthera_ash_boar, 176 HP/con. Ưu tiên ô 7 rồi đến các chiêu theo lớp. Trung vị giây giao chiến trên 5 hạt giống. Hai cột cuối cộng bốn khoảng nghỉ cố định khi có hồi, chưa cộng thời gian chờ kết thúc vận chiêu sau đòn kết liễu, di chuyển hoặc tìm mục tiêu.

| Lớp | Tắt, nghỉ 2 s | Bật, nghỉ 2 s | Tắt, nghỉ 15 s | Bật, nghỉ 15 s | Bật + 8 s nghỉ | Bật + 60 s nghỉ |
|---|---:|---:|---:|---:|---:|---:|
| Vanguard | 43,60 | 32,15 | 42,20 | 28,10 | 40,15 | 88,10 |
| Arcanist | 63,25 | 51,20 | 52,75 | 17,40 | 59,20 | 77,40 |
| Ranger | 65,75 | 41,75 | 64,40 | 28,95 | 49,75 | 88,95 |
| Warden | 57,00 | 57,00 | 47,95 | 47,95 | 65,00 | 107,95 |

Ở Draconis, cùng cách đánh của Arcanist khi bật hồi cho 129,65 + 8 = 137,65 giây và 44,35 + 60 = 104,35 giây. Chênh lệch 33,30 giây đã tính nghỉ. Không dùng ví dụ này để tăng thời gian hồi sinh quái toàn tháp.

## Cách kiểm

[168 cặp đối chiếu](recovery-series.tsv) · [8.400 lượt](recovery-waves.tsv) · [Trang bị, thứ tự kỹ năng và giới hạn](COMBO_TRIAL.md) · [Trình chạy](../../tools/m4/recovery_series.py) · [Chuỗi](../../tools/m4/RecoverySeries.java) · [Nhịp hồi](../../tools/m4/RecoveryDriver.java)

- 7 tầng × 4 lớp Human × 3 cách đánh × 5 hạt giống × 2 khoảng nghỉ × 2 trạng thái hồi = 1.680 chuỗi. Mỗi chuỗi bắt đầu đầy tài nguyên và giữ cùng phiên qua năm nhóm. Dùng loài thường đầu tiên của bãi 5, quái đứng yên và không đánh trả. Không tính AI, đường đi, tốc độ sinh hay tranh bãi. Kết quả offline, chưa kiểm Paper hoặc client.
- Dùng JAR E0E779629071AFAECB4304335BE5913280A6617DE4DD05CDD1BAF283410A6188. Thay duy nhất cách khởi tạo ResourceManager trong bản sao BridgeFixture tạm. Mỗi lượt chạy có SQLite V4 tạm mới, xác minh 1.680 hồ sơ đời 1, nhận tài nguyên qua custody và kiểm tra toàn vẹn SQLite khi đóng. Chỉ nhánh bật gọi RecoveryPulses sau mỗi bước 50 ms. Trình đo chuyển sự kiện gây sát thương và dùng thời gian mô phỏng. Chưa kiểm thứ tự sự kiện thực tế của Paper.
- Hai lần chạy trùng đầu ra từng byte. Nhánh tắt nghỉ 300 tick khớp toàn bộ 2.100 dòng gốc. Đánh thường khớp ở cả bốn tổ hợp. Khi dùng kỹ năng, bật hồi rút ngắn trung vị chiến đấu ở 44/56 cặp nghỉ 2 giây và 45/56 cặp nghỉ 15 giây, các cặp còn lại bằng nhau.
- pause trong bảng thô tính theo tick. mpGain và staGain là tổng hồi thụ động **cả chuỗi**, lặp trên 5 dòng, chỉ lấy một lần. mpCost và staCost tính riêng mỗi nhóm trước hoàn. saved_s là chênh lệch hai trung vị cùng khoảng nghỉ. Kiểm tra mức trần, khoản giữ chỗ, chi phí và tổng sát thương. Chạy lại bằng `python -B tools/m4/recovery_series.py` tại gốc worktree.

RELEASE HOLD.
