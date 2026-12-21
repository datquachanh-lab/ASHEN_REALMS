# Valthera · Bốn mini boss và Fallen Guardian

Thiết kế từ `8e9c0727119b4cce42716903985d58aa2031283b` và chỉ số M4 hiện hành. Bảng dùng Poise và tốc độ trong bản thiết kế boss. Các giá trị này thay thế dự thảo cho mục đích cân bằng, chưa áp dụng vào AI Paper. Thử nghiệm Paper chỉ đo HP đơn, không xác nhận sát thương hay hành vi.

## Độ khó Fallen Guardian theo tổ đội

| Người | HP | ATK | HP mỗi người nếu chia đều | Thêm diện rộng | Gọi lính |
|---:|---:|---:|---:|---|---|
|1|5320|41.00|5320.0|Không|Không|
|2|8778|47.15|4389.0|Không|Không|
|3|12236|53.30|4078.7|Có|Có|
|4|15694|59.45|3923.5|Có|Có|
|5|19152|65.60|3830.4|Có|Có|

ATK × hệ số là giá trị tham chiếu trước giảm trừ cho một người. Không nhân thêm số nhịp khi thiết kế chưa phân bổ sát thương từng nhịp. Mốc HP còn lại, thời gian báo đòn và cách tránh lấy từ hồ sơ bàn giao.

## Wardstone Colossus

HP 1940 · ATK 25 · DEF 15 · RES 13 · Poise 260 · Đi / chạy 0.16 / 0.25

- Mặc định lớp đá phế tích giảm 15% sát thương vật lý; nhưng sau khi tung 'furnace_brazier_crash', song sắt lò lửa giữa ngực mở hé 2.2s (Overheat).
- Đánh vào lõi ngực lúc Overheat gây 1.75x sát thương và gấp đôi sát thương Poise (dễ kích hoạt Stagger 1.5s).
- Tại mốc 50% HP, Boss rung Chuông Thánh Đường sau lưng ('wardstone_aegis_resonance'): nếu không phá vỡ 120 Poise trong 0.95s tụ lực, Boss nhận khiên Đá Cổ Ngữ (12% Max HP) trong 10s.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Obelisk Ruin Sweep|460 / 220 / 420|7.5|48.75|Arc 5.5m / 180°|Heavy Knockback|Lăn i-frame vào sát chân trụ ngược chiều quét|
|Cathedral Bell-Quake|550 / 360 / 460|12.0|58.75|2 Vòng đồng tâm (3.5m trong -> 7.0m ngoài)|Stun 1.0s vòng trong|Né sóng vòng trong ở 0.55s rồi bước vào trong khi sóng ngoài lan ra|
|Furnace Brazier Crash|580 / 260 / 620|14.0|65.00|Khe nứt thẳng 8.5m × 2.5m|Burn (4s) + Mở yếu điểm Overheat 2.2s|Né ngang khe nứt -> dồn sát thương vào lõi lò lửa đang mở|
|Wardstone Aegis Resonance|950 / 300 / 450|24.0|35.00|Vòng chấn 6.0m + Khiên 12% Max HP|Shield + Knockback|Ngắt bằng Shield Bash / Heavy Strike phá Poise trước 0.95s|

## Crimson Executioner

HP 1450 · ATK 37 · DEF 10 · RES 10 · Poise 220 · Đi / chạy 0.21 / 0.34

- Mỗi đòn trúng của Varek cộng 1 tầng 'Executioner's Mark' (tối đa 3 tầng, tồn tại 8s). Ở 3 tầng, đòn 'guillotine_verdict' gây +35% sát thương hành quyết.
- Tại mốc 55% HP, Varek hô 'dreadlord_banner_decree' tạo vùng Bloodied Ground bán kính 7m tăng +20% tốc đánh & ATK trong 12s.
- Kéo Varek ra khỏi vùng cờ hoặc ngắt chiêu hô lệnh sẽ tước buff và mở 1.2s phản công.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Guillotine Verdict|480 / 200 / 440|8.0|83.25|Đường bổ thẳng 5.0m × 2.0m|Execute (+35% khi đủ 3 Mark)|Lăn ngang ở đỉnh giơ rìu; không bao giờ lăn lùi|
|Crimson Tempest|360 / 760 / 440|11.5|90.65|Xoay 360° bán kính 4.5m (3 hit)|Bleed II + 1 Mark/hit|Dash ra ngoài 4.5m -> phản công vào nhịp dừng 0.44s|
|Shield-Hook & Cleave|280 / 380 / 460|9.0|70.30|Đập khiên 3.0m -> Chém nối 3.8m|Stagger 0.5s + Bleed|Cẩn thận đòn 2 nhịp: né cú đập khiên rồi né tiếp nhát bổ ngang|
|Dreadlord Banner Decree|420 / 500 / 480|22.0|61.05|Vòng 7.0m Bloodied Ground (12s)|Self +20% ATK/Speed + Slow địch|Ngắt bằng CC hoặc kéo Boss rời khỏi vùng cờ|

