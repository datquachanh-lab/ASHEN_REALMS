# WP05-S2 · Báo cáo triển khai domain kỹ năng

**ASHEN REALMS · M2.2b · 03/12/2026 · S2 COMPLETE**

## Kết quả hồi quy

`mvn -q test` kết thúc với exit code **0**. Đã so từng cặp `(classname, name)` trong XML Surefire với inventory lấy trước khi sửa S2 và kiểm cả tổng khai báo lẫn từng node testcase.

| Tập kiểm thử | Chạy | PASS | Failure | Error | Skipped |
|---|---:|---:|---:|---:|---:|
| Trước S2 (218 + 61 + 15) | 294 | 294 | 0 | 0 | 0 |
| WP05-S2 | 206 | 206 | 0 | 0 | 0 |
| Tổng | 500 | 500 | 0 | 0 | 0 |

## Hành vi đã triển khai

- **CastArbiter** giữ một token theo SessionKey. Trước khi gọi ledger, token giữ chỗ cho admission hoặc chuyển sang SETTLING. Commit quyết toán toàn bộ, Dodge thành công hoàn toàn bộ và đặt CD 1,5 s. Stagger ngắt cast thu chính xác 0,5 × quote, cho phép nửa đơn vị. Invalidate trả reserve về pool. GCD, Focus và CD được compose qua S1. Shadow Step có kiểm tra độc lập ở 0,8 s và kiểm đích trước reserve và tại commit.
- **SkillExecutor** dispatch 4 basic, 20 class và 7 racial từ catalog S1. DamageCalculator WP-04 tính hit từ chỉ số công chụp khi bắt đầu cast và phòng thủ hiện hành ở impact. Burn chia 20% của damage phi-crit đã tính thành ba tick. Projectile, trap, zone và buff tồn tại trong RAM theo đời nhân vật. Registry bỏ nhịp lỡ, không phát bù dồn.
- **PassiveEngine** xử lý Resolve, Resonance, Deadeye và Grace theo identity của hit hoặc grant. Shield Rebuke, phản xung Sacred solo và pulse Arcane Shield phân biệt hấp thu, vỡ, hết hạn, thay thế và dọn phiên. Riposte tiêu cửa sổ một lần khi nhận receipt parry thành công. Sáu fallback chọn self hoặc thành viên party hợp lệ. Sanctuary truy vấn lại vùng ở mỗi pulse. Grace được cộng khi commit trước khi tính lượng heal/shield của chính lần cast đó.
- **RaceModifierResolver và MovementSpeedResolver** tính modifier theo caster, recipient, element và loại hiệu ứng. Tốc độ gộp một lần với sàn 40%. Buff tạm ở ngoài CharacterData.
- **Biên S3/S4.** Port nhận danh sách contact đã kiểm geometry/policy, life của entity, kết quả CC đã qua DR và terminal event của từng shield. Party giả kiểm một hop, vòng bond, giới hạn HP/khoảng cách và lockout Celestial theo recipient. Với Boss, sink nhận loại CC và Poise của skill để áp policy WP-04. S3 nối combat thật, S4 nối Paper. Lượt này chỉ dùng Java và port giả.

## Kết quả theo QA

| QA | Trạng thái | Số ca Surefire | Phạm vi |
|---|---|---:|---|
| WP05-QA-05 | PASS | 11 | Giao dịch cast, cạnh tranh callback, Focus |
| WP05-QA-06 | PARTIAL | 7 | Khóa Dodge và đích blink qua port giả |
| WP05-QA-07 | PASS | 152 | 24 kỹ năng ở Lv5/25/50, hai roll và các oracle riêng |
| WP05-QA-08 | PARTIAL | 11 | Sự kiện typed, ICD, stack, replay qua port giả |
| WP05-QA-09 | PASS | 15 | 7 racial và modifier theo hướng |
| WP05-QA-10 | PARTIAL | 10 | 6 fallback và party giả |

Ánh xạ từng phương thức và số lần tham số hóa có trong [ma trận nghiệm thu](WP05_05_TEST_AND_QA_PLAN.md). QA-11..16 giữ NOT EXECUTED.

## Toàn vẹn

155/155 file đóng băng khớp manifest S1. Hai ngoại lệ được phép là WP05_05 và WP05_06 Rev 1.2. Quét tất cả file Java mới cho 0 import Bukkit/Paper, 0 Thread.sleep, 0 System.currentTimeMillis. Trong src/main, executeSync chỉ xuất hiện tại khai báo package-private của DatabaseManager. Có 0 callsite production, 0 setQueryTimeout và 0 updateBatch.

| Artifact | SHA-256 trước và sau |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## File mới và SHA-256

