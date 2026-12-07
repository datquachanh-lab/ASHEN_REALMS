# ASHEN REALMS – KIỂM TOÁN 31 BLENDER SKILLS (`BLENDER_SKILLS_AUDIT.md`)

**Ngày kiểm toán:** 2026-12-06  
**Chế độ:** `MODEL PIPELINE VALIDATION ONLY`  
**Môi trường:** Blender `5.3.0` | Python `3.12.10` | Node.js `v24.18.0` | Git `2.56.1.windows.2` | Blender MCP (`protocol_version: 18`, `addon_version: [2, 2]`, `source: native`)

---

## 1. Quy ước trạng thái kiểm toán

- **INSTALLED**: Đã cài đặt đầy đủ thư mục skill vào `.agents/skills/`.
- **DISCOVERED**: Antigravity nhận diện được `SKILL.md` và YAML frontmatter hợp lệ (`name`, `description`).
- **STATIC REVIEW PASS**: Đã đọc và kiểm tra tĩnh `SKILL.md`, script tham chiếu, API Blender 5.3.0, không phát hiện lệnh mạng/hệ thống trái phép hoặc API lỗi thời (`BLENDER_EEVEE_NEXT`, `bone.layers`, `action.fcurves`).
- **RUNTIME PASS**: Đã chạy thực tế trên scene thử nghiệm Blender 5.3.0 qua Blender MCP hoặc CLI.
- **NOT TESTED**: Chưa chạy thực thi runtime trong Phase 1.

---

## 2. Nguồn gốc Repository, Commit Hash & License

| Repository | Commit Hash | Ngày Commit | License | Quyết định |
|---|---|---|---|---|
| `EL4CTEO/blender-skills` (`v1.4.2`) | `9e2c3aa` | 2026-12-04 | MIT License | Cài **18/28** skills phù hợp |
| `majidmanzarpour/blender-game-skills` | `f5a1a73` | 2026-12-03 | MIT License | Cài **1/1** skill (`blender-image-to-3d`) |
| `oh-ashen-one/blender-agent-skills` | `e45ebb2` | 2026-09-15 | MIT License | Cài **3/5** skills phù hợp |
| `luckystrker/blender-skill` | `f99d557` | 2026-10-20 | MIT License | **Loại bỏ** (tiếng Nga, trùng `EL4CTEO`) |
| `rayhanrwa1/blender-render-agent-skill` | `40cf9f5` | 2026-11-17 | MIT License | **Loại bỏ** (Blender 3.x/4.x, bash-centric, trùng `EL4CTEO`) |
| `ahujasid/mcp-for-blender` (`v2.5.0`) | `69efd71` | 2026-12-04 | GPL-3.0-or-later | **Không cài** (MCP server đã kết nối sẵn `source: native`, không ghi đè) |

---

## 3. Bảng kiểm toán chi tiết 31 Skills

### A. 18 Skills từ `EL4CTEO/blender-skills` (MIT, commit `9e2c3aa`)

| Skill | Trạng thái | Script | Ghi chú kiểm tra |
|---|---|---|---|
| `blender-core` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** | 3 `.py` | Đã chạy `env_report.py` trên Blender 5.3.0 |
| `blender-asset-qa` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** | 3 `.py` | Đã chạy `qa_check.py` trên `ASHEN_PIPELINE_TEST` |
| `blender-scene-setup` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Chuẩn đơn vị, collection, naming |
| `blender-retopology-uv` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 4 `.py` | Kiểm tra UV, texel density |
| `blender-texturing` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 3 `.py` | Smart material, decal, painting |
| `blender-pbr-materials` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | PBR & color space |
| `blender-texture-baking` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Bake map |
| `blender-character-rigging` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 5 `.py` | Rigify & game skeleton |
| `blender-animation` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 4 `.py` | Blender 5.x channelbag & loop check |
| `blender-hardsurface-modeling` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Giáp/vũ khí cứng |
| `blender-clothing` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Trang phục nhiều lớp |
| `blender-environment-kits` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 4 `.py` | Modular dungeon/environment |
| `blender-game-optimization` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 3 `.py` | Poly budget, LOD |
| `blender-export-pipelines` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | GLB/FBX/USD (bổ trợ, không dùng trực tiếp cho MC Java) |
| `blender-lighting-lookdev` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Studio lighting & turntable |
| `blender-rendering` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Cycles / `BLENDER_EEVEE` |
| `blender-pipeline-automation` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Batch CLI |
| `blender-workflow-recipes` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 0 | Playbook tham khảo |

