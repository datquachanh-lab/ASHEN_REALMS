# Valthera · Thông số chiến đấu hiện hành

Với 18 loài dưới đây, Poise và tốc độ đi/chạy lấy từ thiết kế chuyển động đã khóa. Hai cột đó thay thế số thử trong [bảng cân bằng trước](BALANCE.md). HP, ATK, DEF, RES và phần thưởng giữ nguyên. Đơn vị tốc độ là thuộc tính di chuyển của Paper. Tốc độ chạy là mục tiêu của bộ tìm đường, chưa đo quãng đường thực tế.

| Loài | HP | ATK | DEF | RES | Poise cũ → mới | Đi / chạy | Phát hiện / giới hạn truy đuổi (khối) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ashen Wolf | 130 | 13 | 7 | 6 | 52 → 35 | 0.24 / 0.38 | 14 / 28 |
| Starving Brigand | 145 | 17 | 8 | 7 | 59 → 30 | 0.22 / 0.34 | 14 / 26 |
| Fallen Militia | 155 | 13 | 12 | 6 | 74 → 45 | 0.20 / 0.30 | 14 / 26 |
| Ash Boar | 160 | 14 | 9 | 5 | 72 → 55 | 0.22 / 0.37 | 13 / 26 |
| Moss Crawler | 170 | 11 | 9 | 8 | 80 → 60 | 0.18 / 0.28 | 12 / 22 |
| Timber Bear | 175 | 15 | 9 | 8 | 85 → 70 | 0.20 / 0.34 | 14 / 28 |
| Scavenger Crow | 105 | 15 | 4 | 10 | 36 → 20 | 0.28 / 0.42 | 16 / 30 |
| Rotting Hound | 130 | 14 | 7 | 6 | 50 → 28 | 0.25 / 0.39 | 14 / 26 |
| Hollow Archer | 110 | 16 | 6 | 5 | 39 → 28 | 0.22 / 0.32 | 18 / 30 |
| Pebble Golem | 185 | 12 | 15 | 5 | 95 → 75 | 0.17 / 0.25 | 12 / 22 |
| Ash Cultist | 115 | 17 | 5 | 12 | 43 → 26 | 0.20 / 0.30 | 16 / 28 |
| Rusted Rat | 100 | 11 | 5 | 6 | 35 → 18 | 0.26 / 0.40 | 12 / 22 |
| Oathbreaker Knight | 462 | 17 | 15 | 6 | 165 → 110 | 0.21 / 0.33 | 16 / 32 |
| Briar Stalker | 330 | 21 | 8 | 9 | 100 → 85 | 0.25 / 0.41 | 16 / 32 |
| Runic Warden Corrupt | 380 | 20 | 7 | 14 | 120 → 120 | 0.20 / 0.31 | 16 / 32 |
| Mercenary Halberdier | 400 | 22 | 11 | 7 | 140 → 95 | 0.22 / 0.34 | 16 / 32 |
| Moss Sentinel | 490 | 15 | 13 | 11 | 170 → 140 | 0.17 / 0.26 | 14 / 28 |
| Hollow Sharpshooter | 290 | 25 | 6 | 7 | 85 → 75 | 0.22 / 0.34 | 20 / 36 |

## Nhịp kỹ năng

Tính theo tick, mỗi giai đoạn làm tròn lên riêng. Hồi chiêu tính từ lúc bắt đầu vận. Cột sát thương là tổng lý thuyết trước phòng thủ khi tất cả nhịp đều trúng. Vùng trúng mô tả ý đồ gốc. Đạn quét từng đoạn theo tick, đòn lao kiểm quãng đường thực đã đi. Xem [bằng chứng Paper](VALTHERA.md).

