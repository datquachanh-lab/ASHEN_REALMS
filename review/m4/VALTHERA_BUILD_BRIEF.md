# Valthera · Phiếu dựng thử tầng 1

[Bản 03 đã kiểm địa hình và sinh quái trên Paper](../m5/frame03/README.md) · RELEASE HOLD.

**Đã có [bản dựng 02 và kiểm tra đường trên Paper](../m5/frame02/README.md).** Chưa nghiệm thu toàn tầng hoặc đưa vào server. Core quản lý NPC, quái, tỉ lệ rơi đồ và cổng.

[So sánh hai đường bờ](valthera-shore.svg) · [Tọa độ máy đọc được](valthera-build.json) · [Bản V4 gốc](FARM_ROUTE_V4.html#t1)

## Mốc không dịch chuyển

World `floor_01_valthera`, Minecraft Java 1.21.4. Đọc cặp số theo X, Z và bộ ba theo X, Y chân, Z. Bắc là −Z. Khung thiết kế 2.500 × 2.500, giữ phần chơi trong hình vuông 2.000 × 2.000 quanh gốc theo thông số cấu hình. Phần ngoài dành cho phông cảnh. Chưa đo biên world thực tế.

- Giữ Dawnwatch tại (95, 66, 175). Bán kính an toàn 120, ngắt đuổi 125. Bố trí sáu mốc trong trường `npc`. Điểm đáp có nền vàng Y65, không lấp chỗ đứng bằng tượng hoặc cột.
- Cổng về tại (95, 66, 212). Nền vàng 3 × 3 ở Y65, chừa AIR tại Y66 và Y67. Không dùng khung Nether. Không xây tầng khác trong world này.
- Dựng lối ra hai hướng đến Rừng thông, Phế tích vịnh cấp 1–3. Sau đó đến Mộ cổ, Bến cảng cấp 4–6. Tuyến xa dẫn tới Rừng tuyết, Đèo cổ ngữ cấp 7–8. Đây là ba cặp lựa chọn. Mỗi bãi giữ 4 loài thường và 1 tinh anh của Valthera.
- Dùng đa giác trong `zones`, đặt biển ngoài bãi ở `gate`. Chừa mặt nền liền mạch cho sinh quái cách điểm đứng 18–44 khối. Không tự chốt Y bãi từ cao độ của thành.
- Bốn sân mini boss tách biệt. Làm đường lao cho Warbear và Warhound, sân có khoảng né móc cho Executioner, vòng trống cho Colossus. Giữ tâm và khoảng trống theo `minis`. Guardian ở (480, 74, 480), bán kính 45. Chừa dải rộng 13 khối theo X qua tâm, gồm điểm viện binh hai bên. [Nền mini boss](MINI_PADS.md) · [Viện binh](GUARDIAN_FLANKS.md).

## Điểm cần dựng mẫu trước

Dựng một lát cắt bờ nam, sân B3 và bãi 4 trước khi làm toàn tầng. Dùng `proposed_coast_xz` và `proposed_bay_axis_xz`. Bản V4 cũ đặt tâm cảng ngoài đường bờ và dòng nước qua sân B3. Giữ vịnh chữ C, mở rộng bờ nam thành doi đất cho cảng, dẫn nước vòng phía bắc sân B3. Cầu gỗ đá nối (−27, 393) đến (−67, 452), rộng đề xuất 7 khối thông thoáng. Đặt trụ đỡ ngoài đường đi. Giữ trục đến (−113, 520) khô ráo. Màu vàng trong sơ đồ chỉ đánh dấu cầu, không lát vàng.

Trong JSON, `shore`, `outside_coast_xz` và `bay_overlap_xz` mô tả xung đột của bản cũ. `roads_xz` đánh số từ 1 trong tài liệu. Đường 17–22 là đoạn đề xuất từ lối vào tới tâm sáu bãi. Không nhân đôi đường 13 khi đọc `bridge_sections`.

## Kiểm tra và bàn giao

Chạy `python -B tools/m4/valthera_build.py` tại gốc dự án để so bản giao với JAR thử M4 và dữ liệu V4. Kiểm tra 2D theo mẫu cách nhau khoảng một khối trên trục đường và viền bãi, các ô nguyên trong năm sân cộng đệm 5 khối. Dải nước rộng 53 khối ước theo nét vẽ. Chưa xác minh độ dốc, khoảng không, sức chứa mob, cầu, va chạm hoặc đường đi thực tế.

Trước khi tích hợp cần ảnh nhìn từ trên, góc đi bộ từ thành tới cảng, ảnh bao quát sân B3, kiểm đường liên tục qua cầu và đối chiếu lại các điểm đáp. Không đưa vào production.
