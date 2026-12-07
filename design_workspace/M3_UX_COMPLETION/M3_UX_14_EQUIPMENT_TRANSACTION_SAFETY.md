# M3_UX_14_EQUIPMENT_TRANSACTION_SAFETY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06

---

## 1. Atomic Equipment Transaction Design (Dùng `TransactionCoordinator` + `EquipmentManager` hiện có)

Không tạo Equipment System thứ hai. Mọi thao tác **Equip / Replace / Unequip** từ Character & Equipment GUI đi qua `TransactionCoordinator` trên `ashen-db-worker` + `inFlightPlayers`:

| Edge Case | Required Safety Contract |
|---|---|
| **Ownership & Class Restriction** | Kiểm tra `item.isOwnedBy(ownerUuid)` và `template.isAllowedForClass(character.getPlayerClass())` trong SQLite transaction trước khi ghi `player_equipment` |
| **Optimistic Revision** | Kiểm tra `expectedRevision` trên `item_instances` (tránh stale GUI click ghi đè trạng thái mới hơn) |
| **Equip Replacement** | Khi mặc món mới vào slot đang có món cũ: atomically cập nhật `player_equipment` sang `instanceId` mới, trả `ItemStack` món cũ về túi (hoặc pending delivery nếu túi đầy), rồi đồng bộ `EquipmentManager.equip` + `StatManager.recalculate` |
| **Unequip & Inventory Full** | Chặn Unequip **trước** khi mutate DB nếu `player.getInventory().firstEmpty() == -1` (tránh mất item) |
| **Pending Delivery (`tx_id`)** | Dùng `ItemTransactionLedger` (`COMMITTED_PENDING_DELIVERY -> DELIVERED`) nếu server crash giữa lúc trả item cũ về túi |
| **Repeated Clicks / Session Invalidation** | Chặn bởi `coordinator.isPlayerBusy(uuid)` + `AshenGuiHolder(CHARACTER_PROFILE)` + `SessionRegistry.isCurrent(uuid, epoch)` |
| **Disconnect / Restart / Cache Consistency** | `PlayerConnectionListener.completeJoinAsync` nạp `EquipmentManager.loadFromDatabase` trước `StatManager.recalculate`; `onPlayerQuit` gọi `equipmentManager.invalidate(uuid)` |
| **Exactly-Once Ownership** | Mỗi `instance_id` chỉ tồn tại tối đa 1 bản trong `player_equipment` (`UNIQUE(instance_id)`) hoặc 1 `ItemStack` trong inventory |
| **Compare (Non-Mutating)** | Chỉ gọi `EquipmentManager.previewEquip(characterData, slot, candidate, statManager)`, **0** DB write, **0** thay đổi `loadouts` |
| **Diagnostic Command Compatibility** | Giữ `/ashen profile` mở Character GUI mới, và giữ `/ashen profile text` (cộng `/ashen admin info <player>`) cho chẩn đoán nhanh |
