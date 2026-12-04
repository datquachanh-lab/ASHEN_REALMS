# PHASE 1 INDEPENDENT PROPOSAL – ADVERSARIAL QA THREAT MODEL & EXPLOIT CHECKLIST

- **Agent:** Agent 06 – QA / Exploit Analyst
- **Milestone:** M2.2 – Combat & Skill Foundation (`ASHEN REALMS: THE ETERNAL TOWER`)
- **Phase Status:** Phase 1 Independent Analysis (authored strictly from read-only M2.1 baseline sources before reviewing any other Phase 1 specialist proposals)
- **Design-Only Compliance:** No Java source files, YAML configs, SQLite databases, server files, or M2.1 frozen artifacts were modified or executed.

---

## 1. Executive Summary & Epistemic Boundary

This document establishes an adversarial threat model covering **17 exploit and stability vectors** across three domains before M2.2 combat, skill, dodge, and death-penalty designs are synthesized:
1. **Surface A (`TM-A01` – `TM-A05`):** Paper 1.21.4 / Minecraft combat mechanics, Hotbar 1–7 inventory manipulation, `Shift`/`F` dodge input spoofing, lag-switch i-frames, TPS clock drift, and Vanilla combat leakage.
2. **Surface B (`TM-B01` – `TM-B06`):** Class × Race × Combat synergy loops from `MASTER_BLUEPRINT.md` (CDR spam, near-100% DR/invulnerability chaining, untargetable kiting/stealth Boss resets, infinite sustain/shield stacking & recursion, CC-lock chains, multiplicative burst explosions).
3. **Surface C (`TM-C01` – `TM-C06`):** Verified interactions with the frozen M2.1 codebase (`StatConfig`, `CharacterStats`, `StatManager`, `ResourceManager`, `CharacterResources`, `PlayerConnectionListener`, `CharacterManager`, `AshenCommand`, `GuiManager`).

### Epistemic Classification Legend
Per Council Rule 12, every claim in this report is explicitly tagged:
- **`Measured`:** Directly observed in read-only M2.1 source code, YAML configs, or frozen M2.1 audit documents (exact file & line cited).
- **`Calculated`:** Mathematically derived from confirmed formulas, bounds, or blueprint percentages.
- **`Estimated`:** Projected operational/gameplay behavior based on Paper 1.21.4 architecture and the 6 GB RAM Windows target (`MASTER_BLUEPRINT.md` VI.2).
- **`Unverified Hypothesis`:** Plausible runtime edge case or attack vector requiring live Paper 1.21.4 / JUnit verification during M2.2 implementation (no tests were run in this design phase).

### Severity Summary
| Severity | Count | Threat IDs |
|---|---:|---|
| **`CRITICAL`** | 11 | `TM-A01`, `TM-A02`, `TM-A03`, `TM-B01`, `TM-B02`, `TM-B03`, `TM-B04`, `TM-C01`, `TM-C02`, `TM-C03`, `TM-C04` |
| **`HIGH`** | 6 | `TM-A04`, `TM-A05`, `TM-B05`, `TM-B06`, `TM-C05`, `TM-C06` |
| **`MEDIUM` / `LOW`** | 0 | (Lower-severity edge cases are folded into guardrails and Section 6 test vectors) |

### Baseline Sources Audited (Read-Only)
- `MASTER_BLUEPRINT.md` (Parts I–X, especially Part II.1–II.6, Part IV.2, Part V.3, Part VI, Part VIII Milestone 2)
- `docs/MILESTONE_2_1_BASELINE_FREEZE.md`, `docs/MILESTONE_2_1_STAT_FOUNDATION.md`, `docs/MILESTONE_2_2_HANDOVER_NOTES.md`
- `design_workspace/M2_2_GAME_DESIGN_COUNCIL/00_project_baseline/PROJECT_BASELINE_AUDIT.md`
- `src/main/resources/config.yml`, `config/stats.yml`, `config/races.yml`, `config/classes.yml`
- `StatConfig.java`, `StatType.java`, `CharacterStats.java`, `StatManager.java`, `ResourceManager.java`, `CharacterResources.java`, `ResourceType.java`, `PlayerConnectionListener.java`, `CharacterManager.java`, `AshenRPG.java`, `AshenCommand.java`, `GuiListener.java`, `GuiManager.java`

---

## 2. Threat Surface A – Paper 1.21.4 / Minecraft Combat & Plugin Exploits

### TM-A01: Hotbar 1–7 Skill-Icon Duping, Dropping, Container Smuggling & Death Drop Leakage
1. **Scenario:** A player attempts to drop (`Q`), move, swap, bundle, craft with, place in an Item Frame/Chest/Hopper/Armor Stand, or drop upon death the plugin-managed skill icons occupying Hotbar Slots 2–7 (`MASTER_BLUEPRINT.md` II.2), or attempts to smuggle an extra class's skill icon onto another account/character.
2. **Preconditions:** M2.2 implements Hotbar Slots 2–5 (Class Skills), Slot 6 (Racial Skill), and Slot 7 (Ultimate) using `ItemStack` placeholders inside the player's vanilla hotbar (`inventory slots 1..6`, 0-indexed).
3. **Expected result:** Skill icons in Slots 2–7 remain strictly soulbound and immovable in their designated hotbar indices, never drop on `Q` or death, cannot enter any container/crafting grid/bundle/offhand/item frame, and cannot be executed by any player whose `CharacterData` does not legally own that class/race skill.
4. **Observed or theoretically predicted problem:** [`Unverified Hypothesis` / `Estimated`] In Paper 1.21.4, blocking only `InventoryClickEvent` on slots 1–6 is notoriously insufficient:
   - Players can use **2x2 inventory crafting slots**, **Bundles** (1.21.4 right-click bundle insert/extract), **Number-key hotbar swaps** (`ClickType.NUMBER_KEY` while hovering over a chest/hopper/player inventory slot), **Offhand swap** (`ClickType.SWAP_OFFHAND` / `F` key), **Death drops** (`PlayerDeathEvent#getDrops()`), **Cursor drop on inventory close**, or **Item Frame / Allay / Armor Stand right-click** (`PlayerInteractEntityEvent`) to extract or duplicate skill items.
   - If a skill icon is a placeable block or usable item (e.g., Snowball, Fire Charge, Bow, Potion, Ender Pearl, Shield) and right-click event cancellation is missed on block-interact (`Action.RIGHT_CLICK_BLOCK`), the item is consumed or placed into the world, permanently breaking the player's hotbar until relog.
   - Worse, if `SkillExecutor` trusts only the `PersistentDataContainer` (`PDC`) tag on the held `ItemStack` without cross-checking `CharacterData` (Race + Class) and slot index, a smuggled skill item lets a Vanguard cast `Meteor Fall` or `Divine Sanctuary`.
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - Tag every skill icon with a server-signed PDC marker (`ashenrpg:skill_slot_icon = <skill_id>` + `owner_uuid`), and **never trust the ItemStack as the source of truth**—`SkillExecutor` must always resolve the castable skill from `(CharacterData.race, CharacterData.playerClass, hotbarSlotIndex)`.
   - Intercept and cancel **all** item-movement pathways for PDC-marked skill icons: `PlayerDropItemEvent`, `InventoryClickEvent` (including `NUMBER_KEY`, `SWAP_OFFHAND`, `DROP`, `CONTROL_DROP`, `SHIFT_LEFT/RIGHT`, `DOUBLE_CLICK`), `InventoryDragEvent`, `PlayerSwapHandItemsEvent`, `PlayerInteractEntityEvent` (ItemFrame/ArmorStand/Allay), `CraftItemEvent` / `PrepareItemCraftEvent`, `PlayerDeathEvent` (strip skill icons from `getDrops()` and re-sync on `PlayerRespawnEvent`), and `EntityPickupItemEvent` (auto-destroy any leaked skill icon on the ground).
   - Explicitly sanitize Slots 2–7 on join, respawn, class selection, and inventory close; before populating Slots 2–7 on first Class selection, move any existing player items from Slots 2–7 to free backpack slots or safe overflow storage (never overwrite/delete player gear).
   - Use non-consumable, non-placeable base materials (e.g., `PAPER` / `CLOCK` / custom-model-data items, or `ItemFlag` + cancelled interact) so client prediction does not consume the icon.
7. **Verification method:** Automated Paper/MockBukkit listener test suite covering all 10 `ClickType` enums, `PlayerDropItemEvent`, `PlayerSwapHandItemsEvent`, `PlayerDeathEvent`, `InventoryDragEvent`, plus manual live Paper 1.21.4 checklist attempting 2x2 craft, Bundle insertion, Hopper/Chest number-key swap, Item Frame placement, and cross-player skill item handoff.

---

### TM-A02: Offhand (`F`) & Sneak (`Shift`) Dodge Input Spoofing, Dual-Trigger Race & Terrain/Fall-Damage Clipping
1. **Scenario:** A player binds a rapid macro to `Shift` and/or `F`, fires both inputs in the same server tick, or aims vertically (`pitch = -90°` / `+90°`) while triggering Dodge to double-dash, chain unintended i-frames, scale arena walls, bypass fall damage, or escape Boss mechanics. Conversely, a legitimate player trying to crouch near a ledge or swap offhand accidentally triggers Dodge and plunges to their death.
2. **Preconditions:** Blueprint II.3 specifies Dodge activation via **`Shift` (ngồi)** or **`F` (đổi tay)**, dashing along look direction, costing `STA`, granting **`0.4s` i-frames**, with cooldown.
3. **Expected result:** Dodge triggers strictly once per cooldown window with server-authoritative horizontal dash velocity, deterministic STA deduction, zero collision with crouching/blocking/offhand-management, and zero vertical flight or fall-damage negation exploits.
4. **Observed or theoretically predicted problem:** [`Estimated` / `Unverified Hypothesis`]
   - **Dual-Input Race:** Sending `PlayerToggleSneakEvent(isSneaking=true)` and `PlayerSwapHandItemsEvent` in the same tick can race if cooldown stamping happens after velocity/STA checks rather than atomically before execution.
   - **Input Collision / Griefing UX:** In Minecraft, `Shift` is heavily overloaded (preventing falling off ledges, dismounting vehicles, descending ladders/scaffolding/water, crouch-placing/interacting, sneaking past mobs). Triggering a sudden forward dash on every `Shift` press causes accidental cliff deaths and breaks basic Minecraft traversal. Meanwhile, `F` (`PlayerSwapHandItemsEvent`) triggers even when holding a skill icon or offhand shield.
   - **Vertical Dash & Fall-Damage Exploit:** "Lướt theo hướng nhìn" (`player.getLocation().getDirection()`) includes the **Y-component (`pitch`)**. Looking straight up (`pitch = -90°`) turns Dodge into a vertical jetpack to climb Boss arena walls/pillars where melee Bosses cannot pathfind; triggering Dodge right before hitting the ground resets downward velocity (`setVelocity`) AND grants `0.4s` i-frames, completely negating lethal fall damage!
   - **Packet Spam / Macroing:** Client mods/macros can send 20 `PlayerToggleSneakEvent` packets/sec. Even when on cooldown, spamming listeners can create chat/ActionBar/sound spam or CPU overhead if not rate-limited.
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Flatten Dash Vector:** Project dash vector strictly onto the **horizontal XZ plane** (`vec.setY(0).normalize().multiply(dashSpeed)` with a tiny fixed hop `y = 0.08..0.15` ONLY when grounded, and `y = 0.0` or **disallow mid-air Dodge** / never reset negative `fallDistance`).
   - **Explicit I-Frame Damage-Type Whitelist:** `0.4s` Dodge i-frames MUST protect against combat attacks/projectiles/telegraphed Boss hits, and MUST **exclude** `VOID`, `FALL`, `SUFFOCATION`, `DROWNING`, `STARVATION`, `WORLD_BORDER`, and Boss `UNBLOCKABLE_WIPE` mechanics (`PENDING_OWNER` confirmation on fall/lava policy).
   - **Resolve `Shift` vs `F` Conflict Cleanly:** Make **`F` (Swap Offhand, cancelled)** the primary instant Dodge trigger (while disabling vanilla offhand swapping for Hotbar 2–7, and reserving offhand for dedicated RPG shield/stat slot if applicable), and require **`Double-Tap Shift`** (or `Shift + Movement Direction` toggleable per player preference, `PENDING_OWNER`) with strict guards: block Dodge while climbing ladders/vines, swimming, gliding (`isGliding()`), inside vehicles, or airborne (`!isOnGround()` unless explicitly designed).
   - **Atomic Server Gate:** Check & atomically acquire `(cooldownReady && !isStunned && !isRooted && !isDead && consume(STA))` in a single Main-Thread method before applying velocity or i-frames; add a lightweight 2–3 tick input debounce to neutralize macro spam.
