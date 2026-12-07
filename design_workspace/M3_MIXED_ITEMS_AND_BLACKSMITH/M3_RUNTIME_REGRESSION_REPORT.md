# M3_RUNTIME_REGRESSION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Evidence Layer Distinction:** Automated Pure-Java/Adapter/SQLite Tests (`VERIFIED PASS`) vs Real-Client Playtest (`NOT EXECUTED — AWAITING OWNER PLAYTEST`)

---

## 1. Automated Regression & Packaging Gate

- **Command:** `mvn clean package` (`01/01`)
- **Result:** `BUILD_EXIT_CODE=0`, **`705/705 PASS`** across **`69` suites** (`655` M2.2 + WP-03 baseline + `50` M3 & runtime hardening tests; `0` failures, `0` errors, `0` skipped, `DIFF=0` against `pre_gate_inventory.json`).
- **New Suites Added in Runtime Hardening:**
  - `src/test/java/com/ashenrealms/rpg/gui/BlacksmithGuiIntegrationTest.java` (`2/2 PASS`)
  - `src/test/java/com/ashenrealms/rpg/listeners/M3RuntimeIntegrationHardeningTest.java` (`3/3 PASS`)
- **Candidate JAR (`target/AshenRPG.jar`):**
  - SHA-256: `974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154`
  - Size / ZIP: `15,160,247` bytes, `550` entries, `CRC_ERRORS=0`, `TEST_OVERLAP=0` (`WP05-S5-EX-01` clean).
- **Protected Artifacts (`UNCHANGED`):**
  - `git log -n 1`: `f150f01` (`m2.2-wp03-complete`, no Git mutation).
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`.
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`.