Đường dẫn tính từ gốc repository. Hash của chính báo cáo nằm ở manifest backup để tránh tự tham chiếu.

| File | SHA-256 |
|---|---|
| `src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java` | `5D5E37CCD5F64FFB4320AE5328C8FCAF111EC07F464B041D747F8D5E22434B11` |
| `src/main/java/com/ashenrealms/rpg/skills/CastArbiter.java` | `0178D200E17664C8548DFFDB7B5531B08FDAC8B9909199E1AE65C9C4E5F9F557` |
| `src/main/java/com/ashenrealms/rpg/skills/CastCooldowns.java` | `C5761C3319F87FB64C73143967DAC507A018C2C42DF62C85671FDCDC41D90DC4` |
| `src/main/java/com/ashenrealms/rpg/skills/HitReport.java` | `F6C3C8B9860D173661D990160A4345789EE6957A50C535930FA746CEC2B99D1F` |
| `src/main/java/com/ashenrealms/rpg/skills/MovementSpeedResolver.java` | `3DB7A922097210585FABDDFCF207205742C2752543080DA90444C0808A5F1972` |
| `src/main/java/com/ashenrealms/rpg/skills/PassiveEngine.java` | `FB1A4ABDBE6B2CFEBAC3D5C758946C25C0818FE72C96C951B47C612E5B3BFE7B` |
| `src/main/java/com/ashenrealms/rpg/skills/RaceModifierResolver.java` | `76B0F47D6FBBB51D43632D5656AA13FBE1E85C91A4F232B80AD42012669C62B9` |
| `src/main/java/com/ashenrealms/rpg/skills/ShieldGrantEvent.java` | `7E50FEEBCA9F309FA26B777FACF8667BB10592714A85FEEC8B06858C2C7D6F7E` |
| `src/main/java/com/ashenrealms/rpg/skills/SkillEventObserver.java` | `6E059F9AE630766909309BF6ABE3E1A71DB37A17E1A036069769FE097ADAAA33` |
| `src/main/java/com/ashenrealms/rpg/skills/SkillExecutor.java` | `A2AA20EA557A5707C7E8F49B0F894FDABB2D8A20097DA426C6EC10696C942F90` |
| `src/main/java/com/ashenrealms/rpg/skills/SkillPorts.java` | `637EF2544C9D6CE8BC52B2E1BE0870A1A9320BC5CC0D041002CD9BFED841CF0D` |
| `src/main/java/com/ashenrealms/rpg/skills/SoloTargetResolver.java` | `1A58FEE511E13CC08CD6A502C24C8FBA2DC8E68C761CB4057F370B2E23F13A54` |
| `src/main/java/com/ashenrealms/rpg/skills/SupportKits.java` | `B98984B0FE2F68B32B81AFEA8C5C56A13D5D01D7B274F0FE5F66497EF561DF7D` |
| `src/test/java/com/ashenrealms/rpg/skills/CastSettlementTest.java` | `AC59B6B815D09D1BCC3E2D053876DC9ED6AAADC5DB5C9E22A6F63B5D23F1474C` |
| `src/test/java/com/ashenrealms/rpg/skills/ClassKitsTest.java` | `94236BA3820CA546320CE11CE15A7B2EB2D4AF24A44960F30BFE790691593711` |
| `src/test/java/com/ashenrealms/rpg/skills/ClassPassivesTest.java` | `A94563A140FAA964FC16F792D4BEFB194A6C7C101A5FB578C6BFA4DDEF882CA7` |
| `src/test/java/com/ashenrealms/rpg/skills/DodgeAdmissionTest.java` | `2283768904283C621E35C6E4A37909B4F4CF273F7439B3229CA229CC2D438C90` |
| `src/test/java/com/ashenrealms/rpg/skills/KitFixture.java` | `B5706C71C0991198222FB0CAC8C3FB6BF9E11A87F441F40ADC0FB46F39145178` |
| `src/test/java/com/ashenrealms/rpg/skills/RacialKitsTest.java` | `0203AE506581DDD7CD2B8466203C970276D8A5339AA72354853674E38220A8BA` |
| `src/test/java/com/ashenrealms/rpg/skills/SoloKitsTest.java` | `4C4644E4CED81BDC33DDAB5237F0E92670445F5EBDCC6DB54896A6DDADD7E6DB` |

## Mốc bàn giao

`.backups/post_wp05_s2_20261203_202819/sha256.csv` bao phủ src/main, src/test, pom.xml và toàn bộ thư mục 13_wp05_skill_system, kể cả báo cáo này. S3 và S4 chờ lượt thực thi tiếp theo. S5 chờ quyền đóng gói riêng.
