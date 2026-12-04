# DEBATE 06 – Vanilla HP Bridge, M2.1 Safety Guards, G1 HUD Threading & Cross-Milestone Hooks

**Status:** `CONSENSUS` (M3/M5 hooks & PvP scope marked `PENDING_OWNER` for final sign-off)  
**Cycles Run:** 1 (Full technical alignment)  
**Participants:** `@combat-designer`, `@skill-designer`, `@qa-exploit-analyst`, `@class-designer`, `@coordinator`

---

## 1. Disputed / Escalated Engineering Issues
1. **M2.1 Bug `G1` & `statsCache` Leak (`TM-C02`):** Calling `StatManager.recalculate` / `getOrCalculate` on `ashen-db-worker` (`PlayerConnectionListener L148`, `AshenCommand L265`) will throw Paper async-API exceptions once HUD / Bukkit Attribute listeners attach, and offline `/ashen admin info` leaks entries into `statsCache`.
2. **Death/Disconnect Loops & Relog Cooldown Exploits (`TM-C03`, `TM-C04`, `CR-QA-09`):** Under M2.1 `CLAMP_CURRENT`, dying or logging out at `0 HP`, logging out to reset `60s` Ultimates, or hitting Slots 2–7 before `selectRace()` / `selectClass()` lacked atomic invariants.
3. **Vanilla Item/Combat Leaks (`TM-A01`, `TM-A05`, `CR-QA-08`):** Uncapped Netherite weapons, Totems of Undying, Golden Apple absorption, and overwriting existing player items in Hotbar Slots 1–7 upon Class selection.
4. **M2.2 Implementation Boundaries:** Coupling with unimplemented Milestone 3 (`RPGItem` durability), Milestone 5 (`FloorManager` Sanctuary), Milestone 6 (`PartyManager`), and PvP policy.

## 2. Locked Technical & Architectural Rulings (`CONSENSUS`)
1. **Main-Thread HUD & `G1` Resolution:**
   - All Bukkit API calls (ActionBar HUD, BossBar, Normalized 20-heart Vanilla HP `clamp(HP/MaxHP * 20.0, 0.5, 20.0)` when `HP > 0`, MoveSpeed attribute `Dwarf -3% / Beastfolk +4%`, Particle/Sound VFX) MUST dispatch strictly via Paper's Main-Thread scheduler.
   - `StatChangeListener` & `ResourceChangeListener` maintain a strict **non-Bukkit pure-Java core contract** (or wrap Bukkit sinks in a `runTask` bridge).
   - Add non-caching `StatManager.calculateTransient(CharacterData)` for offline `/ashen admin info` lookups.
2. **Complete Vanilla Combat Isolation:**
   - Disable Vanilla armor/weapon damage, enchants (`Sharpness`/`Protection`), Strength/Resistance potions, Vanilla Food Health Regen, Totem of Undying (`EntityResurrectEvent` cancelled), Golden Apple absorption, and Vanilla `noDamageTicks` (`0.5s` hit invulnerability bypassed/replaced by `CombatClock` hit tracking).
3. **M2.1 Lifecycle & Safety Guards:**
   - **`CooldownManager` Relog Persistence:** Keep active `expiresAtNano` timestamps in bounded RAM across `PlayerQuitEvent` (lazy prune on login + 60s cleanup sweep; zero SQLite Schema v2 change), blocking combat-log CD resets. Keep cooldowns `> 15.0s` across Death.
   - **Pre-Race Lock:** Players with `!hasRace()` (`persistedCharacter = false`) are barred from Skills and PvP/PvE combat until Race selection completes; Tutorial-complete pre-Class players get Slot 1 Initiate Sword + Slot 6 Racial Skill only.
   - **Hotbar Safety (`syncHotbar`):** Evacuate any existing Vanilla/survival items out of Hotbar Slots 1–7 into open backpack slots (or safe drop/overflow guard) before binding RPG Hotbar icons; protect Slots 1–7 via PDC (`ashenrpg:protected`, `ashenrpg:skill_icon`) across drop/drag/number-key/craft/bundle/item-frame/death events; level-clamp Weapon `B` in M2.2 to block Tier-5 Netherite smuggling at Lv 1.
   - **Atomic Death Penalty & `0 HP` Disconnect Recovery:**
     - Maintain per-UUID Main-Thread `deathLock` (prevents double `-10% XP`).
     - Add atomic `applyDeathXpPenalty(UUID)` and `addXp(UUID, long)` in `CharacterManager` mutating cache + dispatching `CharacterRepository.update(...)` cleanly without mutating stale defensive copies (`getCached()`).
     - On `PlayerRespawnEvent` AND on `PlayerJoinEvent` if persisted `current_hp <= 0.0`, restore **`100%` HP, MP, STA, POISE**, purge debuffs/shields/tags, and apply **`3.0s` Respawn Grace**.
   - **Baseline `CharacterResources` Guards:** Skip `consume()` on `0`-cost actions and clamp Poise drain to `Math.min(poiseDmg, currentPoise)` so Poise breaks reliably trigger instead of returning `INVALID_AMOUNT` / `INSUFFICIENT_RESOURCE`.
4. **Scope & Cross-Milestone Hooks:**
   - Include the **4 trimmed in-memory Class Passives** in M2.2 (`Resolve`, `Arcane Resonance`, capped `Deadeye Rhythm`, `Beacon of Grace`), keyed by `UUID` and cleaned on `PlayerQuitEvent` (zero Schema v2 change).
   - Decouple M3 Durability (`DurabilityPenaltyHook`: default `NoOp`, toggleable `5%` Vanilla clamped-at-1), M5 Sanctuary (`combat.yml` `sanctuary-spawns.floor_<N>` → `world_nexus` fallback), and M6 Party (`AllyTargetResolver` stub capped `<= 5` targets, Solo fallbacks active in M2.2).
   - Default **`PvE-first / Open-world PvP OFF`** in Tower floors unless enabled via explicit `/duel` or arena flag (`PENDING_OWNER`).

## 3. Minority Opinions
- None. All technical guards are verified compatible with M2.1 Frozen Schema v2 (`MILESTONE_2_1_BASELINE_FREEZE.md`).
