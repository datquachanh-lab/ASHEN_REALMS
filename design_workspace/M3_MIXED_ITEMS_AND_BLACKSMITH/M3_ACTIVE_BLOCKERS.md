# M3_ACTIVE_BLOCKERS.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06

---

## 1. Open Parameter & Governance Blockers (from `M3_06_OWNER_DECISION_REGISTER.md`)

| ID | Blocker / Pending Item | Impacted Stage | Status | Mitigation / Next Action |
|---|---|---|---|---|
| `P01` | SQLite wallet vs physical materials authority, projection custody, shared Gold transaction port | `M3-S1` / `M3-S3` | `PENDING_OWNER` | S1 implements SQLite wallet & ledger contracts with clear port boundaries. |
| `P02` | Exact V3 schema/FK, legacy `enhancement_level` handling, durable death token & recovery intent | `M3-S1` / `M3-S2` | `IN_PROGRESS` | S1 implements V3 additive migration preserving `enhancement_level` per `M3-Q02=A`. |
| `P03` | Exact 12 weapon lines, accessory slots, set membership, rune/socket schema, asset mapping taxonomy | `M3-S1` | `IN_PROGRESS` | S1 implements locked 12 weapon lines (`M3-Q06=B`) & `AssetDescriptor` (`M3-Q08=A`). |
| `P04` | Weapon unarmed/broken/invalid fallback, snapshot/preview contract, durability loss & stat tables | `M3-S2` | `PENDING_OWNER` | Tag unapproved numeric stat values as `PROPOSED` until S2/Owner review. |
| `P05` | Tier multipliers, balance thresholds, all equipment/rune/set numeric values | `M3-S2` / `M3-S3` | `PENDING_OWNER` | Keep all numeric tuning in YAML (`items.yml`, `runes.yml`) tagged `PROPOSED`. |
| `P06` | 6 transition rows (stone tier/cost/success rate), failure consequence, Pity threshold/reset, Gold cost | `M3-S3` | `PENDING_OWNER` | Use `M3_08` proposed economy worksheet (90%/80%/70%/60%/45%/30%) only as non-binding reference until approved. |
| `P07` | T1 recipes `A+B`, 14 material concepts, craft rarity/Mythic restriction, repair/rune/socket rules, fusion unlock | `M3-S3` | `PENDING_OWNER` | S1 defines 14 material concepts & T1 recipe schema; S3 requires final Owner sign-off on economy rules. |
| `P08` | Mob drop rates/quantity and anti-farm production integration | `M4` (fixture in `M3`) | `DEFERRED_M4` | Use test fixtures for stones and materials in M3; do not implement M4 live mob drops. |

---

## 2. Asset, Governance & Verification Notes (Post-M3-S4)

| ID | Item | Impacted Scope | Status | Notes |
|---|---|---|---|---|
| `BLK-ECON-01` | Unapproved `PROPOSED` YAML economy defaults (`P05..P08` in `items.yml`, `runes.yml`, `recipes.yml`, `enhancement.yml`) | Production Balance | `PENDING_OWNER` | Consolidated in `M3_FINAL_OWNER_REVIEW.md` for Owner sign-off before live deploy; `P08` live mob drops belong to M4. |
| `BLK-UI-01` | Manual real-client Blacksmith GUI interactive click/visual verification | Client UX | `PENDING_OWNER` | Headless Paper 1.21.4 server boot/stop & `BlacksmithGuiSecurityTest` (`3/3`) passed (`#23`, `#32`); live Minecraft client visual/click checklist documented in `M3_RUNTIME_VERIFICATION_REPORT.md` & `M3_FINAL_OWNER_REVIEW.md`. |
| `BLK-ASSET-01` | 3D/UI assets currently reside in 3 Google Drive folders (`1yuLx29yWteESAWElRPmL5s95vualiuYl`, `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN`, `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7`) | Resourcepack / Client | `CONTRACTED` | Mapped via `M3_ASSET_INTEGRATION_CONTRACT.md`; backend runs cleanly on Vanilla `placeholderKey` fallbacks (`M3-Q08=A`). |
| `BLK-GIT-01` | `GIT-01=B` & `BASE-08 B` local-only policy | Git / Live Deploy | `GOVERNED (LOCAL-ONLY)` | No Git push or live `server/` deploy performed; `server/plugins/AshenRPG.jar` & `test_runtime_server/plugins/AshenRPG/ashen_realms.db` hashes unchanged. |
