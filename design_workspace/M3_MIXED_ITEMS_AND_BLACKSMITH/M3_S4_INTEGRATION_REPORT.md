# M3_S4_INTEGRATION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Stage:** M3-S4 — Adversarial QA, 28 Race×Class Balance, Packaging Gate & Headless Sandbox
> **Sources:** Board `#29` (`@s4-qa-balance`) & Board `#32` (`@verifier`)
> **Date:** 2026-12-06
> **Status:** `VERIFIED PASS`

---

## 1. Stage M3-S4 Deliverables

1. **Adversarial Exploit & 28 Race×Class Balance Suite (`#29`):**
   - `src/test/java/com/ashenrealms/rpg/items/M3AdversarialAndBalanceTest.java` (Pure-Java JUnit 5, `0` `Thread.sleep`, `0` `org.bukkit.*`, `0` `io.papermc.*`).
   - Targeted run (`mvn -q test -Dtest=M3AdversarialAndBalanceTest`): `9/9 PASS` (`0` errors, `0` failures, `0` skipped; `1.198s`) — `adv01..adv08` + `bal01` (`84` `[M3-BALANCE]` rows).
2. **Packaging Gate & Isolated Paper 1.21.4 Sandbox (`#32`):**
   - Pre-gate inventory saved to `.backups/post_m3_s4_20261206_020932/pre_gate_inventory.json` (`65` suites, `691` identities).
   - `mvn clean package`: `BUILD_EXIT_CODE=0`, `691/691 PASS` across `65` suites, `0` missing pre-gate/baseline identities.
   - Candidate `target/AshenRPG.jar`: SHA-256 `FA92E76EEA00717D2838A90A5E87C77771283B82D8D492585B828F5FAAF13733` (`15,151,523` bytes, `625` entries, `0` CRC errors).
   - Headless Paper 1.21.4 sandbox (`.runtime_sandbox/m3_s4_sandbox/`, port `25569`): clean boot & stop (`EXIT_CODE=0`, `ELAPSED_S=17.2`), `schema_migrations=[1, 2, 3]`, `PRAGMA integrity_check=ok`.
3. **Documentation & Contracts (`@docs-ops`):**
   - Completed `M3_ASSET_INTEGRATION_CONTRACT.md`, `M3_FINAL_REGRESSION_REPORT.md`, `M3_BALANCE_VALIDATION_REPORT.md`, `M3_SECURITY_AND_EXPLOIT_REVIEW.md`, `M3_RUNTIME_VERIFICATION_REPORT.md`, `M3_PACKAGING_REPORT.md`, `M3_FINAL_OWNER_REVIEW.md`, `M3_BASELINE_FREEZE.md`, and `M3_HANDOVER_TO_M4.md`.

---

## 2. Milestone 3 Stage Progression Summary

| Stage | Tests Added | Cumulative Regression | Verifier Gate |
|---|---|---|---|
| Baseline (M2.2 + WP-03) | `655` (`58` suites) | `655/655 PASS` | Verified (`M3_REGRESSION_MANIFEST.md`) |
| M3-S1 (`#13`) | `+10` (`+2` suites) | `665/665 PASS` (`60` suites) | `PASS` |
| M3-S2 (`#19`) | `+9` (`+2` suites) | `674/674 PASS` (`62` suites) | `PASS` |
| M3-S3 (`#25`) | `+8` (`+2` suites) | `682/682 PASS` (`64` suites) | `PASS` |
| M3-S4 (`#32`) | `+9` (`+1` suite) | `691/691 PASS` (`65` suites) | `PASS` |
