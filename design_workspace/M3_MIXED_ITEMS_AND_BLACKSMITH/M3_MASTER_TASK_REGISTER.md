# M3_MASTER_TASK_REGISTER.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06

---

## Phase 0 — Documentation Sync & Baseline Lock (`@docs-ops`)

| ID | Task | Status | Deliverable |
|---|---|---|---|
| `M3-P0-01` | Extract `M3_01`..`M3_08` from handover zip without overwriting `M3_00` | `DONE` | `M3_01_*.md` .. `M3_08_*.md` |
| `M3-P0-02` | Parse `target/surefire-reports/TEST-*.xml` (58 suites = 655 tests) | `DONE` | `M3_REGRESSION_MANIFEST.md` |
| `M3-P0-03` | Verify SHA-256 of 3 protected artifacts (`target/AshenRPG.jar`, `server/plugins/AshenRPG.jar`, `ashen_realms.db`) | `DONE` | Recorded in `M3_EXECUTION_LEDGER.md` |
| `M3-P0-04` | Initialize 5 Milestone 3 tracking ledgers | `DONE` | `M3_EXECUTION_LEDGER.md`, `M3_MASTER_TASK_REGISTER.md`, `M3_ACTIVE_BLOCKERS.md`, `M3_IMPLEMENTATION_DECISIONS.md`, `M3_CONTEXT_HANDOVER.md` |
| `M3-P0-05` | Record 3 Google Drive asset folder inventories as reference for `M3_ASSET_INTEGRATION_CONTRACT.md` | `DONE` | Recorded in `M3_IMPLEMENTATION_DECISIONS.md` & `M3_CONTEXT_HANDOVER.md` |

---

## Stage M3-S1 — Item Foundation & SQLite V3 (`@s1-domain-db`)

| ID | Task | Status | Target Files |
|---|---|---|---|
| `M3-S1-01` | Domain enums & models (`Tier`, `Rarity`, `EquipmentCategory`, `EquipmentSlot`, `WeaponType`, `AccessoryType`, `RuneType`, `RuneDefinition`, `SocketState`, `SetDefinition`, `DurabilityState`, `AssetDescriptor`, `MaterialDefinition`, `EnhancementStoneDefinition`, `ItemTemplate`, `ItemInstance`, `ItemRegistry`, `ItemConfigLoader`) | `DONE` | `src/main/java/com/ashenrealms/rpg/items/*` |
| `M3-S1-02` | SQLite Migration V3 (`V3ItemsAndEquipmentMigration`) & registration in `DatabaseManager.defaultMigrations()` | `DONE` | `src/main/java/com/ashenrealms/rpg/database/*` |
| `M3-S1-03` | Persistence repositories (`ItemInstanceRepository`, `EquipmentRepository`, `MaterialWalletRepository`, `ItemTransactionLedger`, `PityRepository`, `DurabilityDeathLedger`) | `DONE` | `src/main/java/com/ashenrealms/rpg/database/*` |
| `M3-S1-04` | Data-driven YAML configs (12 weapon lines, armor, accessories, 14 materials, 7 stone tiers, 6 runes, sets) | `DONE` | `src/main/resources/config/items.yml`, `src/main/resources/config/runes.yml` |
| `M3-S1-05` | S1 JUnit 5 tests (`M3-QA-01`, `M3-QA-02`) | `VERIFIED PASS (665/665)` | `ItemFoundationTest.java`, `V3MigrationAndItemPersistenceTest.java` |

---

## Stage M3-S2 — Stat Integration, Weapon Bridge & Durable Death (`@s2-combat-equip`)

| ID | Task | Status | Notes |
|---|---|---|---|
| `M3-S2-01` | `EquipmentManager`, `EquipmentStatProvider`, `WeaponPowerBridge` (`M3-Q05=A`, `2/4/6` sets, runes) | `DONE` | Pure-Java domain & wiring (`#17`) |
| `M3-S2-02` | `PaperAssetResolver`, `PaperHotbar` PDC extension, `EquipmentDurabilityExtension` | `DONE` | Paper listeners & durable death (`#17`) |
| `M3-S2-03` | S2 JUnit 5 tests (`M3-QA-03..08`) | `VERIFIED PASS (674/674)` | `EquipmentCombatIntegrationTest` (6/6), `PaperEquipmentAdapterTest` (3/3); full `674/674` across `62` suites (`#19`) |

---

## Stage M3-S3 — Crafting, Enhancement, Blacksmith UI & Recovery (`@s3-crafting-ui`)

| ID | Task | Status | Notes |
|---|---|---|---|
| `M3-S3-01` | Atomic Gold + `TransactionCoordinator`, `DualMaterialCraftingEngine` (`T1` only), `TierUpgradeEngine` (`T1->T7`, Pity, deterministic RNG), `StoneFusionEngine` (`5:1`) | `DONE` | Verified `#23` |
| `M3-S3-02` | `EquipmentRepairService`, `RuneInfusionService`, `config/{recipes,enhancement}.yml`, `BlacksmithGui` & `BlacksmithMenuListener`, `AshenRPG` & `AshenCommand` wiring | `DONE` | Verified `#23` |
| `M3-S3-03` | S3 JUnit 5 tests (`M3-QA-09..11`) | `VERIFIED PASS (682/682)` | `26/26` targeted (`#23`); `682/682` across `64` suites (`#25`) |

---

## Stage M3-S4 — Regression, Balance, Sandbox QA, Packaging & Asset Contract (`VERIFIED_PASS`)

| ID | Task | Status | Notes |
|---|---|---|---|
| `M3-S4-01` | Adversarial exploit suite & 28 Race x Class balance validation (`M3AdversarialAndBalanceTest`, `M3-QA-12`) | `VERIFIED PASS (691/691)` | `9/9` targeted (`#29`), `691/691` across `65` suites (`#32`) |
| `M3-S4-02` | Author `M3_ASSET_INTEGRATION_CONTRACT.md` & Section 19 completion reports | `DONE` | Authored by `@docs-ops` |
| `M3-S4-03` | Packaging (`mvn clean package`) & Isolated Paper 1.21.4 Headless Sandbox QA | `VERIFIED PASS (#32)` | Candidate `target/AshenRPG.jar` (`FA92E76E...`), `EXIT_CODE=0`; `server/` & `test_runtime_server/` untouched; real-client GUI checklist & `P05..P08` economy sign-off `PENDING_OWNER` |
