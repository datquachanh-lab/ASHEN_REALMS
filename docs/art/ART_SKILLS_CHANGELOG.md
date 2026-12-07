# ASHEN REALMS – NHẬT KÝ THAY ĐỔI CUSTOM SKILLS (`ART_SKILLS_CHANGELOG.md`)

**Ngày cập nhật:** 2026-12-06  
**Phạm vi:** Chỉ cập nhật các Custom Skills của dự án; giữ nguyên không sửa đổi 22 repository skills bên thứ ba.

| Skill | Phiên bản | Thay đổi đã thực hiện |
|---|---|---|
| `minecraft-model-export` | `1.0.0 -> 1.1.0` | Bổ sung quy trình đã xác minh: Blender 5.3.0 -> MC Java 1.21.4 Item JSON (`pack_format: 46`, `items/*.json`), Blender -> `.bbmodel` (`format 4.10`, `bedrock`), quy tắc đổi trục Z-up -> Y-up, ghi nhận Blockbench `5.2.4` không có CLI headless |
| `ashen-realms-model-quality-assurance` | `1.0.0 -> 1.1.0` | Bổ sung chính sách **Dynamic Benchmark Budget** (`OWNER-ART-03`), phân tách Blender Export QA / Server Pack QA / Client Visual QA (`MANUAL OWNER TEST REQUIRED`) |
| `bettermodel-integration` *(Mới)* | `1.0.0` | Tạo mới chuyên biệt cho **BetterModel `2.2.0` + Paper `1.21.4` (`V1_21_R3`) + Java 21**, cảnh báo bản `3.0.0–3.8.0` yêu cầu Java 25 (`MajorVersion=69`) |
