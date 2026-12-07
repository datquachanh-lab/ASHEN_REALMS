# M3_CONTEXT_HANDOVER.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06

---

## 1. Current State Summary

- **Git HEAD:** `f150f01` (`main`, `m2.2-wp03-complete`, ahead 2 of `origin/main` `4ea2ff5`). Local-only (`GIT-01=B`).
- **Protected Baseline:**
  - `target/AshenRPG.jar` (`F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40`) — VERIFIED
  - `server/plugins/AshenRPG.jar` (`00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`) — VERIFIED
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db` (`B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`) — VERIFIED
- **Baseline Tests:** 58 suites = 655 tests (`0` errors, `0` failures, `0` skipped) recorded in `M3_REGRESSION_MANIFEST.md`.
- **Design Docs:** `M3_00_HANDOVER_AND_SOURCE_AUDIT.md` (original audit preserved) + `M3_01`..`M3_08` synced from handover zip.

---

## 2. Active Swarm & Ownership

| Agent | Scope | Status |
|---|---|---|
| `@docs-ops` | Phase 0 documentation sync, `M3_REGRESSION_MANIFEST.md`, 5 tracking ledgers, SHA-256 verification, Drive folder reference capture | `DONE` |
| `@s1-domain-db` | M3-S1: `src/main/java/com/ashenrealms/rpg/items/*`, `V3ItemsAndEquipmentMigration` & repositories, `DatabaseManager.m3Migrations()`, `config/items.yml` & `config/runes.yml`, S1 JUnit 5 tests (`10/10 PASS`) | `VERIFIED_PASS` |
| `@verifier` | M3-S1 Verification Gate: full `665/665` regression (`60` suites, `0` fail/error/skip), `0` static scan violations in `{items,database}`, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH (`#13`) | `PASS` |
| `@s2-combat-equip` | M3-S2: `EquipmentManager`, `EquipmentStatProvider`, `WeaponPowerBridge`, `PaperAssetResolver`, `PaperHotbar` PDC, `EquipmentDurabilityExtension`, S2 JUnit 5 tests (`63/63` targeted PASS, `#17`) | `VERIFIED_PASS` |
| `@verifier` | M3-S2 Verification Gate: full `674/674` regression (`62` suites, `0` fail/error/skip), `0` static scan violations in `{items,database,skills,combat,resources,hud}`, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH (`#19`) | `PASS` |
| `@s3-crafting-ui` | M3-S3: Atomic Gold + `TransactionCoordinator`, Crafting/Tier/Fusion/Repair/Rune engines, `config/{recipes,enhancement}.yml`, `BlacksmithGui`, `AshenRPG` & `AshenCommand` wiring, S3 JUnit 5 tests (`26/26` targeted PASS, `#23`) | `VERIFIED_PASS` |
| `@verifier` | M3-S3 Verification Gate: full `682/682` regression (`64` suites, `0` fail/error/skip), `0` static scan violations in `{items,crafting,database,combat,skills,resources,hud}` (`1` pre-existing in `character/ProgressionRuleConfig.java:3`), `0` `Thread.sleep` in S1..S3 tests, `WP05-S5-EX-01` clean, `3/3` protected SHA-256 MATCH (`#25`) | `PASS` |
| `@s4-qa-balance` | M3-S4: `M3AdversarialAndBalanceTest.java` (`9/9 PASS`: `adv01..adv08` + `bal01` 28 Race×Class × 3 Stages = `84` `[M3-BALANCE]` rows, `#29`) | `VERIFIED_PASS` |
| `@verifier` | M3-S4 Packaging Gate & Isolated Paper 1.21.4 Sandbox: `mvn clean package` `BUILD_EXIT_CODE=0`, `691/691 PASS` (`65` suites), candidate `target/AshenRPG.jar` (`FA92E76E...`, `625` entries, `0` CRC errors), `WP05-S5-EX-01` clean, `0` static violations, headless Paper sandbox `EXIT_CODE=0`, `server/` & `test_runtime_server/` hashes unchanged (`#32`) | `PASS` |
| `@docs-ops` | Finalized M3 Section 19 reports, `M3_BASELINE_FREEZE.md`, `M3_FINAL_OWNER_REVIEW.md`, and `M3_HANDOVER_TO_M4.md` | `DONE` |
| `@monitor` | Swarm stall monitor | `ACTIVE` |

---

## 3. Non-Negotiable Constraints

1. **DO NOT** overwrite `M3_00_HANDOVER_AND_SOURCE_AUDIT.md`.
2. **DO NOT** modify `V1InitialSchemaMigration.java` or `V2CharacterResourcesMigration.java`.
3. **DO NOT** run `mvn package`, touch `server/`, `test_runtime_server/`, or run any Git write commands (`commit`, `push`, `reset`, etc.).
4. **DO NOT** implement `+0..+10` enhancement gameplay (`M3-Q02=A`); only preserve legacy `enhancement_level` column in DB.
5. **Asset Reference for S4:** Use the 3 Google Drive folder IDs (`1yuLx29yWteESAWElRPmL5s95vualiuYl`, `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN`, `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7`) when creating `M3_ASSET_INTEGRATION_CONTRACT.md`.
