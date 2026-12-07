# M3_PACKAGING_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Verifier:** `@verifier` (Board `#32`)
> **Date:** 2026-12-06
> **Status:** `PASS` (`BUILD_EXIT_CODE=0`)

---

## 1. Pre-Gate Inventory & Backup (`#32`)

- **Backup Directory:** `.backups/post_m3_s4_20261206_020932/`
- **Pre-Gate Inventory:** `pre_gate_inventory.json` (`65` suites, `691` test identities, pre-gate `target/AshenRPG.jar` SHA-256 `F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40`).
- **Build Command:** `mvn clean package` (`BUILD_EXIT_CODE=0`, log: `.backups/post_m3_s4_20261206_020932/mvn_clean_package.log`).

---

## 2. Candidate Artifact Verification (`#32`)

| Property | Verified Value |
|---|---|
| **Path** | `target/AshenRPG.jar` |
| **SHA-256** | `FA92E76EEA00717D2838A90A5E87C77771283B82D8D492585B828F5FAAF13733` |
| **Byte Size** | `15,151,523` bytes |
| **ZIP Entries** | `625` entries (`0` CRC errors) |
| **Required Resources** | `plugin.yml`, `config/{items,runes,recipes,enhancement,stats,classes,races,skills}.yml` present |
| **`WP05-S5-EX-01`** | `0` overlap between `target/classes` and `target/test-classes`; `*Test.class` in `target/classes` = `3` (only inherited `ResourceRecoveryLog$TruncateActionForTest.class`, `$TryLockActionForTest.class`, `$WriteActionForTest.class`) |

---

## 3. Protected Artifacts (`#32`)

- `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` (`UNCHANGED`)
- `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` (`UNCHANGED`)
