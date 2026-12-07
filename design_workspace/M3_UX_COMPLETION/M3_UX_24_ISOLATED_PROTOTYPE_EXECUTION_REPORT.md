# M3_UX_24 — ISOLATED PROTOTYPE EXECUTION REPORT

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** M3-UX-01 — Phase UX-S0B  
**Date:** 2026-12-06  
**Scope:** Isolated sandbox only (`asset_workspace/m3_ux/prototype_pack/`). Zero edits to `src/`, `target/AshenRPG.jar`, `server/`, or `test_runtime_server/`.

---

## 1. Prototype Status Matrix (`PROTO-A .. PROTO-D`)

| Prototype ID | Target Scope | Execution Status | Technical Findings & Exact Blockers |
| :--- | :--- | :--- | :--- |
| **PROTO-A** | Weapon Item Model & Sprite Pipeline (`28` `<race>_<class>` weapons) | **PARTIAL PROTOTYPE BUILT** (`prototype_pack/` validated) | `28/28` sprites staged + `1.21.4` `items/` & `models/item/` JSONs generated & validated. **2 Blockers for final visual:** (1) All `28` sprites are non-square (`185..195 x 64..71`), requiring square padding or 3D model; (2) Zero `.bbmodel`/`.blend` 3D sources in Drive — requires `BLENDER_RECONSTRUCTION_AUTHORIZATION` (`CASE B`). |
| **PROTO-B** | Armor & 14 Character Profile Visuals | **BLOCKED — NO 3D SOURCE** | `11` armor concept boards (`VREF-ARM-3D`) and `14` `Race-Gender.webp` + `13` Profile PNGs (`VREF-UI-MAIN`) imported (`REFERENCE_IMAGE` / `CONCEPT_IMAGE`). Zero `.bbmodel`/`.blend` files exist in Drive. Requires `BLENDER_RECONSTRUCTION_AUTHORIZATION` (`CASE B`). |
| **PROTO-C** | Bronze HUD Overlay (`VREF-HUD-BRONZE`) | **BLOCKED — MISSING SOURCE** | `VREF-HUD-BRONZE` not found in any of the 4 Drive folders (`gdrive readonly search` returned `[]`). |
| **PROTO-D** | Blacksmith Bronze GUI (`VREF-BLACKSMITH-BRONZE`) | **BLOCKED — MISSING SOURCE** | `VREF-BLACKSMITH-BRONZE` not found in any of the 4 Drive folders (`gdrive readonly search` returned `[]`). |

---

## 2. Production & Sandbox Isolation Verification

- **Production `src/`:** Untouched.
- **Candidate JAR `target/AshenRPG.jar`:** Untouched (`SHA-256` unchanged).
- **Live Server & Test DB:** Untouched.
- **Git History:** Untouched.
