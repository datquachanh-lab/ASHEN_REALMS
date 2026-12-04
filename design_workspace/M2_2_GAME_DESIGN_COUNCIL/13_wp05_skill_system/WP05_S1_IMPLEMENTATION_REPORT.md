# WP05-S1 · Báo cáo triển khai lõi kỹ năng

**ASHEN REALMS: THE ETERNAL TOWER · 03/12/2026 · COMPLETE · 294/294 PASS**

Owner ký 30/30 mã cho thiết kế S1–S4 và phân xử WP05-R01. Q24 chọn B, 29 mã còn lại chọn A. Quyền thực thi đợt này kết thúc ở S1. [Sổ quyết định Rev 1.1](WP05_06_OWNER_DECISION_REGISTER.md)

## 1. Bàn giao

- Catalog schema-version 1 gồm 4 basic, 20 class skill và 7 racial. SkillBehaviorId đăng ký ID/owner/slot và các tham số riêng. SkillConfigLoader đọc FileConfiguration thành DTO. SkillCatalog.build chỉ trả catalog bất biến sau khi toàn bộ định nghĩa hợp lệ. Lỗi báo đường dẫn của ID/trường. Dữ liệu chứa phase, cờ hit, hình học và hệ số của từng kit. Handler thực thi thuộc S2. AshenRPG và listener đã khóa, nên S1 cung cấp entry loader và kiểm bằng YAML thật; đăng ký lúc onEnable thuộc S4.
- classes.yml dùng số thập phân cho percent và đủ bốn bảng DEC-03. races.yml cập nhật mô tả Human/Umbrakin. SkillCostCalculator lấy MP trước race bằng CharacterStats.calculate với StatConfig và duy nhất modifier class. Giá hybrid dùng BigDecimal HALF_EVEN. Giá Iron Wall qua ba mốc là 25/39/60 MP. QA so cả 93 dòng tham chiếu Track A cho giá, B mỗi hit và tổng Poise, dùng độ chính xác xuất CSV cho B và Poise. Hai fixture crit/non-crit cố định cho Meteor impact đi qua DamageCalculator của WP-04.
- BasicAttackRules dùng tier mới ở Lv5 và Lv46, cadence theo AGI có sàn 0,60 s, deadline theo CombatClock, Poise chỉ làm tròn ở biên hiển thị. Ranger 22 m, cleave phụ Vanguard M=0,40 tuyệt đối. CooldownManager giữ CD/ICD/GCD/Focus theo UUID trong RAM, xác định long CD bằng duration đã cấp. Ready Focus có hạn 8 s; CD 22 s bắt đầu đúng expiry hoặc successful commit. Bảng 4 micro-GCD được kiểm với registry; GCD thường 0,50 s, micro 0,25 s. Gọi manager trên owner thread. Phần adapter phím/cast và lifecycle còn chờ S4.

## 2. Điều chỉnh test baseline WP05-R01

Tại dòng gốc 165 của StatFoundationTest.yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues, assertion Vanguard rỗng được thay bằng so toàn bộ map sáu modifier: STR/VIT/DEF flat 3/3/4 và percent 0,12/0,15/0,20. Đối chiếu byte với bản S5 xác nhận phần trước và sau assertion cũ nguyên vẹn. Giữ method ID, assertions STR=10, High Elf, nhánh fallback, blueprintDefaults() và 39 file Java test cũ khác. Test mới còn kiểm riêng resource modifier của cả bốn class.

## 3. Hồi quy và định danh Surefire

Lệnh cuối `mvn -q test` trả exit code **0**. So toàn bộ node testcase trong 37 XML với multiset (classname, name) ở post_gate_verification.json của WP04-S5, đồng thời kiểm tổng tests/failures/errors/skipped theo suite. Có 0 baseline ID thiếu, 0 trùng và đúng 15 ID mới.

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Pre-WP-04 | 218 | 218 | 0 | 0 | 0 |
| WP-04 | 61 | 61 | 0 | 0 | 0 |
| WP05-S1 | 15 | 15 | 0 | 0 | 0 |
| **Tổng** | **294** | **294** | **0** | **0** | **0** |

| Kịch bản | Kết quả | Test mới đã chạy |
|---|---|---|
| WP05-QA-01 | PASS | `SkillConfigReaderTest.catalogMatchesRosterBindingsAndCombatCoefficients`<br>`SkillConfigReaderTest.phaseOraclesSeparateImpactGroundAndNonCriticalBurn`<br>`SkillConfigReaderTest.rejectsBrokenRosterWithoutMutatingPublishedCatalog`<br>`SkillConfigReaderTest.rejectsInvalidBindingNumbersAndCapsWithFieldPaths`<br>`SkillConfigReaderTest.tierFixturesMatchAll93TrackAReferenceRows` |
| WP05-QA-02 | PASS | `SkillConfigReaderTest.packagedModifiersMatchEveryDec03CellAndRaceBaseline` |
| WP05-QA-03 | PASS | `SkillConfigReaderTest.costsUseClassOnlyProfileEvenWhenRaceChangesLiveMp`<br>`SkillConfigReaderTest.packagedBasicProfilesMatchSignedRangesAndDisplayPoise`<br>`SkillCoreTest.halfEvenExcessThresholdAndZeroCost`<br>`SkillCoreTest.tierBoundariesCadenceFloorAndExactDeadline` |
| WP05-QA-04 | PARTIAL · S1 core PASS, S4 input adapter pending | `SkillCoreTest.deathUsesGrantedNanosecondsAndQuitPreservesDeadlines`<br>`SkillCoreTest.expiryPrecedesCommitAtBoundaryAndStartsOnlyOneDeadline`<br>`SkillCoreTest.focusCombinesCdrAndBoundsUltimateAndSkillFloor`<br>`SkillCoreTest.focusConsumesOnceOnlyOnSuccessfulClassCommit`<br>`SkillCoreTest.microAndStandardGcdAndIcdAreIndependentAndExpireExactly` |

