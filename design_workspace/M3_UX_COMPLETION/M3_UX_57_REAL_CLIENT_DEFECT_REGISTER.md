# M3_UX_57_REAL_CLIENT_DEFECT_REGISTER.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Complete register of all 12 real-client defects (R3-DEF-001..012) identified in R2 live MC 1.21.4 testing and their R3 resolution status.

## Summary
- **Auditor:** `r3-root-cause` (`board:#129`)
- **Total Defects:** 12 (`7 CRITICAL`, `5 HIGH`) across taxonomy categories `A..G`.
- **Resolution in R3:**
  - **Fixed Across Full Pack (5):** `R3-DEF-003` (16/16 worn `humanoid/` alpha=0 face cutout), `R3-DEF-007` (14/14 `character/` exports), `R3-DEF-008` (31/31 64x64 painterly skill icons), `R3-DEF-009` (`attribute_modifiers` hidden on isolated mock `/give`), `R3-DEF-010` (Vietnamese `[DỮ LIỆU MÔ PHỎNG]` lore).
  - **Fixed in Pilot Scope (5):** `R3-DEF-001`, `R3-DEF-002`, `R3-DEF-011` (9 pilot weapons + 8 pilot armor pieces), `R3-DEF-004`, `R3-DEF-005` (`human_vanguard_t1` vs `t7` 64x32 worn textures). Non-pilot R2 weapons remain unremediated and are flagged in `R3_GALLERY/index.html` under **Failed Assets**.
  - **Mitigated Vanilla Limit (1):** `R3-DEF-006` (Vanilla 1.21.4 `equippable` 2D worn layer limit; BetterModel `UNAPPROVED`).
  - **Process Remediated / Live Test Pending (1):** `R3-DEF-012` (R3 gated on `fp_preview.png`, `vanilla_worn_preview.png`, and automated pack assertions; live MC 1.21.4 remains `CLIENT_TEST_PENDING`).

## Defect Table
| ID | Severity | Category | Title | R3 Status |
|---|---|---|---|---|
| R3-DEF-001 | CRITICAL | B/D | Oversized weapon bounds (30-34u) with 0.68 `firstperson_righthand` scale | FIXED_IN_PILOT (9/9) |
| R3-DEF-002 | CRITICAL | A/B/D | Uniform 4x4 UV swatches on 8-swatch 64x64 atlas | FIXED_IN_PILOT (9/9 wpn, 8/8 arm) |
| R3-DEF-003 | CRITICAL | C/D | 64x32 worn humanoid textures 100% opaque (`0/64` face cutout) | FIXED_ALL_16_SETS |
| R3-DEF-004 | HIGH | A/C | Worn humanoid 64x32 uses crude 5-color flat grid | FIXED_IN_PILOT (`t1`, `t7`) |
| R3-DEF-005 | CRITICAL | B/A | Zero diff (`0/2048`) between T1 and T7 worn textures | FIXED_IN_PILOT (`t1` vs `t7`) |
| R3-DEF-006 | HIGH | E/D | Vanilla 1.21.4 `equippable` renders 2D layers instead of 3D armor | MITIGATED_VANILLA_LIMIT |
| R3-DEF-007 | CRITICAL | C/B/D | Missing `models/item/character/` & `items/character/` | FIXED_ALL_14 (`STATIC_DISPLAY_ONLY`) |
| R3-DEF-008 | HIGH | A/D | Skill icons 32x32 opaque (`0/1024` alpha=0) 8-color line art | FIXED_ALL_31 (64x64 + 7 overlays) |
| R3-DEF-009 | HIGH | F/D | `CLIENT_GIVE_COMMANDS.txt` omitted `attribute_modifiers` suppression | FIXED_IN_R3_COMMANDS |
| R3-DEF-010 | HIGH | F/D | English mock lore and missing armor lore in `/give` commands | FIXED_IN_R3_COMMANDS |
| R3-DEF-011 | CRITICAL | D/B | Uncalibrated first-person and GUI display transforms | FIXED_IN_PILOT |
| R3-DEF-012 | CRITICAL | G/D | R2 QA scored studio renders without client visual verification | PROCESS_FIXED_CLIENT_PENDING |
