# WP02_08 – IMPLEMENTATION REPORT

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening  
**Design baseline:** Revision 1.2  
**Implementation status:** IMPLEMENTED; AUTOMATED TESTS PASS  
**Authorization:** Project Owner granted authority to continue the project in the current Codex conversation on 2026-12-02.  
**Date:** 2026-12-02  

---

## 1. Scope

Implemented the approved WP-02 scope: StatManager listener and cache hardening; read-only offline stat calculation for `/ashen admin info`; CharacterData copy-on-write for tutorial completion; join/quit session-epoch protection; and package-private visibility for `DatabaseManager.executeSync()`.

No SQLite schema, persistence contract, YAML, live-server JAR, or runtime database changes were made. WP-01, `CharacterRepository.updateBatch`, and `synchronous=FULL` remain outside this work package.

## 2. Source Changes

- `StatManager`: deduplicates listeners atomically, supports unregister, isolates listener `RuntimeException` while allowing JVM `Error` to propagate, calculates snapshots without cache/listener side effects, and prevents an older session epoch from replacing newer cached stats.
- `AshenCommand`: `/ashen admin info` uses existing stats read-only or calculates a cache-free snapshot; calculation errors return a safe message.
- `CharacterManager`: `setTutorialCompleted` publishes a copied `CharacterData` value rather than mutating the cached instance; Javadoc explains future continuation threads.
- `PlayerConnectionListener`: uses monotonic per-UUID session epochs, performs conditional invalidation for stale joins, repeats session validation after stat calculation, and documents that async session checks must not use Bukkit APIs.
- `DatabaseManager`: `executeSync()` is package-private. There are no production callers. Tests use one test-only package-local bridge (`TestDatabaseAccess`) so the production database package remains free of Bukkit imports.

## 3. Test Evidence

Command: `mvn -q test` using Apache Maven 3.10.2 and Eclipse Temurin JDK 21.0.13.1.

Result: **121 tests run, 121 passed, 0 failures, 0 errors, 0 skipped.** This includes 110 pre-existing M2.1 regression tests and 11 new WP-02 tests. New coverage checks listener exception behavior and lifecycle, cache-free snapshots, offline admin info and failure handling, copy-on-write publication, stale-session invalidation and reconnect behavior, worker-thread session checks, and method visibility.

Detailed test mapping and the one runtime limitation are recorded in `WP02_05_TEST_AND_QA_PLAN.md`.

## 4. Checks Not Performed

- Paper 1.21.4 server startup and the real `BukkitScheduler.runTask` dispatch path were not exercised. The relevant source path was reviewed, and unit tests verify the pure-Java worker contract; scheduler runtime remains `NOT TESTED`.
- `mvn package` was not run because it would overwrite the frozen candidate `target/AshenRPG.jar`. `mvn test` compiled all 49 production sources and all test sources successfully.
- No JAR was copied to `plugins/` or `server/plugins/`; no server was started or restarted.

## 5. Protected Artifact Check

SHA-256 values after testing match the recorded M2.1 baseline:

| Artifact | SHA-256 | Result |
|---|---|---|
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` | MATCH |
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` | MATCH |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` | MATCH |

## 6. Outcome

WP-02 source implementation and automated regression are complete. The Paper scheduler/runtime integration check remains open as `NOT TESTED`; this report does not claim full Paper-server acceptance.
