# Valthera · Các sân chiến đấu và đường đi sau khi lưu

![Tượng Guardian trên mép vịnh](sentinel.png)

[Guardian về đêm](sentinel-night.png) · [Sàn đấu](court.png) · [Warbear](lodge.png) · [Executioner](axe.png) · [Colossus](prism.png)

Ảnh dựng từ khối thật bằng Vista. Màu vật liệu và ánh sáng mang tính minh họa. Đây là bản 02 của tầng 1. Giữ nguyên [bản 01](../frame01/README.md) để so sánh. Chưa chốt mỹ thuật toàn tầng.

## Tệp địa hình

- [Anvil](Valthera-Regions.zip) gồm 36 tệp region, 24.964 chunk. Chỉ dành cho world thử riêng. Không chứa level.dat, plugin hay dữ liệu người chơi.
- [Sponge v3](Valthera-Frame.zip) gồm 529 mảnh có cả không khí. Dùng min_xyz và size_xyz trong tiles.json. Không dán đè save. Hai ZIP là hai định dạng của cùng thiết kế, chỉ cần dùng một.
- [Kết quả đọc ngược](verified.json) đối chiếu 737.500.000 vị trí trong X,Z −1250…1249 và Y 42…159. Kiểm tên khối và thuộc tính trước khi nạp Paper. [Báo cáo mặt cắt](audit.json) ghi 171.090.495 vị trí có khối khác air, 165.871 ô kiểm cao độ và khoảng trống. Giữ hành lang lối về và chỗ đứng hai viện binh.

## Nhận diện từ đường vào

Phía nam có tượng kiếm sĩ và vành mặt trời vỡ. B1 dùng nhà gỗ với mặt gấu và nanh trắng, B2 dùng đài rìu treo giữa tháp cờ đỏ. B3 giữ cổng nanh và dấu chân Warhound. B4 có vòng thiên văn bằng đồng phong hóa trên hành lang đá. Dọc đường đặt 48 cột cờ. Cờ tuyến Guardian màu vàng. Dấu trắng trên cờ gợi nhóm tuyến, không thay điều kiện cấp độ trong Core.

## M4 · Kiểm chứng bằng Paper

Hai phiên localhost, không client. Paper 1.21.4 build 232, Java 21.0.13.1, AshenRPG CEA2B0D9B3C05758CDC7EC1DD1D51A62A6DD644A8020ACD119701FE93BD611A5. SQLite V4 trong bản sao. Cả hai đã lưu và dừng sạch. DNS giới hạn trong JVM thử, log có lỗi yêu cầu khóa công khai Yggdrasil. Không kiểm đăng nhập hay xác thực công khai.

1. [FrameSurvey](../../../tools/m5/FrameSurvey.java) kiểm tên vật liệu, khoảng không theo từng dòng ở 1.096 chunk. Có 165.871 mặt cắt, 54 ô quanh sáu tâm bãi và 688 điểm trên tám cột kiểm công trình. Tổng 166.613 phép so, 0 sai lệch. Không phải phép kiểm mọi khối trong server.
2. Đọc region sau khi lưu bằng bộ kiểm M4. Cả 65 tuyến giữa thành, bãi và sân có đường theo thứ tự mốc. Lối về cổng có đường. [11 tuyến xuất phát từ thành](routes.json) giữ nguyên số bước và hash đường đi. Bộ dò tĩnh còn CHECK_ROAD ở bốn lối NPC, gồm thợ rèn, nhiệm vụ, kho hội và người giữ cổng. Danh sách nền bảo thủ thiếu đồng cắt phủ sáp và diorit đánh bóng.
3. [PlazaSurvey](../../../tools/m5/PlazaSurvey.java) đo lại trên bản sao vừa lưu. [4.779 cột](plaza.tsv) được kiểm hình va chạm ở Y65 và không khí Y66–68. Có 4.408 ô đủ mặt đỡ hình lập phương, không vướng và ngoài ô kích hoạt cổng, khớp vật liệu bản lưu. Tìm đường bốn hướng qua các mốc via trên tập ô này tới 6/6 điểm NPC. Số bước từ Waystone lần lượt 0, 23, 20, 35, 35 và 61. Không thay bộ lọc cũ, không coi đây là người chơi đi thật.

[Bằng chứng sau lưu](post-save.json) chứa hash log, đường tìm được, bốn kết quả CHECK_ROAD và phép đo bổ sung. Log đầy đủ ở .runtime_sandbox/m4_valthera_frame02 và .runtime_sandbox/m4_valthera_plaza02. Không dùng các JAR kiểm tra trên production.

## Chưa xác minh

Chưa quan sát trong client hoặc Skydive, chưa đo nhịp săn thật, chiến đấu, đổi tầng với người chơi, ánh sáng ban đêm trong game và tải multiplayer trên bản này. Cần hoàn thiện cảnh quan bãi săn, nội thất và chuyển tiếp đường bờ. RELEASE HOLD.
