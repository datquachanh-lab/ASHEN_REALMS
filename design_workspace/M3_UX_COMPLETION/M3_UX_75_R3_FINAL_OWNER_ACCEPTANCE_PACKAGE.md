# M3_UX_75_R3_FINAL_OWNER_ACCEPTANCE_PACKAGE.md

> **Work Package:** M3-UX-S0 (Revision 3 + Hotfix 01)  
> **Purpose:** Final M3-UX-S0 R3 & Hotfix 01 Owner Acceptance Package index, ZIP manifest, SHA-256 checksums, and pending Owner sign-off gates.

## Gate Status (Updated for Hotfix 01)
- `FUNCTION_LOADING_QA`: **PASS (`100/100`)** — 8/8 Hotfix 01 functions verified in Paper 1.21.4 headless sandbox (`R3_HOTFIX01_PARSER_LOG.txt`)
- `FUNCTION_EXECUTION_QA`: **PASS_HEADLESS (`85/100`) | PENDING_CLIENT_RETEST**
- `CHARACTER_EXPORT_QA`: **PASS (`95/100`)** — 14/14 `STATIC_DISPLAY_ONLY` (`128x128`, `[-16, 32]` bounds)
- `CHARACTER_STATIC_RENDER_QA`: **PASS (`92/100`)** — `seraphim_male` flat black face fixed
- `CHARACTER_ARTISTIC_QA`: **CONDITIONAL_PASS (`72/100`)** — Prototype acceptable, below `VREF-UI-MAIN` hero-craft (see `M3_UX_77`)
- `PLAYABLE_CHARACTER_QA`: **NOT_APPLICABLE (`0/100`)** — `STATIC_DISPLAY_ONLY`
- `OWNER_VISUAL_ACCEPTANCE`: **PENDING_OWNER_RETEST**
- `BLOCKED`: `2` (`VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`)

## Deliverable Artifacts (Hotfix 01 — Use These for Client Retest)
- **Hotfix 01 Resource Pack ZIP:** `ASHEN_REALMS_M3_UX_S0_R3_PROTOTYPE_PACK_HOTFIX_01.zip` (`254` entries, `743,562` bytes, `testzip() == None`, SHA-256: `146024e54a2b84df782741854aad9073aedb27d179289b8e4cb563d40032fef7`)
- **Hotfix 01 Test Datapack ZIP:** `ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip` (`9` entries, `8,006` bytes, `testzip() == None`, SHA-256: `2d17fe077d4f9ee3451236802126a9c23bab969e98e44c403d0a7cca4d3d74d2`)
- **Client Test Commands (Updated):** `R3_CLIENT_TEST_COMMANDS.txt` (8 `/function ashen_r3:*` commands + fixed 1.21.4 `/give` syntax)

## Prior R3 Baseline Artifacts (Preserved Untouched)
- **Visual Comparison Gallery:** `R3_GALLERY/index.html` (self-contained with `./assets/`)
- **R3 Resource Pack ZIP:** `ASHEN_REALMS_M3_UX_S0_R3_PROTOTYPE_PACK.zip` (`254` entries, SHA-256: `fc4ce5bcf23723909afbe1fb93741629993dcc2d78460bfdf0333b12cc4645e7`)
- **R3 Test Datapack ZIP:** `ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK.zip` (`8` entries, SHA-256: `02fd12fae394935c6e25d2d23c78bc25e06a27e421eece40222718453227cf5b`)
- **Root Manifests:** `R3_ASSET_MANIFEST.json`, `R3_DEFECT_REGISTER.json`, `R3_QA_RESULTS.json`
- **Reports:** `M3_UX_57_REAL_CLIENT_DEFECT_REGISTER.md` .. `M3_UX_77_R3_CHARACTER_ARTISTIC_AUDIT_AND_UPGRADE.md`
- **Visual Review Package:** `ASHEN_REALMS_M3_UX_S0_R3_VISUAL_REVIEW.zip`
