# M3_FINAL_DOD_TRACEABILITY_MATRIX.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Baseline:** `M2.2 + WP-03` (`655/655 PASS` across `58` suites) -> M3 Correction (`700/700 PASS` across `67` suites)
> **Overall Verdict:** `M3 TECHNICALLY COMPLETE — CANDIDATE FREEZE — M3 FINAL OWNER ACCEPTANCE GATE`

---

## 1. Exact 9 Owner Decisions (`M3_06_OWNER_DECISION_REGISTER.md` Rev 1.3)

| Decision ID | Locked Option | Description | Technical Verification Evidence |
|---|---|---|---|
| `GIT-01` | `B` | Local-only; no push; packaging independent of Git | `VERIFIED PASS` (`git log -n 1` = `f150f01` / `m2.2-wp03-complete`, no Git mutation) |
| `M3-Q01` | `A` | SQLite Migration V3 independent, preserving V1/V2 | `VERIFIED PASS` (`V3ItemsAndEquipmentMigration`, `SCHEMA=[1, 2, 3]`, `INTEGRITY=ok`) |
| `M3-Q02` | `A` | Remove `+0..+10` gameplay; preserve legacy columns, Stone Fusion `5:1` | `VERIFIED PASS` (`BlacksmithGui` `STONE_FUSION`, `config/enhancement.yml` `ratio: 5`, no `+0..+10`) |
| `M3-Q03` | `B` | Probabilistic Tier Upgrade (`T1..T7`) with Pity system | `VERIFIED PASS` (`Tier.java` `1.00..2.35`, `config/enhancement.yml` `pity-threshold: 3..10`) |
| `M3-Q04` | `B` | T1-only Dual-Material Crafting (`A+B`), upgrade tier-by-tier up to `T7` | `VERIFIED PASS` (`18` T1 recipes, `MaterialDefinition` `MAX_FLOOR = 7` across 7 worlds × 2 materials) |
| `M3-Q05` | `A` | Weapon Power replacement (no double-counting with old base) | `VERIFIED PASS` (`WeaponPowerBridge`, `SkillExecutor`, `CastArbiter`, `PaperSkills`, `PaperCombat`) |
| `M3-Q06` | `B` | Three weapon lines per class (`12` lines total) | `VERIFIED PASS` (`12` weapon lines in `config/items.yml`; display names/stats remain `PENDING_OWNER` under `P05`) |
| `M3-Q07` | `B` | Full equipment system (weapons, armor, accessories, Repair, Rune Infusion, Broken Socket, Set Bonus `2/4/6`) | `VERIFIED PASS` (`EquipmentManager`, `ashen_sentinel_set` `2/4/6`, 6 runes, Repair & Broken Socket) |
| `M3-Q08` | `A` | Parallel Code & 3D workflow (Vanilla placeholder first, keep Owner-LOCKED assets intact) | `VERIFIED PASS` (`AssetDescriptor`, `PaperAssetResolver`, `0` Bukkit imports in M3 Pure-Java packages) |

> [!NOTE]
> **Không có `M3-Q09` được Owner phê duyệt.** Hệ số Rarity (`1.00, 1.08, 1.18, 1.32, 1.50, 1.75`) trong `Rarity.java` được khôi phục theo `MASTER_BLUEPRINT.md` / `BLOCKER-01` (không phải một Owner Decision `M3-Q09`).

---

## 2. Technical & Acceptance Gates Matrix

| Gate | Status | Evidence |
|---|---|---|
| Seven-World Material Contract (`7` worlds × `2` = `14`) & Starter T1 Progression | `VERIFIED PASS` | `MaterialDefinition.MAX_FLOOR=7`, `config/items.yml`, `config/recipes.yml`, `M3BalanceRevalidationTest` (`2/2 PASS`) |
| Crash Boundaries (`4/4`) + `CR-01` (`DELIVERED` before player-save) | `VERIFIED PASS` | `TransactionCoordinator.reconcilePendingDeliveries(UUID, Predicate, Callback)`, `BlacksmithGui`, `M3CrashBoundaryAndRecoveryTest` (`7/7 PASS`) |
| `CR-02` (Death identity across full `CombatLife` / server restart) | `VERIFIED PASS` | `CombatLife.ensureDeathSequenceAtLeast`, `DurabilityDeathLedger.maxLastDeathId`, `AshenRPG.java`, `M3CrashBoundaryAndRecoveryTest` (`7/7 PASS`) |
| Combat Balance & Class Identity Loadouts (`28` combos + `12` weapons) | `VERIFIED PASS` | `M3BalanceRevalidationTest` (`2/2 PASS`), `M3_FINAL_BALANCE_REVALIDATION.md` |
| Packaging Gate (`01/01` `mvn clean package`) | `VERIFIED PASS` | `BUILD_EXIT_CODE=0`, `700/700 PASS` (`67` suites, `DIFF=0`), `550` entries, `15,154,046` bytes, `CRC_ERRORS=0`, `TEST_OVERLAP=0`, `BB00E9AE2ACFDEF3BC9627CD197870A79464B452650A7AB0125D311B351F9982` |
| Headless Paper `1.21.4` Sandbox (`port 25569`) | `VERIFIED PASS` | `SANDBOX_BOOT_DONE=True`, `SANDBOX_EXIT_CODE=0`, `SCHEMA=[1, 2, 3]`, `INTEGRITY=ok` |
| `P05` (Equipment/Rune/Set values & balance thresholds) | `PENDING_OWNER` | `M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md` |
| `P06` (6 enhancement rows, Pity, Gold, `stone_t7` proposal) | `PENDING_OWNER` | `M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md` |
| `P07` (18 T1 recipes, 14 world materials, repair/rune/fusion rules) | `PENDING_OWNER` | `M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md` |
| `P08` (Mob drop tables & anti-farm integration) | `DEFERRED_M4` | Deferred to Milestone 4 |
| Real-Client Acceptance (`RC-01..RC-23`, `RC-19A/19B`) | `NOT EXECUTED — AWAITING OWNER REAL-CLIENT EVIDENCE` | `M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md` |
