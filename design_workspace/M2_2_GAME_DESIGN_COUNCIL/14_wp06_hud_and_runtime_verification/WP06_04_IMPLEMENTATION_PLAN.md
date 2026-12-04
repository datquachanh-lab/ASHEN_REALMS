# WP06_04 · Lộ trình triển khai

**ASHEN REALMS · M2.2c · Revision 1.0 · 03/12/2026 · Hồ sơ thiết kế**

**LOCKED** — các hợp đồng kế thừa và baseline WP05-S5 **590/590 PASS**. **PENDING_OWNER** — Q01–Q22 chưa ký. **DEFERRED** — WP-03, chức năng đầy đủ M3–M6, deploy live và Git theo BASE-08 B. Quy tắc JAR WP05-S5-EX-01 và ba hash mốc S5 nằm trong [sổ quyết định](WP06_06_OWNER_DECISION_REGISTER.md). [Kiểm toán nguồn và API hiện hành](WP06_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## Chuỗi thực hiện

WP06-S1 → WP06-S2 → WP06-S3 → WP06-S4 → WP06-S5. Tất cả chặng là **PLANNED / NOT EXECUTED**. Chữ ký thiết kế, quyền chạy sandbox và quyền đóng gói được ghi riêng ở [WP06_06](WP06_06_OWNER_DECISION_REGISTER.md).

| Chặng | Trạng thái | Điều kiện vào | Exit criteria và bằng chứng bàn giao |
|---|---|---|---|
| WP06-S1 · Model HUD, math và view | PLANNED / NOT EXECUTED | Ký Q01, Q02, Q03, Q04, Q05, Q07, Q09, Q14 (8). Bàn giao S5 có đủ 590 ID. | HudPlayerSnapshot và observer detach tương thích API cũ; VanillaHealthMath, ActionBarFormatter, HudThrottlePolicy thuần Java. Đồng hồ giả, mẫu thiếu/expiry/MaxHP đổi, side-effect counters và oracle WP06-QA-01..06 đạt ở lõi. So từng ID baseline, lưu diff và kết quả tĩnh. |
| WP06-S2 · Adapter Paper và lifecycle | PLANNED / NOT EXECUTED | S1 đạt; ký Q06, Q08, Q10, Q11, Q12, Q13, Q15, Q16, Q17 (9). | Publisher/bridge, regain/resurrect, aliveJoin, world/death/respawn, feedback theo lựa chọn ký. Adapter spy chứng minh thread/đời, teardown HUD trước skills/combat/persistence. WP06-QA-07..10 đạt; khép phần adapter QA-01..06. Giữ 590/590 baseline. Bàn giao định danh và provenance build cho sandbox. |
| WP06-S3 · Sandbox, headless và telemetry | PLANNED / NOT EXECUTED | S2 đạt; ký Q18, Q20, Q21 (3) **và quyền riêng dựng/chạy Paper sandbox**. Có build thử chứa WP-06, fixture sạch, baseline hash, provider/policy và cổng trống. | WP06-QA-11..12: kiểm không alias, world probe dương/âm, map 10 nhóm unit; boot → recovery/enable → console/fixture/telemetry → stop → restart/stop sạch. Đối chiếu 3/3 hash mốc S5 trước/sau; packet và allocations đạt budget Q21 trong phạm vi fixture headless; số đo cần kết nối thật được ghi rõ chờ S4. Reload chỉ thử nếu Q20 chọn. Hai log cùng manifest fixture, build và số đo. |
| WP06-S4 · Bốn nhóm hai client | PLANNED / NOT EXECUTED | S3 đạt; ký Q19, Q22 (2); đúng build/config sandbox, hai Minecraft client thật với UUID khác nhau và provider cần thiết. | WP06-QA-13..14 gồm đủ bốn nhóm, log hai phía, ảnh/video/telemetry theo Q22, so pool, HP/XP, deathId, cooldown. Thiếu client/provider giữ PARTIAL/NOT EXECUTED; dừng nếu lỗi và ghi FAIL. Headless chỉ là bằng chứng S3. |
| WP06-S5 · Full regression và packaging | PLANNED / NOT EXECUTED | S1–S4 đạt và có quyền đóng gói riêng. Chụp inventory 590 cũ + N mới đã nghiệm thu từ S1/S2 và các chặng sau nếu có; hash source, live JAR, DB, candidate cũ, môi trường trước clean. | Chạy đúng **01 lần** `mvn clean package`. Exit 0, BUILD SUCCESS, multiset XML trùng, 590/590 + N/N, 0 failure/error/skipped/thiếu/thêm/trùng. CRC toàn archive, resource/descriptor/class thiết yếu đạt, đối chiếu class-origin và whitelist theo WP05-S5-EX-01. Live JAR và DB bất biến; target là ứng viên mới khi được cấp quyền. Lập WP06_S5_PACKAGING_REPORT.md và backup post_wp06_s5 với manifest đọc lại 100%. |

**Bản thử S3/S4 và JAR cuối.** Không ghi đè target/AshenRPG.jar mốc S5 trước cổng đóng gói. Phương thức tạo/cung cấp bản staging độc lập và quyền tương ứng phải được xác định trước khi boot. So code/class/resource ảnh hưởng runtime giữa staging đã nghiệm thu và ứng viên cuối; nếu lệch chức năng thì không chuyển kết quả client sang artifact khác.

**Điều kiện dừng S5.** Mọi sai lệch ở XML, CRC, class-origin, hash bảo vệ hay chuỗi bằng chứng giữ gate mở. Lưu stdout/stderr, exit code, XML, inventory/diff, bảng entry/hash và bản sao JAR. Không chạy lại lượt packaging để thay kết quả. Bàn giao vận hành, Git và live deploy vẫn DEFERRED.
