# M3_BASELINE_FREEZE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Freeze Classification:** **CANDIDATE FREEZE** (Technically Verified; STOPPED AT `M3 FINAL OWNER ACCEPTANCE GATE`)
> **Governance:** `GIT-01=B` & `BASE-08 B` (Local-Only; `git log -n 1` = `f150f01` / `m2.2-wp03-complete`; no Git commit/tag/push; no `server/` or `test_runtime_server/` mutation)

---

## 1. Candidate Freeze vs Formal Accepted Freeze

| Freeze Gate | Status | Notes |
|---|---|---|
| **Technical Candidate Freeze** | `VERIFIED` | Code, SQLite V3, `700/700 PASS` (`67` suites), Seven-World Material Contract (`7` worlds × `2`), `CR-01` & `CR-02` closed (`7/7 PASS`), Balance & Class Identity (`2/2 PASS`), Packaging Gate & Headless Paper `1.21.4` Sandbox (`EXIT_CODE=0`, `SCHEMA=[1,2,3]`, `INTEGRITY=ok`). |
| **Formal Accepted Freeze** | `BLOCKED (M3 FINAL OWNER ACCEPTANCE GATE)` | Chờ Owner ký duyệt `P05..P07` (`M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md`) và hoàn tất kiểm thử real-client (`M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md`). |

---

## 2. Artifact Checksums

- **Candidate Build (`target/AshenRPG.jar`):**
  - SHA-256: `BB00E9AE2ACFDEF3BC9627CD197870A79464B452650A7AB0125D311B351F9982`
  - Size / ZIP: `15,154,046` bytes, `550` entries, `CRC_ERRORS=0`, `TEST_OVERLAP=0`
- **Protected Live Server JAR (`server/plugins/AshenRPG.jar`):**
  - SHA-256: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` (`UNCHANGED`)
- **Protected Runtime DB (`test_runtime_server/plugins/AshenRPG/ashen_realms.db`):**
  - SHA-256: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` (`UNCHANGED`)
