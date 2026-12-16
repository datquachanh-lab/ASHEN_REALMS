# M2.1 và M2.2 · Đối chiếu trước khi chuyển sang M3

**16/12/2026 · Sandbox localhost · RELEASE HOLD**

**Owner Đạt đã duyệt đóng M2.1 và M2.2 với ngoại lệ ADM-03 ngày 16/12/2026.** Chuyển trọng tâm sang M3. ADM-03 vẫn PARTIAL, chưa nghiệm thu phát hành.

## Cơ sở kiểm chứng

- Mốc Git `e8e711d`. Đối chiếu lại pom.xml và toàn bộ src với bản chạy JI. Tổng hợp SHA-256 đầu vào `9eed1d2ad0594ca6402b62a1e05391a5c28506d20095aa8c95215a4d37f898a0`. So từng byte 485 lớp Ashen với JAR `60B5CFE77400FD1873517B58B1D9238E36115B97252E0C096B6FD35853B79B3C`.
- Đọc XML [lượt JI](../scale-04b/ji/result.json) đã lưu, 1.463/1.463 đạt toàn dự án, không bỏ qua. Không chạy lại Maven. Trong đó có 457 ca trong gói skills, 35 combat, 39 hud. Số này không phải số ca Paper.
- [Trích sự kiện, hash và trạng thái trước/sau](evidence.json). Các bản sao ở `.runtime_sandbox/m22_{cc04,adm03,hold}`. Mỗi bản dùng Paper 1.21.4 build 232, SQLite V4 và đúng một plugin quan sát QA bên cạnh AshenRPG. Chỉ kết nối loopback. Yggdrasil không truy cập được do cô lập mạng. Không xác thực tài khoản online.
- Hai phiên đầu dùng kết nối giao thức 769 không có đồ họa. Plugin gọi đầu vào kỹ năng trên thanh thật và chủ động ngắt kết nối để tạo cửa sổ thời gian. Không tạo callback, không gọi commit trực tiếp. Ca cuối dùng Minecraft từ cache.

## M2.1 · Stat và Resource

[Hồ sơ đóng cũ](../../docs/MILESTONE_2_1_FORMAL_CLOSURE_EXECUTION_REPORT.md) thuộc schema cũ. Bằng chứng bổ sung cho V4 dùng cùng DB và playerdata sau khi tắt sạch CC-04, đối chiếu hash trước khi khởi động bản sao ADM-03. So số lưu trong character_resources với lần đầu thấy READY sau restart.

| Người thử | Đời nhân vật | HP | MP | STA | Poise | Khớp |
|---|---:|---:|---:|---:|---:|---:|
| A · Human Vanguard | 1 | 345,95 | 90 | 84 | 108,996 | 4/4 |
| B · Drakari Warden | 2 | 201,859140625 | 90 | 60 | 0 | 4/4 |

So sánh dùng giá trị đầy đủ trước khi định dạng. B giữ cả Poise bằng 0. Trường generation trong Life là đời combat, trường character trong POOL mới là đời nhân vật. **M2.1 đủ bằng chứng đề nghị đóng kỹ thuật** trong phạm vi này. Chưa có nghiệm thu production.

## M2.2 · Combat, kỹ năng, HUD và lưu theo lô

Các hồ sơ nền [WP04](../../design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_S5_PACKAGING_REPORT.md), [WP05](../../design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_S5_PACKAGING_REPORT.md), [WP06](../../design_workspace/M2_2_GAME_DESIGN_COUNCIL/14_wp06_hud_and_runtime_verification/WP06_S5_PACKAGING_REPORT.md) và [WP03](../../design_workspace/M2_2_GAME_DESIGN_COUNCIL/15_wp03_batch_persistence/WP03_S4_PACKAGING_REPORT.md) đã chốt đóng gói theo phiên bản. [38 ca bổ sung](../scale-04b/MATRIX.md) kiểm sâu kỹ năng, không đại diện mọi tổ hợp tộc và lớp.

### CC-04 · [RejoinQA](RejoinQA.java)