7. **Verification method:** Unit tests verifying atomic dual-trigger rejection (`Shift` + `F` same tick), XZ vector clamping at `pitch = ±90°`, `fallDistance` preservation, and root/stun lockout; live Paper 1.21.4 tests with high-pitch dodge, cliff-edge fall dodge, and ladder/water sneak tests.

---

### TM-A03: Lag-Switch / Packet Burst & Vanilla `noDamageTicks` (`invulnerability`) Abuse
1. **Scenario:** (a) A player uses a lag-switch/blink mod to freeze client packets right before a Boss telegraph hits, then flushes buffered Dodge + movement packets; OR (b) a player stands in fire/cactus/low-damage add hits to trigger Minecraft's built-in `10-tick` (`0.5s`) `noDamageTicks` invulnerability window to completely ignore a lethal Boss slam; OR (c) a party of 5 players and multi-hit skills (`Rapid Volley`, `Rain of Arrows`) lose 80% of their hits because the Boss is stuck in vanilla `noDamageTicks`.
2. **Preconditions:** Paper 1.21.4 applies vanilla `LivingEntity#noDamageTicks` (`10` ticks = `0.5s` immunity where equal-or-lower damage is dropped and higher damage only deals the delta). M2.2 adds `0.4s` (`8` ticks) Dodge i-frames.
3. **Expected result:** Dodge i-frames last strictly `0.4s` server-authoritatively with no packet-buffer extension; Bosses and players receive every legitimate multi-hit RPG attack independently of vanilla `noDamageTicks`; environmental tick damage never grants immunity against Boss attacks.
4. **Observed or theoretically predicted problem:** [`Measured` (Paper 1.21.4 vanilla behavior) / `Estimated`]
   - **Vanilla `noDamageTicks` Shielding Exploit:** If AshenRPG applies damage via vanilla `LivingEntity#damage(double)` without bypassing/resetting `noDamageTicks` (or without managing RPG HP directly), taking `1` damage from fire/poison/small add sets `noDamageTicks = 20` (active immunity for 10 ticks). Any subsequent Boss hit within `0.5s` only deals `bossDmg - lastDamage` or is cancelled outright!
   - **Multi-Hit & Party DPS Destruction:** `Rapid Volley`, `Rain of Arrows`, `Meteor Fall` AoE ticks, and 5-player party attacks hitting within `0.5s` will overwrite or cancel each other if vanilla `noDamageTicks` is active on mobs/Bosses.
   - **Lag-Switch Hitbox Desync:** If the server validates AoE/melee hits using client-reported hit packets without server-side raycast/range/LOS validation, a lag-switched player can stand outside Boss melee range on the server while delivering burst melee hits upon un-freezing.
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Decouple RPG Damage Pipeline from Vanilla `noDamageTicks`:** Route all RPG combat damage through AshenRPG's own `CombatDamagePipeline` (`ResourceManager.consume(HP)` for players, MythicMobs/RPG HP handler for mobs). For vanilla hurt animation/knockback feedback, reset `target.setNoDamageTicks(0)` or apply visual damage animation without letting vanilla immunity swallow RPG hits.
   - **Strict Server-Authoritative I-Frame Timestamps:** Track i-frames strictly on the server at the moment the Dodge packet is processed on the Main Thread (never trust client timestamps), and disallow starting a new Dodge until `cooldown >= 3.0x iFrameDuration` (minimum `1.2s–2.0s` CD for `0.4s` i-frames, `PENDING_OWNER`).
   - **Server-Side Movement/Reach Sanity Hooks (ASHEN GUARD Ready):** Enforce maximum reach validation (`<= skillRange + latencyBuffer`, e.g., `+0.5` blocks) and Line-of-Sight checks on Main Thread before applying damage; log abnormal packet-burst gaps (`> 500ms` stall followed by rapid actions) via observer hook for future ASHEN GUARD.
7. **Verification method:** Unit tests firing 5 simultaneous `Rapid Volley` hits in 1 tick confirming all 5 register full RPG damage; test taking 1 fire damage followed 1 tick later by a 50-damage Boss hit confirming full 50 RPG damage applies; live Paper 1.21.4 test with simulated packet latency confirming i-frame window never exceeds `400ms` server-side.

---

### TM-A04: Server TPS Degradation Mismatch (Server Ticks vs Wall-Clock Milliseconds)
1. **Scenario:** Under heavy load on the target 6 GB RAM Windows host (`MASTER_BLUEPRINT.md` VI.2) during a 5-player Boss fight with particles and MythicMobs Adds, server TPS drops from `20 TPS` to `10–12 TPS` (`83–100ms/tick`). A player dodges or chains skills/buffs during the lag spike.
2. **Preconditions:** `CooldownManager` and buff/i-frame timers use inconsistent time bases (e.g., `System.currentTimeMillis()` for cooldowns vs `BukkitRunnable` tick counts for `0.4s` i-frames or `4s` `Mountain Stance`), or use non-monotonic wall clock (`System.currentTimeMillis()`).
3. **Expected result:** Cooldowns, `0.4s` i-frames, buff durations, and DoT intervals maintain exact proportional ratios regardless of TPS dips and never break if the host OS adjusts system time (NTP/DST).
4. **Observed or theoretically predicted problem:** [`Calculated` / `Estimated`]
   - **Tick-vs-Wall-Clock Ratio Break:** Suppose Dodge has `0.4s` i-frames implemented as `runTaskLater(..., 8L)` (8 ticks) and a `1.5s` cooldown tracked via `System.currentTimeMillis()`. At `10 TPS` (100ms/tick), `8 ticks` lasts **`0.80s` real time** (doubling invulnerability!), while the `1.5s` wall-clock cooldown still expires in `1.5s` real time — boosting i-frame uptime from `26.7%` to **`53.3%`**! At `5 TPS`, `8 ticks = 1.6s > 1.5s` cooldown → **100% permanent invulnerability**!
   - **Inverted Break:** Conversely, if a Boss telegraph executes on a tick scheduler (slower during lag) while `Mountain Stance` (`4s`) runs on wall-clock, players' defensive buffs expire *before* the slowed Boss attack lands.
   - **NTP Clock Jump:** Using `System.currentTimeMillis()` (wall clock) for cooldowns causes a `-60s` NTP correction to freeze all player skills for +60 extra seconds, or a `+60s` jump to reset every Ultimate cooldown on the server instantly.
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Single Consistent Time Domain for Combat Timers:** Choose ONE unified monotonic clock across **all** real-time combat states (`CooldownManager`, `i-frames`, `buff/debuff durations`, `DR decay`, `combat-tag`):
     - **Recommended:** Use **`System.nanoTime()`** (converted to ms via monotonic `CombatClock` interface injectable for deterministic JUnit testing!) for ALL cooldowns, i-frame expiry timestamps (`nowMs < iframeUntilMs`), and buff/debuff expiry timestamps, AND check expiry lazily at event evaluation time (not solely via `runTaskLater` cleanup!).
     - Only use Paper tick schedulers (`runTaskTimer`) as a periodic *sweep/visual ticker* (e.g., every 1–2 ticks) that compares against `CombatClock.monotonicMillis()`.
     - Note: If Boss animations/telegraphs in MythicMobs are tick-based, document the TPS-drift tolerance (`>18 TPS` operating envelope) and ensure i-frame expiry is ALWAYS checked via `monotonicMillis` so lag can NEVER extend `0.4s` i-frames into `1.6s` invulnerability.
7. **Verification method:** Deterministic JUnit 5 tests with a fake `CombatClock` verifying i-frames expire strictly at `t + 400ms` even when the tick sweep is delayed by `2000ms` (simulating a `2s` GC/TPS freeze), and verifying immunity to wall-clock jumps.

---

### TM-A05: Vanilla Combat, Enchantment, Potion & Attack-Cooldown Leakage into Independent RPG Combat
1. **Scenario:** A player brings Vanilla Sharpness V / Fire Aspect / Sweeping Edge / Knockback II weapons, Protection IV Diamond/Netherite armor, Totem of Undying, Enchanted Golden Apples, Strength II / Instant Health II potions, or rapid left-click bare-hand/icon-slot swings into Floor 1–7 combat.
2. **Preconditions:** Blueprint II.2 states: *"ASHEN REALMS sử dụng hệ thống chiến đấu RPG độc lập với sát thương Minecraft Vanilla."* M2.2 does not yet have M3 `RPGItem` enforcement.
3. **Expected result:** All combat damage, mitigation, healing, and death prevention flow exclusively through AshenRPG's `DamageCalculator`, `ResourceManager`, and `DeathPenaltyListener`; Vanilla multipliers and consumables cannot bypass RPG balance.
4. **Observed or theoretically predicted problem:** [`Estimated` / `Unverified Hypothesis`]
   - **Double-Dipping / Vanilla Bypass:** If `EntityDamageByEntityEvent` leaves Vanilla damage intact alongside RPG damage, or reads `event.getFinalDamage()` as input `B`, then Vanilla Sharpness, jump-crits (`1.5x`), Strength potions, and Vanilla Armor/Protection silently multiply or negate RPG combat math.
   - **Totem / Absorption / Golden Apple Bypass:** Vanilla `EntityResurrectEvent` (Totem of Undying) cancels player death and refills Vanilla hearts, bypassing `DeathPenaltyListener` (`-10% XP`). Vanilla Golden Apple Absorption hearts absorb Vanilla damage while RPG HP drops (or vice versa).
   - **Hotbar Slot 2–7 Left-Click Spam:** Clicking left-mouse while holding Slots 2–7 deals Vanilla 1-damage punches that apply Vanilla knockback stunlock to melee mobs without using Slot 1 weapon or attack speed (`AGI`).
   - **Vanilla Bow Draw vs Ranger Skills:** Holding a Vanilla Bow in Slot 1 fires Vanilla arrows whose damage ignores `DEX` / `DamageCalculator`, or triggers `ProjectileHitEvent` twice if not tagged.
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Total Vanilla Damage Intercept (`EventPriority.HIGH` / `HIGHEST`):** On player-initiated and RPG-mob-initiated `EntityDamageByEntityEvent` / `ProjectileHitEvent`, compute damage exclusively via `DamageCalculator` (ignoring Vanilla enchantments/armor/strength potions) and set Vanilla event damage to `0.0` (or apply via controlled RPG HP bridge with `DamageModifier` zeroed).
   - **Restrict Basic Attacks to Slot 1:** Left-click basic attacks (`Slot 1`) enforce an RPG Attack Speed cooldown scaled by `AGI`; left-clicking with Slots 2–7 either redirects to Slot 1 basic attack or cancels combat damage so players cannot spam-punch knockback.
   - **Neutralize Vanilla Consumable/Resurrect Bypasses:** Define explicit M2.2 policy (`PENDING_OWNER`) cancelling or disabling Vanilla `EntityResurrectEvent` (Totem), Vanilla `EntityRegainHealthEvent` (saturation/regen potions), and Vanilla Armor damage reduction inside Tower worlds (`floor_01..07`, `world_eternal_nexus`), routing all healing exclusively through `ResourceManager.restore(HP)`.