## Armored Warbear

HP 1750 · ATK 27 · DEF 15 · RES 9 · Poise 250 · Đi / chạy 0.2 / 0.35

- Khởi đầu trận với 3 lớp Giáp Công Thành (giảm 25% sát thương vật lý; không giảm sát thương phép).
- Khi gấu dùng 'siege_barding_trample', nếu người chơi dụ gấu húc vào tường/cột đá hoặc chặn bằng kỹ năng Counter, gấu tự kích hoạt 'barding_shatter_stagger' (choáng 1.65s) và rớt vĩnh viễn 1 lớp giáp.
- Khi bung hết 3 lớp giáp, gấu tăng +15% tốc chạy nhưng nhận đủ 100% sát thương vật lý + 1.25x sát thương chí mạng.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Ironclad Earth-Maul|460 / 220 / 540|7.5|58.05|Nón 4.5m / 130°|Armor Break (-20% DEF, 5s)|Lăn qua chân sau khi gấu chồm thẳng đứng|
|Siege Barding Trample|420 / 380 / 540|10.5|63.45|Đường húc 9.5m × 2.8m|Knockup + Stun 0.8s|Đứng trước vật cản rồi né vuông góc để gấu húc tường tự choáng|
|Fortress War-Roar|380 / 540 / 440|16.0|43.20|Vòng 6.5m|Self +20% DEF (6s) + Đẩy lùi|Chuyển sang sát thương phép hoặc giữ khoảng cách chờ hết 6s|
|Barding Shatter (Mechanic State)|0 / 1650 / 0|0.0|0.00|Self Vulnerability Window|-1 Lớp Giáp Barding + 1.5x DMG nhận vào|Dồn toàn bộ burst skill & Ultimate trong 1.65s gấu ngã choáng|

## Gilded Warhound

HP 1300 · ATK 31 · DEF 8 · RES 12 · Poise 190 · Đi / chạy 0.26 / 0.43

- Mục tiêu dính Bleed từ Alpha sẽ bị đánh dấu 'Marked Prey' trong 6s — Alpha tự động ưu tiên đổi mục tiêu sang người bị đánh dấu và tăng +15% tốc độ lao.
- Alpha có chuỗi né ngang 'predator_stalk_dash' để vòng ra sau lưng người chơi đánh tầm xa/healer.
- Nếu người chơi thanh tẩy Bleed hoặc né chuẩn (i-frame) cú 'gilded_jaw_rend', Alpha mất dấu Prey và lộ bụng không giáp trong 1.2s.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Gilded Jaw-Rend|300 / 260 / 380|6.5|62.00|Nhảy vồ 7.5m|Deep Bleed (5s) + Marked Prey|Canh né 0.30s ngay lúc cất nhảy -> phản công khi chạm đất|
|Tail-Halberd Drift Slash|320 / 280 / 420|9.0|66.65|Lướt 4m + Quét đuôi 360° (3.8m)|Slow II (3s) + Bleed|Không áp sát sớm ngay sau khi Alpha lướt ngang — chờ hết vòng đuôi|
|Chain-Snap Alpha Frenzy|360 / 500 / 400|16.0|46.50|Vòng 7.0m|Self +25% Speed/ATK (7s)|Ngắt tiếng hú bằng CC/Stun để triệt tiêu trạng thái cuồng nộ|
|Predator Flank-Dash|240 / 320 / 360|8.0|38.75|Lướt vòng cung 5.5m ra sau lưng|Tái định vị + Nối ngay Jaw-Rend|Xoay camera theo hướng lướt và giữ sẵn 25 STA cho cú vồ nối tiếp|

## Fallen Guardian

HP 5320 · ATK 41 · DEF 15 · RES 14 · Poise 420 · Đi / chạy 0.2 / 0.33

Thời gian đến cuồng nộ 480 giây.

