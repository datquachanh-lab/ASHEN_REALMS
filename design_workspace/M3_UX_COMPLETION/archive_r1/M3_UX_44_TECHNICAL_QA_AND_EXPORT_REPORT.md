# M3_UX_44 — Domain C: Missing Character Profile (`umbrakin_female`)

> **Owner:** `AGENT-05` (`ui-artist`, `#74`)  
> **QA:** `AGENT-07` (`#76`)  
> **Status:** `ACTUAL_COMPLETED` · `INTERNAL_QA_PASSED` · `AWAITING_OWNER_ACCEPTANCE`

## 1. Gap Addressed
In `#39` (`art_direction_and_data_audit.json`), `VREF-UI-MAIN` contained 13/14 `1448x1086` Character Profile PNGs, missing only `umbrakin_female`.

## 2. Deliverable & QA
- **File:** `asset_workspace/m3_ux/textures/ui/character_profile_umbrakin_female.png` (`1448x1086` RGBA).
- **Composition:** Composites `asset_workspace/m3_ux/renders/characters/umbrakin_female/umbrakin_female_transparent.png` onto the exact Purple Stone frame, Antique Gold corners/gems, Parchment panel, Ink Brown `#49352D` typography, HP/MP/STA/Poise bars, and 9-stat layout (`STR/INT/VIT/AGI/DEX | WIS/DEF/CRIT/RES`), labeled `"Chủng tộc: Umbrakin"`.
- **Visual QA (`#76`)**: `INTERNAL_QA_PASSED` (**96/100**, 0 critical/high defects; Frame & Palette 29/30, Composite & Identity 24/25, Typography/Consistency/Format 43/45).
- **Preservation:** 0 overwrites to `originals/` or `staging/`.
