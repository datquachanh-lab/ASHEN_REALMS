# M3_UX_16_OWNER_VISUAL_DIRECTION_REGISTER.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Work Package `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`2026-12-06`)
> **Status:** `5/5 UX DECISIONS APPROVED — VISUAL REFERENCES LOCKED`

---

## 1. Sổ Phê duyệt Chính thức của Project Owner (`Revision 2.1`)

| Decision ID | Scope | Status | Authority & Date |
|---|---|---|---|
| `UX-D01` | Combat HUD & Skill Hotbar (`WP-UX01`, `WP-UX02`) | **`APPROVED`** | Project Owner (`2026-12-06`) |
| `UX-D02` | Character & Equipment GUI (`WP-UX03`) — **LOCKED to `VREF-UI-MAIN`** | **`APPROVED — LOCKED`** | Project Owner (`2026-12-06`) |
| `UX-D03` | Blacksmith 6-Tab Redesign (`WP-UX04`) | **`APPROVED`** | Project Owner (`2026-12-06`) |
| `UX-D04` | Tooltip Localization & Vanilla Attribute Removal (`WP-UX05`) | **`APPROVED`** | Project Owner (`2026-12-06`) |
| `UX-D05` | UX Delivery Roadmap & Governance (`UX-S0A`/`UX-S0B` authorized; `UX-S1..S4` still gated) | **`APPROVED (LIMITED)`** | Project Owner (`2026-12-06`) |

---

## 2. Sổ Tham chiếu Hình ảnh Đã Khóa (Strict Per-Interface Isolation)

| Ref ID | Interface Scope | Authoritative Source | Status | Isolation Rule |
|---|---|---|---|---|
| **`VREF-UI-MAIN`** | Character & Equipment GUI (7 Races × Male/Female = 14 models + original UI) | `https://drive.google.com/drive/folders/1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e?usp=drive_link` | `AUTHORITATIVE — OWNER APPROVED — LOCKED` | Nguồn bắt buộc duy nhất cho Character & Equipment GUI. **Không** áp palette nâu đồng của HUD/Blacksmith đè lên Character GUI. |
| **`VREF-HUD-BRONZE`** | Combat HUD (`HP/MP/STA/Poise/Dash`) & Skill Hotbar (`Slot 1..7`) | Concept HUD nâu đồng đã được Owner duyệt | `OWNER APPROVED — LOCKED` | Chỉ áp dụng cho Combat HUD & Skill Hotbar; giữ nguyên bảng màu nâu đồng đã duyệt. |
| **`VREF-BLACKSMITH-BRONZE`** | Blacksmith 6-Tab GUI (`CRAFT_T1..STAT_PREVIEW`) | Concept Blacksmith nâu đồng đã được Owner duyệt | `OWNER APPROVED — LOCKED` | Chỉ áp dụng cho Blacksmith GUI; giữ nguyên bảng màu nâu đồng đã duyệt. |
| `VREF-UI-MODELS` | Shared Models & Game UI | Drive `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN` | `OWNER LOCKED` | Bảo toàn nguyên trạng read-only khi export. |
| `VREF-WPN-3D` | 12 Weapon Lines (`T1..T7`) | Drive `1yuLx29yWteESAWElRPmL5s95vualiuYl` | `OWNER LOCKED` | Bảo toàn nguyên trạng read-only khi export. |
| `VREF-ARM-3D` | 4 Armor Pieces (`HELMET..BOOTS`) | Drive `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7` | `OWNER LOCKED` | Bảo toàn nguyên trạng read-only khi export. |

---

## 3. Phạm vi Quyền Hạn Hiện Hành (`Updated Authorization`)

| Phase | Scope | Authorization Status | Current Gate |
|---|---|---|---|
| **`UX-S0A`** | Asset Import & Visual Specification (SHA-256, read-only originals, staging copies, mapping, `VIS-01..VIS-12`) | **`AUTHORIZED`** | **`BLOCKED — ASSET EXPORT REQUIRED`** |
| **`UX-S0B`** | Isolated Rendering Prototype (Character & Equipment GUI, HUD & Skill Hotbar, Blacksmith GUI, Resource Pack rendering) | **`AUTHORIZED (LIMITED / ISOLATED)`** | Gated on `UX-S0A` actual asset export |
| **`UX-S1..UX-S4`** | Full Production Implementation, Packaging & Integration | **`NOT GRANTED`** | Requires Owner Visual Fidelity Acceptance after `UX-S0B` |
