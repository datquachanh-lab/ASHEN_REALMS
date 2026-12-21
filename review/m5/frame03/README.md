# Valthera · Tầng 1 từ thành đến đèo cổ ngữ

[Địa hình](relief.png) · [Các khu](districts.png) · [36 tệp region](Valthera-Regions.zip) · [529 mảnh .schem](Valthera-Frame.zip) · [Quy trình dựng tầng](../../../.agents/skills/ashen-floor-builder/SKILL.md)

![Thành Dawnwatch](dawn.png)

Tâm thành (95, 66, 175). Cổng về (95, 66, 212). Khung X và Z từ −1250 đến 1249, Y từ 42 đến 159. Dựng ảnh trực tiếp từ dữ liệu khối bằng Vista, có xấp xỉ vật liệu và ánh sáng. Chưa có ảnh client hoặc Skydive. Bản dựng để duyệt, chưa phát hành.

| Lộ trình | Bãi thứ nhất | Bãi thứ hai | Tinh anh quan sát được theo bãi |
|---|---|---|---|
| Cấp 1–3 | [Rừng thông](zone1.png) | [Phế tích vịnh](zone2.png) | 0/50 và 3/50 |
| Cấp 4–6 | [Mộ cổ](zone3.png) | [Bến cảng](zone4.png) | 2/50 và 0/50 |
| Cấp 7–8 | [Rừng tuyết](zone5.png) | [Đèo cổ ngữ](zone6.png) | 3/50 và 1/50 |

[Thợ rèn](forge.png) · [Nhiệm vụ](commission.png) · [Thương nhân](merchant.png) · [Kho](vault.png) · [Guardian ban đêm](sentinel-night.png)

## Đối soát

- [Bản thiết kế](audit.json) và [kết quả đọc lại Anvil](verified.json). 24.964 chunk, 737.500.000 vị trí trong khung, 170.672.901 khối khác không khí. [Đường trước khi lưu](routes.json) và [đường tới các công trình](approaches.json).
- [Paper 1.21.4 build 232](paper.json) trên bản sao localhost. FrameSurvey đối chiếu 166.613 điểm trong 1.096 chunk, 0 sai lệch. Có lỗi lấy public key Yggdrasil trong môi trường offline. Không thử xác thực online.
- [330 lần sinh](spawns.tsv). Chỉ số bãi 0–5. Lượt 0–4 mỗi bãi kiểm trực tiếp năm loại. Lượt 5–54 kiểm 50 lần chọn ngẫu nhiên với vị trí người xem mô phỏng tại tâm, mật độ 100%. Thực thể Paper thật, 300/300 lượt đúng danh sách và cấp, 9 tinh anh. Chưa xác nhận tỉ lệ dài hạn, loot, tải 100 người hoặc hình ảnh model trên client.
- Sau shutdown sạch, tools/m5/hunt_report.py đọc lại 65 tuyến và đường về, sáu lối tới điểm mốc, bốn lối vào nhà dịch vụ, hai cánh sân Guardian và sáu vị trí NPC. Waystone ngay tâm nên đường dài 0. Với NPC, đối chiếu nền và ba ô trống theo đường [đã đo va chạm bản 02](../frame02/plaza.tsv). Chưa đo lại hình va chạm trực tiếp bản 03. Không suy ra AI hay người chơi đi được mọi hướng.
- Hai ZIP là hai cách dùng cùng địa hình. Chỉ mở region trong bản sao world trống đã dừng. ZIP không kèm level.dat, plugin, nhân vật hay dữ liệu sản xuất. Không chép đè save. Dùng .schem để sửa cục bộ theo tọa độ từng mảnh. Xem [hướng dẫn công cụ](../README.md).

SHA-256
```
51716c7403d257827099eba4eaf112329e7cac69b5a2229ad431367d0084eb44  Valthera-Regions.zip
c994e5c00a7015123e1268e23d35aae79103915da7cc875b6b90054090ac456c  Valthera-Frame.zip
```
