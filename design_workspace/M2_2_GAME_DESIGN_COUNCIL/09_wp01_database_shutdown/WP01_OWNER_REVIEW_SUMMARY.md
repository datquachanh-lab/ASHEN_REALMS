# WP-01: OWNER REVIEW & IMPLEMENTATION PLAN (`WP01_OWNER_REVIEW_SUMMARY.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-01 – Database Shutdown Hardening (Revision 13 – All 8/8 Owner Decisions Locked; Design Baseline Complete)  
**Mode:** `S1 AND S2 EXECUTED — REGRESSION GATE OPEN — S3 AWAITS OWNER`  
**Date:** 2026-12-02  

---

## 1. Owner Decision Register – Immutable Approved Decisions (`8/8 APPROVED`)

| Decision ID | Owner Decision | Status | Locked Constraints (Preserved Unchanged) |
|---|---|---|---|
| **WP01-Q1** | **Option 1** – Durable `CharacterData` Recovery File | `APPROVED` | Preserve SQLite Schema v2; `updated_at` heuristic + canonical payload `CRC32` |
| **WP01-Q2** | **Option A** – Nominal `~11–12s` Shutdown Budget | `APPROVED` | Nominal target (`5s` drain, `1–2s` force, `3s` flush, `1–2s` close); NOT a hard upper bound |
| **WP01-Q3** | **Resolution = Option A** | `APPROVED` | NO-GO for production `setQueryTimeout()`. Driver and SQLite share 5000 ms, scoped to 2000 ms during final persistence and restored to 5000 ms in `finally`. [S1 measurements](WP01_S1_JDBC_TIMEOUT_REPORT.md) |
| **WP01-OPEN-01** | **Candidate A** – Append-only framed Recovery Log | `APPROVED` | Canonical **`format_version = 2`**, `operation_id` (`F-05` full collision scope), `F-02` direct 5-tuple `SourceIdentity` (`WP01-OPEN-04` Option B `76B` frame), `F-03` `76B` `.prev` `Arrays.equals` (`S1–S6`), `.recover.tmp` + `PHASE_5`/`PHASE_6` (`P6-1..P6-5`), `R9-02` 4-layer NTFS backup retention, `F-07` `.events.log` quarantine dedup, strict `sequence_no` (`WP01-OPEN-05` Option A) & 16-row independent `ARCS`/`ARLS` Matrix |
| **WP01-OPEN-02** | **MINIMAL FAIL-CLOSED** – No cross-manager snapshot barrier | `APPROVED` | No immutable refactor; `F-01` 8-row Transition Ownership Table & 4-point live-worker `Connection.close()`/ownership invariant without blocking legitimate work inside surviving worker |
| **WP01-OPEN-03** | **DEFER** – Hoãn `CharacterRepository.updateBatch` | `APPROVED` | Keep M2.1 per-row `repository.update()` semantics and SQLite Schema v2 unchanged |
| **WP01-OPEN-04** | **Option B** – Expand `ARCS`/`ARLS` state frame to `76B` | `APPROVED` | Embed `source_origin_operation_id (UUID 16B)` directly in `76B` `ARCS`/`ARLS` state frame (`0` `v2` files in prod); direct 5-tuple `SourceIdentity` verification across all scenarios (`F-02` closed) |
| **WP01-OPEN-05** | **Option A** – Preserve `sequence_no` verbatim across compaction | `APPROVED` | Retained unapplied records keep original `sequence_no` & `CRC32`; new appends continue `last + 1` monotonically across generations; forward gaps valid post-compaction/quarantine (`F-08` closed) |

---

## 2. Resolved Owner Questions (`WP01-OPEN-04` & `WP01-OPEN-05` — Closed in Revision 13)

| Question ID | Finding | Approved Owner Resolution | Impact on Revision 13 Specification |
|---|---|---|---|
| **`WP01-OPEN-04`** | **`F-02`** (`P1`) | **Option B (`APPROVED`)** | `ARCS`/`ARLS` state frame expanded from `60B` to `76B` with `source_origin_operation_id (UUID 16B)` (`state_crc32` covers bytes `[4..69]`). All 5 components of `SourceIdentity` are verified directly in all cases including `.bak`-only `gen >= 2` rollback. |
| **`WP01-OPEN-05`** | **`F-08`** (`P2`) | **Option A (`APPROVED`)** | Existing unapplied `sequence_no` preserved verbatim across compaction; new appends continue `last + 1`; Options B & C excluded. |

---

## 3. Historical design review — Revision 12–13 Findings Closure Matrix (`F-01` – `F-08`)

