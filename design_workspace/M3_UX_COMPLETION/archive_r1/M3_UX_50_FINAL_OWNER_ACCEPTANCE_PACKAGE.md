# M3_UX_50 — Consolidated Visual QA Scorecard (`AGENT-07`)

> **Auditor:** `AGENT-07` (`visual-qa`)  
> **Threshold:** `INTERNAL_QA_PASSED` requires `>= 90/100` AND `0` critical/high defects.

## 1. Domain Scores

| Domain / Batch | Board Ref | Score | Critical/High Defects | Verdict |
|---|---|---|---|---|
| **Domain A Pilot (4 Seraphim T1)** | `#55` | `95, 95, 93, 95 / 100` | `0` | `INTERNAL_QA_PASSED` |
| **Domain A Full (40 3D + 28 Fallbacks)** | `#62`, `#66` | `93–95 / 100` | `0` (`1` MEDIUM resolved) | `INTERNAL_QA_PASSED` |
| **Domain B (14 Characters)** | `#73` | `94 / 100` avg | `0` | `INTERNAL_QA_PASSED` |
| **Domain C (`umbrakin_female` Profile)** | `#76` | `96 / 100` | `0` | `INTERNAL_QA_PASSED` |
| **Domain D (16 Armor Sets)** | `#81` | `94–95 / 100` | `0` | `INTERNAL_QA_PASSED` |
| **Domain E (Unblocked UI)** | `#47` | `92 / 100` (partial) | `0` (2 layouts `BLOCKED`) | `INTERNAL_QA_PASSED` (Partial) |
| **Domain F (31 Skills + 7 Overlays)** | `#47` | `95 / 100` | `0` (`1` LOW sheet caption) | `INTERNAL_QA_PASSED` |
| **VIS-10 (37+1 Tooltips)** | `#47` | `98 / 100` | `0` | `INTERNAL_QA_PASSED` |

## 2. Defect & Note Log
- **`DEF-UX-S0-WPN-FALLBACK-01` (MEDIUM, `#62`) — CLOSED (`#66`)**: 256x256 fallback icons initially retained dark concept-sheet boxes/text; regenerated from clean transparent `*_icon.png` renders (`NEAREST`, `alpha=0`) and verified PASS.
- **LOW Note (`#47`)**: `_skills_and_overlays_sheet.png` caption `INSUFFICIENT_RESOURCE` slightly clips final `E`; actual `32x32` overlay PNG is unaffected.