### B. 1 Skill từ `majidmanzarpour/blender-game-skills` (MIT, commit `f5a1a73`)

| Skill | Trạng thái | Script | Ghi chú kiểm tra |
|---|---|---|---|
| `blender-image-to-3d` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 9 `.py` | Có `references/blender-5-notes.md`, gated orthographic review |

### C. 3 Skills từ `oh-ashen-one/blender-agent-skills` (MIT, commit `e45ebb2`)

| Skill | Trạng thái | Script | Ghi chú kiểm tra |
|---|---|---|---|
| `voxel-diorama-blender` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 2 `.py` | Lưu ý: `SKILL.md` thiếu trường `license:` trong frontmatter (repo dùng MIT) |
| `concept-target-visual-gate` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 0 | Lưu ý: `SKILL.md` thiếu trường `license:` trong frontmatter (repo dùng MIT) |
| `blender-staged-scene-construction` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | 3 `.py` | Lưu ý: `SKILL.md` thiếu trường `license:` trong frontmatter (repo dùng MIT) |

### D. 9 Custom Skills của ASHEN REALMS (MIT, đã hiệu chỉnh theo Mục IV)

| Skill | Phiên bản | Trạng thái | Điều chỉnh đã áp dụng |
|---|---|---|---|
| `minecraft-character-modeling` | `1.1.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (khối & rig test) | Tách Classic 4px & Slim 3px độc lập với giới tính; giữ nguyên 7 chủng tộc Blueprint |
| `minecraft-voxel-modeling` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (khối test) | Hình học khối, chống z-fighting |
| `minecraft-pixel-texturing` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (`Closest` 16×16) | Bỏ giới hạn cứng mật độ texel cho tới khi chốt pipeline |
| `minecraft-character-rigging` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (`armature.collections`) | Kiểm tra xương thân + tai/sừng/đuôi/cánh |
| `minecraft-animation` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (keyframe 1–24) | Xác minh `action.layers` / channelbags trên Blender 5.3.0 |
| `medieval-rpg-modeling` | `1.1.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | Chuyển sang chuẩn **Medieval RPG** (không mặc định Dark Fantasy) |
| `minecraft-model-export` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **NEEDS REVIEW** | Bỏ giới hạn kích thước texture cứng; chờ chốt pipeline Java/Blockbench |
| `ashen-realms-art-direction` | `1.1.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / NOT TESTED | Chuẩn Medieval RPG, giữ nguyên 7 chủng tộc trong `MASTER_BLUEPRINT.md` |
| `ashen-realms-model-quality-assurance` | `1.0.0` | INSTALLED / DISCOVERED / STATIC REVIEW PASS / **RUNTIME PASS** (quy trình Front/Side/Back/3/4) | Đã áp dụng cho `ASHEN_PIPELINE_TEST` |

---

## 4. Kết luận kiểm toán

- **Độ an toàn script:** **PASS** — Quét toàn bộ script trong 31 skills không thấy lệnh tải mạng (`urllib`, `requests`, `curl`, `wget`) hay `os.system`.
- **Tương thích Blender 5.3.0:** **PASS** (tĩnh toàn bộ 31 skills; runtime đã kiểm chứng trên `blender-core`, `blender-asset-qa` và luồng modeling/rig/pixel/animation).
- **Xung đột chỉ dẫn:** Đã loại bỏ hoàn toàn các repo trùng chức năng (`luckystrker`, `rayhanrwa1`) và các skill xung đột (`blender-mcp-isolated-sessions`, `blender-rig-verification`).