| Finding | Severity | Closure Status | Summary of Documentation Change | Remaining Risk / Uncertainty |
|---|---|---|---|---|
| **`F-01`** | `P0` | `CLOSED – DOCUMENTATION CONSISTENT` | Transition 7 narrowed strictly to `FINAL_PERSISTENCE ONLY (workerTerminatedCleanly == true)`; added 8-row **Shutdown State & SQLite Connection Ownership Table** (`Spec Sec 2.1`). | Runtime deferred-close timing (`UA-01`, `0/97` tests run). |
| **`F-02`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | **`WP01-OPEN-04 = Option B (APPROVED)`:** Expanded `ARCS`/`ARLS` state frame to `76B` embedding `source_origin_operation_id (UUID 16B)`; direct 5-tuple `SourceIdentity` verification across all paths. | Runtime serialization tests unexecuted (`0/97`). |
| **`F-03`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | Defined `76B` read -> `.prev` copy + `force(true)` -> fresh-read `Arrays.equals` verification -> 4 crash boundaries -> safe delete gate + 4-guarantee distinction table (`Spec Sec 5.2`). | Windows NTFS directory metadata power-loss bounds (`UA-01`). |
| **`F-04`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | Fixed `T16 [4]` typo -> `T16 [2]`; created 8-column **Canonical Scenario Inventory** reconciling **`38` Base Test IDs / `50` Named Scenarios / `97` Canonical Executable Subcases** (`S1:4, S2:14, S3:63, S4:16`). | `0 / 97` canonical subcases executed (`PROPOSED – NOT EXECUTED`). |
| **`F-05`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | Added Pre-Allocation Cleanliness Gate and expanded `operation_id` collision check to `{0} ∪ MAIN ∪ .state/.prev ∪ retained .bak ∪ quarantine/.events.log`. | Runtime retry verification unexecuted (`0/97`). |
| **`F-06`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | Added **`P6-1..P6-5` `PHASE_6_ROLLBACK_CLEANUP` Crash Boundary Matrix** covering `MAIN` verify, `PHASE_6` publish, `.new`/`.bak`/state cleanup & dir sync. | Windows NTFS mid-unlink power-loss bounds (`UA-01`). |
| **`F-07`** | `P2` | `CLOSED – DOCUMENTATION CONSISTENT` | Required fresh byte verification (`Arrays.equals`) before quarantine dedup AND forced `.events.log` append on every hit (`event_utc, reason_code, op_id, phase`). | Filesystem test execution pending (`0/97`). |
| **`F-08`** | `P2` | `CLOSED – DOCUMENTATION CONSISTENT` | **`WP01-OPEN-05 = Option A (APPROVED)`:** Preserve existing `sequence_no` verbatim across compaction; monotonic `last+1`; valid post-compaction gaps. | Runtime compaction tests unexecuted (`0/97`). |

---

## 4. Verification & Epistemic Status Breakdown, Reconciled Scenario Counts & Go/No-Go

- **Epistemic Status Breakdown (S1/S2 execution):**
  1. **Resolved in Documentation (`DESIGN ONLY`):** `REV-06..14`, `P0-01..17`, `P1-01..13`, `R9-01..07`, `R10-01..12`, and `F-01`–`F-08` (**8/8 closed in docs; 8/8 Owner Decisions approved**).
  2. **Verified by Executable Tests:** **`18 / 97`** (4 S1 and 14 S2 passed).
  3. **Still `UNVERIFIED` (Runtime / OS Execution Required):** `Connection.close()` OS-stall latency, and Windows NTFS parent-directory entry durability under sudden power loss (`P0-07`, `P0-16`, `R9-02`).
- **Mathematically Reconciled Scenario Inventory (`F-04` — Denominator = `97` Canonical Executable Subcases):**
  - `WP01-S1`: `4` Base Test IDs | `4` Named Scenarios | **`4` Canonical Executable Subcases** *(raw isolated JDBC ONLY: `T20..T22, T25`)*
  - `WP01-S2`: `14` Base Test IDs | `14` Named Scenarios | **`14` Canonical Executable Subcases** *(`DatabaseManager` state machine & integration)*
  - `WP01-S3`: `11` Base Test IDs | `23` Named Scenarios | **`63` Canonical Executable Subcases** *(Candidate A `v2` & Independent Applied Ledger `v2`)*
  - `WP01-S4`: `9` Base Test IDs | `9` Named Scenarios | **`16` Canonical Executable Subcases** *(`CharacterManager` & `onDisable()`)*
  - **Total (`WP01-S5`/`S6`):** **`38` Base Test IDs | `50` Named Scenario Rows | `97` Canonical Executable Subcases (`4 + 14 + 63 + 16 = 97`)**, **`18 / 97` executed** (S3: 63 and S4: 16 remain proposed).
- **Owner gate.** S1 and S2 have run. The baseline regression gate remains open. S3 requires Owner authorization. [S2 implementation and regression results](WP01_S2_IMPLEMENTATION_REPORT.md)
