# M3_UX_21 — ASSET DISCOVERY AND IMPORT MANIFEST

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** M3-UX-01 — Phase UX-S0A  
**Date:** 2026-12-06  
**Full Machine Manifest:** `asset_workspace/m3_ux/manifests/imported_assets_manifest.json`

---

## 1. Google Drive Discovery Summary

| Reference ID | Drive Folder ID | Files Found | Files Imported | Staging Path |
| :--- | :--- | :---: | :---: | :--- |
| `VREF-UI-MAIN` | `1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e` | 29 | 29/29 | `asset_workspace/m3_ux/staging/VREF-UI-MAIN/` |
| `VREF-UI-MODELS` | `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN` | 29 (mirror of `VREF-UI-MAIN`) | 29/29 (shared) | `asset_workspace/m3_ux/staging/VREF-UI-MAIN/` |
| `VREF-ARM-3D` | `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7` | 11 | 11/11 | `asset_workspace/m3_ux/staging/VREF-ARM-3D/` |
| `VREF-WPN-3D` | `1yuLx29yWteESAWElRPmL5s95vualiuYl` | 36 | 36/36 | `asset_workspace/m3_ux/staging/VREF-WPN-3D/` |
| **TOTAL UNIQUE** | — | **76** | **76/76** | `asset_workspace/m3_ux/originals/` & `staging/` |

---

## 2. Asset Classification Breakdown

1. **`VREF-UI-MAIN` (29 files):**
   - **14 × `Race-Gender.webp` (`1376x768` / `1377x768`):** Race Selection UI reference screens for all 7 races × Male/Female (`Human`, `High Elf`, `Dwarf`, `Drakari`, `Beastfolk`, `Umbrakin`, `Seraphim`). Classification: `REFERENCE_IMAGE`.
   - **1 × `Hồ Sơ Chiến Binh Voxel Huyền Bí-1.png` (`1448x1086`):** Human Male Character Profile UI (`Purple Stone Frame`, `Antique Gold` corners, `Parchment` panel `#49352D`, HP/MP/STA/Poise bars, Base & Combat Stats). Classification: `REFERENCE_IMAGE`.
   - **12 × UUID `.png` (`1448x1086`):** Racial Character Profile UI screens (e.g., `0db16a93-2ae2-4361-8d55-b7d423dbd59d.png` = High Elf Female). Classification: `REFERENCE_IMAGE`.
   - **2 × UUID `.png` (`1536x1024`):**
     - `3a723d75-9bd1-482d-a193-6511a6dafc2f.png`: `WEAPON COLLECTION - 28 CONCEPTS` master design sheet. Classification: `CONCEPT_IMAGE`.
     - `74a2daea-5a88-4db9-88db-6be45bcf3f19.png`: `ARMOR & EQUIPMENT MASTER DESIGN` sheet. Classification: `CONCEPT_IMAGE`.

2. **`VREF-ARM-3D` (11 files):**
   - **11 × `.png` (`1536x1024`):** Racial & Class Armor Concept Boards (e.g., `Bộ Sưu Tập Giáp Người Lùn ACB-03.png`, `Bảng thiết kế giáp Vanguard Human.png`, etc.). Classification: `CONCEPT_IMAGE`.

3. **`VREF-WPN-3D` (36 files):**
   - **28 × `<race>_<class>.png` (`185..195 x 64..71`):** 2D side-view weapon sprites for all `7` races × `4` classes (`vanguard`, `arcanist`, `ranger`, `warden`). Classification: `2D_SPRITE_CONCEPT` (non-square dimensions).
   - **8 × UUID `.png` (`1536x1024`):** Detailed Racial Weapon Spec sheets (e.g., `09d13b07-b7b2-4e26-84d3-5278a2d6d760.png` = `SERAPHIM - WEAPON COLLECTION WCB-07` with Multi-View, Shape Breakdown, Material Palette, Tier Evolution T1–T5+, Inventory Icons). Classification: `CONCEPT_IMAGE`.

---

## 3. Exact Missing / Unsupplied Assets (`BLOCKED` / `OPEN_DECISION`)

| Missing Asset Category | Search / Audit Evidence | Status |
| :--- | :--- | :--- |
| **`ORIGINAL_3D_SOURCE` (`.bbmodel`, `.blend`, `.glb`, `.obj`)** | `gdrive readonly search --name-contains ".bbmodel"` & `".blend"` returned `[]`; all 76 Drive files are `.png`/`.webp`. | **MISSING FROM DRIVE** (`CASE B` Blender Reconstruction Authorization required) |
| **`VREF-HUD-BRONZE` (Bronze HUD concept)** | `gdrive readonly search --name-contains "HUD"` returned `[]`; not among 76 imported files. | **MISSING FROM DRIVE** |
| **`VREF-BLACKSMITH-BRONZE` (Blacksmith Bronze GUI concept)** | `gdrive readonly search --name-contains "Blacksmith"` returned `[]`; not among 76 imported files. | **MISSING FROM DRIVE** |

> **Epistemic Integrity:** No 2D `.png`/`.webp` concept sheet is claimed as a 3D source file. Exact SHA-256 hashes, byte counts, and dimensions for all 76 files are recorded in `asset_workspace/m3_ux/manifests/imported_assets_manifest.json`.
