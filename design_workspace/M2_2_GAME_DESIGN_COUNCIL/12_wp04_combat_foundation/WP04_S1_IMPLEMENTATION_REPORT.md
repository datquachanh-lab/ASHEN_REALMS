# WP04-S1 · Pure-Java Stat & Damage Core

**Hoàn tất ngày 03/12/2026 · 231/231 PASS.** Owner đã ký S1–S4. Phạm vi thực thi đợt này kết thúc ở S1. [Sổ quyết định rev 1.1](WP04_06_OWNER_DECISION_REGISTER.md) · [QA và mapping từng method](WP04_05_TEST_AND_QA_PLAN.md)

## 1. Kết quả triển khai

- **FR-01.** `StatGrowth` tính 8 stat thường và CRIT với hai tốc độ riêng, kẹp theo StatType. Cấu hình đóng gói áp HP nền 150, growth 2/0,10 và tỷ lệ 10/4/1/1,5. Hai constructor cũ của StatConfig vẫn nhận cùng tham số, tốc độ CRIT mặc định bằng 0. Loader dùng fallback 0 cho growth thiếu, âm, phi số, NaN hoặc vô hạn. Model trực tiếp từ chối rate âm/không hữu hạn.
- **Nguồn cấu hình.** AshenRPG nạp `config/stats.yml` vào StatConfig cho combat. ProgressionRuleConfig tiếp tục đọc riêng `config.yml: base-stats.*` cho caller legacy. Giá trị từ hai nguồn không trộn. `StatConfig.defaults()` và đường fallback khi không nạp cấu hình giữ mốc M2.1, còn resource đóng gói cấp giá trị V2. Kiểm kê test trước khi sửa YAML cho thấy test baseline đọc resource (`StatFoundationTest.yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues`) assert STR=10, không khóa HP/growth cũ.
- **FR-02.** DamageCalculator nhận DamageInput bất biến (copy danh sách modifier), B/S đã resolve, critRoll được tiêm. Hàm kiểm hit blocked/evaded trước sàn 1, chọn DEF/RES hoặc bypass giáp cho TRUE, áp element, crit, outgoing cộng và DR nhân. Caller chọn tier B=13 từ Lv5 và DEF cho Shield Bash. Kết quả là damage trước hấp thụ khiên/trừ HP. `DamageInput.Critical.disabled()` dùng cho đường không crit.
- **FR-03.** CombatClock.system() dùng System::nanoTime, constructor nhận LongSupplier. Deadline giữ start và duration, so elapsed unsigned nên cả biên wrap signed long và khoảng thời gian 0 đều xác định. Không dùng wall-clock, scheduler hoặc sleep trong unit test.

## 2. Maven và phạm vi QA

`mvn -q test` trả exit code **0**. Đối chiếu 26 file XML Surefire với danh mục 218 cặp (classname, name) lưu trước sửa. Đủ từng định danh baseline, không trùng testcase. Hash tất cả file test có từ trước khớp bản kiểm kê trước S1.

| Nhóm | Run | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Baseline M2.1 + WP-02 + WP-01 | 218 | 218 | 0 | 0 | 0 |
| WP04-S1, 4 lớp JUnit mới | 13 | 13 | 0 | 0 | 0 |
| Tổng | **231** | **231** | **0** | **0** | **0** |

QA-01/02/03/05 PASS. QA-04 và QA-06 PARTIAL: lõi đạt, phần overkill/HP tại adapter và lifecycle scheduler/quit/reconnect thuộc S4. QA-07..14 chưa chạy. Bằng chứng thực thi của đợt này là unit test và fixture reader, chưa bao gồm runtime Paper. [XML Surefire](../../../target/surefire-reports/)

## 3. Kiểm tra tĩnh và bất biến

Sáu file domain mới (StatGrowth, DamageType, DamageInput, DamageResult, DamageCalculator, CombatClock) có **0 import Bukkit/Paper**. Trong toàn bộ `stats.*` còn đúng 5 dòng import Bukkit ở 3 file và 0 import Paper:

| File | Import hiện hữu |
|---|---|
| StatConfig.java | org.bukkit.configuration.file.FileConfiguration |
| ClassModifierRegistry.java | org.bukkit.configuration.ConfigurationSection và org.bukkit.configuration.file.FileConfiguration |
| RaceModifierRegistry.java | org.bukkit.configuration.ConfigurationSection và org.bukkit.configuration.file.FileConfiguration |