- **1. Aegis Guard Stance (Thế Thủ Đại Khiên — Phase 1 & 2)** Mỗi 18s, Boss giơ Đại Khiên Aegis of Valthera trong 2.5s (giảm 60% sát thương từ phía trước). Nếu người chơi đánh thường liên tiếp 2 lần vào mặt khiên, Boss phản công tức thì bằng 'p1_aegis_counter_thrust' (2.10× xuyên giáp). Cách phá: đánh vòng sau lưng hoặc dùng kỹ năng phá giáp/Stun.
- **2. Solar Heart Resonance (Cộng Hưởng Trái Tim Mặt Trời — Phase 2 & 3)** Từ 65% HP trở xuống, lõi Solar Heart giữa ngực bừng sáng. Sau mỗi kỹ năng lớn, trên sàn đấu trường xuất hiện Solar Seals (1 ấn khi Solo, 2–3 ấn khi Party 3–5 người) phát nổ sau 2.8s. Phá hoặc né sạch Solar Seals giúp Boss không tích tầng Solar Charge (tối đa 3 tầng = +30% sát thương Ultimate).
- **3. Sovereign Poise Break & Riposte Window (Vỡ Thế 420 Poise)** Phá đủ 420 Poise kích hoạt 'stagger' trong 2.0s: Boss quỳ gối hạ đại khiên, nhận 1.50× sát thương và reset toàn bộ tầng Solar Charge.
- **4. Dynamic Boss Scaling (1–5 Người Chơi)** Áp dụng đúng công thức Blueprint: 1 người (1.00× HP / 1.00× DMG) → 3 người (2.30× HP / 1.30× DMG + mở thêm Solar Seals & triệu hồi 2 Fallen Valthera Militia ở Phase 2) → 5 người (3.60× HP / 1.60× DMG).

### 100% – 65% · The Oathbound Knight (Hiệp Sĩ Giữ Lời Thề)

Di chuyển đĩnh đạc, xen kẽ kiếm-khiên có nhịp rõ ràng, dùng Aegis Guard để trừng phạt spam đánh thường.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Solaris Oathbreaker Combo|320 / 720 / 520|7.0|96.35|2 Nhịp: Chém ngang 5.5m -> Bổ dọc 6.0m|Armor Sundering (-20% DEF, 6s)|Né nhịp 1 ngang, né nhịp 2 vào phía tay kiếm -> mở 1.0s phản công|
|Aegis Fortress Slam|420 / 240 / 520|9.5|90.20|Nón 5.5m + Sóng chấn địa 6.5m|Stun 1.0s + Knockback|Không đỡ trực diện; lăn i-frame vượt qua tay khiên|
|Aegis Counter-Thrust (Phản đòn)|360 / 200 / 460|6.0|86.10|Đâm thẳng xuyên giáp 6.5m × 1.8m|Heavy Bleed + Phá Block|Ngừng spam đánh khi khiên giơ lên; né ngang nếu lỡ kích hoạt|

### 65% – 30% · Solar Heart Awakened (Thức Tỉnh Trái Tim Mặt Trời)

Kích hoạt chuyển pha ở 65% HP, mở khóa chiêu diện rộng & Solar Seals trên sàn; Party 3–5 người triệu hồi 2 Fallen Militia hỗ trợ.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Solar Heart Awakening (Chuyển Phase 2)|840 / 440 / 470|999.0|102.50|Sóng đấu trường 9.5m|Knockback + Boss bật Solar Aura|Quỳ tụ lực 0.84s rất rõ -> chạy/Dash ra ngoài vòng 9.5m|
|Sovereign Sun-Cyclone|420 / 880 / 460|13.0|112.75|Xoay 360° bán kính 5.5m (3 hit)|Burn + Bleed|Rút ra ngoài 5.5m trong 0.88s xoay -> dồn sát thương vào nhịp dừng|
|Radiant Pillar Consecration|480 / 480 / 420|14.0|94.30|Cắm kiếm tạo 3–5 cột sáng Solar Seals (r=2.5m)|Burn + Tích Solar Charge nếu trúng|Di chuyển khỏi vòng sáng trên mặt đất trong 1.2s trước khi cột nổ|

### < 30% · Twilight of Valthera (Hoàng Hôn Valthera)

Hào quang 9 tia chuyển sắc đỏ-vàng, giảm 20% cooldown toàn bộ chiêu, bỏ Aegis Guard để dồn toàn lực liên hoàn & tung tuyệt chiêu.

| Chiêu | Báo / tác dụng / hồi thế (ms) | Hồi (s) | ATK × hệ số | Vùng | Hiệu ứng | Đối sách |
|---|---|---:|---:|---|---|---|
|Eclipse Breaker 3-Hit Combo|280 / 900 / 570|11.0|120.95|Chém trái -> Quét ngược -> Nhảy bổ 6.5m|Poise Crush + Burn|Né đúng nhịp 3 lần (tốn STA chuẩn Soulslike) -> thưởng 1.2s phản công|
|Judgment of Valthera (Tuyệt Chiêu Boss Cuối)|920 / 400 / 730|20.0|143.50|Đường kiếm xé đất 11.5m × 3.5m + 3 khe sáng chữ thập|Heavy Burn + Poise Shatter|Nạp đại kiếm giơ cao 0.92s: né vuông góc 2 nhịp tránh khe chữ thập -> cửa sổ phản công lớn 1.5s|

