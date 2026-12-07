# M3_HANDOVER_TO_M4.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER
> **From:** Milestone 3 (`M3-CR-001` Mixed Items, Equipment, Crafting & Enhancement)
> **To:** Milestone 4 (Mob AI, Loot Drops & Spawning)
> **Date:** 2026-12-06

---

## 1. Verified Candidate Baseline Entering Milestone 4

- **Test Baseline:** `700/700 PASS` across `67` suites (`655` `M2.2 + WP-03` + `45` M3; `0` fail/error/skip).
- **Database Schema:** SQLite `V3` (`V1InitialSchemaMigration` + `V2CharacterResourcesMigration` + `V3ItemsAndEquipmentMigration` via `DatabaseManager.m3Migrations()`).
  - Note: `DatabaseManager.defaultMigrations()` remains at `V1+V2` to preserve legacy baseline tests; M4 should build on `m3Migrations()` (or add `V4` on top of `V1..V3`).
- **Candidate JAR:** `target/AshenRPG.jar` (`BB00E9AE2ACFDEF3BC9627CD197870A79464B452650A7AB0125D311B351F9982`).
- **Governance:** `GIT-01=B` (`f150f01` / `m2.2-wp03-complete`) & `BASE-08 B` local-only preserved.

---

## 2. M3 Integration Points Available to Milestone 4

1. **Seven-World Materials & Enhancement Stones (`P08` — `DEFERRED_M4`):**
   - `MaterialWalletRepository` and `MaterialDefinition` (`7` worlds × `2` materials = `14`, `MAX_FLOOR = 7`) + `EnhancementStoneDefinition` (`T1..T7`) are ready for M4 mob drop tables and anti-farm loot integration.
   - `TransactionCoordinator` and `ItemTransactionLedger` provide idempotent `tx_id` granting/reconciliation across all 4 crash boundaries (`BEFORE_COMMIT`, `AFTER_COMMIT_BEFORE_DELIVERY`, `AFTER_DELIVERY_BEFORE_ACK`, `AFTER_ACK_BEFORE_SAVE`) including `CR-01` post-ack missing-inventory recovery.
2. **Combat & Equipment Power (`M3-Q05=A`):**
   - `EquipmentManager`, `EquipmentStatProvider`, `WeaponPowerBridge`, and `EquipmentDurabilityExtension` (`CR-02` monotonic `CombatLife.ensureDeathSequenceAtLeast` across restarts) are wired into `StatManager`, `SkillExecutor`, `CastArbiter`, `PaperSkills`, and `PaperCombat`. M4 mob damage/EHP tuning should target the class-appropriate `EARLY`, `MID`, and `LATE` curves documented in `M3_FINAL_BALANCE_REVALIDATION.md`.
3. **3D/UI Asset Contract:**
   - `AssetDescriptor` (`Pure-Java`) + `PaperAssetResolver` (`Paper`) and `M3_ASSET_INTEGRATION_CONTRACT.md` document the `T1..T7` `modelKey` / `armorLayerKey` / `placeholderKey` mapping.

---

## 3. Open Items Carried Forward (`M3 FINAL OWNER ACCEPTANCE GATE`)

- Owner sign-off on `PROPOSED / PENDING_OWNER` YAML economy defaults (`P05..P07`) in `M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md` & `M3_FINAL_OWNER_REVIEW.md`.
- Owner real-client Blacksmith GUI acceptance (`M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md`, currently `NOT EXECUTED — AWAITING OWNER REAL-CLIENT EVIDENCE`).