| Loài | Chiêu | Báo / hiệu lực / hồi thế | Hồi chiêu (giây) | ATK × hệ số | Vùng dự kiến |
|---|---|---:|---:|---:|---|
| Ashen Wolf | Hamstring Lunge | 6 / 5 / 8 | 6.0 | 17.55 | Dash 4.5m |
| Starving Brigand | Rusty Cleaver Chop | 8 / 4 / 9 | 6.5 | 23.80 | Cone 2.8m / 70° |
| Fallen Militia | Militia Shield Shove | 7 / 4 / 8 | 7.0 | 14.95 | Front 2.4m |
| Ash Boar | Iron-Tusk Rush | 8 / 7 / 9 | 7.5 | 21.00 | Line 6.0m × 1.8m |
| Moss Crawler | Moss Shell Slam | 9 / 4 / 10 | 8.0 | 15.95 | Radius 3.0m |
| Timber Bear | Timber Maul Slam | 9 / 5 / 10 | 7.5 | 24.00 | Cone 3.2m / 110° |
| Scavenger Crow | Iron-Beak Dive | 6 / 5 / 8 | 6.0 | 20.25 | Dive Line 5.5m |
| Rotting Hound | Feral Throat Snap | 6 / 4 / 8 | 6.0 | 18.20 | Dash 4.0m |
| Hollow Archer | Watchtower Twin-Shot | 9 / 6 / 8 | 7.5 | 23.20 | 2 Arrows (16m) |
| Pebble Golem | Cobblestone Stomp | 10 / 4 / 11 | 8.5 | 18.60 | Radius 3.2m |
| Ash Cultist | Ashen Bell Toll | 9 / 6 / 9 | 9.0 | 22.10 | Radius 4.5m |
| Rusted Rat | Trench Gnaw Leap | 5 / 4 / 7 | 5.5 | 13.75 | Dash 3.5m |
| Oathbreaker Knight | Oathbreaker Shield Charge | 8 / 6 / 9 | 8.0 | 26.35 | Line 5.0m |
| Oathbreaker Knight | Broken Vow Cleave | 10 / 4 / 10 | 10.0 | 31.45 | Cone 3.5m / 100° |
| Briar Stalker | Briar-Thorn Pounce | 7 / 5 / 8 | 7.0 | 34.65 | Leap 6.0m |
| Briar Stalker | Pack Hunter's Howl | 9 / 8 / 8 | 14.0 | 0.00 | Aura 8.0m |
| Runic Warden Corrupt | Valthera War-Banner Rally | 10 / 8 / 9 | 13.0 | 24.00 | Radius 6.0m |
| Runic Warden Corrupt | Flanged Mace Judgment | 10 / 5 / 10 | 9.0 | 35.00 | Cone 3.4m / 90° |
| Mercenary Halberdier | Halberd Crescent Sweep | 8 / 5 / 9 | 7.5 | 35.20 | Arc 4.2m / 180° |
| Mercenary Halberdier | Mercenary Polearm Tempest | 9 / 11 / 10 | 12.0 | 46.20 | 360° Radius 3.8m (2 hits) |
| Moss Sentinel | Sanctuary Tremor | 11 / 6 / 11 | 9.5 | 27.00 | Radius 4.5m |
| Moss Sentinel | Boulder Backhand | 9 / 5 / 10 | 8.0 | 24.75 | Arc 3.8m / 150° |
| Hollow Sharpshooter | Triple Crossbow Barrage | 9 / 9 / 9 | 8.5 | 43.75 | 3-Bolt Fan (18m) |
| Hollow Sharpshooter | Gale-Eye Snipe | 13 / 3 / 10 | 11.0 | 53.75 | Piercing Line 22m |

## Các hệ số đang thử trong sandbox

Tài liệu gốc nêu tên một số trạng thái nhưng không định lượng toàn bộ. Các giá trị dưới đây cần đối chiếu khi có người chơi.

- Chảy máu I, II và độc lần lượt dùng 8%, 12% và 6% ATK nền mỗi 0,5 giây. Cùng loại làm mới thời hạn. Gale-Eye Snipe gây choáng ngắn 0,5 giây và chảy máu 3 giây.
- Làm chậm I/II giảm 15%/30%. Xuyên giáp dùng 25%, nghiền Poise nhân 1,5 sát thương Poise. Hiệu ứng giảm công áp dụng vào lúc chốt thông số đòn.
- Vận tốc đẩy ngang/dọc thường 0,55/0,18, mạnh 0,85/0,28, hất lên 0,12/0,52. Đạn thường đi 1,6 khối mỗi tick, đạn xuyên đi 2,4 khối. Ba tia quạt tách nhau 12 độ.
- Di chuyển trên mặt đất dùng thân Husk. Scavenger Crow bay lên và bổ xuống trong Iron-Beak Dive. Ngoài chiêu vẫn dùng tìm đường mặt đất. [Đo chuyển động](crow-paper.json).
