# WP04-S2 · Kết quả triển khai phòng thủ và khống chế

**03/12/2026 · WP04-S2 COMPLETE · 246/246 PASS**

S2 thực hiện OWN-02 A, oracle #4 B và #5 A theo chữ ký ngày 03/12/2026. Kết quả bao phủ lõi chiến đấu thuần Java. Hai kịch bản QA-09 và QA-10 còn phần adapter tài nguyên và vòng đời phiên ở S4. [Ma trận QA và định danh test](WP04_05_TEST_AND_QA_PLAN.md) · [Sổ quyết định](WP04_06_OWNER_DECISION_REGISTER.md)

## 1. Hợp đồng đã triển khai

| Lớp | Hành vi và biên tích hợp |
|---|---|
| `SessionKey`, `SessionStates` | UUID và epoch xác định phiên. Epoch mới thay state cũ. Callback mang epoch thấp hơn bị bỏ qua khi phiên mới đang hoạt động. Chỉ token khớp mới có thể dọn phiên. Manager chạy trên một luồng sở hữu. |
| `ShieldManager`, `ShieldGrant`, `Absorption` | Loại lớp hết hạn trước mỗi thao tác. Refresh lấy max của lượng còn lại và grant, làm mới hạn, giữ vị trí FIFO của lớp. Grant trả phần tăng thực nhận. Cùng MaxHP, tổng khiên tối đa 45%. Nếu MaxHP vừa giảm, chỉ nguồn đang grant có thể bị cắt. Khi các nguồn khác đã vượt trần mới, grant nhận 0 và những lớp đó tiếp tục tới lúc bị trừ hoặc hết hạn. |
| `PoiseManager`, `PoiseInput`, `PoiseImpact`, `TargetKind`, `StaggerResult` | Tính Poise theo level. Khiên phủ hết và hyper-armor chỉ cho một lần giảm 50%. Khi khiên vỡ giữa đòn, hyper-armor áp lên toàn bộ Poise gốc. Caller xử lý tuần tự từng cặp evaluate/apply. Chỉ loss thực vượt từ dương về 0 mới có thể mở Stagger. |
| `AppliedLoss` | Kết quả spend gồm status, before, applied, after và crossedZero. Kiểm tra số hữu hạn, không âm, quan hệ giữa ba số và cạnh dương → 0. Cổng RAM giả trong test kẹp lượng trừ theo current và giữ MaxPoise. |
| `CcDrTracker`, `CcInput`, `CcResult` | HARD_CC/ROOT chia sẻ cửa sổ cố định 12 s. Ba lần đầu có 100%, 50%, 25% thời lượng. Lần thứ tư mở miễn nhiễm 3 s. SLOW giữ các lớp còn hạn để phục hồi lớp yếu hơn khi lớp mạnh hết hạn. Boss chuyển HARD_CC/ROOT/KNOCKBACK thành lượng Poise dương do caller truyền. |

Shield trừ lớp sắp hết hạn nhất trước, cùng hạn trừ theo FIFO. Với hit 10 và shield đủ, cổng HP nhận 0 còn base Poise 40 vẫn tạo impact 20. Với shield 3, HP nhận 7 và Poise nhận 40 trước hyper-armor. Test tích hợp gọi `DamageCalculator` của S1 cho cả hai nhánh.

Stagger của player/mob/boss kéo dài lần lượt 1/1,5/2 s. Boss đang Stagger nhận vulnerability +15%. Nếu ngắt cast, kết quả mang chi phí 50% và cooldown fizzle 2 s. Kết thúc Stagger phát một tín hiệu refill 100% MaxPoise và mở miễn nhiễm 2,5 s tính từ hạn gốc. Deadline dùng nanos đơn điệu của `CombatClock`.

Adapter S4 chịu trách nhiệm xác thực token còn online trước khi chuyển callback vào manager, gọi `clearSession` khi quit và tiêu thụ tín hiệu refill. Sau khi dọn đúng phiên, manager giải phóng cả epoch. `activeSessionCount()` đếm các phiên còn lớp khiên ở lần quan sát gần nhất.

## 2. Kết quả Maven và phạm vi QA

`mvn -q test` kết thúc với exit code **0**. Đối chiếu từng cặp `(classname, name)` từ XML Surefire trước và sau S2.

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline trước WP-04 | 218 | 218 | 0 | 0 | 0 |
| WP04-S1 | 13 | 13 | 0 | 0 | 0 |
| WP04-S2 | 15 | 15 | 0 | 0 | 0 |
| **Tổng** | **246** | **246** | **0** | **0** | **0** |

