# WP05-S5 · Báo cáo cổng đóng gói ngày 03/12/2026

**WP05-S5 COMPLETE (APPROVED WITH NAMED EXCEPTION WP05-S5-EX-01)**

### Kết quả ban đầu · GATE FAILED

Maven hoàn tất một lượt đóng gói và toàn bộ 590 test đạt. Tiêu chí yêu cầu 0 entry khớp `*Test.class` ghi nhận 3 entry. Đối chiếu tất cả class đã dịch từ `src/test` với JAR cho 0 entry trùng. Ứng viên nằm ở `target/AshenRPG.jar`, chờ Owner nghiệm thu tại thời điểm ghi Rev 1.5.

## Môi trường và thực thi

| Thuộc tính | Ghi nhận |
|---|---|
| Bắt đầu kiểm kê | 2026-12-03T22:02:12.747440+07:00 |
| Hệ điều hành | Windows 11 amd64, build 10.0.26300 |
| Java và Maven | Eclipse Temurin OpenJDK 21.0.13.1+2 LTS, Apache Maven 3.10.2 |
| Locale, encoding, timezone của Maven | en_US, UTF-8, Asia/Saigon (UTC+07:00) |
| Lệnh | `mvn clean package`, 1/1 lượt |
| Kết quả Maven | BUILD SUCCESS, exit 0 |
| Thời gian Maven | 46.525 s, kết thúc 2026-12-03T22:03:13+07:00 |

[Môi trường](../../../.backups/post_wp05_s5_20261203_220212/environment.txt) · [Log Maven đầy đủ](../../../.backups/post_wp05_s5_20261203_220212/mvn_clean_package.log) · [Exit code](../../../.backups/post_wp05_s5_20261203_220212/build_exit_code.txt)

## Hồi quy và định danh Surefire

| Nhóm | Ca đạt |
|---|---:|
| Trước WP-04 (110 M2.1 + 11 WP-02 + 97 WP-01) | 218 |
| WP-04 (13 + 15 + 16 + 17) | 61 |
| WP05-S1 | 15 |
| WP05-S2 | 206 |
| WP05-S3 | 35 |
| WP05-S4 | 55 |
| **Baseline + WP-05** | **279 + 311 = 590/590** |

49 suite. Tổng thuộc tính suite và số node testcase đều là 590, 0 failures, 0 errors, 0 skipped. So multiset (classname, name) cho 0 thiếu, 0 thêm, 0 trùng và 0 đổi tên/thay thế. 279 cặp baseline khớp inventory đã duyệt ở WP04-S5, gồm định danh WP05-R01. Cả 16 kịch bản tự động giữ PASS. [Inventory trước cổng](../../../.backups/post_wp05_s5_20261203_220212/pre_gate_inventory.json) · [Kết quả sau cổng](../../../.backups/post_wp05_s5_20261203_220212/post_gate_verification.json)

## JAR ứng viên

| Kiểm tra | Kết quả |
|---|---|
| SHA-256 WP04-S5 trước clean | `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B` |
| SHA-256 WP05-S5 sau package | `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D` |
| Dung lượng và entries | 14915409 bytes, 515 entries phân biệt |
| ZIP CRC | PASS toàn bộ 515 entries |
| Descriptor và config | plugin.yml khớp nguồn sau filtering name/version theo POM. stats.yml, classes.yml, races.yml, skills.yml khớp từng byte với nguồn. |
| Class trọng yếu | 29/29 entry yêu cầu hiện diện. Danh mục đầy đủ nằm trong JSON sau cổng. |
| Class từ target/test-classes và ba fixture chỉ định | 0 |
| Mẫu loại trừ `*Test.class` | **FAIL · 3 entry** |

Cả ba entry là interface lồng trong `src/main/java/com/ashenrealms/rpg/resources/ResourceRecoveryLog.java` (dòng 45, 50 và 55). Đã đối chiếu trực tiếp các entry với JAR WP04-S5 được lưu trong backup.

| Entry | Khớp từng byte với WP04-S5 |
|---|---|
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TruncateActionForTest.class` | Có |
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$TryLockActionForTest.class` | Có |
| `com/ashenrealms/rpg/resources/ResourceRecoveryLog$WriteActionForTest.class` | Có |

## Bất biến và phạm vi bàn giao

| Artifact | SHA-256 trước | SHA-256 sau |
|---|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` |

Trước và sau cổng, 133 file src/main, 57 file src/test và pom.xml đều khớp manifest S4 (191/191, 0 thêm/thiếu). Quét 64/64 file thuộc skills, combat, database, character/recovery cho 0 import Bukkit/Paper, 0 Thread.sleep, 0 System.currentTimeMillis. DatabaseManager.executeSync vẫn package-private, 0 production callsites, 0 setQueryTimeout và 0 updateBatch.

Lần chạy duy nhất bắt đầu kiểm kê lúc `2026-12-03T22:02:12+07:00`. Bộ lọc tên ban đầu giữ cổng S5 ở trạng thái GATE FAILED để Owner phân xử ba entry trong bảng trên. Bản sao ở `.backups/post_wp05_s5_20261203_220212` lưu bằng chứng của lần chạy này. [Manifest SHA-256](../../../.backups/post_wp05_s5_20261203_220212/sha256.csv)

BASE-08 B tiếp tục hiệu lực. Chưa deploy live/test, boot Paper hoặc thao tác Git. Handoff thiết kế giữ nguyên ranh giới WP-06 (HUD, Normalized 20-Heart Bridge, đa client Paper), WP-03 (updateBatch), M3 và M6.

## Phán quyết chốt · 03/12/2026

**WP05-S5-EX-01 · APPROVED.** Owner duyệt đúng ba interface WP-01 ở bảng entry phía trên. Cả ba khớp từng byte với JAR WP04-S5. Kết quả đối chiếu toàn bộ `target/test-classes` là 0 class test trong JAR. Từ WP-06 áp dụng quy tắc đối chiếu class biên dịch và danh sách ngoại lệ đích danh theo [sổ quyết định Rev 1.6](WP05_06_OWNER_DECISION_REGISTER.md).

**WP05-S5 COMPLETE.** Owner nghiệm thu chính `target/AshenRPG.jar` với SHA-256 `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`, 14915409 bytes, 515/515 entry đạt ZIP CRC và đủ 29/29 class trọng yếu. Hồi quy 590/590 PASS thuộc lần build gốc. WP-01 giữ nguyên và không có lần rebuild khi ký duyệt. JSON chứng cứ trong cả hai bản sao giữ kết quả kiểm tra ban đầu. WP-06 tiếp nhận phạm vi HUD, 20-Heart Bridge và đa client Paper. WP-03 giữ updateBatch. M3/M6 và deploy vận hành theo BASE-08 B vẫn ngoài phạm vi WP-05. [Manifest chốt cuối](../../../.backups/post_wp05_s5_closed_20261203_221150/sha256.csv)
