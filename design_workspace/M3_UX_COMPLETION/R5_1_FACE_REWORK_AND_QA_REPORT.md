# R5_1_FACE_REWORK_AND_QA_REPORT.md

**Work Package:** M3-UX-S0 (Revision R5.1)  
**Scope:** Crisp 16x16 Minecraft-Style Blocky Face Rework, R5-ANIM-001 Upright Fix, Daylight Visual QA, & Full 19-Model Expansion  
**Grounded Evidence:** Board `#214`–`#221`, `asset_workspace/m3_ux/r5_1/manifests/R5_1_PILOT_BUILD_MANIFEST.json`, `asset_workspace/m3_ux/r5_1/manifests/R5_1_ALL19_BUILD_MANIFEST.json`

---

## 1. Executive Summary

Revision **R5.1** resolves the R5 facial style and animation feedback by replacing semi-realistic/noisy facial shading and vertical barcode hair stripes with a unified **16x16 Minecraft-style blocky face language** (upscaled 2x nearest-neighbor to 32x32) and blocky hair clusters across all **14 Race/Gender** characters (`human`, `high_elf`, `dwarf`, `drakari`, `beastfolk`, `umbrakin`, `seraphim` × `male`/`female`) plus **5 Armor/Equipped** `.bbmodel` 4.10 rigs (**19 `.bbmodel` files total**). It also resolves defect **`R5-ANIM-001`** by restoring upright root/hip posture on `turn`, `equip_interact`, and `rpg_skill`.

Independent Visual QA (`r51-visual-qa`) inspected all 6 daylight render sheets against `staging/VREF-UI-MAIN/*.webp` and issued **PASS (97/100)** for both the Pilot 6+3 gate (`#216`) and the All-14 expansion gate (`#221`).

---

## 2. Pilot 6 + Armored 3 Rework & Visual QA (`#214`–`#216`)

### 2.1 Pilot Scope
- **6 Base Characters:** `human_male` (Classic-4px, 14 elements), `human_female` (Slim-3px, 16 elements), `seraphim_male` (Classic-4px, 26 elements), `seraphim_female` (Slim-3px, 26 elements), `umbrakin_female` (Slim-3px, 23 elements), `drakari_male` (Classic-4px, 18 elements).
- **3 Armored Equipped Models:** `human_male_vanguard_t1` (51 elements), `human_male_vanguard_t7` (62 elements), `umbrakin_female_vanguard_t1` (55 elements).
- **Render Evidence (`asset_workspace/m3_ux/r5_1/renders/`):**
  - `r5_1_face_before_after_comparison.png`
  - `r5_1_pilot6_daylight_sheet.png`
  - `r5_1_armor3_daylight_sheet.png`
  - `r5_1_distance_readability.png`
  - `r5_1_animations_upright_sheet.png`

### 2.2 Pilot Visual QA Scores (`board:#216`)
| QA Dimension | Score | Verified Result |
| :--- | :--- | :--- |
| **MC Blocky Face Fidelity** | **97/100** | Crisp 2x2 MC blocks, 2–3px eyes with specular highlight, 1-row brows/mouth, subtle 1-row nose hint; matches `VREF-UI-MAIN` style. |
| **Anti-Defect Compliance** | **98/100** | **ZERO** semi-realistic noses/lips, **ZERO** portrait-miniature noise, **ZERO** barcode hair stripes. |
| **Daylight & Distance Readability** | **96/100** | Clean readability at 1x, 0.5x, and 0.25x scales in bright daylight (minor composite box padding note only). |
| **Armor + Face Clearance** | **97/100** | T1 and T7 helmets frame faces cleanly on Classic-4px and Slim-3px rigs with zero clipping or z-fighting. |
| **R5-ANIM-001 Uprightness** | **98/100** | All 7 key poses (`idle`, `walk`, `run`, `turn`, `equip_interact`, `rpg_skill`, `dash`) verified upright where expected across all 6 pilots. |
| **Overall Pilot Verdict** | **PASS (97/100)** | Approved for full 14-character + 5-armor expansion. |

---

## 3. Full 19-Model Expansion & All-14 Visual QA (`#217`–`#221`)

### 3.1 Remaining 8 Characters + 2 Standalone Armor Models
- **8 Additional Characters (`asset_workspace/m3_ux/r5_1/bbmodel/characters/`):**
  - `high_elf_male` (Classic-4px, 18 elements, 12 animations)
  - `high_elf_female` (Slim-3px, 18 elements, 12 animations)
  - `dwarf_male` (Classic-4px, 17 elements, 12 animations)
  - `dwarf_female` (Slim-3px, 16 elements, 12 animations)
  - `drakari_female` (Slim-3px, 22 elements, 12 animations)
  - `beastfolk_male` (Classic-4px, 17 elements, 12 animations)
  - `beastfolk_female` (Slim-3px, 17 elements, 12 animations)
  - `umbrakin_male` (Classic-4px, 18 elements, 12 animations)
- **2 Standalone Armor Models (`asset_workspace/m3_ux/r5_1/bbmodel/armor/`):**
  - `human_vanguard_t1_armor` (39 elements, 12 animations)
  - `human_vanguard_t7_armor` (51 elements, 12 animations)
- **Total `.bbmodel` 4.10 Files Verified:** **19 / 19** (`14` characters + `3` equipped + `2` standalone armor).

### 3.2 All-14 Visual QA Verdict (`board:#221`)
- **Inspected Sheet:** `asset_workspace/m3_ux/r5_1/renders/r5_1_all14_daylight_sheet.png`
- **Verdict:** **PASS (97/100)**
- **Verified:** All 14 Race/Gender models share a unified crisp 16x16 Minecraft-style blocky face language with zero semi-realistic noses/lips, zero portrait-miniature noise, zero barcode hair stripes, strong race/gender identity (ears, horns, tails, wings, crowns, braided beard, asymmetric Drakari scales, Umbrakin male dark-skin eye contrast), and bright daylight readability.

---

## 4. Honest Epistemic Boundaries

- **Measured:** Blender 5.3.0 builds, `.bbmodel` 4.10 exports (19/19), 6 daylight render sheets, and independent `r51-visual-qa` inspection (`97/100` Pilot, `97/100` All-14).
- **Pending Live Client Test:** `PLAYABLE_CHARACTER_QA: PENDING_CLIENT_TEST`, `REAL_CLIENT_QA: PENDING`, and `OWNER_ACCEPTANCE_QA: PENDING_OWNER` remain open until the Project Owner connects with a live Minecraft Java 1.21.4 client to `127.0.0.1:25575`.
