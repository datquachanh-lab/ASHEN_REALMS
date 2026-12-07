# M3_UX_11_ASSET_INVENTORY_AND_MAPPING.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Local Workspace Scan & Import Readiness (`UX-S0A`)

- **Scan Result (`2026-12-06`):** `0` local asset files (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bbmodel`, `.mcmeta`, `.ttf`, `.otf`) found outside build/runtime directories.
- **Gate Status:** **`BLOCKED — ASSET EXPORT REQUIRED`**. Không tuyên bố bất kỳ tài sản nào là `production-ready` khi chưa hoàn tất đủ 8 bước nhập tài sản tại [M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md).

---

## 2. Schema Kiểm kê Khi Có Asset Export (8 Bắt buộc)

Mọi tệp được export từ Drive phải được ghi vào bảng kiểm kê thực tế với đủ 8 trường:
1. `filename` & đường dẫn read-only trong `originals/` (cấm ghi đè; chỉ copy sang `staging/` để xử lý)
2. `asset_identity` (khớp Race / Gender / Equipment / UI)
3. `dimensions_px` & `format`
4. `original_sha256`
5. `storage_mode`: `READ_ONLY_ORIGINAL` vs `STAGING_COPY`
6. `domain_mapping`: `Race / Gender / Slot / GUI Screen`
7. `asset_tier`: `CONCEPT_IMAGE` | `3D_SOURCE_MODEL` | `PRODUCTION_READY_ASSET`
8. `paper_1_21_4_status`: `VERIFIED` | `PROTOTYPE_REQUIRED` | `OPEN_DECISION`

---

## 3. Authoritative Mapping Registry (Chờ Điền Metadata Export)

| Domain | Count | Target Asset Identities | Authoritative Reference | Current Status |
|---|---:|---|---|---|
| **Original Character Models (`7` Races × `Male/Female`)** | **`14`** | `human_{male,female}`, `high_elf_{male,female}`, `dwarf_{male,female}`, `drakari_{male,female}`, `beastfolk_{male,female}`, `umbrakin_{male,female}`, `seraphim_{male,female}` | **`VREF-UI-MAIN`** / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Character & Equipment UI Chrome** | `TBD` | Original frame, equipment slot layout, stat panel, ornaments | **`VREF-UI-MAIN`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Combat HUD & Skill Hotbar UI** | `TBD` | Bronze HUD bars (`HP/MP/STA/Poise/Dash`), Hotbar frame | **`VREF-HUD-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Blacksmith 6-Tab UI** | `TBD` | Bronze Blacksmith panels, tabs, buttons, socket overlays | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Weapons (`12` lines)** | `12` | `ashen:weapon/<line>` | `VREF-WPN-3D` (`1yuLx29y...`) | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Armor (`4` pieces)** | `4` | `ashen:armor/<id>` + `ashen:layer/ashen_sentinel` | `VREF-ARM-3D` (`1cpDA2PW...`) | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Accessories (`2`), Materials (`14`), Stones (`7`), Runes (`6`)** | `29` | `ashen:accessory/*`, `ashen:mat/*`, `ashen:stone/*`, `ashen:rune/*` | `VREF-UI-MODELS` (`14u1-TdO...`) | `BLOCKED — ASSET EXPORT REQUIRED` |
| **Skill Icons (`31` skills in `skills.yml`)** | `31` | `ashen:skill/<skill_id>` *(PROPOSED)* | **`VREF-HUD-BRONZE`** / `VREF-UI-MODELS` | `BLOCKED — ASSET EXPORT REQUIRED` |
