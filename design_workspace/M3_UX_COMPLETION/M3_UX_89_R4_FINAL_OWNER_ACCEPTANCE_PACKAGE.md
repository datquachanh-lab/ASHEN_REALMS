# M3_UX_89_R4_FINAL_OWNER_ACCEPTANCE_PACKAGE.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#170`–`#186`, `R4_ASSET_MANIFEST.json`, `R4_QA_RESULTS.json`, `R4_DEFECT_REGISTER.json`  
**Overall Acceptance Status:** `PENDING_OWNER` (`CLIENT_TEST_PENDING`; `OPEN_DECISION` on Rendering Architecture)

---

## 1. R4 Deliverable Package

| Artifact | Purpose | SHA-256 / Verification |
| :--- | :--- | :--- |
| `ASHEN_REALMS_M3_UX_S0_R4_PROTOTYPE_PACK.zip` | Resource pack (`pack_format: 46`, 254 files) | `686f1f293ea8f3af5b860a3afba9db942125dad2ce48d8a704fb6945e0bad18b` (`testzip()==None`) |
| `ASHEN_REALMS_M3_UX_S0_R4_TEST_DATAPACK.zip` | Test datapack (`pack_format: 61`, 8/8 Paper 1.21.4 verified) | `593759cbb0b6a3785f19b620767006dace8e28ddb4ac2ae8cb51aa42c687b7f3` (`testzip()==None`) |
| `ASHEN_REALMS_M3_UX_S0_R4_VISUAL_REVIEW.zip` | Offline-portable `R4_GALLERY/`, `M3_UX_78..89`, R4 manifests, `R4_CLIENT_TEST_COMMANDS.txt` | Verified `testzip()==None` (see `R4_QA_RESULTS.json`) |
| `R4_GALLERY/index.html` | Interactive comparison gallery (Original Ref vs R2 vs R3.1 vs R4, relative `./assets/...`) | 48 cards, 156 verified relative images |
| `design_workspace/M3_UX_COMPLETION/M3_UX_78..89` | Complete R4 audit, QA, architecture decision, and retest documentation | `DOCUMENT_MANIFEST.json` (`revision: R4`, `53` docs) |

## 2. Gate & Open Decision Summary for Owner Sign-Off

- **Static & Sandbox Gates:** `EXPORT_STATIC_QA: PASS` | `PAPER_SANDBOX_QA: PASS (8/8)` | `VISUAL_QA (Gates 1-4): PASS (93-95/100)`.
- **Pending Gates:** `Gate 5 (Actual Client Presentation): CLIENT_TEST_PENDING` (execute `M3_UX_88_R4_CLIENT_RETEST_GUIDE.md` in live Minecraft 1.21.4) | `Gate 6 (Owner Acceptance): PENDING_OWNER`.
- **Open Architectural Decision (`M3_UX_83`):** Approve either **Hybrid Option A + Option C (BetterModel 2.2.0 on Paper 1.21.4 + Java 21)** with live validation (`EXP-01..03`) for 3D player race rigs & 3D worn armor, or **Pure Option A** (`64x32` 2D worn armor + `STATIC_DISPLAY_ONLY` character models).
- **Blocked Items (Preserved Out-of-Scope):** `VREF-HUD-BRONZE` (full Bronze HUD) and `VREF-BLACKSMITH-BRONZE` (full Bronze Blacksmith layout; 6 tabs `CRAFT_T1..STAT_PREVIEW` preserved).