7. **Verification method:** Live Paper 1.21.4 integration tests equipping Protection IV Netherite armor + Sharpness V sword + Strength II potion + Totem of Undying, asserting identical RPG damage output/intake as unenchanted baseline gear and confirming Death Penalty triggers cleanly at `0 RPG HP`.

---

## 3. Threat Surface B – Blueprint Class, Race & Combat Synergy/Loop Exploits

### TM-B01: `High Elf` (`Elven Focus` -15% CD) + `Arcanist` Spam, Pre-Buff Snapshotting & Ultimate Reduction Loops
1. **Scenario:** A `High Elf` `Arcanist` (or `Warden`/`Vanguard`) activates `Elven Focus` (Slot 6: `-15% hồi chiêu kỹ năng kế tiếp`, `MASTER_BLUEPRINT.md` II.6) to exploit Ultimate cooldowns (`Meteor Fall`, `Divine Sanctuary`, `Unbreakable`), pre-buff before combat to double-dip `Elven Focus`, chain with low-CD `Arcane Bolt`/`Flame Burst` spam, or combine with future M3 CDR items/runes.
2. **Preconditions:** High Elf passive grants `+5% Max MP, -2% Max HP` (`config/races.yml` L17–22, `CONFIRMED`). `Elven Focus` grants `-15%` cooldown on next skill (`CONFIRMED` concept; cost, CD, buff duration, and target-skill eligibility are `MISSING`).
3. **Expected result:** `Elven Focus` provides a meaningful tactical 15% cooldown shave on a single active class skill cast within a short window, cannot self-trigger, cannot be pre-banked indefinitely, cannot break Ultimate balance, and stacks multiplicatively (with a hard CDR cap) against future M3 CDR sources.
4. **Observed or theoretically predicted problem:** [`Calculated` / `Unverified Hypothesis`]
   - **Ultimate CD Skew (Calculated):** If `Elven Focus` applies to Slot 7 Ultimates without restriction, a `60s` Ultimate loses **`9.0s`** of cooldown (huge raid impact on `Divine Sanctuary` / `Unbreakable` / `Meteor Fall`), whereas using it on a `4s` `Arcane Bolt` saves only `0.6s`. High Elf becomes a mandatory "meta tax" for every Endgame Raid class with a strong Ultimate, invalidating all 6 other races.
   - **Pre-Buff / Double-Dip Loop (Calculated):** If `Elven Focus` has no short expiration window (e.g., sits on the player indefinitely until next cast) and starts its own cooldown on *activation* rather than *consumption*: Player casts `Elven Focus` at `t = -25s` before Boss pull → pulls Boss at `t = 0s` → casts `Meteor Fall` (gets -15% CD) → immediately casts `Elven Focus` again at `t = 1s` (already off CD!) → casts `Frost Nova` (-15% CD). That yields two back-to-back reductions in the opening burst window.
   - **Self-Targeting / Fizzle Bugs:** If `Elven Focus` does not exclude Slot 6 (`Elven Focus`) and Dodge, players accidentally waste it on Dodge or—worse—reduce `Elven Focus`'s own cooldown. If a cast fails (out of MP / target out of range / interrupted), consuming `Elven Focus` feels broken; conversely, if `Elven Focus` is consumed *after* projectiles land instead of *at cast commit*, rapid double-casts (`Arcane Bolt` + `Flame Burst`) can both read the active flag and both get -15% CD!
   - **Future Additive CDR Collapse (Calculated):** If M3 introduces even `35%–50%` CDR gear/runes and `Elven Focus` stacks additively (`50% + 15% = 65%` → `85%+`), low-CD skills (`Arcane Bolt`, `Arcane Shield`) approach `0s` CD, creating infinite MP-gated or net-positive cast loops.
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Buff Window & Cooldown Start:** Give `Elven Focus` a strict **`6s–8s` expiry window** (`PENDING_OWNER` exact number) and start `Elven Focus`'s cooldown (`25s–35s`) only **upon consumption or expiry** (preventing pre-pull double-dipping).
   - **Strict Target Scope:** Apply `Elven Focus` ONLY to **Slots 2–5 (Class Skills)**—explicitly exclude Slot 6 (self), Dodge, Basic Attack (Slot 1), and either **exclude Slot 7 Ultimates** or cap Ultimate reduction to `-7.5%` / max `4.0s` shaved (`PENDING_OWNER`).
   - **Atomic Consumption at Cast Commit:** Consume the `Elven Focus` buff inside the same atomic cast-commit step as `ResourceManager.consume(MP)` and `CooldownManager.startCooldown(...)`—never on projectile hit, and never on failed/cancelled casts.
   - **Multiplicative CDR & Hard Floor:** Compute effective cooldown as `effectiveCD = max(minSkillCooldownFloor, baseCD * (1 - gearCDR) * (1 - elvenFocusCDR))` with a global **hard CDR cap of `40%`** and an absolute per-skill **GCD/floor of `>= 0.5s`**.
7. **Verification method:** Unit tests covering: (a) pre-buff expiry after 8s, (b) Slot 6/7/Dodge exclusion, (c) atomic single-use under rapid 2-skill cast in same tick, (d) failed cast preserves buff, and (e) hard CDR cap enforcement at 40% combined with synthetic M3 CDR modifiers.

---