Tick 126, B trúng Shield Bash và gửi thao tác đổi tay qua mạng. Paper hủy đổi tay, STA 85 giữ nguyên, không có miễn sát thương. Tick 127 không còn phiên cũ, dấu choáng hoặc đồng hồ HUD. Tick 128 phiên 3 cùng đời nhân vật 2 đã sẵn sàng, thao tác đổi tay vẫn do Core tiếp quản, STA 85 → 60, có khung miễn sát thương và vận tốc Z −1,1. Còn 1.060,34 ms tới hạn cũ. Xác minh đường nhận thao tác Paper, chưa ghi nhận phím F vật lý trong cửa sổ này.

### ADM-03 · [CastQA](CastQA.java)

Tick 122 A vận Heavy Strike, STA 84 → 58. Tick 123 thoát, token cũ INVALIDATED. Tick 129 đã vào phiên khác, còn khoảng 180 ms theo mốc 550 ms tính từ lúc quan sát windup. STA 84, cooldown 0. Tick 139 sau hạn cũ, B vẫn 201,859140625 HP, không hiệu ứng, A còn 84 STA. Chỉ cast mới gây một impact ở tick 151, B còn 162,728370625 HP và nhận giảm phòng thủ. STA A còn 58.

[CastArbiter.clearSession và advance](../../src/main/java/com/ashenrealms/rpg/skills/CastArbiter.java#L156) thu hồi token và duyệt các đòn đang vận theo tick. Không quan sát thấy callback cũ thực sự chạy qua phiên. Giữ PARTIAL theo yêu cầu ma trận gốc. [GY](../scale-04b/gy.json) kiểm đổi phiên ngay trong vòng duyệt offline và [FF](../scale-04b/dx/ff.json) phát lại có chủ đích trên Paper, tách khỏi bằng chứng tự nhiên.

### DMG-05 · [HoldQA](HoldQA.java)

Đạt xác nhận giữ và thả chuột trên client 1.21.4. Tick 3672 có đúng một ENTITY_ATTACK bị hủy, một cast và ba ImpactId khác đích khớp riêng ba receipt ngay trong tick. Golem dịch chuyển sau 14 tick. Đến tick 3752, HP còn 219,99808 / 233,33226 / 233,33226 / 250. Sai lệch giữa HP giảm và sát thương Core từng đích dưới 0,00002. Không có lần trừ Vanilla thêm. Đạt trong mẫu thao tác Owner xác nhận. Không có sự kiện đào để đo độc lập thời lượng giữ nút. Đối chứng sweep lấy từ EZ, không suy có sweep trong lần này.

### Kiểm tra bổ sung trước khi đóng

[OverlapQA](OverlapQA.java) đọc trực tiếp hai hạn windup trong [bản sao m22_overlap](overlap.json) từ cùng trạng thái sau CC-04. Đòn mới bắt đầu trước hạn cũ 216,5634 ms. Tick 138 qua hạn cũ, token cũ INVALIDATED, đúng token mới còn WINDUP, cooldown 0, STA 58 và B chưa mất máu. Tick 144 chỉ đòn mới chạm mục tiêu. Không phát lại callback. Hai kết nối giao thức 769, không dùng client đồ họa.

### Quyết định đóng

37 PASS trong phạm vi từng mẫu, 1 PARTIAL. CC-04 đạt tiêu chí vòng đời phía server của ma trận 28, thao tác phím vật lý trước hạn chưa đo. ADM-03 chưa quan sát callback cũ tự nhiên. Owner chấp nhận ngoại lệ khi đóng M2.2. Giữ kiểm thử GY/FF cho mọi thay đổi bộ lập lịch. Rủi ro còn lại là thay đổi thứ tự xử lý ở phiên bản sau có thể cho đòn cũ tác động nhầm phiên.

Cả bốn lượt Paper thoát mã 0, client thử đã đóng. SQLite quick_check đạt, toàn bộ sáu dòng item_instances giữ nguyên từng lượt. Không thay Core, công thức, schema, dữ liệu gốc hoặc production. Chưa gỡ RELEASE HOLD.
