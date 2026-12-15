# M3 Vanilla-First Core Static Audit (`370eca10`)

- **Branch / Base Commit:** `codex/scale-04b-review` (`370eca10`)
- **Date:** `2026-12-15`
- **Auditors:** `@verifier` (board `#15`) & `@coordinator` (line-verified in working copy)
- **Epistemic Status:** `Static Analysis` (no `.java` edits and no post-hold Maven/Paper execution under `.agents/rules/game-design-council.md`). Baseline `mvn -o -B test` on `370eca10` prior to hold: **`Tests run: 1070, Failures: 0, Errors: 0, Skipped: 0`** (`Measured`, board `#7`).

---

## 1. Equipment & Blacksmith Transaction Boundary (`P1`)

### Verified Evidence (`370eca10`)
- **`BlacksmithGui.java` (`L807-832`):** `renderEquippedItems` populates the selection list from `equipmentManager.getLoadout(uuid).slots()` (all 7 `EquipmentSlot`s: weapon, armor, accessories) with `"item:" + item.instanceId()` for `TIER_UPGRADE`, `REPAIR`, and `RUNE_INFUSION`.
- **`WeaponCustody.java` (`L10-11`, `L47-53`):** `WeaponCustody.MUTATIONS` contains `TIER_UPGRADE`, `EQUIP_REPAIR`, `UNLOCK_SOCKET`, `INFUSE_RUNE`, and `REPAIR_BROKEN_SOCKET`.
- **`TransactionCoordinator.java` (`L240-251`, `L339-351`):**
  - `L240-241`: Attaches `WeaponMutation guard` (`PaperWeapons`) to **every** transaction whose `action` is in `WeaponCustody.MUTATIONS`, regardless of which `EquipmentSlot` was selected.
  - `L339-341`: Skips `equipmentManager.syncUpdatedItemInLoadout(ownerUuid, result.updatedItem())` and `statManager.recalculate(...)` whenever `mutation != null && WeaponCustody.MUTATIONS.contains(action)`.
- **`PaperWeapons.java` (`L340-360`):** `begin(Operation op, String action, String request)` validates exclusively against `WeaponCustody proof = active.get(id)` (the equipped `WEAPON` slot) and checks `new WeaponCustody.Change(tx, action, request, proof).validRequest()`, which compares `request` against `proof.id() + "/" + proof.revision()`.

### Impact (`Pending Owner Confirmation / Patch Design`)
- Attempting a Blacksmith mutation (`TIER_UPGRADE`, `EQUIP_REPAIR`, `UNLOCK_SOCKET`, `INFUSE_RUNE`, `REPAIR_BROKEN_SOCKET`) on **any non-weapon slot** (armor or accessories), or when unarmed (`proof == null`), fails in `PaperWeapons.begin` (`"Cần xác minh lại vũ khí đã trang bị."` or `"Vật phẩm đã thay đổi."`) and returns `TxStatus.REJECTED_VALIDATION`.
- Design decision required before patching: either scope `WeaponMutation` custody guarding to `WEAPON`-slot mutations (allowing non-weapon loadout items through `equipmentManager.syncUpdatedItemInLoadout` + `statManager.recalculate`), or extend `PaperWeapons` / custody tracking across non-weapon equipment slots.

---

## 2. HUD / 20-Heart Bridge & Respawn / Dead-Join Lifecycle (`P1` / `P2`)

### Finding 2.1 (`P1`) — `PaperSkills.tick` / `PaperSkills.loaded` omits `combat.hud.onLifeReady(l)`
- **`PaperSkills.java` (`L95-100`, `L229-231`):**
  - `loaded(key, captured)` adds `uuid` to `admitted` and calls `refresh(p)`, or adds `uuid` to `awaitingWorldLoad` when `online(captured) == null` (e.g., `p.isDead()` or `!combat.life.alive(l.session())` or world mismatch).
  - `tick()` (`L229-231`) removes `l.id()` from `awaitingWorldLoad` and calls `loaded(l.session(), l)`, **without calling `combat.hud.onLifeReady(l)`** (unlike `PlayerConnectionListener.java:147`, `PaperSkills.java:374`, and `PaperSkills.java:385`).
