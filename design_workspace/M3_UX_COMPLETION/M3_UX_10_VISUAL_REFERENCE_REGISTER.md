# M3_UX_10_VISUAL_REFERENCE_REGISTER.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Sổ Đăng ký Visual References Đã Khóa (`Revision 2.1`)

| Ref ID | Interface / Domain | Authoritative Source | Owner Status | Local Export Audit |
|---|---|---|---|---|
| **`VREF-UI-MAIN`** | Character & Equipment GUI (`7` Races × `Male/Female` = `14` models + original UI layout/slots/stats/ornaments) | `https://drive.google.com/drive/folders/1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e?usp=drive_link` | **`AUTHORITATIVE — OWNER APPROVED — LOCKED`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| **`VREF-HUD-BRONZE`** | Combat HUD (`HP/MP/STA/Poise/Dash`) & Skill Hotbar (`Slot 1..7`) nâu đồng | Owner-approved Bronze HUD concept | **`OWNER APPROVED — LOCKED`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| **`VREF-BLACKSMITH-BRONZE`** | Blacksmith 6-Tab GUI nâu đồng | Owner-approved Bronze Blacksmith concept | **`OWNER APPROVED — LOCKED`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VREF-UI-MODELS` | Shared Models & Game UI | Drive `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN` | `OWNER LOCKED` | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VREF-WPN-3D` | 12 Weapon Lines (`T1..T7`) | Drive `1yuLx29yWteESAWElRPmL5s95vualiuYl` | `OWNER LOCKED` | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VREF-ARM-3D` | 4 Armor Pieces (`HELMET..BOOTS`) | Drive `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7` | `OWNER LOCKED` | `BLOCKED — ASSET EXPORT REQUIRED` |

> [!CAUTION]
> **Strict Palette & Design Separation:** Không áp dụng palette nâu đồng của `VREF-HUD-BRONZE` hoặc `VREF-BLACKSMITH-BRONZE` lên Character & Equipment GUI (`VREF-UI-MAIN`). Mọi thông số `filename`, `dimensions`, `format`, `SHA-256` của các file gốc đang ở trạng thái `BLOCKED` do chưa có export cục bộ trong workspace (`0` tệp `.png`/`.jpg`/`.webp`/`.bbmodel`/`.ttf` tìm thấy).

---

## 2. Phân biệt 3 Tầng Tài sản

1. **Concept Image:** Ảnh thiết kế tham chiếu của Owner (`VREF-UI-MAIN`, `VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`).
2. **3D Source Model:** Tệp model gốc (`.bbmodel` / `.json` + texture gốc) của 14 biến thể nhân vật, 12 dòng vũ khí, 4 mảnh giáp.
3. **Production-Ready Asset:** Tài sản đã được kiểm định định dạng, kích thước, UV, và khả năng hiển thị trên Vanilla Client `1.21.4` thông qua `UX-S0A` & `UX-S0B`.

---

## 3. Đặc tả `VIS-01..VIS-12` cho Giai đoạn `UX-S0A` & `UX-S0B`

| ID | Screen / Artifact | Locked Reference | Status |
|---|---|---|---|
| `VIS-01` | Character Profile (`7` Races × `Male/Female` = `14` variants) | **`VREF-UI-MAIN`** (+ `VREF-UI-MODELS`) | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-02` | Combat HUD & Skill Hotbar (`Slot 1..7` + Dash) | **`VREF-HUD-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-03` | Equipment Management (Equip / Unequip / Compare) | **`VREF-UI-MAIN`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-04` | Blacksmith — `CRAFT_T1` | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-05` | Blacksmith — `TIER_UPGRADE` | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-06` | Blacksmith — `REPAIR` | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-07` | Blacksmith — `RUNE_INFUSION` (3 nút + Socket states) | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-08` | Blacksmith — `STONE_FUSION` (5:1) | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-09` | Blacksmith — `STAT_PREVIEW` (Before/After) | **`VREF-BLACKSMITH-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
| `VIS-10` | Item Tooltip (Zero Vanilla Attributes, Vietnamese) | `M3_UX_05` | `READY FOR UX-S0B PROTOTYPE` |
| `VIS-11` | Transaction Feedback & Structured Result Banners | `M3_UX_05` | `READY FOR UX-S0B PROTOTYPE` |
| `VIS-12` | Skill Icon Library (`31` skills × 7 states) | `skills.yml` + **`VREF-HUD-BRONZE`** | `BLOCKED — ASSET EXPORT REQUIRED` |
