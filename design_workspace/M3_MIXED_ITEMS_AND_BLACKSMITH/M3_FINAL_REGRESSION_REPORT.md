# M3_FINAL_REGRESSION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Verifier:** `@verifier` (Board `#32`)
> **Date:** 2026-12-06
> **Result:** `691/691 PASS` across `65` suites (`0` failures, `0` errors, `0` skipped)

---

## 1. Regression Summary

- **Command:** `mvn clean package` (`BUILD_EXIT_CODE=0`, log: `.backups/post_m3_s4_20261206_020932/mvn_clean_package.log`).
- **Baseline Preservation:** All `655` pre-existing `(classname, name)` test identities from `M3_REGRESSION_MANIFEST.md` (`58` suites) remain intact and passing (`PRE_GATE_IDENTITY_MATCH: missing=0`).
- **Milestone 3 Additions (`+36` tests across `+7` suites):**
  - **S1 (`#13`, `+10`):** `ItemFoundationTest` (`7`), `V3MigrationAndItemPersistenceTest` (`3`)
  - **S2 (`#19`, `+9`):** `EquipmentCombatIntegrationTest` (`6`), `PaperEquipmentAdapterTest` (`3`)
  - **S3 (`#25`, `+8`):** `CraftingAndBlacksmithTest` (`5`), `BlacksmithGuiSecurityTest` (`3`)
  - **S4 (`#29`, `+9`):** `M3AdversarialAndBalanceTest` (`9`)
- **Total:** `655 + 36 = 691` tests across `65` suites — `691 PASS`, `0` failures, `0` errors, `0` skipped.

---

## 2. Static & Packaging Compliance (`#32`)

- **Pure-Java Static Scan (`src/main/java/com/ashenrealms/rpg/{items,crafting,database,combat,skills,resources,hud}`):**
  - `import org.bukkit.`: `0`
  - `import io.papermc.`: `0`
  - `Thread.sleep`: `0`
  - `System.currentTimeMillis`: `0`
  - `setQueryTimeout`: `0`
- **`WP05-S5-EX-01` Pre-Check:** `0` overlap between `target/classes` and `target/test-classes`; `*Test.class` in `target/classes` = `3` (only inherited `ResourceRecoveryLog$TruncateActionForTest.class`, `$TryLockActionForTest.class`, `$WriteActionForTest.class`).
