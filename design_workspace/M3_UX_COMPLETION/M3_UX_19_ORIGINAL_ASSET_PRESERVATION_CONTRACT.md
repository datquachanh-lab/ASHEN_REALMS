# M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Work Package `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Status:** `AUTHORITATIVE — OWNER APPROVED — LOCKED`
> **Mode:** `DESIGN & GOVERNANCE CONTRACT — NO SOURCE EDITS / NO BUILD / NO ASSET MUTATION`

---

## 1. Mục đích & Phạm vi Bất biến

Tài liệu này khóa hợp đồng bảo toàn tài sản gốc (Original Asset Preservation Contract) cho toàn bộ Milestone 3 UX (`M3-UX-01`), bao gồm:
- Toàn bộ thiết kế nhân vật **7 Chủng tộc × 2 Giới tính = 14 biến thể gốc**.
- Toàn bộ bố cục giao diện Nhân vật & Trang bị gốc (`VREF-UI-MAIN`: `https://drive.google.com/drive/folders/1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e?usp=drive_link`).
- Toàn bộ giao diện Combat HUD & Skill Hotbar nâu đồng (`VREF-HUD-BRONZE`) và Blacksmith GUI nâu đồng (`VREF-BLACKSMITH-BRONZE`).
- Toàn bộ model Vũ khí (`1yuLx29yWteESAWElRPmL5s95vualiuYl`), Giáp (`1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7`), và Model/UI (`14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN`) đã được Owner khóa.

---

## 2. Danh mục 14 Biến thể Nhân vật Gốc Bắt buộc Bảo toàn (`7` Races × `Male/Female`)

| # | Race | Male Variant ID (`LOCKED`) | Female Variant ID (`LOCKED`) | Source Authority | Export Status |
|---:|---|---|---|---|---|
| 1 | **Human** | `human_male` | `human_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 2 | **High Elf** | `high_elf_male` | `high_elf_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 3 | **Dwarf** | `dwarf_male` | `dwarf_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 4 | **Drakari** | `drakari_male` | `drakari_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 5 | **Beastfolk** | `beastfolk_male` | `beastfolk_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 6 | **Umbrakin** | `umbrakin_male` | `umbrakin_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| 7 | **Seraphim** | `seraphim_male` | `seraphim_female` | `VREF-UI-MAIN` / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |

---

## 3. Danh mục Nghiêm cấm Tuyệt đối (Hard Prohibitions)

Không bất kỳ agent, công cụ hay kỹ sư nào được tự ý thay đổi:
1. **Character Geometry** (hình khối / mesh / voxel structure).
2. **Character Proportions** (tỷ lệ cơ thể).
3. **Character Silhouette** (đường nét nhận diện tổng thể).
4. **Character Textures** (bề mặt, UV, chi tiết vẽ tay).
5. **Character Colors** (bảng màu gốc).
6. **Character Hairstyles** (kiểu tóc).
7. **Character Facial Design** (khuôn mặt, biểu cảm, mắt).
8. **Original UI Layout** (bố cục gốc của `VREF-UI-MAIN`, `VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`).
9. **Equipment Slot Positions** (vị trí các ô trang bị gốc).
10. **Stat Panel Layout** (bố cục bảng chỉ số gốc).
11. **Original UI Ornamentation** (hoa văn, khung viền, đá tím, vàng cổ).
12. **Original Weapon Models** (`1yuLx29yWteESAWElRPmL5s95vualiuYl`).
13. **Original Armor Models** (`1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7`).
14. **Original Asset Identity** (không đổi tên/danh tính làm mất truy vết).

**Cấm tuyệt đối:**
- Không tạo model thay thế.
- Không tự đơn giản hóa model.
- Không tự thay đổi phong cách nghệ thuật.
- Không sử dụng AI-generated replacement assets.
- Không ghi đè file gốc (bản gốc luôn ở chế độ **read-only**).
- Không áp dụng bảng màu nâu đồng của `VREF-HUD-BRONZE` / `VREF-BLACKSMITH-BRONZE` đè lên Character & Equipment GUI (`VREF-UI-MAIN`) nếu làm thay đổi thiết kế Character GUI đã LOCK.

---

## 4. Quy trình Nhập Tài sản Bắt buộc (`UX-S0A` Asset Import Protocol)

Khi Owner cung cấp bản export cục bộ từ Google Drive, bắt buộc thực hiện đủ 8 bước trước khi dùng trong prototype `UX-S0B`:
1. Lập danh sách file đầy đủ (`filename`, đường dẫn tương đối).
2. Ghi nhận `asset_id` / danh tính tài sản khớp với bảng mapping.
3. Ghi nhận kích thước (`width × height px`, dung lượng byte) và định dạng (`.png`, `.bbmodel`, `.json`, `.ttf`, v.v.).
4. Tính và lưu mã **SHA-256** cho từng tệp gốc.
5. Lưu trữ bản gốc tại thư mục read-only bất biến (`originals/`), tuyệt đối không sửa trực tiếp.
6. Chỉ tạo bản sao làm việc trong thư mục `staging/` khi xử lý cắt texture hoặc đóng gói Resource Pack thử nghiệm.
7. Lập bảng ánh xạ 1-1 giữa từng tệp và `Race / Gender / Equipment / UI`.
8. Phân loại rạch ròi: **Concept Image** vs **3D Source Model** vs **Production-Ready Resource Pack Asset** (không bao giờ tuyên bố production-ready khi chưa kiểm tra định dạng và khả năng tích hợp trên Paper `1.21.4`).

---

## 5. Quy tắc Leo thang (`OPEN_DECISION` Protocol)

Nếu phát hiện bất kỳ tệp tài sản nào bị thiếu, sai định dạng, hoặc **không thể tái hiện chính xác** trên Vanilla Client Minecraft Java `1.21.4`:
1. **DỪNG NGAY** hạng mục đó.
2. Mở một mục **`OPEN_DECISION`** kèm bằng chứng kỹ thuật chính xác (tệp thiếu, giới hạn engine/client `1.21.4`, phương án đề xuất).
3. Báo cáo trực tiếp cho Project Owner quyết định — **tuyệt đối không tự chọn phương án thay thế**.
