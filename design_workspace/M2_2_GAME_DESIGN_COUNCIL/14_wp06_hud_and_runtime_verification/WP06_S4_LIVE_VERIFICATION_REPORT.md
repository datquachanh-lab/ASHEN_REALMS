# WP06_S4 · Báo cáo Nghiệm thu Live Sandbox & Chốt Chặng WP06-S4

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2c · WP06-S4 · 05/12/2026**

## 1. Tóm tắt Phiên kiểm chứng Live & Bản vá phát sinh

1. **Phiên 1 (`s4_server_20261205_230320.log`):**
   - `AshenTester1` (`22:58:42`) và `AshenTester2` (`22:58:47`) kết nối vào sandbox `.runtime_sandbox/wp06_s4_20261204_130304/` (`127.0.0.1:25568`).
   - Log phát hiện `NullPointerException` tại `PaperHotbar.syncCooldowns` (`1,858` lần) do `SkillHotbar.binding(...)` trả về `null` cho các slot chưa gắn skill.
2. **Bản vá & Kiểm chứng hồi quy:**
   - Bổ sung `if (b == null) continue;` trong `PaperHotbar.syncCooldowns(...)` và thêm ca test slot `null` vào `VanillaIsolationAndCooldownTest`.
   - Chạy `mvn -q test`: **`640/640 PASS`**, `0 failures`, `0 errors`, `0 skipped`.
   - Build lại staging JAR `AshenRPG-wp06-s3-staging.jar` (`SHA-256: 943906976370BBEC87E2765ECBA735C30C9D67D1DF658929D620687DF6AA24DA`) và khôi phục nguyên vẹn `target/AshenRPG.jar` (`567E3CEA...`).
3. **Phiên 2 (`s4_server_20261205_231900.log` — sau bản vá):**
   - `AshenTester` (`Test2`, `23:10:06`) vào server, thực hiện `/ashen class`, `/ashen profile`, `tutorial = true`, chọn class, kiểm tra death/Sanctuary fallback (`23:18:00`), thoát (`23:18:50`) và `stop` sạch (`23:18:59`).
   - **`Exceptions/Errors: 0`**.
4. **Quyết định Owner (`05/12/2026`):**
   - Owner trực tiếp xác nhận đã kiểm tra thực tế đạt yêu cầu, miễn trừ bằng chứng ảnh chụp (`0` ảnh chụp trong `S4_EVIDENCE/`) và ký chốt **`WP06-S4 COMPLETE`** (`WP06-QA-12..14 = PASS` theo `OWNER_SIGNED_OFF`).

## 2. Danh mục Bằng chứng thực tế trong `S4_EVIDENCE/`

| Tệp | Dung lượng (bytes) | SHA-256 | Ghi chú |
|---|---|---|---|
| `ashen_realms_s4_20261205_230320.db` | `61,440` | `106DA4E9C465F78B18EB7E8F23A125C7D4656077F01D770723C7B58E7F241608` | DB phiên 1 (`AshenTester1`, `AshenTester2`) |
| `s4_server_20261205_230320.log` | `1,626,896` | `EF2E16AAAE10429C70451EE8DA921CEFD4EA669E4768F24333960BF4DC746C2B` | Log phiên 1 (phát hiện NPE `syncCooldowns`) |
| `ashen_realms_s4_20261205_231900.db` | `61,440` | `6E00B1A2DD6FA97EECEC4A8F6D2829A26D72478923516326B1FB94272CC4C275` | DB phiên 2 (sau bản vá) |
| `s4_server_20261205_231900.log` | `10,231` | `E8E3C51C09BA06C84A0DE9C37DBC0339CFD9D7115E61099AF94664BE07E52813` | Log phiên 2 (`0` Exception/Error, tắt sạch) |
| Ảnh chụp `group1..4` | `0` tệp | `N/A` | Owner miễn trừ ngày `05/12/2026` |

## 3. Xác nhận Hồi quy & Protected Artifacts

- **Maven Surefire (`mvn -q test`):** **`640/640 PASS`**, `0 failures`, `0 errors`, `0 skipped`.
- **QA Matrix (`WP06_05` Rev `1.4`):** **`14/14` kịch bản (`WP06-QA-01..14`) đạt `PASS`**.
- **Protected Artifacts (`3/3` khớp SHA-256 tuyệt đối):**
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
  - `target/AshenRPG.jar`: `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`