StatConfig.fromConfig là facade Bukkit legacy. Trong 4 lớp test mới, chỉ fixture reader dùng YamlConfiguration. Kiểm tra source xác nhận executeSync() package-private chỉ xuất hiện ở khai báo trong production, 0 lời gọi setQueryTimeout() và updateBatch(). Đối chiếu hash nguồn trước/sau giữ nguyên các file WP-01/WP-02 bảo vệ, schema, recovery, ProgressionRuleConfig và pom.xml.

## 4. Artifact bảo vệ

| File | SHA-256 khớp trước và sau test |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `DC73C86CC72ADAF2062AB3F740991599A9EE33C654D80A9B5C639FA88C814BFB` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## 5. Danh mục file và mốc sao lưu

Đường dẫn tính từ gốc dự án. Hash của chính báo cáo được lưu bên ngoài trong manifest để tránh tự tham chiếu. [Manifest SHA-256 của backup](../../../.backups/post_wp04_s1_20261203_010059/sha256.csv)

| File | Thay đổi | SHA-256 sau S1 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/combat/CombatClock.java` | Mới | `7AACFAE9478722E6DBE117AA3001147D44CC32434E5596A8319C9690E0E7004F` |
| `src/main/java/com/ashenrealms/rpg/stats/DamageCalculator.java` | Mới | `B3664FE06C3653600403587CDE6CCD439C3BAFDA5770AFACB803A81D0B0BFA58` |
| `src/main/java/com/ashenrealms/rpg/stats/DamageInput.java` | Mới | `ACD7A63BA3399C45393D4CD7E76E73D9DD97019DFB7ABB7BAF45A170FC408A17` |
| `src/main/java/com/ashenrealms/rpg/stats/DamageResult.java` | Mới | `2F527F569ED3B1DC0A338D70686E7AEB8079FA1035B736339236AE9C887FF29A` |
| `src/main/java/com/ashenrealms/rpg/stats/DamageType.java` | Mới | `2F974E42E88BBB4C7872E7B283ACAB662361B0ECDA99BA2408436FBAAAB14862` |
| `src/main/java/com/ashenrealms/rpg/stats/StatConfig.java` | Sửa | `38D72A3C2954270FC9BDA4A7F0DA051136238364170FA35A962907E109E3D29E` |
| `src/main/java/com/ashenrealms/rpg/stats/StatGrowth.java` | Mới | `B7C42DF36221722CBC27162E60AC2166718CC8531E680398F726EC5C17296B73` |
| `src/main/resources/config/stats.yml` | Sửa | `BC4FE73023497B564BE1BC05EAF3EB3097406CB38027112D19DE0AC24A83011B` |
| `src/test/java/com/ashenrealms/rpg/combat/Wp04CombatClockTest.java` | Mới | `B2DCBE753F93932ADCE7F47983A5926E4D55EFCB8D04CDED92F51BF7A3E1DB8B` |
| `src/test/java/com/ashenrealms/rpg/stats/Wp04DamageCalculatorTest.java` | Mới | `C1CE826A4B683D47A5174DBA834B68BE22598C3090D8C70FEE27B196F13138F4` |
| `src/test/java/com/ashenrealms/rpg/stats/Wp04StatConfigReaderTest.java` | Mới | `528716CB4B6280EFB4CBBA25AF6D6046F2132E1278D0406AA6262B233E5D5603` |
| `src/test/java/com/ashenrealms/rpg/stats/Wp04StatGrowthTest.java` | Mới | `0CF12D1F8D924A3AAE226BF49B8F34B1782AC9CCCBD60ECD999108B26FE3CEB1` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_05_TEST_AND_QA_PLAN.md` | Sửa | `9655FAD845373177555A12F36FD2BF71B8630DE250C5679603E14F9A3ACC9FDD` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_06_OWNER_DECISION_REGISTER.md` | Sửa | `CD66366BF381BBA1DB1C9F6842BF89890C6C7CDC927CC53A981B6833EB14B137` |
| `design_workspace/M2_2_GAME_DESIGN_COUNCIL/12_wp04_combat_foundation/WP04_S1_IMPLEMENTATION_REPORT.md` | Mới | Xem sha256.csv |

Backup post_wp04_s1 chứa src/main, src/test, pom.xml và toàn bộ thư mục tài liệu WP-04 tại mốc này. S5 chờ phiếu đóng gói riêng.
