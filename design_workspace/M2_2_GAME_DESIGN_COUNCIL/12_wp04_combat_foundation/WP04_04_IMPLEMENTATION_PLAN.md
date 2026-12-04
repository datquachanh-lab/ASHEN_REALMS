# WP04_04 · Kế hoạch triển khai

**ASHEN REALMS: THE ETERNAL TOWER · WP-04 / M2.2a – Combat Foundation**  
**Revision 1.0 · 03/12/2026 · PLAN & DESIGN ONLY**  

## 1. Trình tự và tiêu chí bàn giao

Các chặng dưới đây là kế hoạch tương lai theo yêu cầu ngày 03/12. Tất cả đang **PLANNED / NOT EXECUTED**. Owner có thể ký một chặng hoặc nhiều chặng trong cùng phiếu. Chỉ những lựa chọn có ảnh hưởng tới đầu ra của chặng mới là điều kiện mở chặng đó. [Phiếu quyết định](WP04_06_OWNER_DECISION_REGISTER.md)

| Chặng | Điều kiện vào và chữ ký | Công việc theo thứ tự | Exit criteria / bằng chứng |
|---|---|---|---|
| **WP04-S1 · Pure-Java Stat & Damage Core** | Ký BASE-01/02, OPT-01 hoặc hoãn bật giá trị mới, OWN-02 phần công thức/clock. Ghi rõ boundary legacy và tier/Shield Bash hoặc hoãn cung cấp B/S. | 1. Kiểm caller/constructor, tách reader cấu hình khỏi logic growth. 2. Tạo CombatClock tiêm LongSupplier. 3. DamageCalculator thuần Java, crit roll tiêm được và policy tách dữ liệu. 4. Viết unit fixtures thuần Java. | WP04-QA-01..06 đạt phần lõi, các adapter case ghi rõ chặng sau. Bằng chứng Lv1/Lv50, cấu hình thiếu key, zero/min damage, deadline đúng biên. Domain mới 0 import Bukkit/Paper. Lưu các policy và oracle đã ký. |
| **WP04-S2 · Pure-Java Defensive & Control Systems** | S1 đã nghiệm thu. Ký OWN-02 phần shield/Poise/CC cùng luật stacking, expiry/reset. | ShieldManager trước, rồi PoiseManager và CcDrTracker. Gắn SessionKey, dùng CombatClock, mô phỏng spend/refill qua cổng RAM giả. | WP04-QA-09/10 PASS, đọc lại kết quả shield → HP → Poise trong fixture. Chứng minh expiry/dọn token cũ và CLAMP_CURRENT. |
| **WP04-S3 · Character Progression & XP API** | S2 hoàn tất. Ký BASE-07 và hợp đồng phạt XP, commit, overflow/cap. | Kết nối nguồn epoch thuần Java. Thêm addXpAsync và applyDeathXpPenaltyAsync, copy-on-write qua worker, update per-row, sau commit mới publish. Giữ StatManager Option A và calculateSnapshotOnly cho offline. | WP04-QA-11/12 PASS trên DB test biệt lập. Có đối chiếu snapshot cũ, cache mới, row sau reopen và số lần ghi khi quit/reconnect hoặc lỗi update. |
| **WP04-S4 · Bukkit Listeners & Combat Bridge** | S3 hoàn tất. Ký BASE-05/06, OWN-01, OWN-02 phần Dodge, chính sách nguồn lethal, môi trường, overkill, respawn và fallback. | Nối CombatDamageListener vào pipeline. Đăng ký DodgeListener, DeathPenaltyListener trên main thread sau recovery. Wire token lifecycle, loss bão hòa và deathLock. Dọn khi quit/disable. Xuất kết quả cho WP-06. | WP04-QA-07/08/13/14 và các nhánh tích hợp của QA-04/06/09/10/12 đạt. Count một lần trừ STA, HP, XP cho mỗi event đúng loại. Nếu chọn lõi death chưa kích hoạt trước WP-06, ghi rõ phần adapter live còn hoãn, chỉ nghiệm thu phạm vi đã ký. |
| **WP04-S5 · Full Regression & Packaging Gate** | S1–S4 có kết quả và các phần hoãn được Owner chấp thuận. Cần chữ ký riêng cho clean build/package. | Khi có quyền, lưu danh mục baseline 218 theo lớp/method, phiên bản môi trường và SHA-256 artifact bảo vệ trước chạy. Chạy `mvn clean package` một lần theo cổng. Đọc XML Surefire, lập diff định danh baseline/new, băm candidate ở target và đối chiếu JAR live cùng DB test sau chạy. | Exit 0. Đủ **218/218 test cũ + N/N test WP-04 mới**, tổng 218+N, 0 failures/errors/skipped, không bớt/thay test cũ. N lấy từ test thực tế (14 QA là 14 kịch bản, có thể gồm nhiều test). SHA-256 JAR live và DB test trước/sau trùng từng byte. Ghi manifest, log build, XML và hash candidate. S5 không bao gồm deploy hoặc mở Paper. |

## 2. Xử lý khi chưa đạt

- Một gate gameplay chưa ký: giữ module ở bước thiết kế hoặc áp đúng phương án Owner đã ký cho việc hoãn resolver/config. Các mock không chứng nhận hành vi Paper thực.
- Một test thất bại: ghi stage, QA ID, đầu vào, trace, XML và giá trị kỳ vọng đã ký. Chưa chuyển chặng cho đến khi hồi quy đạt hoặc Owner thay đổi phạm vi bằng văn bản.
- Kết quả đóng gói dùng baseline tham chiếu từ S5/S6 WP-01 và QA WP-02 rev 1.4. DB test có thể đã thay đổi hợp lệ sau live join, nên mốc so sánh cho build tương lai là hash ngay trước cổng. [Báo cáo S5/S6](../09_wp01_database_shutdown/WP01_S5_S6_RUNTIME_VERIFICATION_REPORT.md) · [QA live](../11_wp02_pre_m22_hardening/WP02_05_TEST_AND_QA_PLAN.md)
