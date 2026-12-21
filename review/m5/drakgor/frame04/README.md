# Drak’Gor · Hai bờ Huyết Giác

[Bản đồ 17 góc](index.html) · [Bộ ZIP](Drak’Gor-Atlas.zip) · [36 region](Drak’Gor-Regions.zip) · [529 mảnh Sponge v3](Drak’Gor-Frame.zip)

![Trại nhìn về phía cổng](court.png)

Từ sân trống chiến ở (0,66,0), đi về nam qua [cầu](span.png) đến cổng (0,66,84). Xưởng xương ở phía đông, trướng thủ lĩnh phía tây. Năm lối lên từ sông có tọa độ bậc trên và hướng đi xuống trong [features.json](features.json). Lối cạnh cầu chính ở X14, Z59. Cấu trúc cột đất nung dựa vào địa hình [Eroded Badlands](https://help.minecraft.net/hc/en-us/articles/360046470431-Minecraft-Types-of-Biomes) của Minecraft, tham khảo ngày 21/12/2026 theo máy phát triển. Địa hình, tượng và công trình tự dựng.

| Bãi | Cấp | Tâm X, Z | Tinh anh trong 50 lần |
|---|---|---|---:|
| [Cồn bọ cạp](zone1.png) | 24–26 | −218,102 | 1 |
| [Đồi hóa thạch](zone2.png) | 24–26 | 192,−145 | 1 |
| [Khe xương](zone3.png) | 27–28 | −369,259 | 0 |
| [Trại săn](zone4.png) | 27–28 | 352,−266 | 5 |
| [Đất tế](zone5.png) | 29–30 | −550,451 | 4 |
| [Vách máu](zone6.png) | 29–30 | 510,−440 | 3 |

## Kiểm chứng

- [Anvil](verified.json) khớp 737.500.000 ô trong 24.964 chunk. [Schematic](tiles.json) đọc lại đủ 529 mảnh. 170.038 ô bảo vệ không có vật chắn. Nền bùn nén ở bản nháp không được bộ kiểm sân Guardian xác nhận nên đã đổi nền và họa tiết sân trước khi chạy Paper.
- [Paper localhost](paper.json) kiểm 171.240 điểm trên 1.166 chunk, 0 sai lệch. [Sau lưu](drak’gor-qa.json) đối chiếu lại 75 tuyến, vùng tập kết và hai cánh sân Primal Behemoth, sáu bãi và năm cầu thang. Mỗi thang kiểm nền và ba ô trên đầu của 18 hàng rộng ba khối cùng điểm tiếp nước. Chưa đánh giá người chơi bơi lên thật.
- [300/300 lần sinh](spawns.tsv) với người xem mô phỏng và 30 lần chỉ định loài. Lỗi tải khóa Yggdrasil trên localhost cô lập. Nhật ký `.runtime_sandbox/m4_drakgor_frame04/paper.log`. Đã lưu và dừng. Ảnh Vista là bản dựng khối với ánh sáng mô phỏng. Chưa kiểm client hoặc tải.
- Nhập một định dạng vào world trống floor_04_drakgor. Schematic dùng min_xyz, offset bằng 0. Region không kèm level.dat, NPC hoặc Core. Không ghi đè save thật. RELEASE HOLD.

SHA-256 bộ Atlas `7D9C7867B594036774742E06E417B48ECF5A56B24F95B6E40C4AA4C70231AAA9`.
