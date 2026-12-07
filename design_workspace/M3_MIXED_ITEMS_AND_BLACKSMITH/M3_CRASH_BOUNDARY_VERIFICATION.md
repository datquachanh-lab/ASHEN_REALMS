# M3_CRASH_BOUNDARY_VERIFICATION.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Verification Suite:** `src/test/java/com/ashenrealms/rpg/crafting/M3CrashBoundaryAndRecoveryTest.java` (`7/7 PASS`)
> **Status:** `VERIFIED PASS`

---

## 1. Hardening & Root-Cause Fixes Implemented

1. **4 Crash Boundaries (`TransactionCoordinator.TxCheckpoint`):**
   - `BEFORE_COMMIT`, `AFTER_COMMIT_BEFORE_DELIVERY`, `AFTER_DELIVERY_BEFORE_ACK`, `AFTER_ACK_BEFORE_SAVE`.
2. **Idempotent Inventory Delivery (`BlacksmithGui.hasInstanceInInventory`):**
   - Kiểm tra `item_instance_id` hiện có trên toàn bộ `player.getInventory().getContents()` trước khi `addItem`, chống dupe khi retry ở `AFTER_DELIVERY_BEFORE_ACK`.
3. **`CR-01` Root Cause & Fix (Crash AFTER `DELIVERED` ack, BEFORE player inventory saved):**
   - **Root Cause:** `ItemTransactionLedger.findPendingByOwner` chỉ truy vấn `state = 'COMMITTED_PENDING_DELIVERY'`. Nếu server crash sau `markDelivered` nhưng trước khi `player` inventory kịp save, lần login lại từ pre-delivery snapshot sẽ bị mất item dù ledger đã ghi `DELIVERED`.
   - **Fix:** Thêm `ItemTransactionLedger.findDeliveredByOwner(...)` và overload `TransactionCoordinator.reconcilePendingDeliveries(ownerUuid, inventoryHasInstance, callback)` (nối với `BlacksmithGui.reconcilePendingDeliveriesForPlayer`): với các bản ghi `DELIVERED` có `instanceId` thuộc sở hữu `ownerUuid` trong `item_instances`, chưa trang bị trong `equipmentManager` và **thiếu khỏi inventory hiện tại** (`!inventoryHasInstance.test(instanceId)`), hệ thống phát lại đúng 1 `ItemStack` mà không double-debit gold/materials hay tạo `ItemInstance` mới.
4. **`CR-02` Root Cause & Fix (Death identity across full `CombatLife` / server restart):**
   - **Root Cause:** `CombatLife.deaths` là `static final AtomicLong` khởi tạo từ `0` mỗi lần JVM khởi động lại, dẫn đến `deathId` sau restart quay về `1` và bị `DurabilityDeathLedger.tryClaimDeathId` (`WHERE excluded.last_death_id > durability_death_ledger.last_death_id`) bỏ qua nhầm là sự kiện cũ.
   - **Fix:** Thêm `DurabilityDeathLedger.maxLastDeathId(Connection)` + `CombatLife.ensureDeathSequenceAtLeast(long minFloor)` và gọi ngay khi `AshenRPG.onEnable()` khởi tạo DB (`maxDeathId` từ SQLite), đảm bảo mọi `deathId` sau restart luôn lớn hơn nghiêm ngặt mọi `deathId` đã lưu.

---

## 2. Crash Boundary & Recovery Matrix (`M3CrashBoundaryAndRecoveryTest`)

| Test Case | Boundary / Scenario | Verified Behavior | Result |
|---|---|---|---|
| `crash01BeforeCommitLeavesZeroStateChangesAndAllowsCleanRetry` | `BEFORE_COMMIT` | SQLite rollback toàn bộ; retry thành công sạch. | `PASS` |
| `crash02AfterCommitBeforeDeliveryReconcilesOnceOnRestart` | `AFTER_COMMIT_BEFORE_DELIVERY` | Reconcile giao đúng **1** `item_instance_id`, lần 2 là `0`. | `PASS` |
| `crash03AfterDeliveryBeforeAckIsIdempotentAndDoesNotDuplicate` | `AFTER_DELIVERY_BEFORE_ACK` | Ack `DELIVERED` sạch và giữ nguyên **1** bản sao. | `PASS` |
| `crash04AfterAckBeforeSaveAndDuplicateTxIdMismatchRejected` | `AFTER_ACK_BEFORE_SAVE` + Duplicate `tx_id` | Replay cùng `(tx_id, action)` trả `IDEMPOTENT_REPLAY`; khác action trả `REJECTED_VALIDATION`. | `PASS` |
| `crash05DeliveredBeforeInventorySaveReconcilesWithoutDoubleDebit` | **`CR-01` (DELIVERED before inventory save)** | Reopen DB, khôi phục inventory snapshot trước delivery (rỗng) -> reconcile giao lại đúng **1** item, **0** double debit gold/materials, **0** duplicate `ItemInstance`, lần reconcile thứ 2 = `0`. | `PASS` |
| `runtimeCombatLifeDeathIdDurableDedupAcrossRestart` | Runtime `CombatLife.claim` replay | Replay cùng `deathId` qua DB restart không trừ durability lần 2. | `PASS` |
| `crash06DeathAfterFullRuntimeRestartGeneratesNewMonotonicDeathIdAndAppliesDurabilityOnce` | **`CR-02` (Full runtime + `CombatLife` restart)** | Khởi tạo lại hoàn toàn `DatabaseManager`, `CharacterManager`, `SessionRegistry`, `ResourceManager`, `CombatLife`, `EquipmentManager`: replay `deathId1` cũ = `0` mutation; `claim` mới sinh `deathId2 > deathId1` và trừ durability đúng **1** lần. | `PASS` |