Bằng chứng QA-02 còn gồm method baseline nêu ở mục 2. QA-05..16 ở trạng thái NOT EXECUTED. [Kế hoạch QA Rev 1.1](WP05_05_TEST_AND_QA_PLAN.md)

## 4. Kiểm tra bất biến và hash bảo vệ

Quét 8 lớp Java domain mới dưới skills/: 0 import org.bukkit/io.papermc, 0 Thread.sleep, 0 System.currentTimeMillis. Adapter riêng config/SkillConfigLoader.java nhập FileConfiguration. DatabaseManager.executeSync giữ package-private, đúng một khai báo và 0 production callsites. Toàn bộ production Java có 0 lời gọi setQueryTimeout() / updateBatch().

Manifest post_wp04_s5_20261203_060848 có 225 mục, bản lưu gốc khớp 225/225. So workspace với 150 đường dẫn nguồn, hồ sơ WP-04, pom và JAR trong manifest: 147/147 file ngoài ba ngoại lệ R01/classes.yml/races.yml khớp SHA-256. 70 báo cáo Surefire ở target là output được Maven tạo lại; đã so định danh và kết quả chạy. Năm file chứng cứ riêng của backup S5 được kiểm ở thư mục lưu trữ. Không chạy package, Paper, deploy hoặc Git.

| Artifact | SHA-256 trước = sau |
|---|---|
| server/plugins/AshenRPG.jar | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| target/AshenRPG.jar | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| test_runtime_server/plugins/AshenRPG/ashen_realms.db | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

## 5. File mới/sửa và bản sao

Đường dẫn tính từ root dự án. SHA của chính báo cáo nằm trong manifest ngoài báo cáo, tránh tự tham chiếu. Backup bao gồm src/main, src/test, pom.xml và trọn thư mục WP-05. 157 file payload được đọc lại và so với workspace cùng manifest. [Manifest SHA-256](../../../.backups/post_wp05_s1_20261203_195431/sha256.csv)

| Thay đổi | File | SHA-256 sau S1 |
|---|---|---|
| Sửa | `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_05_TEST_AND_QA_PLAN.md` | `C853FBA15363793825A2CF9AB765C13CF21BEB1A25A127570ECFF2C8ACE6D1FE` |
| Sửa | `design_workspace/M2_2_GAME_DESIGN_COUNCIL/13_wp05_skill_system/WP05_06_OWNER_DECISION_REGISTER.md` | `F485DFDC587F77BF72F17F20F3CDF3CD19A44B592979AA360F4435A21D41874F` |
| Mới | `src/main/java/com/ashenrealms/rpg/config/SkillConfigLoader.java` | `03E733B855BFBAAE88C7334EB840CF47C10C7573E12BF9EF59DB419EF290CB68` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/BasicAttackRules.java` | `4B5B21C05D822F59DE740591E52C225E52A473D420EFD75AE0974835CEF6C966` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/CooldownManager.java` | `78A3F98B3ADFE8984A269BA84EA2DF61EB2B5062D8C6A32D2D4422B5D8264ACB` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillBehaviorId.java` | `363CCB34D129A4204FA7BC3280AF192D7C79D34827C7227FE464FE157F08C9EB` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillCatalog.java` | `A0993D9BE5454C4839FE4957528F2ED0FA46CF2F5D3BC1B5D08C1A22FDB1386D` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillCatalogValidator.java` | `755EE20F19BD731FF6BB355CAE2394B6FD947FF00C0AE524774E83C71FCF5009` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillCostCalculator.java` | `9A7FF899B374EEE9D469A4D1EF746D1B52C6BA8AA04E5C58BD34E4DE080A948A` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillDefinition.java` | `E88BED6C5A475FAD0287C806D55FE4E4A94AB65820C6DDE95412379741152084` |
| Mới | `src/main/java/com/ashenrealms/rpg/skills/SkillPhase.java` | `CB243FFC3163D44ABFC65446B47ED1454D533611A0B10D04181BA252DA870140` |
| Sửa | `src/main/resources/config/classes.yml` | `CA820D9F0326FB14C65B6038F93B0CF62045379E18203FCB7D809F837AB983F1` |
| Sửa | `src/main/resources/config/races.yml` | `7F77DD07203F6E264C192AB7035218D7E125F7CF71AA53F8F13D9F6B589DD617` |
| Mới | `src/main/resources/config/skills.yml` | `DFA8BD16EB7D97F15969FC3E84C8EC64A43EFDF10BA0B4654F3A508A1D40C766` |
| Mới | `src/test/java/com/ashenrealms/rpg/skills/SkillConfigReaderTest.java` | `61D494FD0A5353526AFAB23AE615E29B30E83FD7CEA178D95285A5BE2598F6CE` |
| Mới | `src/test/java/com/ashenrealms/rpg/skills/SkillCoreTest.java` | `E965F24BBCC9B208E156B04995505180CE9E5929ADD22C367F40A078D5D8076E` |
| Sửa | `src/test/java/com/ashenrealms/rpg/StatFoundationTest.java` | `A7DD573EE75158F5BAD548580445E5C4CDF281C36D5F8F147A72FF926BF0B14B` |
| Mới | WP05_S1_IMPLEMENTATION_REPORT.md | Mục tương ứng trong sha256.csv |
