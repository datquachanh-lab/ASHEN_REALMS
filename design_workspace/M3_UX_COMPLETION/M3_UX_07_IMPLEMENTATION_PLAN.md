# M3_UX_07_IMPLEMENTATION_PLAN.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY` (Không triển khai `UX-S1..UX-S4` khi chưa có quyền Full Implementation)

---

## 1. Lộ trình Triển khai Phân tầng & Ma trận Phân quyền (`Revision 2.1`)

| Chặng | Phạm vi | Quyền hiện hành | Trạng thái & Điều kiện mở cổng |
|---|---|---|---|
| **`UX-S0A`** | **Asset Import & Visual Specification:** Thực hiện đủ 8 bước nhập tài sản (danh sách file, asset identity, kích thước/định dạng, SHA-256 gốc, lưu read-only `originals/`, tạo bản sao `staging/`, mapping Race/Gender/Equipment/UI, phân loại Concept vs 3D Model vs Production-Ready) và chốt `VIS-01..VIS-12` | **`AUTHORIZED`** | **`BLOCKED — ASSET EXPORT REQUIRED`** (Chưa có bản export cục bộ trong workspace) |
| **`UX-S0B`** | **Isolated Rendering Prototype:** Chạy prototype cô lập cho Character & Equipment GUI (`VREF-UI-MAIN`), Combat HUD & Skill Hotbar (`VREF-HUD-BRONZE`), Blacksmith GUI (`VREF-BLACKSMITH-BRONZE`), và Resource Pack rendering (`M3_UX_13`) | **`AUTHORIZED (LIMITED / ISOLATED)`** | Chờ hoàn tất `UX-S0A` & có đủ asset gốc (cấm sửa production source/JAR) |
| **`UX-S1`** | **Structured Outcome Localization & Attribute Removal:** Việt hóa theo `(TxStatus, payloadJson)`, loại bỏ Vanilla `ATTRIBUTE_MODIFIERS` trên Paper `1.21.4`, ẩn internal IDs | **`NOT GRANTED`** | Chờ Owner ký Visual Fidelity Acceptance (`UX-S0B`) & cấp quyền `UX-S1..S4` |
| **`UX-S2`** | **Blacksmith 6-Tab Redesign (`VREF-BLACKSMITH-BRONZE`):** Tách 3 nút `RUNE_INFUSION`, đọc `template.maxSockets()`, Before/After stats, Pity progress, không fallback action sai | **`NOT GRANTED`** | Chờ quyền Full Implementation từ Owner |
| **`UX-S3`** | **Character & Equipment GUI (`VREF-UI-MAIN`) + Hotbar/HUD (`VREF-HUD-BRONZE`):** `CharacterProfileGui` (atomic Equip/Unequip/Compare `M3_UX_14`, giữ `/ashen profile text`), `PaperHotbar` 31 skills × 7 states (Slot 1–7, `amount == 1`), `ActionBarFormatter` | **`NOT GRANTED`** | Chờ quyền Full Implementation từ Owner |
| **`UX-S4`** | **Resource Pack Production Integration & Full Gate:** Tích hợp asset đã duyệt, chạy `705 + N` tests, `mvn clean package`, sandbox & Visual Acceptance | **`NOT GRANTED`** | `GIT-01=B`, `BASE-08 B`, `WP05-S5-EX-01` |

---

## 2. Ràng buộc Cứng

- **Không tự cấp quyền `UX-S1..UX-S4`** từ việc `UX-D01..UX-D05` được duyệt.
- **Không chạy `UX-S0B` bằng asset giả/AI-generated** khi chưa có bản export gốc từ Owner.
- Nếu bất kỳ phần tử nào của `VREF-UI-MAIN`, `VREF-HUD-BRONZE`, hoặc `VREF-BLACKSMITH-BRONZE` gặp giới hạn Vanilla Client `1.21.4` trong `UX-S0A`/`UX-S0B`, phải lập **`OPEN_DECISION`** trình Owner.