### TM-B02: `Vanguard` (`Iron Wall` + `Counter Stance` + `Unbreakable`) + `Dwarf` (`Mountain Stance`) Near-100% DR / Invulnerability Chaining & Boss Reflection One-Shot
1. **Scenario:** A `Dwarf` `Vanguard` combines Dwarf passive (`+5% DEF`), `Mountain Stance` (`-20%` damage taken for `4s`), `Iron Wall`, `Counter Stance`, `Unbreakable` (Ultimate), and `0.4s` Dodge i-frames—either overlapping them simultaneously for `>=100%` Damage Reduction (DR) or staggering them sequentially for continuous invulnerability—or uses `Counter Stance` to reflect a 5-player scaled Boss wipe attack back at the Boss.
2. **Preconditions:** Blueprint II.5–II.6 defines Vanguard (`Iron Wall`, `Counter Stance`, `Unbreakable`) and Dwarf (`+5% DEF`, `Mountain Stance -20% DMG taken for 4s`). Exact DR percentages, durations, and cooldowns are `MISSING`.
3. **Expected result:** Defensive cooldowns meaningfully mitigate spike damage and reward timing, but incoming damage NEVER reaches `0%` from DR stacking, active defensive uptime remains strictly bounded (leaving mandatory vulnerability windows requiring positioning and Soulslike Dodge), and `Counter Stance` reflects bounded damage proportional to the Vanguard's own stats rather than Boss wipe scaling.
4. **Observed or theoretically predicted problem:** [`Calculated`]
   - **Additive DR Immunity Overflow (Calculated):** Suppose `Iron Wall = 35% DR`, `Unbreakable = 50% DR`, `Mountain Stance = 20% DR`. Under naive additive stacking: `35% + 50% + 20% = 105% DR` → `Damage * (1 - 1.05) = -5%` (**0 damage or negative damage that heals the player!**).
   - **Sequential Invulnerability Rotation (Calculated):** Even without overlapping, suppose `Iron Wall` lasts `5s` (`15s` CD), `Counter Stance` lasts `2.5s` (`12s` CD), `Mountain Stance` lasts `4s` (`25s` CD), `Unbreakable` lasts `6s` (`60s` CD), plus 4 Dodges (`0.4s` each = `1.6s` i-frames over 15s). Total defensive coverage in a 20s Boss burst phase = `5 + 2.5 + 4 + 6 + 1.6 = 19.1s / 20s` (**95.5% uptime!**), allowing a Dwarf Vanguard to completely ignore Soulslike Boss mechanics.
   - **`Counter Stance` Boss-Scaling Reflect Exploit (Calculated):** Per Blueprint IV.2, 5-player Boss Damage scales by `1 + 0.15 × (5 - 1) = 1.60x`. If a Boss AoE/Slam deals `1,500` raw damage and `Counter Stance` reflects `100%` of raw damage, the Vanguard reflects `1,500` (or more on raid wipes) instantly—turning Boss difficulty scaling into free player DPS!
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Strict Multiplicative DR Stacking + Hard Cap:** Compute combined incoming damage multiplier as `finalMultiplier = C(DEF/RES) × Π(1 - DR_i)` with a **hard total buff-DR cap of `65%`** (meaning `Π(1 - DR_i) >= 0.35`, excluding `0.4s` Dodge i-frames and explicit Ultimate death-prevention mechanic if `Unbreakable` uses a "cannot drop below 1 HP" or shield model instead of 100% immunity). Never allow additive DR summation.
   - **Mutual-Exclusion / Active Stance Tag:** Give `Iron Wall`, `Counter Stance`, and `Mountain Stance` a shared **`DEFENSIVE_STANCE` or overlap penalty**, OR enforce total non-Ultimate defensive buff uptime `<= 40–45%` across any 30s rotation window (e.g., `Iron Wall` `4s / 18s CD`, `Counter Stance` `1.5s parry window / 14s CD`, `Mountain Stance` `4s / 30s CD`, `Unbreakable` `5s / 60s CD` — exact values to be tuned in Phase 2–3).
   - **Cap `Counter Stance` Output by Attacker Stats (Not Boss Raw Damage):** `Counter Stance` triggers a **fixed-formula counterattack** (`DamageCalculator` using Vanguard's `STR`/`DEF`, e.g., `B_counter × (1 + STR × R) × M_counter`), NOT a raw percentage reflection of incoming Boss damage; limit to **1 counter proc per stance** (prevents multi-hit AoE machine-gun reflection) and disallow parrying `UNBLOCKABLE` red telegraphs.
   - **Enforce `Dwarf` Mobility Tradeoff:** Ensure Dwarf's `"giảm nhẹ tốc chạy"` (`races.yml` L29, e.g., `-4%` move speed) is actually implemented in M2.2 so Dwarf pays a real positioning cost for its defensive power.
7. **Verification method:** Automated Phase 5 mathematical simulator testing 60-second Dwarf Vanguard rotations (confirming peak DR never exceeds 65% buff-DR cap and total defensive uptime <= target ceiling); JUnit tests proving `Counter Stance` deals identical counter damage against a 50-damage mob and a 50,000-damage Boss wipe attack, and procs at most once per activation.

---

### TM-B03: `Ranger` (`Shadow Step`) + `Beastfolk` Speed / `Umbrakin` (`Veil of Shadow`, `+4% Dodge`) Untargetable Kiting & Stealth Boss-Reset Abuse
1. **Scenario:** (a) A `Beastfolk` `Ranger` stacks `+4%` move speed, `Shadow Step`, `Hunter Trap`, and Dodge to permanently outrun melee mobs/Bosses or blink onto unreachable terrain; OR (b) an `Umbrakin` `Ranger` uses `Veil of Shadow` (stealth) to drop Boss aggro (either freezing Boss AI while dealing free damage, or accidentally/maliciously resetting Boss HP to 100% in Solo/Party runs); OR (c) `Umbrakin` `+4% Né tránh` stacks into untargetable RNG/i-frame immunity.
2. **Preconditions:** Blueprint II.5–II.6 defines Ranger (`Shadow Step`, `Hunter Trap`, `Precise Shot`, `Rapid Volley`, `Rain of Arrows`), Beastfolk (`+4% Move Speed, -2% DEF`, `Predator Instinct +12% CRIT 6s`), and Umbrakin (`+4% Né tránh, -3% Healing Received`, `Veil of Shadow`).
3. **Expected result:** Ranger is agile and excels at spacing, but Bosses retain fair threat/leashing and anti-cheese counterplay; `Veil of Shadow` provides brief defensive repositioning/stealth without breaking Boss state or allowing invisible attacking; `Umbrakin` `+4% Né tránh` is clearly bounded and cannot stack to invulnerability.
4. **Observed or theoretically predicted problem:** [`Estimated` / `Unverified Hypothesis`]
   - **Terrain / AI Pathing Cheese:** If `Shadow Step` performs a raw teleport (`player.teleport(targetLoc)`) through raycast without strict passable-floor/verticality/arena-boundary checks, Rangers can blink through 1-block-thick walls, iron bars, glass panes, Boss arena doors, or onto 4-block-high pillars where melee mobs/Bosses cannot pathfind, killing Bosses with 0 damage taken.
   - **Infinite Kiting Loop:** `Beastfolk (+4% speed)` + `Shadow Step` + `Dodge` + `Hunter Trap` (root/slow) exceeds standard Minecraft/MythicMobs melee pursuit speed. Without Boss gap-closers, ranged retaliation, or `STA` exhaustion pressure (both `Shadow Step` and `Dodge` should compete for `STA`!), a Ranger never gets hit.
   - **Stealth Aggro-Drop & Boss Reset Griefing:** In Paper/MythicMobs, granting vanilla `PotionEffectType.INVISIBILITY` or clearing mob target (`mob.setTarget(null)`) during a **Solo Boss fight** causes MythicMobs to detect 0 valid targets and **immediately reset the Boss to 100% HP**—or worse, leaves the Boss standing motionless while the stealthed Ranger drops `Hunter Trap` / `Rain of Arrows` DoTs! In a 5-player party, an Umbrakin casting `Veil of Shadow` instantly dumps aggro onto the healer (`Warden`) without warning.
   - **Ambiguous `Umbrakin` `+4% Né tránh`:** As flagged in `PROJECT_BASELINE_AUDIT.md` §3.2, if `+4% Né tránh` is implemented as extending `0.4s` Dodge i-frames or stacking linearly with future `AGI`/equipment evasion, players can stack evasion near 100% or introduce frustrating RNG misses into a skill-based Soulslike combat model.
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **`Shadow Step` Safety Constraints:**
     - Restrict `Shadow Step` to **line-of-sight, horizontal-priority ground-validated blinks** (max vertical delta `<= 1.5` blocks, full player bounding-box collision check against solid/passable blocks, WorldGuard/Boss-arena bounds check, never blink through walls/doors).
     - Require **`STA` cost** on `Shadow Step` (shared resource pool with Dodge!) so Rangers cannot chain `Dodge -> Shadow Step -> Dodge` endlessly without starving Stamina.
   - **`Veil of Shadow` Hard Rules:**
     - Short duration (`2.0s–3.0s`, `PENDING_OWNER`), **immediately breaks** upon ANY outgoing attack, skill cast, trap placement, or incoming AoE damage (stealth does NOT grant damage immunity—AoE telegraphs still hit and reveal the player!).
     - In Solo Boss encounters, `Veil of Shadow` applies **"Untargetable by Direct Single-Target Attacks + Reduced Threat"** rather than wiping the Boss's encounter table, preventing accidental Boss HP resets (Boss continues patrolling/casting AoE toward last known position).
   - **Deterministic `Umbrakin` `+4% Né tránh`:** Define `+4% Né tránh` as a **bounded, non-stacking mechanic**—either `-4% Dodge STA cost & -4% Dodge CD` (skill-based, zero RNG, preserves `0.4s` i-frames strictly!) OR capped passive graze/evasion (`hard cap <= 15%` globally, never applies to Boss wipe AoEs) (`PENDING_OWNER`). Ensure the `-3% Healing Received` drawback applies to ALL healing sources (`Healing Light`, `Divine Sanctuary`, passive regen).
7. **Verification method:** Live Paper 1.21.4 tests attempting `Shadow Step` through 1-block walls, fences, iron bars, and onto 3-block ledges; Solo Boss test casting `Veil of Shadow` verifying Boss does not reset HP and AoE breaks stealth immediately; unit tests verifying `Veil of Shadow` breaks on `Precise Shot` / `Hunter Trap` cast and `Umbrakin` receives strictly `97%` of `Healing Light`.

---

### TM-B04: `Warden` Infinite Sustain, Over-Shielding, `Guardian Bond` Recursion & Multi-Warden Party Stacking
1. **Scenario:** (a) A `Seraphim` `Warden` stacks `Sacred Shield` + `Celestial Blessing` + `Divine Sanctuary` + `Healing Light` to out-heal and over-shield all Boss damage indefinitely; OR (b) two Wardens in a 5-player party cast `Guardian Bond` on each other (`A -> B` and `B -> A`) and take damage; OR (c) a 5-player party stacks 3–5 `Seraphim` Wardens rotating `Celestial Blessing` and `Divine Sanctuary` for 100% uptime; OR (d) `Purifying Wave` cleanses un-cleanseable Boss phase mechanics.
2. **Preconditions:** Blueprint II.5–II.6 defines Warden (`Healing Light`, `Sacred Shield`, `Purifying Wave`, `Guardian Bond`, `Divine Sanctuary`) and Seraphim (`+4% RES, -3% CRIT DMG`, `Celestial Blessing` party shield). Blueprint V.3 allows Party up to 5 players with no class uniqueness limit.
3. **Expected result:** Shields are capped and non-stacking (or strictly bounded), healing consumes net-negative `MP` under sustained Boss DPS (forcing MP management), `Guardian Bond` never recurses or multiplies mitigation, and `Purifying Wave` cleanses only tagged standard debuffs.
4. **Observed or theoretically predicted problem:** [`Calculated` / `Unverified Hypothesis`]
   - **`Guardian Bond` Infinite Recursion (`StackOverflowError`):** If `Guardian Bond` redirects `X%` of damage taken by Ally B onto Warden A via the standard damage pipeline (`onDamage(B)` triggers `applyDamage(A)`), and Warden A is ALSO bonded to Warden B (`A <-> B` or triangle `A -> B -> C -> A`), a single hit triggers infinite ping-pong damage redirection until the JVM crashes with `StackOverflowError` (or divides damage exponentially to zero!).
   - **Unbounded Shield Stacking (Calculated):** Without a shield cap or overwrite rule, casting `Sacred Shield` (`25% Max HP`) + `Celestial Blessing` (`20% Max HP`) + `Arcane Shield` (`25% Max HP`) + a second Warden's `Sacred Shield` (`25% Max HP`) creates a **`95%–200%+ Max HP` permanent barrier**, completely nullifying Boss burst telegraphs (`1 + 0.15 × (N-1)` = only `+60%` Boss damage at 5 players!).
   - **5-Seraphim / Multi-Warden Staggered Rotation (Calculated):** In a 5-player party, 5 players with `Seraphim` (`Celestial Blessing`, e.g., `6s` duration / `30s` CD) can cast sequentially every `6s` for **100% permanent party-wide shield uptime** unless a per-target shield lockout/overwrite rule exists.
   - **Infinite MP Sustain Loop:** If passive MP regen (especially in-combat!) exceeds or equals `Healing Light` MP-per-second cost, a Warden can heal infinitely with zero attrition, turning every Boss into a zero-risk DPS dummy.
   - **`Purifying Wave` Mechanic Skip:** Removing all active effects/debuffs indiscriminately could strip Boss encounter flags, arena DoTs, or self-imposed drawbacks (`Umbrakin -3% heal`, `Vanguard` stance debuffs).
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Shield Architecture Guardrails:**
     - All temporary Absorption Shields use a **single unified Shield Pool** (separate from `ResourceType.HP`, never stored in SQLite `character_resources`) with a **hard cap `<= 40%–50% of target Max HP`** (`PENDING_OWNER`).
     - **Same-source shields refresh/replace (take higher remaining value, NEVER stack additively)**; cross-source shields cap at the global ceiling and decay/expire strictly after `4s–8s`.
     - Add a **per-target `Celestial Blessing` Exhaustion/Lockout debuff** (e.g., `15s–20s`) so 5 Seraphim cannot chain-rotate permanent party shields.
   - **`Guardian Bond` Anti-Recursion Guardrails:**
     - Mark redirected damage with a `DamageFlag.REDIRECTED_BOND` flag that **cannot trigger `Guardian Bond` again** (strict 1-hop maximum!).
     - Enforce **one active incoming bond per target** and disallow self-bonding or mutual bonding (`A <-> B` rejected or overwrites cleanly); break bond automatically if distance `> 12–15 blocks` or Warden HP `< 20%` (prevents accidental Warden suicide).
   - **In-Combat MP Attrition Rule:** Passive MP regen in combat MUST be reduced (e.g., `25%–40%` of out-of-combat regen, `PENDING_OWNER`), and `Healing Light` / `Sacred Shield` MP/sec costs MUST exceed passive in-combat MP regen so sustained spam drains MP within `30–45s`.
   - **Typed Debuff Cleanse Registry:** Tag every debuff with `cleanseable: true|false`; `Purifying Wave` removes ONLY `cleanseable: true` negative effects (up to a cap of `1–2` debuffs per cast, never Boss encounter mechanics or racial passives).
7. **Verification method:** JUnit 5 tests for `A <-> B` and `A -> B -> C -> A` `Guardian Bond` verifying strictly 1-hop execution with 0 recursion; shield stacking test firing 5x `Celestial Blessing` + 2x `Sacred Shield` verifying pool caps strictly at `<= 50% Max HP` and lockout blocks chain-shielding; 60s simulated Warden heal-spam test confirming net-negative MP balance in combat.

---

### TM-B05: `Drakari` + `Frost Nova` + `Shield Bash` + `Hunter Trap` CC-Lock Chains & Poise Stagger-Lock
1. **Scenario:** (a) A 3–5 player party combines `Vanguard` (`Shield Bash` stun/poise break), `Arcanist` (`Frost Nova` root/freeze/slow), `Ranger` (`Hunter Trap` root/snare), and `Drakari` (`Dragon Roar` AoE slow) in sequence to immobilize/stun a Boss or PvP opponent for 100% of the fight; OR (b) rapid multi-hit mobs/attacks break a player's `POISE` (`ResourceType.POISE`) and repeatedly re-stagger the player before they can Dodge.
2. **Preconditions:** Blueprint II.1 defines `POISE` as *"Khả năng chống bị ngắt chiêu"*. Blueprint II.5–II.6 defines 4 CC skills across classes/races. `PROJECT_BASELINE_AUDIT.md` §2.3 confirms Poise rules, stagger duration, and Diminishing Returns (DR) are `MISSING`.
3. **Expected result:** Crowd Control creates tactical openings (interrupts, spacing, burst windows) without ever permitting permanent stun/root lock against Bosses, mobs, or players; Poise break triggers a brief stagger followed by mandatory stagger-immunity and Poise reset.
4. **Observed or theoretically predicted problem:** [`Calculated` / `Unverified Hypothesis`]
   - **Perma-CC Party Chain (Calculated):** Suppose `Shield Bash` stuns `1.5s` (`10s` CD), `Frost Nova` roots `2.5s` (`14s` CD), `Hunter Trap` roots `2.5s` (`15s` CD). With 1 Vanguard + 2 Arcanists + 2 Rangers rotating CC without Diminishing Returns: `1.5 + 2.5 + 2.5 + 2.5 + 2.5 = 11.5s` of uninterrupted hard CC every `10–15s` → **~100% Boss/PvP immobilization**!
   - **Slow Stacking to 0 Movement:** Stacking `Dragon Roar` slow (`30%`) + `Frost Nova` chill (`40%`) + `Hunter Trap` slow (`30%`) additively yields `100%` slow (pseudo-root bypassing root DR!).
   - **Poise Infinite Stagger-Lock:** If `POISE = 0` causes every incoming hit to interrupt/stagger the player (and M2.1 `CLAMP_CURRENT` + no passive regen leaves `POISE` stuck at `0.0`!), a single pack of 3 Floor-1 mobs hitting every `0.5s` will permanently stagger-lock the player to death with zero ability to cast or Dodge!
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Category-Based Diminishing Returns (DR):** Group CC into `HARD_CC` (Stun/Freeze), `ROOT` (Immobilize/Trap), and `SLOW`:
     - Within a `15s` DR tracking window per target: 1st application = `100%` duration → 2nd = `50%` → 3rd = `25%` → 4th+ = **`IMMUNE`** until `15s` elapses after the last CC expires.
     - **Slows NEVER stack additively:** Apply only the **strongest active slow**, hard-capped at `<= 50%` movement reduction (and `<= 30%` on Bosses).
   - **Boss CC Resistance Tiering:** Standard/Solo/Party Bosses (`MASTER_BLUEPRINT.md` IV) MUST be **immune to direct Hard Stuns/Roots** from basic skills; instead, `Shield Bash`/`Frost Nova`/`Hunter Trap` deal **Poise Damage** to the Boss's Stagger/Poise bar—triggering a single controlled Stagger window (e.g., `2.0s–3.0s`) only when Boss Poise reaches `0`, followed by `20s–30s` Boss Stagger Immunity and full Poise reset.
   - **Player Poise Break & Grace Window:** When a player's `POISE` hits `0.0`, apply a single short stagger (`0.5s–0.75s` interrupt), immediately grant **`4.0s` Stagger Immunity**, and **refill `POISE` to `100%`** (via `ResourceManager.restore(POISE, max)`) upon stagger recovery so a player can NEVER be stagger-locked at `0 Poise`.
7. **Verification method:** JUnit 5 DR state-machine tests verifying `100% -> 50% -> 25% -> 0% (IMMUNE)` decay across 4 consecutive stuns and `15s` reset; Boss-tagged entity test verifying direct stun converts to Poise damage; player Poise-break test verifying automatic Poise refill and 4s stagger immunity against 10 rapid hits.

---

### TM-B06: Burst Stacking, Multiplicative Formula Explosion & `Human` Passive Scaling Anomaly
1. **Scenario:** (a) A player combines `Human Resolve` (`+8% DMG 5s`) or `Beastfolk Predator Instinct` (`+12% CRIT 6s`) or `Drakari` (`+4% Fire DMG`) with high primary stat `S`, high skill multiplier `M`, and `CRIT` damage multiplier in `Damage = B × (1 + S × R) × M × C`; OR (b) `DEF`/`RES` mitigation `C` uses a linear formula causing 0-damage immunity or negative damage; OR (c) a player picks `Human` expecting meaningful `+3%` CRIT from `config/races.yml`.
2. **Preconditions:** Blueprint II.2 defines `Damage = B × (1 + S × R) × M × C`. `config/races.yml` L11–15 sets Human `percent: {def: 0.03, crit: 0.03, res: 0.03}`. `config/stats.yml` L16 sets `base CRIT = 5.0`. `CharacterStats.java` L93–99 applies `(base + flat) * (1 + pct)`.
3. **Expected result:** Damage scales smoothly from Lv 1 to Lv 50+ (including future M3 `Mythic 1.75x` gear + `+10` enhancement + Runes) without one-shot burst explosions or zero-damage DEF walls; all 7 races deliver balanced, transparent combat value.
4. **Observed or theoretically predicted problem:** [`Calculated` & `Measured`]
   - **Linear `C` Mitigation Collapse (Calculated):** If `C` is implemented as `max(0, 1 - DEF / 100)` or flat subtraction `Damage - DEF`, reaching `DEF >= 100` makes Vanguard completely immune to all physical damage (`C = 0`).
   - **Multiplicative Burst Stacking (Calculated):** If `Damage` multiplies `(1 + S*R) × M × CritDmg × (1 + HumanResolve) × (1 + FireBonus) × (1 + GearBonus)` with unconstrained `R` (e.g., `R = 0.05` at `INT = 200` → `11x`), a Lv 50 `Meteor Fall` (`M = 3.0`) critting at `2.0x` deals `B × 11 × 3 × 2 × 1.08 × 1.04 = 74.1 × B`, trivializing Solo Bosses in 1–2 rotations and instantly one-shotting any PvP target.
   - **Measured `Human` Passive Edge Case (`config/races.yml` L11–15 & `CharacterStats.java` L93–99):** Because `CRIT` is a percentage `[0..100]` with `base = 5.0`, applying `PERCENT +0.03` computes `5.0 × 1.03 = 5.15` (**only `+0.15` percentage points of CRIT!**), while `DEF` and `RES` at Lv 1 (`10.0`) gain only `+0.3` points. Compared to `High Elf +5% Max MP`, `Dwarf +5% DEF`, or `Beastfolk +4% Move Speed`, Human's passive is negligibly weak at low levels unless `CRIT` uses a flat bonus or the "secondary stats" definition is clarified (`PENDING_OWNER`).
   - **`Seraphim` `-3% CRIT DMG` Trap (`races.yml` L53):** Must clarify whether `-3% CRIT DMG` means additive `1.50x -> 1.47x` or multiplicative `1.50x * 0.97 = 1.455x`, and ensure CRIT DMG cannot drop below `1.0x` (where critting would deal *less* damage than a non-crit!).
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Hyperbolic Mitigation Formula for `C`:** Mandate asymptotic mitigation `C = K / (K + effectiveDefOrRes)` (where `K` scales smoothly with attacker level or is tuned for Lv 1–50+, e.g., `C` asymptotically approaches `0.15–0.20` hard floor, NEVER reaching `0.0` or negative).
   - **Additive Damage-Bonus Bucket + Bounded Crit Multiplier:** Group temporary/racial % damage buffs (`Human Resolve +8%`, `Drakari +4% Fire`, future Set Bonuses) into a single **additive** bonus bucket `(1 + sumBonusPct)` rather than multiplying each source separately; bound baseline `CRIT DMG` around `1.50x` (with a hard floor `>= 1.10x` and hard cap `<= 2.25x` even with M3 gear).
   - **Resolve `Human` Passive (`PENDING_OWNER`):** Formally escalate to Project Owner whether Human `+3% chỉ số phụ` stays as `PERCENT +0.03` on `DEF/CRIT/RES` (accepting `+0.15` CRIT at Lv 1) or adjusts to a balanced definition (e.g., flat `+3.0` CRIT or `+3%` to `VIT/DEF/RES` or all secondary stats).
7. **Verification method:** Parametric spreadsheet / JUnit 5 boundary tests across Lv 1, 10, 25, 50, and synthetic M3 Mythic+10 stat profiles checking: `C > 0` for `DEF = 1_000_000`, `CritDmg >= 1.10` for Seraphim, and peak 5-second burst DPS vs Boss HP stays within intended TTK bands.

---

## 4. Threat Surface C – M2.1 Baseline Interaction & Persistence Risks in M2.2

### TM-C01: `StatConfig.baseStatsForLevel` Unconditional Flat Growth Breaches `CRIT` Cap (`[0..100]`)
1. **Scenario:** Project Owner approves a non-zero `scaling.per-level-stat-growth` in `config/stats.yml` (currently `0.0` placeholder) for M2.2 progression, and characters level up toward Lv 50 (or admins test Lv 50–1000 via `/ashen admin setlevel`).
2. **Preconditions:** *Measured* in `StatConfig.java` L169–181 (`baseStatsForLevel`), `StatType.java` L19 (`CRIT` range `[0.0, 100.0]`), `config/stats.yml` L16 (`base CRIT = 5.0`), and `CharacterManager.java` L300 (`adminSetLevel` allows up to `1000`).
3. **Expected result:** Primary/defensive attributes (`STR, INT, VIT, AGI, DEX, WIS, DEF, RES`) grow appropriately with character level while `CRIT` remains tightly controlled (e.g., `5%–25%` base across Lv 1–50) so Ranger class identity, `Predator Instinct` (`+12% CRIT`), and M3 Amethyst Runes retain meaningful progression value.
4. **Observed or theoretically predicted problem:** [`Measured` & `Calculated`]
   - In `StatConfig.java` L175–179:
     ```java
     double bonus = effectiveExtraLevels * perLevelStatGrowth;
     for (StatType type : StatType.values()) {
         double raw = baseStats.get(type) + bonus;
         scaled.put(type, type.clamp(Double.isFinite(raw) ? raw : type.getMaxValue()));
     }
     ```
   - Because `CRIT` is iterated identically to `STR..RES` with the same flat `perLevelStatGrowth`:
     - At `per-level-stat-growth = 2.0`: Lv 25 has **`53.0% CRIT`**, Lv 49 hits **`100.0% CRIT`** (hard-clamped cap) for EVERY class (even Vanguard and Warden!).
     - Even at `per-level-stat-growth = 1.0`: Lv 50 has **`54.0% CRIT`** base before Ranger modifiers, `Predator Instinct` (+12%), or M3 gear/runes.
     - Setting `per-level-stat-growth` low (e.g., `0.2`) to protect `CRIT` starves `STR/INT/VIT/DEF` growth across 50 levels (`+9.8` total stat gain from Lv 1 to Lv 50!).
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Design Mandate for M2.2 `StatConfig` Extension (Backward-Compatible):** Add optional per-stat level growth overrides (`scaling.per-level-stat-growth-overrides` or explicit `scaling.per-level-crit-growth`, defaulting to `0.0` for `CRIT`!) in `config/stats.yml` while keeping legacy `per-level-stat-growth` applied ONLY to non-`CRIT` stats (or per-class stat growth tables in `classes.yml` via `StatModifierProvider`), preserving 100% M2.1 backward compatibility when overrides are omitted.
   - Ensure `CRIT` chance in `DamageCalculator` is always clamped to `[0.0, 100.0]` (or a balance soft/hard cap like `75%–85%`, `PENDING_OWNER`), and flag `/ashen admin setlevel` > 50 as test-only.
7. **Verification method:** JUnit 5 regression test on `StatConfig.baseStatsForLevel(50)` with approved growth config asserting `STR/VIT/etc.` scale as designed while `CRIT` remains strictly within the approved Lv 50 baseline ceiling (`<= 15%–20%` before class/gear/buffs).

---

### TM-C02: `G1` Async `StatChangeListener` & `ResourceChangeListener` Thread-Safety Crash When Connecting M2.2 HUD / Bukkit Attributes
1. **Scenario:** M2.2 registers a `StatChangeListener` (e.g., to update Vanilla `Attribute.MOVEMENT_SPEED` for Dwarf/Beastfolk, update ActionBar/BossBar HUD, or sync Vanilla Hearts) or a `ResourceChangeListener` (to update HUD on HP/MP/STA/Poise change). A player joins the server, OR an admin runs `/ashen admin info <offlinePlayer>`.
2. **Preconditions:**
   - *Measured* in `PlayerConnectionListener.java` L136–150: `completeJoinAsync` runs inside `characterManager.loadPlayer(...).thenCompose(...)` on **`ashen-db-worker`** (off Main Thread!) and calls `statManager.recalculate(data)` / `statManager.recalculateUnassigned(uuid)` directly on that worker thread.
   - *Measured* in `StatManager.java` L84, L106, L189–193: `recalculate(...)` synchronously invokes every registered `StatChangeListener.onStatsRecalculated(...)` on the caller's thread (`ashen-db-worker`).
   - *Measured* in `AshenCommand.java` L249, L265: `handleAdminInfo` calls `statManager.getOrCalculate(data)` inside `findCharacter(...).whenComplete(...)`—also on `ashen-db-worker` for offline players (polluting `statsCache` for offline players AND firing `StatChangeListener` off Main Thread!).
   - *Measured* in `ResourceManager.java` L396–398, L421–423, L451–453: `ResourceChangeListener` fires synchronously on whichever thread mutates the resource.
3. **Expected result:** No Bukkit/Paper API call (`Player`, `AttributeInstance`, `BossBar`, `Inventory`, `Entity`) ever executes on `ashen-db-worker`; offline `/ashen admin info` lookups never fire live HUD updates or leak offline entries into `statsCache`.
4. **Observed or theoretically predicted problem:** [`Measured` (call paths) & `Estimated` (Paper 1.21.4 runtime crash)]
   - Connecting any Bukkit/Paper HUD or Movement Speed attribute listener directly to `StatManager.registerListener(...)` will immediately invoke Bukkit entity/attribute APIs on `ashen-db-worker` during every player join!
   - Paper 1.21.4 throws `IllegalStateException` (async entity/attribute modification) or causes race-condition corruption on player join, breaking login flow (`completeJoinAsync`'s `.exceptionally(...)` at `PlayerConnectionListener.java` L175 catches the exception and converts a valid login into **`JoinOutcome.LOAD_FAILED`**, locking the player out of their resources!).
   - Secondary leak (*Measured* in `AshenCommand.java` L265): `statManager.getOrCalculate(data)` for an **offline** player inserts that offline UUID into `StatManager.statsCache` permanently (since offline players never fire `PlayerQuitEvent` to call `statManager.invalidate(uuid)`), creating a slow memory leak if admins inspect many offline players!
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Mandatory Main-Thread Dispatch Contract for M2.2 Listeners:** Every Bukkit/Paper-facing `StatChangeListener` and `ResourceChangeListener` MUST check `Bukkit.isPrimaryThread()` and bounce execution via `plugin.getServer().getScheduler().runTask(plugin, ...)` (verifying `plugin.isEnabled() && player.isOnline()` before touching Bukkit APIs), AND wrap listener invocations defensively so a listener failure can never abort `completeJoinAsync`.
   - **Resolve `G1` Cleanly in M2.2c:** Move `statManager.recalculate` / HUD sync to Main Thread (or introduce a pure-read `StatManager.calculateTransient(CharacterData)` for offline `/ashen admin info` so it neither caches offline entries nor fires `StatChangeListener`).
   - **Never Acquire DB/Resource Locks Inside Listeners:** Preserve the M2.1 Lock Ordering DAG (`MILESTONE_2_2_HANDOVER_NOTES.md` §6.3)—HUD listeners must be read-only snapshots with zero blocking I/O.
7. **Verification method:** Unit test registering a thread-asserting `StatChangeListener` that throws if called from `ashen-db-worker` during `completeJoinAsync` and `handleAdminInfo`; live Paper 1.21.4 test joining with 2 clients + running `/ashen admin info <offline>` verifying `0` async Bukkit exceptions and `0` offline cache retention.

---

### TM-C03: `CLAMP_CURRENT` Policy vs Death/Respawn Loop, Max-HP Debuff Permanent Damage & Vanilla HP Bridge Desync
1. **Scenario:** (a) A player's RPG `HP` drops to `0.0` (death), and the player disconnects on the "You Died!" screen before respawning, then logs back in; OR (b) a Boss applies a temporary `-30% Max HP` debuff (`StatModifier` on `VIT` or `ResourceModifier` on `HP`) that later expires; OR (c) RPG `HP` (`500/500`) desyncs from Vanilla Hearts (`20.0`).
2. **Preconditions:** *Measured* in `config/stats.yml` L38 (`max-change: "CLAMP_CURRENT"`), `CharacterResources.java` L168–169 (`CLAMP_CURRENT -> Math.min(current, clampedNewMax)`), `CharacterResources.java` L122–130 (`consume` allows `current` to reach `0.0`), and `ResourceManager.java` L233–243 (`fromStored` loads exact `0.0` from SQLite without auto-refilling).
3. **Expected result:** Respawning cleanly restores RPG resources per Owner-approved respawn policy; disconnecting on the death screen cannot cause an infinite 0-HP death loop or double Death Penalty; temporary Max-HP debuffs do not silently bypass damage mitigation; Vanilla Hearts accurately mirror RPG HP ratio without causing premature Vanilla death or false immortality.
4. **Observed or theoretically predicted problem:** [`Measured` (M2.1 `CLAMP_CURRENT` & `fromStored` logic) & `Calculated`]
   - **0-HP Disconnect Death Loop:** When a player dies (`HP -> 0.0`), `PlayerDeathEvent` fires and applies `-10% XP` (`DeathPenaltyListener`). If the player clicks "Disconnect" instead of "Respawn", `PlayerQuitEvent` saves `current_hp = 0.0` to SQLite (`unloadAndSaveAsync`). When they reconnect, `fromStored` faithfully restores `current_hp = 0.0` (no auto-heal!). If M2.2's combat/HUD tick checks `if (rpgHp <= 0) killPlayer()`, the player dies **again immediately upon join**, suffering a **second `-10% XP` Death Penalty** in an infinite loop!
   - **Double Death Penalty Race:** If a player at `1 HP` takes 2 hits in the same tick (or a DoT tick right as lethal hit lands), `DeathPenaltyListener` could execute `-10% XP` twice unless guarded by an atomic `isDead / deathPenaltyApplied` state flag cleared only on `PlayerRespawnEvent`.
   - **Temporary Max-HP/MP Debuff Permanent Loss (`CLAMP_CURRENT`):** Under `CLAMP_CURRENT`, if a player at `1000/1000 HP` receives a `10s` `-30% Max HP` curse (`max: 1000 -> 700`), `current` is clamped to `700`. When the curse expires (`max: 700 -> 1000`), `current` stays `700/1000`—converting a temporary Max-HP debuff into **300 permanent unmitigated true damage**. (Note: conversely, temporary Max-HP *buffs* do NOT heal on apply and clamp cleanly on expiry—safe from heal-loop exploits, unlike `PRESERVE_RATIO` which would allow heal-exploitation if a player had a bug in `oldMax` or healed fractionally!).
   - **Vanilla Hearts ↔ RPG HP Desync:** If M2.2 sets Vanilla `Player#setHealth(scaled)` with `scaled = 20.0 * (rpgHp / rpgMaxHp)`, then when `rpgHp = 1.0` out of `1000.0`, `scaled = 0.02`. Any tiny Vanilla environmental scratch (`0.5` damage) kills the player via Vanilla while RPG HP is still `> 0`, OR rounding `scaled` to `0.0` triggers Vanilla death prematurely!
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Explicit Respawn Restoration & Join-Sanity Guard:**
     - On `PlayerRespawnEvent` (AND on `PlayerJoinEvent` if `!player.isDead() && resourceManager.getCurrent(uuid, HP) <= 0.0`), explicitly restore RPG `HP/MP/STA/POISE` to the Owner-approved respawn ratio (recommended: **`100%` at Sanctuary**, `PENDING_OWNER`) without re-triggering `DeathPenaltyListener`.
     - Guard `DeathPenaltyListener` with a per-UUID `deathLock` (`Set<UUID> deadPlayers`) set atomically when `HP` first reaches `0.0` and cleared strictly on `PlayerRespawnEvent` (and `PlayerQuitEvent` after persisting death-completed state).
   - **Keep `CLAMP_CURRENT` & Restrict Max-HP Debuffs:** Keep `CLAMP_CURRENT` as the immutable baseline policy (`MILESTONE_2_1_BASELINE_FREEZE.md`), and forbid temporary negative Max-HP debuffs in M2.2 (use Healing-Received Reduction or Damage-Taken Amplification instead); document that temporary Max-HP *buffs* increase ceiling without auto-healing.
   - **Safe Vanilla HP Visual Bridge:** Display exact RPG `HP/MP/STA/POISE` on ActionBar/BossBar, and map Vanilla Health strictly as `clamp(ceil_min, 20.0, 20.0 * rpgHp / rpgMaxHp)` where `ceil_min = 0.5` (half a heart) whenever `rpgHp > 0.0`! Only set Vanilla health to `0.0` (triggering real Vanilla death) when RPG `HP` actually reaches `0.0` inside AshenRPG's lethal handler.
7. **Verification method:** Unit & integration tests for: (a) lethal hit + disconnect before respawn + reconnect verifying 0 double XP penalty and clean Sanctuary respawn with valid HP; (b) 2 simultaneous lethal hits in 1 tick verifying exactly one `-10% XP` deduction; (c) `rpgHp = 0.1 / 1000.0` verifying Vanilla display stays `>= 0.5` hearts (player alive) until `rpgHp == 0.0`.

---

### TM-C04: Option A Persistence (`30s` Flush), Combat-Log Cooldown Reset, Regen Flush Storm, Pre-Race Relog Heal & XP Penalty Race
1. **Scenario:**
   - **(a) Combat-Log Cooldown & Debuff Wipe:** A player casts their `60s` Ultimate (`Meteor Fall` / `Unbreakable` / `Divine Sanctuary`) and `30s` Racial Skill, takes a lethal DoT, then immediately disconnects (`PlayerQuitEvent`) and reconnects `2s` later.
   - **(b) Passive Regen Flush Storm:** 50+ players fight and passively regenerate `HP/MP/STA/POISE` every `1s`, marking entries dirty continuously.
   - **(c) Pre-Race Non-Persisted Relog Heal:** A player closes the Race Selection GUI (`persistedCharacter = false`), takes damage, and relogs.
   - **(d) Death Penalty XP Persistence Race:** Player dies, loses `10% XP`, and immediately disconnects or server crashes before XP is saved to SQLite.
2. **Preconditions:**
   - *Measured* in `AshenRPG.java` L111–121 (`dirty-save-interval: 30s`), `ResourceManager.java` L79 (`isDirty() = persistedCharacter && mutationVersion > persistedVersion`), L514–605 (`unloadAndSaveAsync` saves dirty resources on quit).
   - *Measured* in `CharacterManager.java` L332–355 (`unloadPlayer` persists cached `CharacterData` asynchronously; currently lacks `removeXp`/`applyDeathXpPenalty` API per `PROJECT_BASELINE_AUDIT.md` §4.2).
   - *Measured* in `MILESTONE_2_2_HANDOVER_NOTES.md` §6.5 (requires cleaning up combat state on quit to avoid memory leaks).
3. **Expected result:** Disconnecting cannot reset active cooldowns, dodge combat death, evade `-10% XP` loss, or reset pre-race HP; passive regen does not overload SQLite `ashen-db-worker`; Death Penalty XP loss is durably persisted immediately on `ashen-db-worker`.
4. **Observed or theoretically predicted problem:** [`Measured` (M2.1 quit/flush paths) & `Calculated`]
   - **Combat-Log Cooldown Reset (CRITICAL):** If `CooldownManager` clears a player's cooldown map in `PlayerQuitEvent` to prevent memory leaks, **relogging resets every Ultimate and Racial cooldown to `0s` in 2 seconds!** Players will macro-relog between Boss waves or tough elites to spam `Meteor Fall` / `Divine Sanctuary` every 5 seconds.
   - **Combat-Log Death Evasion:** Disconnecting right before a Boss attack lands removes the player entity from the world without triggering `DeathPenaltyListener`, letting them avoid `-10% XP` and equipment durability loss.
   - **Pre-Race Non-Persisted Relog Heal (Measured):** In `ResourceManager.java` L79 & L205–211, players without a selected Race have `persistedCharacter = false`, so `isDirty()` is always `false` and `unloadAndSaveAsync` discards their damaged HP. Relogging gives instant 100% HP/MP/STA/Poise.
   - **Regen Flush Load & Quit-Spam Starvation (Estimated):** Under M2.2 passive regen, `CharacterResources.restore` already returns `ALREADY_FULL` when full (`CharacterResources.java` L140–142), which avoids dirtying idle full-HP players—**GOOD**. However, during active combat/regen, 100% of fighting players are dirty every `30s` (safe for 1 single SQLite batch transaction), UNLESS M2.2 erroneously calls `savePlayerAsync(uuid)` per regen tick or per skill cast! Additionally, a malicious player rapid-relogging (`quit -> join -> quit`) triggers immediate per-player SQLite writes on single-thread `ashen-db-worker` every cycle, queuing behind/delaying critical writes.
   - **Death Penalty XP Rollback Race (Measured):** Because `CharacterManager` has no atomic async XP mutation API yet, if M2.2 edits a copied `CharacterData` (`getCached` returns `data.copy()` at `CharacterManager.java` L97!) the XP deduction is **silently lost** (mutating a defensive copy never updates `CharacterManager.cache` or SQLite!).
5. **Severity:** `CRITICAL`
6. **Suggested correction:**
   - **Persist Short-Term Cooldowns in Bounded Expiry Cache Across Relog (RAM-Only, Schema v2 Compatible):** Do **NOT** delete active cooldown expiry timestamps on `PlayerQuitEvent`! Keep `Map<UUID, Map<String, Long>>` keyed by monotonic `expiresAtMs` and prune expired entries periodically (e.g., every 60s when `now > expiresAtMs`), so relogging NEVER resets cooldowns while memory remains strictly bounded (`O(active_cooldowns)`) with zero Schema v2 changes.
   - **Combat-Tag Policy on Disconnect (`PENDING_OWNER`):** Track a `10s–15s` Combat Tag (`lastCombatActionMs`). If a player disconnects while combat-tagged (especially inside a Boss arena), either apply an immediate combat-log penalty (e.g., count as Death Penalty / forfeit Boss run) or lock re-entry / preserve active DoT damage on reconnect (`PENDING_OWNER` choice).
   - **Lock Pre-Race Players Out of Combat:** Players with `!characterData.hasRace()` MUST remain in `The Nexus` safe zone and be blocked from casting skills, dodging in combat, or dealing/taking combat damage until Race selection completes.
   - **Option A Regen Hygiene:** Passive regen task MUST call ONLY `resourceManager.restore(...)` in RAM (never `savePlayerAsync`), ticking at `1.0s` (`20 ticks`) or `0.5s` (`10 ticks`) — relying strictly on Option A's existing `30s` `flushDirtyAsync()` batch and `unloadAndSaveAsync` on quit. Never call `restore` if `current >= max`.
   - **Dedicated Atomic `CharacterManager.applyDeathXpPenaltyAsync(UUID, double lossRatio)`:** Implement XP mutation directly inside `CharacterManager` on `ashen-db-worker` (mutating the live cached `CharacterData` + `repository.update(conn, existing)` immediately, mirroring `adminSetLevel`), NEVER mutating the defensive copy returned by `getCached(uuid)`!
7. **Verification method:** JUnit 5 tests verifying: (a) casting Ultimate → `onPlayerQuit` → `onPlayerJoin` preserves remaining cooldown strictly; (b) `applyDeathXpPenaltyAsync` persists exact `floor(xp * 0.90)` to SQLite and never drops `level`; (c) 1,000 regen ticks on full-resource players produce `0` dirty flags and `0` SQLite writes; (d) pre-race player cannot initiate combat.

---

### TM-C05: Dual Config Source Drift (`config.yml` vs `config/stats.yml`) & Hotbar Overwrite Data Loss on Class Selection
1. **Scenario:** (a) M2.2 combat/progression code reads base stats from `config.yml` (`ProgressionRuleConfig` / `BasicStats`) while `StatManager` reads from `config/stats.yml` (`StatConfig`), causing stat mismatches between `/ashen profile`, HUD, and `DamageCalculator`; OR (b) a player fills Hotbar Slots 2–7 with valuable items (or Vanilla gear/food/potions) and selects their Class via `/ashen class` or completes Tutorial, overwriting Slots 2–7 with skill icons.
2. **Preconditions:** *Measured* in `src/main/resources/config.yml` L13–26 (`base-stats: str..poise`) vs `src/main/resources/config/stats.yml` L7–25 (`base-stats` + `base-resources`), and `PROJECT_BASELINE_AUDIT.md` §4.3.
3. **Expected result:** `StatConfig` (`config/stats.yml`) is the sole canonical source of base stats and resources for all M2.2 systems; assigning or syncing Hotbar Slots 2–7 never deletes a player's existing inventory items.
4. **Observed or theoretically predicted problem:** [`Measured` (duplicate config keys) & `Estimated`]
   - Editing `config/stats.yml` for M2.2 balance while leaving `config.yml` at M1 defaults causes silent divergence if any new M2.2 class accidentally invokes `characterManager.computeBasicStats(data)` instead of `statManager.getOrCalculate(data)`.
   - Overwriting `player.getInventory().setItem(slot, skillIcon)` for indices `1..6` without evacuating existing non-skill items permanently destroys player items (a severe item-loss bug in an MMORPG, especially once M3 `RPGItem`s exist!).
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Single Source of Truth Mandate:** All M2.2 systems (`DamageCalculator`, `SkillExecutor`, `DodgeListener`, HUD) MUST read exclusively from `StatManager` (`CharacterStats`) and `ResourceManager` (`CharacterResources`)—deprecating `BasicStats` strictly to M1 legacy fallback only.
   - **Non-Destructive Hotbar Evacuation:** Before placing skill icons into Slots 2–7 (`indices 1..6`), inspect existing items: if non-air and not already a skill icon, move to empty backpack slots (`9..35`); if backpack is full, either refuse Class-Hotbar binding with a clear warning (`"Vui lòng chừa trống ô túi đồ"`) or drop safely / queue in a pending claim buffer—NEVER silently overwrite!
7. **Verification method:** Code audit / unit test confirming `DamageCalculator` and `SkillExecutor` depend solely on `StatManager` + `ResourceManager` (zero reference to `BasicStats`); live Paper test filling all 36 inventory slots and triggering Class selection / Hotbar sync confirming `0` items lost.

---

### TM-C06: PvP vs PvE Boundary Gaps, Friendly Fire, Safe-Zone (`The Nexus`) Griefing & Pre-M6 Party Fallback Abuse (`PENDING_OWNER`)
1. **Scenario:** (a) A player casts AoE skills (`Flame Burst`, `Frost Nova`, `Meteor Fall`, `Dragon Roar`, `Rain of Arrows`, `Hunter Trap`) inside `The Nexus` (`world_nexus`), Sanctuary, or next to `Citizens` NPCs / other players in open floors; OR (b) `Warden` (`Healing Light`, `Sacred Shield`, `Divine Sanctuary`) / `Seraphim` (`Celestial Blessing`) are used in M2.2 before M6 `PartyManager` exists, either healing hostile targets or scaling infinitely across 20 nearby players.
2. **Preconditions:** *Measured* in `MASTER_BLUEPRINT.md` (PvP is unmentioned; `FloorManager`/`Sanctuary` is M5; `PartyManager` is M6; `WorldGuard`/`Citizens` are external plugins in Part VI.3) and `PROJECT_BASELINE_AUDIT.md` §2.3 & §4.4.
3. **Expected result:** Offensive skills NEVER harm players (unless explicit PvP mode is approved & enabled), NEVER harm Citizens NPCs / ArmorStands / invincible entities, NEVER fire inside Safe Zones (`world_nexus` / Sanctuary), and Warden/Seraphim support skills have a safe, capped M2.2 pre-M6 targeting fallback.
4. **Observed or theoretically predicted problem:** [`Measured` (missing PvP/Party/Sanctuary definitions) & `Estimated`]
   - **Paper Default `pvp=true` Friendly Fire:** In default Paper `server.properties`, `pvp=true`. If M2.2 AoE skills iterate `world.getNearbyLivingEntities(...)` and apply damage without checking `target instanceof Player`, an `Arcanist` casting `Meteor Fall` in a Boss fight will **slaughter their own 4 teammates** (and trigger `-10% XP` Death Penalty on them!).
   - **NPC & Safe-Zone Griefing:** `Citizens` NPCs are `LivingEntity`/`Player` entities with metadata `"NPC"`. Casting `Dragon Roar` / `Frost Nova` / `Hunter Trap` in `The Nexus` can damage, slow, knock back, or spam particles on hub NPCs and AFK players.
   - **Pre-M6 Uncapped Zerg Healing/Shielding:** Without `PartyManager` in M2.2, if `Celestial Blessing` / `Divine Sanctuary` shields/heals "all players within 8 blocks" with no target cap, 20 players clustering together get `4x` the intended raid value (compared to Blueprint's 5-player party cap).
   - **PvP Balance Collapse (`PENDING_OWNER`):** If PvP is later toggled on without a dedicated PvP damage/CC scaling modifier, PvE Boss-tuned burst skills will 1-shot players.
5. **Severity:** `HIGH`
6. **Suggested correction:**
   - **Mandatory Target-Filter Contract (`CombatTargetFilter`):**
     - **Default M2.2 Mode = Strictly PvE (`pvp-enabled: false` in config, `PENDING_OWNER`):** Offensive skills filter strictly to valid hostile/combat non-player `LivingEntity` targets, explicitly excluding: `Player` (unless PvP explicitly enabled + duel/arena flag), entities with `NPC` metadata (`Citizens`), `ArmorStand`, `Display`, `Marker`, invulnerable/tamed entities, and dead entities.
     - **Safe-Zone Guard:** Maintain a configurable list of non-combat worlds (`world_nexus`) and optional WorldGuard region hook where offensive skills and hostile combat damage are blocked at cast start (zero MP/STA consumed, zero cooldown triggered).
   - **Pre-M6 Party Fallback Interface (`PartyService` stub):** Define a clean `AllyTargetResolver` interface for M2.2 (ready to plug into M6 `PartyManager`):
     - Before M6 exists, support skills (`Warden` / `Seraphim`) target **Self + up to `4` nearest eligible non-hostile players within skill radius** (hard cap **`maxTargets = 5`** including caster, matching Blueprint Party size 1–5), with a config toggle `allow-non-party-ally-support` (default `true` for M2.2 testing, switches to Party-only in M6).
   - **Flag PvP Scope as `PENDING_OWNER`:** If Owner ever requests PvP (Open-world vs Duel/Arena), require a dedicated PvP balance pass (PvP damage multiplier `0.25x–0.40x`, strict CC DR, separate combat-log rules).
7. **Verification method:** Unit tests on `CombatTargetFilter` with mock `Player`, `NPC`-tagged entity, `ArmorStand`, and `Monster` confirming zero friendly fire; `AllyTargetResolver` test with 15 nearby players confirming strictly `<= 5` targets receive `Celestial Blessing`; live Paper test inside `world_nexus` confirming offensive skill casts are safely blocked.

---

## 5. Mandatory Exploit Guardrails Matrix (Non-Negotiable Invariants for Phases 2–5)

All Phase 2 cross-reviews, Phase 3 synthesis, Phase 4 blueprints, and Phase 5 balance audits MUST satisfy these **15 non-negotiable guardrails**:

| Guardrail ID | Target Threat(s) | Mandatory Invariant (Must Hold in Final M2.2 Design) |
|---|---|---|
| **`G-01`** | `TM-A01`, `TM-C05` | Hotbar Slots 2–7 icons are strictly soulbound, non-droppable, non-smuggleable (all inventory/bundle/craft/death events intercepted); `SkillExecutor` authorizes by `(CharacterData, slotIndex)`, never by item PDC alone; existing items in Slots 2–7 are evacuated safely, never deleted. |
| **`G-02`** | `TM-A02` | Dodge velocity is strictly XZ-flattened (no vertical flight at `pitch = ±90°`), preserves `fallDistance`, rejects mid-air/ladder/vehicle abuse, resolves `Shift` vs `F` collision cleanly (`F` primary + guarded `Shift` option), and executes via a single atomic server gate. |
| **`G-03`** | `TM-A03` | `0.4s` Dodge i-frames whitelist combat damage only (excluding `VOID`, `FALL`, `SUFFOCATION`, `DROWNING`, `UNBLOCKABLE_WIPE`); RPG combat damage bypasses Vanilla `noDamageTicks` so multi-hit skills and 5-player parties never drop hits and environmental ticks never shield players from Boss hits. |
| **`G-04`** | `TM-A04` | All combat timers (`CooldownManager`, `0.4s` i-frames, buffs/debuffs, CC DR windows, combat-tag) use a single monotonic clock (`System.nanoTime()` / injectable `CombatClock`), never mixing wall-clock cooldowns with tick-based i-frames. |
| **`G-05`** | `TM-A05` | RPG damage is 100% independent of Vanilla weapon enchantments, Vanilla armor/Protection, Vanilla jump-crits, Vanilla Strength/Regen potions, and Vanilla Totem of Undying; Slot 1 basic attack enforces RPG attack cooldown (`AGI`). |
| **`G-06`** | `TM-B01` | `Elven Focus` (`-15% CD`) has a short `6s–8s` expiry window, starts its own CD on consumption/expiry (no pre-pull double-dip), consumes atomically at cast commit, excludes Slot 6/Dodge/Basic Attack (and caps/excludes Slot 7 Ultimate), and stacks multiplicatively under a global `40%` hard CDR cap and `>= 0.5s` skill floor. |
| **`G-07`** | `TM-B02` | Percentage Damage Reduction buffs stack **multiplicatively** with a hard buff-DR cap (`<= 65%`, never `100%`); Vanguard + Dwarf defensive rotation uptime stays bounded; `Counter Stance` deals fixed stat-scaled counter damage (max 1 proc/cast, never raw Boss damage reflection). |
| **`G-08`** | `TM-B03` | `Shadow Step` validates LOS, bounding-box collision, max vertical delta (`<= 1.5` blocks), arena bounds, and costs `STA`; `Veil of Shadow` breaks immediately on any attack/skill/AoE hit and never resets Solo Boss HP; `Umbrakin` `+4% Né tránh` has a deterministic, non-exploitable definition and `-3%` heal penalty applies universally. |
| **`G-09`** | `TM-B04` | Absorption Shields share a single non-SQLite pool capped at `<= 40%–50% Max HP` with overwrite-not-stack same-source rules and `Celestial Blessing` per-target lockout; `Guardian Bond` enforces strict 1-hop (`REDIRECTED_BOND` flag, zero recursion); in-combat MP regen is strictly lower than sustained heal-spam MP cost; `Purifying Wave` cleanses only `cleanseable: true` debuffs. |
| **`G-10`** | `TM-B05` | CC enforces category Diminishing Returns (`100% -> 50% -> 25% -> IMMUNE` over `15s`); Slows do not stack additively (strongest only, capped `<= 50%` / `<= 30%` on Bosses); Bosses convert direct Hard CC into Poise damage; Player Poise break triggers brief stagger + `4s` stagger immunity + immediate `100%` Poise reset. |
| **`G-11`** | `TM-B06` | `C` (DEF/RES mitigation) uses an asymptotic hyperbolic curve (`K / (K + stat)`) with a positive floor (never `0` or negative); % damage buffs sum additively in one bucket; `CRIT DMG` has hard bounds (`[1.10x, 2.25x]`). |
| **`G-12`** | `TM-C01` | `CRIT` is decoupled from flat `per-level-stat-growth` in `StatConfig` (or uses explicit per-stat override defaulting `CRIT` growth to `0.0`) so Lv 50 characters cannot auto-cap `100% CRIT`. |
| **`G-13`** | `TM-C02` | All Bukkit/Paper-facing `StatChangeListener` & `ResourceChangeListener` implementations dispatch safely to Main Thread (fixing `G1`), offline `/ashen admin info` never mutates `statsCache` or fires live HUD listeners, and M2.1 Lock Ordering DAG remains acyclic. |
| **`G-14`** | `TM-C03`, `TM-C04` | Respawn (and alive-join with `0 HP`) restores resources cleanly without re-triggering `DeathPenaltyListener`; `deathLock` prevents double `-10% XP`; active cooldowns persist in a bounded RAM expiry map across quit/rejoin; pre-race players are locked out of combat; passive regen stays strictly RAM-only (Option A `30s` flush); Death Penalty XP uses an atomic `CharacterManager` async DB method (never mutating `getCached()` copy). |
| **`G-15`** | `TM-C05`, `TM-C06` | `StatConfig` (`config/stats.yml`) is the sole stat source of truth; M2.2 defaults to strict PvE (`CombatTargetFilter` blocks friendly fire, Citizens NPCs, and `world_nexus` casts); pre-M6 support skills cap at `<= 5` allied targets via an extensible `AllyTargetResolver` interface. |

---

## 6. Proposed Adversarial Verification Plan for M2.2 (Not Executed – Design Specification Only)

> **Epistemic Note:** Zero tests or builds were executed in Phase 1. The matrix below defines the required verification gate for M2.2 implementation and Phase 5 sign-off.

### 6.1 Pure-Java JUnit 5 Security & Edge-Case Suite
1. **`StatConfigCritCapTest`:** Verify Lv 1, 25, 50, 100 stats under approved `stats.yml` scaling; assert `CRIT < 100.0` at Lv 50 across all 4 classes & 7 races.
2. **`DamageCalculatorBoundaryTest`:** Assert `C > 0` at `DEF/RES = 0, 100, 10_000, 1_000_000`; assert `NaN`/`Infinity`/negative damage is impossible; assert Seraphim `CRIT DMG >= 1.10x`; assert multiplicative buff-DR never exceeds `65%` cap (`Vanguard + Dwarf` full stack).
3. **`CombatClockDriftTest`:** Inject deterministic `CombatClock`; simulate 2,000ms tick freeze (0.5 TPS) and assert `0.4s` i-frames expire strictly at `400ms` monotonic time, never extending with tick lag.
4. **`CooldownPersistenceRelogTest`:** Start 60s Ultimate CD → simulate `PlayerQuit` + `PlayerJoin` after 2s → assert `~58s` remaining; assert `Elven Focus` cannot self-reduce, expires after window, and consumes atomically on dual-cast.
5. **`GuardianBondRecursionTest`:** Bond `A <-> B` and `A -> B -> C -> A` → deal 100 damage to `A` → assert strictly 1 hop, finite total damage, zero `StackOverflowError`.
6. **`ShieldCapAndLockoutTest`:** Apply 5x `Celestial Blessing` + 2x `Sacred Shield` → assert total shield `<= cap (40–50% Max HP)` and per-target lockout prevents continuous chain-shielding.
7. **`CrowdControlDrAndPoiseTest`:** Fire 4 consecutive stuns in 10s → assert `100% -> 50% -> 25% -> IMMUNE`; assert Boss entity converts stun to Poise damage; assert Player Poise `0.0` grants stagger immunity + full Poise reset.
8. **`DeathPenaltyAtomicityTest`:** Fire 2 simultaneous lethal hits in 1 tick → assert exactly one `-10% XP` loss, level unchanged, persisted to SQLite; simulate disconnect before respawn + reconnect → assert zero second XP penalty and non-zero HP recovery.
9. **`AsyncListenerThreadSafetyTest` (`G1`):** Register thread-asserting `StatChangeListener`; run `completeJoinAsync` and `/ashen admin info <offline>` → assert zero off-thread Bukkit violations and zero offline cache leak.
10. **`RegenDirtyFlushHygieneTest`:** Run 1,000 regen ticks on full-resource characters → assert `0` dirty flags and `0` SQLite queries.

### 6.2 Paper 1.21.4 Live-Server & 2-Client Adversarial Checklist
- **Hotbar Exploit Battery:** Attempt `Q` drop, `Ctrl+Q`, `F` offhand swap, Number-key swap into Chest/Hopper, 2x2 inventory craft, Bundle insertion, Item Frame click, and death-drop for Slots 2–7; verify full-inventory Class selection evacuates items cleanly without loss.
- **Dodge & Movement Battery:** Test Dodge at `pitch = -90°/+90°`, mid-air fall off 25-block tower, on ladders/water, simultaneous `Shift + F` macro, and `Shadow Step` against 1-block walls/iron bars/3-block ledges.
- **Vanilla Bypass Battery:** Test Sharpness V + Strength II + Protection IV Netherite + Golden Apple + Totem of Undying + fire tick before Boss slam; assert RPG formulas and Death Penalty remain 100% authoritative.
- **Multi-Client Party/Safe-Zone Battery:** 2+ clients test `Meteor Fall` / `Dragon Roar` / `Frost Nova` in `world_nexus` and next to each other in Floor 1; assert zero friendly fire, zero NPC harm, and `AllyTargetResolver` cap.

---

## 7. Escalated `PENDING_OWNER` Decisions Affecting Security & Exploit Surface

The following unresolved decisions require Project Owner approval before M2.2 implementation because they directly determine exploit boundaries:

1. **PvP Scope (`TM-C06`):** Confirm M2.2 is strictly **PvE-only** (`pvp-enabled: false` in Tower worlds) and defer PvP/Duel balancing to a dedicated future milestone.
2. **Dodge Trigger Priority (`TM-A02`):** Confirm **`F` (Swap Offhand)** as primary instant Dodge and **`Double-Tap Shift` / opt-in Shift** (with ladder/airborne/ledge guards) rather than raw single-tap `Shift` to prevent cliff-edge UX failures and crouch conflicts.
3. **Dodge I-Frame Environmental Scope (`TM-A02`, `TM-A03`):** Confirm `0.4s` i-frames apply strictly to combat attacks/projectiles/normal Boss hits and explicitly exclude `FALL`, `VOID`, `DROWNING`, `SUFFOCATION`, and `UNBLOCKABLE` Boss wipe mechanics.
4. **`Elven Focus` Ultimate Eligibility (`TM-B01`):** Confirm whether `Elven Focus` (`-15% CD`) is restricted to **Slots 2–5 only** (recommended) or allowed on Slot 7 Ultimates with a hard cap (e.g., max `4s` shaved).
5. **`Umbrakin` `+4% Né tránh` Definition (`TM-B03`):** Confirm deterministic Dodge efficiency (`-4% Dodge STA / -4% Dodge CD`) vs capped RNG passive evade (`<= 15%` global cap).
6. **`Human` `+3% chỉ số phụ` Definition (`TM-B06`):** Confirm whether `CRIT` stays `+3%` relative (`5.0 -> 5.15`) or adjusts to a balanced secondary-stat formula.
7. **Combat-Log Policy (`TM-C04`):** Confirm penalty for disconnecting while combat-tagged (e.g., preserve cooldowns only in M2.2 vs apply Death Penalty / Boss forfeit on combat-log).
8. **Respawn Resource State & Vanilla Item Policy (`TM-A05`, `TM-C03`):** Confirm `100%` HP/MP/STA/Poise restoration upon Sanctuary respawn and explicit disabling of Vanilla Totem/Golden Apple/Protection combat overrides in Tower worlds.
