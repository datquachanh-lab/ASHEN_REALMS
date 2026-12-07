# M3_EXECUTION_LEDGER.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001` Mixed Items, Equipment, Crafting & Enhancement)
> **Git Baseline:** `main` @ `f150f01` (`tag: m2.2-wp03-complete`, ahead 2 of `origin/main` `4ea2ff5`)
> **Date:** 2026-12-06

---

## 1. Protected Artifacts SHA-256 Verification (VERIFIED)

| Artifact Path | Baseline SHA-256 | Current / Post-M3-S4 SHA-256 | Status |
|---|---|---|---|
| `target/AshenRPG.jar` | `F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40` | `FA92E76EEA00717D2838A90A5E87C77771283B82D8D492585B828F5FAAF13733` (`15,151,523` bytes, `625` entries, `0` CRC errors) | `REPACKAGED (S4 GATE #32)` |
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | `UNCHANGED` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` | `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` | `UNCHANGED` |

---

## 2. Regression Baseline Verification (VERIFIED)

- **Source:** `target/surefire-reports/TEST-*.xml`
- **Suites:** `58`
- **Total Tests:** `655` (`0` errors, `0` failures, `0` skipped)
- **Manifest:** `design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REGRESSION_MANIFEST.md`

---

## 3. Stage Execution Log

| Stage | Owner | Status | Notes / Evidence |
|---|---|---|---|
| **Phase 0 (S0): Documentation Sync & Ledgers** | `@docs-ops` | `DONE` | Extracted `M3_01`..`M3_08` (preserved `M3_00_HANDOVER_AND_SOURCE_AUDIT.md`), verified 3/3 protected SHA-256 hashes, generated `M3_REGRESSION_MANIFEST.md` (58 suites / 655 tests), initialized all 5 tracking ledgers, recorded Google Drive asset folder references. |
| **M3-S1: Item Foundation & SQLite V3** | `@s1-domain-db` | `VERIFIED_PASS` | Implemented `items/*` Pure-Java domain, `config/items.yml` & `config/runes.yml` (`# PROPOSED` numeric tuning), `V3ItemsAndEquipmentMigration` + 6 persistence repositories, `DatabaseManager.m3Migrations()` (preserving `defaultMigrations()` at V1+V2). `@verifier` (`#13`): `665/665 PASS` across `60` suites (`0` fail/error/skip), `0` static violations in `{items,database}`, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH. |
| **M3-S2: Stat Integration, Weapon Bridge & Durable Death** | `@s2-combat-equip` | `VERIFIED_PASS` | Implemented `EquipmentLoadout`, `EquipmentManager`, `EquipmentStatProvider`, `WeaponPowerBridge`, `PaperAssetResolver`, `PaperHotbar` PDC extensions, `EquipmentDurabilityExtension` (`#17`). `@verifier` (`#19`): `674/674 PASS` across `62` suites (`0` fail/error/skip), `0` static violations in `{items,database,skills,combat,resources,hud}`, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH. |
| **M3-S3: Crafting, Enhancement, Pity, Fusion, Repair, Runes & Blacksmith UI** | `@s3-crafting-ui` | `VERIFIED_PASS` | Implemented atomic Gold (`CharacterRepository`/`CharacterManager`), `TransactionCoordinator`, `DualMaterialCraftingEngine` (`T1` only), `TierUpgradeEngine` (`T1->T7`, Pity, deterministic RNG, zero `+0..+10`), `StoneFusionEngine` (`5:1`), `EquipmentRepairService`, `RuneInfusionService`, `config/{recipes,enhancement}.yml` (`# PROPOSED / PENDING_OWNER`), `BlacksmithGui` + `BlacksmithMenuListener`, `AshenRPG` & `AshenCommand` wiring (`#23`). `@verifier` (`#25`): `682/682 PASS` across `64` suites (`0` fail/error/skip), `0` static violations in `{items,crafting,database,combat,skills,resources,hud}` (`1` pre-existing in `character/ProgressionRuleConfig.java:3`), `0` `Thread.sleep` in S1..S3 tests, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH. |
| **M3-S4: Full Regression, Balance, Paper Sandbox QA & Asset Contract** | `@s4-qa-balance` / `@verifier` / `@docs-ops` | `VERIFIED_PASS` | `@s4-qa-balance` (`#29`): `M3AdversarialAndBalanceTest` `9/9 PASS` (`adv01..adv08` + `bal01` 28 Race×Class × 3 Stages = `84` `[M3-BALANCE]` rows). `@verifier` (`#32`): `mvn clean package` `BUILD_EXIT_CODE=0`, `691/691 PASS` across `65` suites (`0` missing baseline/pre-gate identities), `0` static violations, `WP05-S5-EX-01` clean, isolated Paper 1.21.4 sandbox `EXIT_CODE=0` (`schema_migrations=[1,2,3]`, `PRAGMA integrity_check=ok`), `server/` & `test_runtime_server/` hashes unchanged. Pending Owner sign-off on `PROPOSED` YAML economy defaults (`P05..P08`) & manual real-client UI checklist. |