15 định danh S2 gồm 5 test khiên, 4 test Poise, 5 test CC và 1 test pipeline dùng chung. **QA-09 và QA-10** đạt phần S2, trạng thái **PARTIAL (S2 core PASS; S4 adapter/lifecycle pending)**. QA-07/08/11/12/13/14 giữ `NOT EXECUTED`. S3 (XP), S4 (resource/listener) và S5 (đóng gói) chưa thực hiện. Phiên này không chạy Paper hay deploy.

## 3. Kiểm tra tĩnh và SHA-256

Đã quét 14 file production và 4 file test mới trong `com.ashenrealms.rpg.combat`. Số tham chiếu Bukkit/Paper, `Thread.sleep`, `System.currentTimeMillis` và `ResourceManager` thật đều bằng 0. Trong production, `DatabaseManager.executeSync` chỉ xuất hiện tại khai báo package-private, có 0 callsite. Số lời gọi `setQueryTimeout` và `updateBatch` cũng bằng 0.

Đối chiếu manifest S1 cho kết quả 68/68 file `src/main/`, 30/30 file `src/test/` và `pom.xml` khớp SHA-256. [Manifest S1](../../../.backups/post_wp04_s1_20261203_010059/sha256.csv)

| Artifact | SHA-256 trước và sau S2 |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Các đường dẫn dưới đây tính từ `src/main/java/com/ashenrealms/rpg/combat/` hoặc `src/test/java/com/ashenrealms/rpg/combat/` theo cột nhóm.

| Nhóm | File mới | SHA-256 |
|---|---|---|
| Production | `Absorption.java` | `9025B0E06287EFF996B8C6D1F90124C9D26D09FD07440BE98997062BCDF35543` |
| Production | `AppliedLoss.java` | `1981A1DEAC0308E937B180F4B1D4DB500860E322DE542E73504BD7781ECAEA59` |
| Production | `CcDrTracker.java` | `830C4E6B8E5289648F1098920C911ADB78B0AFC4B1999C6B98CFE3BB752C7398` |
| Production | `CcInput.java` | `C86B49B7B741C460D246281A4C7A253404D1911B24470E1D89697E24378882F5` |
| Production | `CcResult.java` | `6848E64899F2E30672107C34BE8CBABF4D97B382352B3DCC0BF3E8D1E49C1832` |
| Production | `PoiseImpact.java` | `280A8D52C6AF1C90C853C6BAB4079F076B6B8EC9A2D49F2F81A9745EF9BB4DC8` |
| Production | `PoiseInput.java` | `3A673D94F7981BBC24953892DB039561069B6048A39935688204BEFF1A27978B` |
| Production | `PoiseManager.java` | `A4D88A1A5C14D60CFB2602944A4A8F400934FA078EF9C22AE245E3D2FEEF6B7F` |
| Production | `SessionKey.java` | `26B078D53718F8E49CA896C240CAD464164DD2B603E374B2559931B31C32130A` |
| Production | `SessionStates.java` | `3A4274E95CBF188E6BEB392E61150C2DDB96B7824F87E5C29E482F6F40D7A09A` |
| Production | `ShieldGrant.java` | `7DC728D2CC1C607F7B6CE2792B7F4E34E875C87F4DFD8A213ACD615D88E68DC2` |
| Production | `ShieldManager.java` | `7A8C6478CB3E871DD950E60AD0C9483705FD9685B351F06444ADEF9FF766AB61` |
| Production | `StaggerResult.java` | `46588E1F9DE501DA886ECB9D61836BA39B1284C49D068603F66075FB2959BD73` |
| Production | `TargetKind.java` | `E294E56D25BD94831D5B9BE0968DE68E7E2CDDB38CFBE5A5BEB6A35A5D79C490` |
| Test | `Wp04CcDrTest.java` | `F91EDEAD3678B5EFBECC21D3F9484BDDF3AEEAC9CE3AC080F7CB295FED2E7C5C` |
| Test | `Wp04DefensePipelineTest.java` | `5F046DE67B329AD78804B1668ABDDCEF4322907C5366B3DCF39BB6C90CCFF868` |
| Test | `Wp04PoiseTest.java` | `AB40C9BD9372F8B4BB1B780E84F25B19546C55EE938DD2A2C5E108B67EFB0BD7` |
| Test | `Wp04ShieldTest.java` | `B6196D7C6D04ACB6EC3869A3F980389EE33F50EB11CF5C533C34D815A7EFBEE3` |

## 4. Mốc bàn giao

Bản sao chứa toàn bộ `src/main/`, `src/test/`, `pom.xml` và thư mục thiết kế WP-04 ở đúng cấu trúc đường dẫn của workspace. Manifest ghi đường dẫn và SHA-256 từng file. Đã đọc lại manifest, đối chiếu tập đường dẫn và tính lại hash của bản gốc lẫn bản sao cho từng dòng. [Manifest sau S2](../../../.backups/post_wp04_s2_20261203_014027/sha256.csv)
