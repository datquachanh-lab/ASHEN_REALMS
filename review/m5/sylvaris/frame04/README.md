# Sylvaris · Aethelgard và sáu bãi săn

[Mở bản đồ tương tác](index.html) · [Tải trọn bộ rồi giải nén](Sylvaris-Atlas.zip) · [36 region](Sylvaris-Regions.zip) · [529 mảnh Sponge v3](Sylvaris-Frame.zip)

![Sân Ancient Forest Warden nhìn từ điểm tập kết](warden.png)

Tầng 2 là world riêng floor_02_sylvaris. Thành ở (0,70,0), cổng về (0,70,84), điểm tập kết (0,72,842). Khung 2.500 × 2.500, X và Z từ −1250 đến 1249, Y 42…159. Chỉ dùng một cách nhập trên world thử trống. Region không kèm level.dat, người chơi, NPC, Core hoặc logic chuyển tầng. Với schematic, dùng [min_xyz từng mảnh](tiles.json), offset nội bộ bằng 0. Không ghi đè save đang chơi.

## Thứ tự khám phá

| Bãi | Cấp | Tâm X, Z | Khoảng trống | Số tâm ứng viên | Tinh anh cấu hình | Quan sát |
|---|---|---|---|---:|---:|---:|
| [Trảng đom đóm](zone1.png) | 9–11 | 70, −228 | 5×5×4 | 3.483 | 2% | 0/50 |
| [Tán hoa](zone2.png) | 9–11 | 224, −72 | 7×7×3 | 2.498 | 3% | 1/50 |
| [Đầm bào tử](zone3.png) | 12–14 | 350, 178 | 3×3×4 | 4.799 | 4% | 0/50 |
| [Lạch rễ](zone4.png) | 12–14 | −297, 271 | 5×5×4 | 4.963 | 4% | 1/50 |
| [Rừng thiêng](zone5.png) | 15–16 | −190, −619 | 3×3×4 | 5.072 | 5% | 1/50 |
| [Hốc cây mục](zone6.png) | 15–16 | 581, −358 | 5×5×3 | 4.780 | 6% | 3/50 |

Mỗi cặp bãi cho hai hướng farm cùng cấp. [Shellback](B1.png), [Archdruid Queen](B2.png), [Hydra](B3.png) và [Stag Lord](B4.png) có sân riêng. Hình chạm, cây và tượng là địa hình cố định. Model quái di động do Core và bộ hiển thị quản lý.

## Kiểm định

- [Anvil](verified.json). Đọc lại 24.964 chunk, so 737.500.000 vị trí với dữ liệu thiết kế. 202.210.804 khối khác không khí. Đọc độc lập từng biome trong 24 section mỗi chunk. Đã sửa bộ xuất gán nhầm rừng lạnh, 66 điểm ghép cao độ quanh thành và vòm cổng bị vùng bảo vệ che mất. Chân bốn tượng được lùi 30 khối để không xâm phạm khoảng trống sân. Không sử dụng bản xuất cũ.
- [Đường đi trước Paper](sylvaris-qa.json) và [sau shutdown](paper.json) khớp 65 tuyến giữa điểm đến, 6 lối từ cổng bãi vào tâm, 3 lối NPC và đường cổng về. Kiểm hai cánh Guardian. Tâm sinh tiềm năng đếm trên đa giác raster trong vòng 18–44 khối, có chồng lấn.
- Paper 1.21.4 build 232 localhost, bản sao M4. 175.510 lần kiểm tại 1.186 chunk, 0 lệch. Có lỗi lấy public key Yggdrasil do môi trường offline. [Dữ liệu sinh](spawns.tsv) dùng chỉ số bãi 0–5, mỗi bãi lượt 0–4 kiểm riêng 5 model, lượt 5–54 dùng vị trí người xem mô phỏng và thực thể thật. 300/300 lượt ngẫu nhiên sinh đúng roster, cấp và khoảng cách. Không suy tỉ lệ dài hạn từ 6 tinh anh.
- Ảnh Vista dựng từ khối theo [vị trí camera](cameras.json), có xấp xỉ vật liệu và ánh sáng. Đã thử chuyển 14 điểm, 28 ảnh và liên kết bằng Node với DOM tối giản. Chưa thử trình duyệt thật, Skydive, client, tải 100 người, đánh boss hay dịch chuyển qua cổng trên bản này. RELEASE HOLD.

## SHA-256

```
04074598d4455c33bbf8dfadded73b7674153839bab614629de365994cb75e8a  Sylvaris-Regions.zip
1ae8af46d9bab0b7047ba7fbbdc79ee197f67e09aea664468fa9d84f78b75844  Sylvaris-Frame.zip
```
