# Valthera · Bản dựng địa hình 01

![Thành Dawnwatch](dawn.png)

[Tổng thể 2.500 × 2.500](relief.png) · [Đường đến sáu bãi](districts.png) · [Thành đêm](dawn-night.png) · [Từ điểm đáp](spawn.png) · [Lò rèn](smith.png) · [Cổng về](south.png) · [Guardian](court.png)

Bản dựng khối ngoại tuyến của tầng 1. Tất cả ảnh do bộ dựng chẩn đoán tạo từ dữ liệu khối. Chưa có ảnh trong game, chưa qua kiểm định mỹ thuật cuối. Đường, dấu cổng và sân có tọa độ. NPC, phản ứng cổng, chiến đấu và quái thuộc Core.

## Hai định dạng của cùng bản dựng

- [Valthera-Frame.zip](Valthera-Frame.zip) chứa 529 mảnh Sponge v3 và bảng tọa độ XYZ. Thể tích X, Z từ −1250 đến 1249, Y từ 42 đến 159. Đầu mỗi mảnh là góc có tọa độ nhỏ nhất. Có không khí. Chỉ dán trong world mới cô lập.
- [Valthera-Regions.zip](Valthera-Regions.zip) chứa 36 tệp Anvil trong floor_01_valthera/region. Không có level.dat, tài khoản, database hay plugin. Chỉ dùng làm dữ liệu địa hình cho bản thử mới, tuyệt đối không giải nén đè vào save. Chưa đo hành vi nạp, ánh sáng, dòng nước, cấu trúc ngoài biên hay block update trên Paper. Tránh dùng chung với bản Sponge trong cùng world.
- Khung thiết kế có vùng ngoại cảnh. Phần chơi theo M4 nằm trong biên ±1000. Đường biên thực tế do server kiểm soát. Bản Anvil có đá và bedrock bổ sung dưới Y42. Phần dư của chunk ở ngoài khung chưa xử lý chuyển tiếp.

## Đối chiếu

| Phép kiểm | Kết quả tĩnh |
|---|---|
| [Mặt cắt và mốc](audit.json) | 165.871 ô có nền và khoảng trống theo bộ lọc, 27 trục đường, marker cổng và Guardian đúng vật liệu |
| [Đọc ngược Anvil](verified.json) | 24.964 chunk. Tên khối và thuộc tính tại 737.500.000 vị trí trong khung trùng dữ liệu nguồn. 171.056.108 vị trí khác air |
| [Bộ dò tuyến của M4](routes.json) | 11/11 đường từ Dawnwatch đến cửa bãi, điểm đứng mini boss và điểm tập hợp Guardian theo hành lang, tránh ô kích hoạt cổng |
| Guardian | Tâm 480,74,480. Hai chỗ viện binh khả dụng tại 473,74,478 và 487,74,478. Chưa gọi boss thật |
| Chỗ sinh quái | Đếm nền 3 × 3 trống ba khối trong đa giác, cách tâm 18–44 khối. Chưa đo tần suất hoặc số quái sống |

| Cấp | Tuyến | Bước theo tuyến đến cửa | Tâm đặt 3 × 3 khả dụng |
|---|---|---:|---:|
| 1–3 | Rừng thông | 218 | 3.556 |
| 1–3 | Phế tích vịnh | 304 | 2.803 |
| 4–6 | Mộ cổ | 520 | 4.866 |
| 4–6 | Bến cảng | 455 | 4.320 |
| 7–8 | Rừng tuyết | 792 | 5.025 |
| 7–8 | Đèo cổ ngữ | 927 | 4.838 |

Các giá trị steps trong audit.json là quãng đi ngắn trên lưới tới tâm. Bảng trên dùng routes.json theo từng mốc bắt buộc tới cửa bãi. Chúng có đích khác nhau.

## Những phần còn thô

Cần phân biệt kiến trúc từng sân rõ hơn, nhất là Guardian, làm mềm đường chuyển tuyết, thêm cảnh quan dọc đường và kiểm chi tiết khi đi bộ. Chưa kiểm chuyển động mob, va chạm, điều kiện spawn thật, hiệu năng nhiều người hoặc thay đổi vật liệu do server. Chưa dùng Skydive. Chưa mở client. RELEASE HOLD.

## Tái tạo bằng thư mục mới

```powershell
$d='.runtime_sandbox/valthera_rebuild01'
python -B -X utf8 tools/m5/valthera.py $d
python -B -X utf8 tools/m5/schematic.py $d "$d/tiles"
python -B -X utf8 tools/m5/floor_audit.py $d final
python -B -X utf8 tools/m5/relief.py $d
python -B -X utf8 tools/m5/anvil.py $d
python -B -X utf8 tools/m5/anvil_verify.py $d
java -Xmx400m tools/m5/Vista.java "$d/final/city" 1280 city
java -Xmx400m tools/m5/Vista.java "$d/final/boss" 1280 boss
```

Dừng nếu bất kỳ bước nào lỗi. Hash của các gói bàn giao nằm trong audit.json và verified.json. Thời gian ghi tệp bên trong ZIP có thể thay đổi khi dựng lại.
