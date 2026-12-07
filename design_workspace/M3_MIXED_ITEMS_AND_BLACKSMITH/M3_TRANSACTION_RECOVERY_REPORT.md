# M3_TRANSACTION_RECOVERY_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Sources:** Board `#23` (`@s3-crafting-ui`) & Board `#25` (`@verifier`)
> **Date:** 2026-12-06

---

## 1. Atomic Commit & Concurrency Architecture

1. **Per-Player Serialization & Optimistic Revisioning:**
   - `TransactionCoordinator` (`com.ashenrealms.rpg.crafting`) serializes operations per player and validates `ItemInstance.revision` before committing mutations.
   - `tx_id` idempotency is enforced via `ItemTransactionLedger` so retries never reroll RNG outcomes (`TierUpgradeEngine`) or double-debit materials, stones, or Gold.

2. **Atomic Gold Coexistence with WP-03 `updateBatch`:**
   - `CharacterRepository.debitGold` / `creditGold` / `findGold` and `CharacterManager.syncCachedGold` / `debitGoldAsync` / `creditGoldAsync` synchronize SQLite `players.gold` and `CharacterManager`'s Copy-on-Write cache snapshot on `ashen-db-worker`.
   - Verified by `CharacterManagerBatchShutdownTest` (`5/5 PASS` in `#23`) that `flushForShutdown` `updateBatch` does not overwrite committed Gold mutations.

3. **Delivery-State Reconciliation (`COMMITTED_PENDING_DELIVERY -> DELIVERED`):**
   - When a craft or transaction commits to SQLite but the player's bag is full or the player disconnects before inventory delivery completes, the ledger entry remains in `COMMITTED_PENDING_DELIVERY` and is reconciled to `DELIVERED` on retry/login/restart without re-debiting or re-rolling.

---

## 2. Failure & Recovery Test Verification (`#23` & `#25`)

| Scenario | Verified By | Result |
|---|---|---|
| `tx_id` replay, crash before/after commit, full-bag pending delivery recovery | `CraftingAndBlacksmithTest` (`5/5`) | `PASS` |
| Stale Gold cache prevention & `flushForShutdown` `updateBatch` coexistence | `CharacterManagerBatchShutdownTest` (`5/5`) | `PASS` |
| Blacksmith GUI duplicate click, drag/swap, disconnect cleanup | `BlacksmithGuiSecurityTest` (`3/3`), `GuiSecurityTest` (`3/3`) | `PASS` |
| Full Milestone 3 regression suite (`64` suites) | `@verifier` (`mvn -q test`, `#25`) | `682/682 PASS` (`0` fail/error/skip) |
