# WP-01: DATABASE SHUTDOWN AUDIT (`WP01_DATABASE_SHUTDOWN_AUDIT.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-M2.2 Hardening)  
**Work Package:** WP-01 – Database Shutdown Hardening (ARCH-04 Option B; Owner Decisions WP01-Q1, WP01-Q2, WP01-Q3)  
**Mode:** `PLAN & DESIGN ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Date:** 2026-12-02  

---

## 1. Current Architecture & Source Evidence

| Component | File & Line Range | Role / Mechanism | Classification |
|---|---|---|---|
| Plugin Lifecycle Entry | `src/main/java/com/ashenrealms/rpg/AshenRPG.java:130-167` | `onDisable()` cancels Bukkit tasks (`137`), calls `databaseManager.shutdownWithFlush(...)` (`143-148`), clears `statManager` (`152`) and `resourceManager` if flush succeeded (`154-156`) | `VERIFIED` |
| Single-Thread DB Executor | `src/main/java/com/ashenrealms/rpg/database/DatabaseManager.java:74, 148-152` | `Executors.newSingleThreadExecutor` daemon thread named `ashen-db-worker` | `VERIFIED` |
| Connection Lock | `DatabaseManager.java:75` | `private final ReentrantLock connectionLock = new ReentrantLock();` | `VERIFIED` |
| Ownership & File Lock | `DatabaseManager.java:76-84, 664-720` | JVM System-property registry (`JVM_OWNER_REGISTRY_PROP`) + OS `FileChannel.tryLock()` on `<db>.lock` | `VERIFIED` |
| Async Submission | `DatabaseManager.java:252-285` | `supplyAsync` / `runAsync` checks `shuttingDown \|\| dbExecutor.isShutdown()`, submits to `dbExecutor`, acquires `connectionLock` in `executeWithConnection` (`536-570`) | `VERIFIED` |
| Sync Execution | `DatabaseManager.java:296-299` | `public executeSync()` delegates to `executeWithConnection()` (unbounded `connectionLock.lock()`, `0` callsites in `src/main/java`) | `VERIFIED` |
| Bounded-Lock Sync Execution | `DatabaseManager.java:306-333` | `executeSyncWithTimeout()` checks `workerTimedOutDuringShutdown`, calls `connectionLock.tryLock(waitMs, MILLISECONDS)`, then executes `work.apply(connection)` | `VERIFIED` |
| Shutdown & Deferred Close | `DatabaseManager.java:349-491, 536-638` | `shutdownWithFlush()` drains `dbExecutor`, runs `preCloseFlush`, sets `closeRequested=true`, closes or delegates deferred close to exiting worker | `VERIFIED` |
| Character Persistence & Flush | `src/main/java/com/ashenrealms/rpg/character/CharacterManager.java:32-34, 363-400` | `cache`, `onlineSessions`, `loadingPlayers`; `saveAllBlocking()` loops `cache.values()` inside `executeSyncWithTimeout`, calling `repository.update` per entry; clears `cache` only if `flushed==true` | `VERIFIED` |
| Character Schema Columns | `src/main/java/com/ashenrealms/rpg/database/CharacterRepository.java:26-42, 241-252` | Persists `uuid`, `username`, `race`, `player_class`, `level`, `xp`, `current_floor`, `gold`, `guild_id`, `tutorial_completed`, `created_at`, `updated_at` (`players`) + `completed_quests` (`player_floors`) | `VERIFIED` |
| Resource Flush & Recovery | `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java:108-117, 613-657`; `ResourceRecoveryLog.java:39-90` | `saveAllBlocking()` runs `repository.upsertBatch` inside `executeSyncWithTimeout`; failures export CRC32-verified records to `ResourceRecoveryLog` | `VERIFIED` |
| Existing Shutdown Tests | `src/test/java/com/ashenrealms/rpg/ResourcePostPatchSafetyTest.java:135-355, 845-975` | Tests `d1WorkerUnblockingAfterTimeoutClosesConnectionDeferred`, `d1CharacterManagerShutdownHonorsShutdownLockTimeout`, `d1FailedConnectionCloseRetainsOwnershipGuard`, `d1InterruptedShutdownWithActiveWorkerUsesDeferredClose` | `VERIFIED` |

---

## 2. REV-01 – Worker and In-Memory State Mutation Audit

`connectionLock` protects JDBC `Connection` access only; it does **not** protect `CharacterManager` or `ResourceManager` in-memory fields. Every asynchronous DB operation and shared-state mutator is audited below:

| Operation | Source Location | Execution Context | Shared State Affected | Synchronization | Can Execute After Shutdown Begins? | Can Overlap Final Persistence? | Evidence Status |
|---|---|---|---|---|---|---|---|
| `CharacterManager.loadPlayer` | `CharacterManager.java:59-78` | Main Thread (`59-60`); `ashen-db-worker` (`62-78`) | `onlineSessions`, `loadingPlayers`, `cache` | `ConcurrentHashMap` / `newKeySet()` | **Yes** (if queued before `dbExecutor.shutdown()`) | **Yes** (if `workerTimedOutDuringShutdown==true`) | `VERIFIED` |
| `CharacterManager.selectRace` / `selectClass` | `CharacterManager.java:123-167, 197-225` | `ashen-db-worker` (`supplyAsync`) | `cache` (`put`) | `ConcurrentHashMap` | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `CharacterManager.setTutorialCompleted` | `CharacterManager.java:229-240` | `ashen-db-worker` (`supplyAsync`) | `CharacterData` fields (`tutorialCompleted`, `updatedAt`) inside `cache` | **None** (in-place mutation on mutable object) | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain; torn read on `copy()`) | `VERIFIED` |
| `CharacterManager.adminSetRace` / `adminSetClass` / `adminSetLevel` / `adminResetCharacter` | `CharacterManager.java:247-325` | `ashen-db-worker` (`supplyAsync`) | `cache` (`put` / `remove`) | `ConcurrentHashMap` | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `CharacterManager.unloadPlayer` | `CharacterManager.java:336-354` | Main Thread (`336-337`); `ashen-db-worker` (`339-354`) | `onlineSessions`, `loadingPlayers`, `cache` (`remove`) | `ConcurrentHashMap` | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `CharacterManager.saveAllBlocking` | `CharacterManager.java:363-400` | Main Thread (`AshenRPG.onDisable():146`) | Reads `cache.values()`; clears `cache`, `onlineSessions`, `loadingPlayers` (`395-397`) | `ConcurrentHashMap`; `executeSyncWithTimeout` for DB only | **Yes** (runs during `preCloseFlush`) | N/A (is final persistence) | `VERIFIED` |
| `ResourceManager.loadOrInitializeAsync` | `ResourceManager.java:215-270` | `ashen-db-worker` (`supplyAsync`) | `activeEntries`, `activeSessionEpochs`, `pendingRetrySaves` | `ConcurrentHashMap` | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `ResourceManager.savePlayerAsync` / `flushDirtyAsync` | `ResourceManager.java:467-512` | Caller collects; `ashen-db-worker` (`commitSingleIfLatest` / `commitBatchWithIsolation`) | `ManagedEntry.persistedVersion`, `pendingRetrySaves`, `lastCommittedVersionByUuid` | `ConcurrentHashMap` + `synchronized markPersistedUpTo` (`93`) | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `ResourceManager.unloadAndSaveAsync` | `ResourceManager.java:515-605` | Caller (`518-547`); `ashen-db-worker` (`553-605`) | `activeEntries` (`remove`), `pendingRetrySaves` (`compute`), `lastDeadLetteredVersionByUuid` | `ConcurrentHashMap` + `deadLetterExportLock` | **Yes** (if queued pre-shutdown) | **Yes** (if worker survives drain) | `VERIFIED` |
| `ResourceManager.saveAllBlocking` | `ResourceManager.java:613-657` | Main Thread (`AshenRPG.onDisable():144`) | Reads `activeEntries`, `pendingRetrySaves`; calls `markCommitSuccess` (`640`), `clearAll` (`650`), or `exportAllShutdownFailures` (`654`) | `ConcurrentHashMap` + `deadLetterExportLock`; `executeSyncWithTimeout` for DB | **Yes** (runs during `preCloseFlush`) | N/A (is final persistence) | `VERIFIED` |

---

## 3. REV-04 – Timeout and Blocking Operation Analysis

**Critical Distinction:** `executeSyncWithTimeout` (`DatabaseManager.java:317`) bounds **only lock acquisition** (`connectionLock.tryLock(waitMs, MILLISECONDS)`), NOT SQL execution (`329`) or `Connection.close()`. `PRAGMA busy_timeout = 5000` (`817`) bounds **only per-lock SQLite retry wait**, NOT total SQL execution time. `Statement.setQueryTimeout()` has **0 occurrences** in `src/main/java`.

| Operation & Source Location | Configured Timeout | Actual Timeout Scope | Enforceable? | Interruption Effective? | Native I/O May Remain Blocked? | Shutdown Consequence | Evidence |
|---|---|---|---|---|---|---|---|
| `DatabaseManager.shutdownWithFlush` graceful drain (`378`) | `5,000 ms` (`43`) | `dbExecutor.awaitTermination` | **Yes** (for `awaitTermination` wait) | N/A (caller waits) | Yes (worker inside SQLite) | Falls through to `shutdownNow()` | `VERIFIED` |
| `DatabaseManager.shutdownWithFlush` forced drain (`385-386`) | `2,000 ms` (`44`) | `dbExecutor.awaitTermination` after `shutdownNow()` | **Yes** (for wait); **No** (for killing worker) | **Partial** (Java code only; `INFERRED` native C calls ignore `interrupt()`) | **Yes** | Sets `workerTimedOutDuringShutdown=true`; currently still calls `preCloseFlush` (`420`) | `VERIFIED` / `INFERRED` |
| `executeSyncWithTimeout` lock wait (`317`) | `2,000 ms` (`45`) | `connectionLock.tryLock(waitMs)` | **Yes** | **Yes** | No | Throws `SQLException`; flush fails | `VERIFIED` |
| `executeSyncWithTimeout` SQL work (`329`) | **None** (`setQueryTimeout` absent) | Unbounded `work.apply(connection)` | **No** | **No** | **Yes** | Main Thread blocks beyond `2,000ms` lock timeout | `VERIFIED` |
| SQLite `PRAGMA busy_timeout` (`817`) | `5,000 ms` | Per-statement SQLite file-lock retry | **No** (for total query time) | **No** | **Yes** | Each statement in `saveAllBlocking` can stall up to `5,000ms` + disk I/O | `VERIFIED` |
| `CharacterManager.saveAllBlocking` loop (`381-385`) | `2,000 ms` lock wait only | `N` sequential `repository.update` calls | **No** | **No** | **Yes** | `O(N)` Main Thread latency; no recovery log if failed | `VERIFIED` |
| `ResourceManager.saveAllBlocking` (`632-643`) | `2,000 ms` lock wait only | Single `repository.upsertBatch` | **No** | **No** | **Yes** | Falls back to `ResourceRecoveryLog` on `SQLException` | `VERIFIED` |
| `closeConnectionAndReleaseOwnershipLocked` (`581-638`) | `2,000 ms` close lock wait (`452`); **None** on `Connection.close()` / `FileLock` | `connToClose.close()` (`598`), `quietCloseLock`, `Files.deleteIfExists` | **No** | **No** | **Yes** | Retains JVM ownership fail-closed if close fails (`636`) | `VERIFIED` |
| `ResourceRecoveryLog` write/force (`ResourceRecoveryLog.java`) | **None** | `FileChannel.tryLock` + write + `force(true)` | **No** | **No** | **Yes** | Can block Main Thread on slow disk; retains snapshot in memory on `IOException` | `VERIFIED` |

---

## 4. Confirmed Risks & Unverified Assumptions Summary

- **`SHD-01` (HIGH – `VERIFIED`):** `shutdownWithFlush()` (`418-420`) runs `preCloseFlush` even when `workerTimedOutDuringShutdown == true`, allowing unsafe overlap with a surviving `ashen-db-worker` mutating `CharacterManager` / `ResourceManager` shared state.
- **`SHD-02` (MEDIUM in M2.1 / HIGH in M2.2 – `VERIFIED`):** `CharacterManager.saveAllBlocking()` has no durable recovery file fallback (`WP01-Q1` addresses this).
- **`SHD-03` (MEDIUM – `VERIFIED`):** `11–12s` shutdown budget (`WP01-Q2`) is a nominal target only; total elapsed time is **not** mathematically bounded without proven query/close bounds.
- **`SHD-04` (LOW–MEDIUM – `VERIFIED`):** `CharacterManager.setTutorialCompleted()` (`232-236`) mutates `CharacterData` in-place, preventing safe cross-thread snapshotting while a worker is alive.
- **`SHD-05` (LOW–MEDIUM – `VERIFIED` — `REV-13` / `REV-10`):**
  - *Async Admission (`DatabaseManager.java:252-270`):* `supplyAsync` checks `shuttingDown || dbExecutor.isShutdown()` (`254`) and catches `RejectedExecutionException` (`268-270`) to return `CompletableFuture.failedFuture(IllegalStateException)` when racing with `dbExecutor.shutdown()` (`365`).
  - *Repeated Shutdown (`DatabaseManager.java:364`):* `shutdownWithFlush()` has no idempotency guard (`if (shuttingDown)`), so a second invocation re-runs `preCloseFlush` and close steps.
  - *Interrupt Handling (`DatabaseManager.java:396-415, 434-436, 480-482`):* Catching `InterruptedException` clears the interrupt flag so `awaitTermination(forceMs)` (`401`) can wait; `interrupted` is tracked and `Thread.currentThread().interrupt()` is restored at `481`.
  - *Timestamp Precision (`CharacterManager.java:68, 125, 216, 349, 380`; `CharacterRepository.java:252`):* `updated_at` uses `Instant.now().toEpochMilli()` (millisecond precision), which is a **heuristic only** — susceptible to OS/NTP clock rollbacks and 1ms collisions. Under clock rollback, a newer logical SQLite state can carry an *older* `updated_at` timestamp (or vice versa), so SQLite Schema v2 cannot establish logical commit ordering, guarantee stale-data detection, or guarantee exactly-once recovery (`P0-08`, `P0-11`: older timestamp with differing payload MUST be quarantined, never destructively deleted; `P0-12`: per-record `record_written_at_epoch_ms` in `format_version=2` and mandatory `payload.created_at` field #11 are distinct from `file_created_at_epoch_ms`).
  - *Format Compatibility (`P1-10` — `VERIFIED` Static Audit):* `0` `CharacterRecoveryLog` classes exist in M2.1 `src/main/java`, confirming zero production/runtime `v1` files exist before adopting `format_version = 2`.
  - *FileLock vs File Deletion (`DatabaseManager.java:702-713`):* `releaseFileLockOnlyLocked()` closes `osFileLock` / `lockFileChannel` (`quietCloseLock`) separately from `Files.deleteIfExists(.lock)` (`708`), so `.lock` file presence alone does not prove lock ownership (`P1-05`).
- **`UA-01` (`UNVERIFIED`):** `sqlite-jdbc` `Statement.setQueryTimeout()` effectiveness, transaction validity after timeout, and `Connection.close()` native blocking behavior require runtime verification (`WP01-Q3`, `WP01-T20..T25`).

---

## 5. Scope Control & Locked Owner Decisions (`REV-14` / Revision 13)

- **Owner Decision Register (`8/8 APPROVED` — All Open Questions Resolved):** `WP01-Q1` (Option 1), `WP01-Q2` (Option A), `WP01-Q3` (Option B), `WP01-OPEN-01` (**Candidate A** Framed Recovery Log `format_version = 2` with `F-02` direct 5-tuple `SourceIdentity` [`WP01-OPEN-04` Option B `76B` frame], `F-05` full `operation_id` collision scope & generation overflow guards, `F-03` `76B` `.compact.state.prev` `Arrays.equals` byte-equality + 4-guarantee distinction, 6-step `.recover.tmp` + `PHASE_5`/`PHASE_6` + `F-06` `P6-1..P6-5` crash matrix, `R9-02` 4-layer NTFS deferred `.bak` retention, `F-07` `.events.log` + verified quarantine deduplication, strict `sequence_no` + `F-08` Option A verbatim preservation across compaction [`WP01-OPEN-05`], 8-point `T30` middle-frame rescan, and 16-row independent `ARCS`/`ARLS` Startup Recovery Matrix), `WP01-OPEN-02` (**MINIMAL FAIL-CLOSED** — no cross-manager snapshot barrier, `F-01` 8-row Transition Ownership Table, & 4-point live-worker `Connection.close()`/ownership invariant), `WP01-OPEN-03` (**DEFER** `CharacterRepository.updateBatch`, `P0-10`), `WP01-OPEN-04` (**Option B** — expand `ARCS`/`ARLS` state frame to `76B` embedding `source_origin_operation_id`), `WP01-OPEN-05` (**Option A** — preserve existing `sequence_no` verbatim across compaction).
- **Verification Evidence Status Summary (Epistemic Separation — `Revision 13`):**
  1. **`VERIFIED` (Static Source Audit Only):** M2.1 codebase behaviors (`SHD-01..05`), `0` `CharacterRecoveryLog` (`v1`) classes in `src/main/java`, `Statement.setQueryTimeout()` `0` callsites in `src/main/java`, and `DatabaseManager.java` `releaseFileLockOnlyLocked()` vs `.lock` file unlink split.
  2. **`SPECIFIED IN DOCS (NOT TESTED)` (`0 / 97` Canonical Subcases Executed):** All WP-01 Revision 1–13 hardening protocols (`F-01` through `F-08` **8/8 closed in documentation** via `WP01-OPEN-04 = Option B` & `WP01-OPEN-05 = Option A`). Official Canonical Scenario Inventory denominator = **`97` executable subcases** across **`38` Base Test IDs** and **`50` Named Scenario Rows** (`S1: 4, S2: 14, S3: 63, S4: 16`), all **`PROPOSED – NOT EXECUTED`**.
  3. **`UNVERIFIED` (Runtime / OS Execution Required):** `UA-01` (`sqlite-jdbc` `Statement.setQueryTimeout()` native interruptibility & post-timeout `Connection` validity in `WP01-S1`), `Connection.close()` OS-stall latency, and Windows NTFS parent-directory durability under sudden power loss.
- M2.1 persistence semantics and SQLite Schema v2 remain **frozen and unchanged**.
- `CharacterManager` batching (`WP01-OPEN-03 = DEFER`, `P0-10`) and `CharacterData` / `ResourceManager` cross-manager snapshot refactoring (`WP01-OPEN-02 = MINIMAL FAIL-CLOSED`, `P0-09`) are **explicitly excluded** from WP-01 implementation scope.

---

## 6. Revision 12–13 Audit Findings Closure Matrix (`F-01` – `F-08`)

| Finding | Severity | Closure Status | Audit Evidence & Affected Sections | Remaining Uncertainty |
|---|---|---|---|---|
| **`F-01`** | `P0` | `CLOSED – DOCUMENTATION CONSISTENT` | Transition 7 narrowed strictly to `FINAL_PERSISTENCE ONLY (workerTerminatedCleanly == true)`; `Section 2.1` Connection Ownership Table added across all 4 docs; contradicting phrase removed. | Live worker deferred-close timing (`UA-01`, `0/97` executed). |
| **`F-02`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | **`WP01-OPEN-04 = Option B (APPROVED)`:** `ARCS`/`ARLS` state frame expanded to `76B` embedding `source_origin_operation_id (UUID 16B)`, enabling direct 5-tuple `SourceIdentity` verification across all scenarios (`0` `v2` files in prod). | Runtime serialization tests unexecuted (`0/97`). |
| **`F-03`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | `Section 5.2`/`5.3` define exact `76B` read, `force(true)`, fresh-read `Arrays.equals`, 4 replacement boundaries, safe delete gate, and 4-row guarantee distinction table; tested in `T34-E`/`T38-E`. | NTFS directory durability not provable via Java NIO. |
| **`F-04`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | Fixed `T16 [4]` -> `T16 [2]`; created 8-column Canonical Scenario Inventory (`Test Plan Sec 6`) totaling **`97` subcases** (`S1:4, S2:14, S3:63, S4:16`) across `38` Base IDs & `50` Named Rows, synced across all 4 docs. | `0/97` canonical subcases executed (`PROPOSED – NOT EXECUTED`). |
| **`F-05`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | `Section 5.2`/`5.3` add Pre-Allocation Cleanliness Gate and check `{0} ∪ MAIN ∪ .state/.prev ∪ retained .bak ∪ quarantine/.events.log` (`T34-A`, `T38-A`). | Runtime retry coverage unexecuted (`0/97`). |
| **`F-06`** | `P1` | `CLOSED – DOCUMENTATION CONSISTENT` | `Section 5.2`/`5.3` add **`P6-1..P6-5`** Crash Boundary Matrix covering `MAIN` check, `PHASE_6` write, `.new`/`.bak`/state cleanup, and dir sync (`T34-C/D`, `T38-C/D`). | Windows NTFS mid-unlink power-loss bounds (`UA-01`). |
| **`F-07`** | `P2` | `CLOSED – DOCUMENTATION CONSISTENT` | `Section 5.2` requires verified byte equality (`Arrays.equals`) before quarantine blob dedup AND forced `<quarantine>.events.log` append on every hit (`T34-D`, `T38-D`). | Filesystem test execution pending (`0/97`). |
| **`F-08`** | `P2` | `CLOSED – DOCUMENTATION CONSISTENT` | **`WP01-OPEN-05 = Option A (APPROVED)`:** `Section 5.2` preserves existing unapplied `sequence_no` verbatim across compaction, monotonic `last+1`, valid gaps, `Long.MAX_VALUE` fail-closed (`T15`). | Runtime compaction tests unexecuted (`0/97`). |