- **Impact:** If `PlayerPostRespawnEvent` drains `combat.mailbox` before async `PaperWeapons.death` (`deathStore.submitConfirmed`) marks `CombatLife` alive, or if a player transitions worlds during `LOADING` / `CUSTODY_PENDING`, `awaitingWorldLoad` admits skills and hotbar sync while `PaperHudBridge` (`ActionBarPublisher` + `VanillaHealthBridge`) stays un-armed.
- **Remediation Spec:** Covered in `02_LISTENER_AND_7_PARTIALS_AUDIT.md` §2.5 (`PaperSkills.java:229-231` patch diff).

### Finding 2.2 (`P2`) — Unarmed dead-player reconnect with persisted `HP > 0`
- **`PlayerConnectionListener.java` (`L144-148`, `L193`, `L200-203`):**
  - When `!deferred` (`!CUSTODY_PENDING`, `JoinOutcome.LOADED`), `PlayerConnectionListener` does **not** run `prepareBody(...)` (which only executes inside the `deferred` branch at `L200`).
  - If an unarmed player reconnects while `player.isDead()` with persisted `HP > 0`, `completeAliveJoin` returns `false`, skipping `combat.notifyHudReady(skillLife)` (`L147`) — while `combat.skillLoaded(key, skillLife)` (`L144`) already ran and queued `awaitingWorldLoad`.
- **`DeathPenaltyListener.java` (`L121-135`, `L147-153`):**
  - When the dead player clicks Respawn, `respawn(PlayerRespawnEvent)` sees `op == null` and `ResourceManager.getCurrent(uuid, HP) > 0`, so it returns early at `L128` without inserting `key` into `respawning` (`L134`).
  - In `post(PlayerPostRespawnEvent)` (`L147-153`), `if (op != null || combat.managed(p.getWorld()))` executes `if (!respawning.remove(key, p)) return;` (`L148`) and exits early, skipping `combat.skills.respawn(e)` (`L152`)!
- **Impact:** `PaperSkills.respawn(e)` is bypassed on managed-world manual respawn after an unarmed `player.isDead()` + `HP > 0` reconnect.

### Finding 2.3 (`Minor`) — `VanillaHealthBridge` foreign `MAX_HEALTH` > `+19.0` & base-value restore clamp
- **`VanillaHealthBridge.java` (`L149-155`, `L171-175`, `L210-213`):**
  - `L151`: `desiredBase = Math.max(1.0, TARGET_MAX_HEALTH - foreignDelta)`. If a third-party/external modifier contributes `foreignDelta > +19.0`, `desiredBase` clamps at `1.0`, leaving `effectiveMaxHealth(player) > 20.0`, while `applyView` caps `targetHealth` at `Math.min(view.targetHealth(), maxAllowed)` (where `VanillaHealthView.targetHealth()` is scaled to `20.0`).
  - `L211-212`: `restoreOwnership` restores `maxHealth.setBaseValue(state.capturedBaseMaxHealth)` without clamping `player.getHealth()` down first if `state.capturedBaseMaxHealth` plus modifiers is lower than current health (Paper/Bukkit clamps or throws if health exceeds new max depending on order; setting/clamping `player.getHealth()` safely first avoids edge-case clamping mismatch).

---

## 3. Persistence & Recovery (`Static Analysis` Summary by `@verifier`, `#15`)
- `@verifier` (`#15`) reported no P0/P1 defects in:
  - `DatabaseManager.forGeneration`, `GenerationFence.bind` / `batch`, `V4CharacterIdentityMigration` SQLite triggers
  - `ResourceManager` `loading`/`waiting` custody and `pendingRetrySaves` logout/relog handoff
  - `CharacterRecoveryLog` / `CompactionStore` CRC32 & 2-phase compaction, `ResourceRecoveryLog` `identity_v1` / CRC32 / `FileLock` / poisoning, and `CharacterManager.open` startup replay order.
- *(Note: these persistence modules remain verified by the `1070/1070` offline suite on `370eca10`; no edits were made.)*
