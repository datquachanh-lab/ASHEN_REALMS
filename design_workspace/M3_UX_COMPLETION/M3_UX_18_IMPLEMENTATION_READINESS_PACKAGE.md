# M3_UX_18_IMPLEMENTATION_READINESS_PACKAGE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Work Package `M3-UX-01` **Revision 2.1**
> **Date:** 2026-12-06
> **Current Gate:** **`M3 UX-S0 (R2) — ASSET PRODUCTION & INTERNAL QA COMPLETE — AWAITING_OWNER_ACCEPTANCE & CLIENT_TEST_PENDING`** (`76/76` originals intact; `82` `_r2` + `40` `_r1` weapons, `14` `_r2` characters, `1` `_r2` `umbrakin_female` profile, `16` `_r2` armor sets with M/F equipped renders, `25` unblocked UI PNGs incl. 6 Blacksmith tabs, `39` skill PNGs, `41` tooltip PNGs `INTERNAL_QA_PASSED`; `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` full layouts `BLOCKED`; `UX-S1..UX-S4` **NOT GRANTED**)

---

## 1. Trạng thái Sẵn sàng Hiện tại

| Readiness Dimension | Status | Verified Baseline / Blocker |
|---|---|---|
| **M3 Core & Runtime Hardening Baseline** | `VERIFIED` | `705/705 PASS` (`69` suites), SQLite V3, `9/9` M3 Owner Decisions LOCKED, Candidate JAR `974171BC...` |
| **UX Design Approval (`UX-D01..UX-D05`)** | **`APPROVED (5/5)`** | Recorded in `M3_UX_16_OWNER_VISUAL_DIRECTION_REGISTER.md` (`2026-12-06`) |
| **Original Asset Preservation Contract** | **`LOCKED`** | `M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md` (`7` races × `2` genders = `14` models + UI + Weapons + Armor) |
| **Blender `5.3.0` MCP Integration** | **`VERIFIED`** | `BLENDER_EEVEE`, UV, Principled BSDF, Armature, glTF 2.0 & OBJ verified (`M3_UX_20`) |
| **Drive Asset Discovery & Import (`UX-S0A`)** | **`76/76 IMPORTED (2D ONLY)`** | `29` `VREF-UI-MAIN` (`VREF-UI-MODELS` mirror), `11` `VREF-ARM-3D`, `36` `VREF-WPN-3D` (`M3_UX_21`). **0 `.bbmodel`/`.blend`/`.glb` 3D sources** in Drive; `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` missing from Drive. |
| **Isolated Rendering Prototype (`UX-S0B`)** | **`INTERNAL_QA_PASSED` · `CLIENT_TEST_PENDING`** | `asset_workspace/m3_ux/exports/ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` (`727` files, `1,187,835` bytes, `pack_format: 46` for `1.21.4`: `131` weapon items/models/textures, `64` armor items/models + `16` `equipment/*.json`, `31` skill icons + `7` overlays, `18` `tooltip` sprites incl. `ashen:bronze`, `13` Blacksmith tab sprites) + `CLIENT_GIVE_COMMANDS.txt` (`58` commands). |
| **Blender `5.3.0` Asset Production (`M3-UX-S0` R2)** | **`INTERNAL_QA_PASSED` · `AWAITING_OWNER_ACCEPTANCE`** | `82` `_r2` + `40` `_r1` weapons (`588/588` matrix, `92/100`), `14` `_r2` characters (`93/100`), `16` `_r2` armor sets / `64` pieces (`92/100`, `16/16` Male/Female equipped), `1` `_r2` `umbrakin_female` profile, `41` tooltips (`DEF-R2-TTP-01..02` fixed), `39` skill PNGs (`95/100`), `25` unblocked UI PNGs (6 Blacksmith tabs). |
| **Blocked Full UI Layouts** | **`BLOCKED`** | `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` missing from Drive & `.user_uploaded/*.zip` (`OPEN-UX-S0-02`). |
| **Full Implementation (`UX-S1..UX-S4`)** | **`NOT GRANTED`** | Strictly prohibited until Owner completes `AWAITING_OWNER_ACCEPTANCE`, resolves `VREF-HUD-BRONZE` / `VREF-BLACKSMITH-BRONZE`, runs live Paper `1.21.4` client test (`CLIENT_TEST_PENDING`), and grants `UX-S1..S4`. |

---

## 2. Exact Blockers & Open Decisions (`M3_UX_26`)

1. **`OPEN-UX-S0-01` (Blender 3D Reconstruction Authorization):** Drive contains `0` `.bbmodel`/`.blend`/`.glb`/`.obj` files. Owner must either authorize Blender `5.3.0` `CASE B` reconstruction from `WCB-01..07` & `ACB-*` or upload original 3D files.
2. **`OPEN-UX-S0-02` (Missing UI Concept Sources):** Upload `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` to Drive or authorize strict `VREF-UI-MAIN` palette derivation.
3. **`OPEN-UX-S0-03` (2D Weapon Sprite Square Padding):** Approve `256x256` square canvas padding for 2D fallback alongside 3D voxel export.

---

## 3. Hard Guardrails Checklist (Đã xác nhận tuân thủ)

- [x] Bảo toàn `705` baseline test identities (không chạy/sửa test trong revision tài liệu này).
- [x] Bảo toàn `9/9` M3 Owner Decisions & `V1/V2/V3` & Combat formulas.
- [x] Zero production source edits, zero candidate JAR replacement, zero Git mutation, zero live deploy.
- [x] Không tự duyệt `P05–P07`, không mở M4, không tự cấp quyền `UX-S1..UX-S4`.
