# 04 – SKILL MECHANICS & EXECUTION ARCHITECTURE PROPOSAL
**Milestone:** M2.2 – Combat & Skill Foundation (`ASHEN REALMS: THE ETERNAL TOWER`)  
**Author:** Agent 04 – Skill Designer  
**Phase:** Phase 1 – Independent Proposal (Strict Isolation)  
**Baseline Sources:** `MASTER_BLUEPRINT.md` (II.1–II.6, VI.4, VIII.2), `PROJECT_BASELINE_AUDIT.md`, `MILESTONE_2_2_HANDOVER_NOTES.md`, `PlayerClass.java`, `Race.java`, `CharacterResources.java`, `PlayerConnectionListener.java`, `ItemBuilder.java`, `stats.yml`, `races.yml`, `classes.yml`.

> **Epistemic Status Legend:**
> - `CONFIRMED`: Frozen in M2.1 baseline or explicitly mandated in `MASTER_BLUEPRINT.md`.
> - `PROPOSED`: Newly designed mechanics, formulas, or numeric parameters pending Phase 2–4 council alignment and Project Owner approval.
> - `PENDING_OWNER`: Explicit design choices requiring Project Owner decision.
> - *Note:* All combat timings, DPS/HPS ratios, and cooldown interactions below are `Calculated` or `Estimated` analytically; **no live server tests or simulations were executed**.

---

## 1. Skill System Architecture & Hotbar UX

### 1.1 Hotbar 1–7 Binding & Pre-Class Tutorial State
Per `MASTER_BLUEPRINT.md` (Part II.2, `CONFIRMED` framework):

| Hotbar Index (Bukkit) | UI Slot | Bound Function | M2.2 Behavior | Baseline State Check |
|---:|---:|---|---|---|
| `0` | **Slot 1** | **Primary Weapon** | Left-Click Basic Attack (melee cleave or class projectile) | `CONFIRMED` role / `PROPOSED` attack mechanics |
| `1` | **Slot 2** | **Class Skill 1** | Right-Click activation (Locked placeholder until Class chosen) | `CONFIRMED` slot / `PROPOSED` UX |
| `2` | **Slot 3** | **Class Skill 2** | Right-Click activation (Locked placeholder until Class chosen) | `CONFIRMED` slot / `PROPOSED` UX |
| `3` | **Slot 4** | **Class Skill 3** | Right-Click activation (Locked placeholder until Class chosen) | `CONFIRMED` slot / `PROPOSED` UX |
| `4` | **Slot 5** | **Class Skill 4** | Right-Click activation (Locked placeholder until Class chosen) | `CONFIRMED` slot / `PROPOSED` UX |
| `5` | **Slot 6** | **Racial Skill** | Right-Click activation (Unlocked immediately after Race selection) | `CONFIRMED` slot / `PROPOSED` UX |
| `6` | **Slot 7** | **Class Ultimate** | Right-Click activation (Locked placeholder until Class chosen) | `CONFIRMED` slot / `PROPOSED` UX |
| `7`–`8` | **Slots 8–9** | **Free Utility Slots** | Consumables, Quest items, Food, Keys (normal Vanilla inventory behavior) | `PROPOSED` |

**Baseline Edge Case Found (`PlayerConnectionListener` & `config.yml`):**
- `config.yml` enforces `require-tutorial-for-class: true`. Players enter Floor 1 Tutorial with `hasRace() == true` and `hasPlayerClass() == false` (`MILESTONE_2_2_HANDOVER_NOTES.md`, `PlayerConnectionListener.java` L109–111).
- **Handling:**
  - While `hasPlayerClass() == false`: **Slot 1** holds a protected Tutorial Weapon (*"Ashen Initiate Blade"*, `B = 8.0`, `STR`), **Slot 6** holds their active **Racial Skill**, and **Slots 2–5 & 7** display locked grey glass/barrier placeholder icons (`ashenrpg:skill_locked = true`) indicating *"Complete Floor 1 Tutorial to unlock Class Skills"*.
  - Upon `CharacterManager.selectClass(...)` completion, `SkillManager.syncHotbar(Player)` atomically populates Slot 1 class weapon visual and Slots 2–5 + 7 skill icons on the Paper Main Thread.

---

### 1.2 Input UX & Conflict Resolution (`Right-Click` vs `Left-Click` vs `F` / `Shift` Dodge)

In Paper 1.21.4, raw Vanilla interactions conflict severely with RPG Hotbar casting and `Shift` / `F` Soulslike Dodge. The input pipeline resolves these deterministically:

#### A. Activation Bindings (`PROPOSED`)
1. **Slot 1 (Basic Attack) — Left-Click Only:**
   - **Melee Classes (`Vanguard`, Pre-Class):** Intercept `EntityDamageByEntityEvent` (cancel Vanilla damage, run RPG `DamageCalculator` melee arc) AND `PlayerInteractEvent` (`LEFT_CLICK_AIR` / `LEFT_CLICK_BLOCK`) for swing animation/cleave detection so hits register smoothly without Vanilla knockback/sweeping-edge bleed.
   - **Ranged/Caster Classes (`Arcanist`, `Ranger`, `Warden`):** Intercept `PlayerInteractEvent` (`LEFT_CLICK_AIR` / `LEFT_CLICK_BLOCK`, `EquipmentSlot.HAND`) to fire RPG projectile/raycast attacks **without requiring Vanilla arrows or charging a bow**. Cancel `RIGHT_CLICK_*` Vanilla bow draw / item use on Slot 1 so right-clicking while holding Slot 1 never fires a Vanilla arrow or places/consumes the weapon.
2. **Slots 2–7 (Skills) — Right-Click Primary Activation:**
   - Intercept **both** `PlayerInteractEvent` (`RIGHT_CLICK_AIR` and `RIGHT_CLICK_BLOCK`, `EquipmentSlot.HAND` only) **and** `PlayerInteractEntityEvent` (`EquipmentSlot.HAND` only) so right-clicking directly on a mob/boss or block still fires the skill instead of silently failing!
   - Always call `event.setCancelled(true)`, `event.setUseItemInHand(Event.Result.DENY)`, `event.setUseInteractedBlock(Event.Result.DENY)` on Slots 2–7 so interactive blocks (chests, doors, buttons) or Vanilla item behaviors (`BOW`, `SHIELD`, `ENDER_PEARL`, `TOTEM_OF_UNDYING`) never trigger when casting a skill.
   - **Left-Click on Slots 2–7:** Cancel `EntityDamageByEntityEvent` and `BlockBreakEvent` when holding a skill icon so frantic left-clicks never deal Vanilla 1-heart fist damage or break world blocks.
   - **Optional Quick-Cast Mode (`PENDING_OWNER`):** A future `/ashen quickcast` toggle (`PlayerItemHeldEvent` -> pressing `2`–`7` immediately casts and snaps `getInventory().setHeldItemSlot(0)` back to Slot 1) can sit cleanly on top of this architecture, but **Select Slot 2–7 + Right-Click** is recommended as the M2.2 baseline because it requires zero accidental-cast recovery and matches `MASTER_BLUEPRINT.md` II.2 verbatim.

#### B. Conflict Resolution with Soulslike Dodge (`Shift` / `F`) (`PROPOSED`)
| Conflict Scenario | Root Cause in Minecraft | Mandatory M2.2 Resolution |
|---|---|---|
| Pressing `F` to Dodge while holding Slot 1–7 | `PlayerSwapHandItemsEvent` attempts to move weapon or skill icon to Offhand (`Slot 40`) | **Always cancel `PlayerSwapHandItemsEvent`** if main-hand or off-hand is in Slots 1–7 (or has `ashenrpg:protected` PDC tag). Route `F` exclusively to `DodgeListener`. |
| Offhand Item Slot (`Slot 40`) | Vanguard holding shield or player putting torches/totems in offhand interferes with right-click skill priority | **Lock Offhand (`Slot 40`) in combat** or reserve Offhand solely for cosmetic class visuals (e.g., Vanguard visual shield with Vanilla block disabled; `PlayerInteractEvent` checks `HAND` only). |
| Holding `Shift` to sneak vs Dodge | `Shift` toggles sneak (`PlayerToggleSneakEvent`); players may crouch-walk then cast skills | Trigger Dodge **only on rising edge** (`event.isSneaking() == true`) if `Shift` Dodge is enabled (recommend `F` primary + configurable `Shift` double-tap or single-tap in `DodgeListener`). **Never block skill casting merely because `player.isSneaking()` is true.** |
| Pressing Dodge (`F`/`Shift`) during Skill Windup | Player wants to abort slow cast to dodge a boss slam | **Dodge-Cancel Allowed:** Cancels active windup task; skill enters `0s` CD and consumes `0` MP/STA; Dodge consumes normal Dodge `STA` + Dodge `CD`. |
| Casting a Skill during Dodge `0.4s` I-Frames | Player macros Dodge + Instant/AoE skill while invulnerable | **Hard Input Lockout:** During the `0.4s` (`8 ticks`) Dodge i-frame window, `SkillExecutor` rejects all skill casts (`DENIED_IN_DODGE`). |
| Double-packet Right-Click on Block | Minecraft client sends `RIGHT_CLICK_BLOCK` + `RIGHT_CLICK_AIR` or offhand duplicate | Filter `event.getHand() == EquipmentSlot.HAND` + `1-tick (50 ms)` per-UUID input deduplication gate. |

---

### 1.3 Item Protection & Paper 1.21.4 Visual Cooldowns (`PROPOSED`)

#### A. PersistentDataContainer (PDC) Schema
Using existing `ItemBuilder.persistentString(...)` conventions:
- `ashenrpg:protected` (`BYTE = 1`) — Present on all Slot 1 bound weapons (M2.2 starter) and Slots 2–7 skill icons.
- `ashenrpg:skill_icon` (`BYTE = 1`) — Present on Slots 2–7 only.
- `ashenrpg:skill_id` (`STRING`) — Exact lowercase ID (e.g., `"shield_bash"`, `"dragon_roar"`).
- `ashenrpg:hotbar_slot` (`INTEGER`, `1..6`) — Locked target slot index.
- `ashenrpg:owner_uuid` (`STRING`) — Bound player UUID (anti-transfer safeguard).

#### B. Mandatory Event Locks (Zero Drop / Move / Dupe)
1. `PlayerDropItemEvent`: Cancel if `ashenrpg:protected` is present.
2. `InventoryClickEvent` & `InventoryDragEvent`: Cancel if `currentItem`, `cursor`, or `ClickType.NUMBER_KEY` (`hotbarButton` `0..6` for Slots 1–7, or `1..6` once M3 allows swapping Slot 1 weapons) touches `ashenrpg:skill_icon` or `ashenrpg:protected`. Also block `MOVE_TO_OTHER_INVENTORY` (Shift-click) and `SWAP_OFFHAND` (`F` inside GUI!).
3. `PlayerDeathEvent`: Strip any item with `ashenrpg:skill_icon` (and M2.2 bound Slot 1 weapon) from `event.getDrops()` so players never drop skill icons on death; re-sync via `SkillManager.syncHotbar(Player)` on `PlayerRespawnEvent`.
4. `PlayerInteractEntityEvent` / `PlayerArmorStandManipulateEvent` / `PrepareItemCraftEvent` / `InventoryMoveItemEvent`: Block inserting skill icons into Item Frames, Armor Stands, Crafting grids, Bundles, or Hoppers.

#### C. Paper 1.21.4 Cooldown Visualization Without `Material` Collision
- **Pitfall:** Standard `player.setCooldown(Material, ticks)` locks *every* item sharing that `Material` (e.g., if `Veil of Shadow` uses `ENDER_PEARL` and a player has another pearl, or if two skills share `BLAZE_POWDER`).
- **Paper 1.21.4 Solution:**
  1. Assign **unique Materials** across each player's 7 active hotbar slots where possible, **AND** use Paper/MC 1.21.4's **`UseCooldownComponent`** (`ItemMeta.getUseCooldown().setCooldownGroup(NamespacedKey)` keyed to `ashenrpg:skill_<skill_id>`), calling `player.setCooldown(itemStack, ticks)` (or setting per-group cooldown) so cooldown sweeps render cleanly per individual skill icon without colliding with other skills or inventory items!
  2. Pair with a throttled **ActionBar / BossBar Skill HUD** showing `[GCD]` and exact remaining `0.0s` timers on cooldown attempt.

---

### 1.4 `CooldownManager` Rules & Persistence Policy (`PROPOSED`)

1. **Monotonic Wall-Clock Timing:**
   - Store `expiresAtNano = System.nanoTime() + (long) (cooldownSeconds * 1_000_000_000L)`.
   - *Rationale:* Prevents TPS dips (`< 20 TPS`) from slowing down player cooldowns, and `System.nanoTime()` is immune to OS wall-clock/NTP jumps.
2. **Global Cooldown (GCD):**
   - Standard **Skill GCD = `0.50s` (`500 ms`)** triggered on skill execution across Slots 2–7.
   - **Reaction/Utility Exemption (`0.25s` micro-GCD):** `Counter Stance`, `Arcane Shield`, `Shadow Step`, and non-damaging Racial Buffs (`Human Resolve`, `Elven Focus`, `Mountain Stance`, `Predator Instinct`, `Veil of Shadow`) trigger only a `0.25s` micro-lockout and can interrupt the tail of standard GCD? *Simpler & safer:* Standard skills trigger `0.50s` GCD; Reaction skills (`Counter Stance`, `Arcane Shield`, `Elven Focus`, `Veil of Shadow`) trigger `0.25s` GCD and **ignore standard GCD** so players can react smoothly! (Slot 1 Basic Attacks have their own `attackCooldown` scaled by `AGI`, independent of Skill GCD, except during an active skill cast windup).
3. **Anti-Relog Exploit Policy (Schema v2 Compatible):**
   - Schema v2 (`MILESTONE_2_1_BASELINE_FREEZE.md`) has no `cooldowns` table.
   - **Rule:** On `PlayerQuitEvent`, **do NOT wipe `CooldownManager` entries**! Keep active `expiresAtNano` timestamps in RAM (`ConcurrentHashMap<UUID, Map<String, Long>>`) and lazily prune expired entries on login or via a 60s lightweight sweep. This blocks "logout + relog to reset 60s Ultimate cooldown" without requiring any SQLite Schema v3 migration.
   - Only **transient combat states** (active windup task, active `Counter Stance`, active `Guardian Bond` tether, active `Elven Focus` buff, active `Veil of Shadow` stealth) are cleanly cancelled on `PlayerQuitEvent`.
4. **Death Cooldown Policy (`PROPOSED`):**
   - On Death, **preserve active cooldowns `> 15.0s`** (Ultimates / Racial skills) to prevent intentional-death Ultimate resets during Boss encounters, while clearing short basic skill cooldowns (`<= 15.0s`) on respawn.
5. **`Elven Focus` (`-15%` Next Skill Cooldown) Rules:**
   - Grants `elven_focus_ready` state (`8.0s` window).
   - Consumed **only** by the next **Class Skill (Slots 2–5)** or **Class Ultimate (Slot 7)** at cast execution.
   - Does **not** trigger on Slot 1 Basic Attack, Dodge, or `Elven Focus` itself.
   - Applied formula: `effectiveCD = Math.max(1.5, baseCD * 0.85)` (prevents sub-second spam loops if future gear adds CDR; global future CDR cap proposed at `40%`).

---

### 1.5 Cast Time, Instant Skills, `POISE`, & Interrupt Rules (`PROPOSED`)

`MASTER_BLUEPRINT.md` (II.1) defines `POISE` as *"Khả năng chống bị ngắt chiêu"*.

1. **Instant Skills (`castTime = 0.0s`):**
   - Execute immediately on the tick of validation (`not Dead`, `not Staggered`, `not In-Dodge`, `not In-Cast`, `off Cooldown`, `sufficient MP/STA`).
   - Resource (`MP`/`STA`) and Cooldown are committed immediately at execution.
2. **Cast-Time / Windup Skills (`castTime > 0.0s`, e.g., `0.20s` – `0.90s`):**
   - Caster enters `CASTING` state (`CastSession` holding `BukkitTask`, `skillId`, `target/aim`).
   - **Movement Penalty:** Light windup (`-25%` move speed, e.g. `Precise Shot`); Heavy windup (`-40%` to `-60%` move speed, e.g. `Heavy Strike`, `Meteor Fall`).
   - **Resource & Cooldown Commit Timing:** Committed upon **successful cast completion**, NOT at windup start (prevents losing a 50s Ultimate CD when Dodge-cancelling!).
   - **Poise Hyper-Armor & Break Check:**
     - While `CASTING`, incoming damage reduces `POISE` via `ResourceManager.consume(uuid, ResourceType.POISE, poiseDmg)` (clamping to `0.0` if `poiseDmg > currentPoise` — note: check `current` first because `CharacterResources.consume` returns `INSUFFICIENT_RESOURCE` without draining to `0` when `amount > current`!).
     - **Baseline Code Pitfall Found:** `CharacterResources.java` L122–124 returns `INSUFFICIENT_RESOURCE` without changing `current` if `amount > current`! Therefore, to drain `POISE` down to `0` on a Poise-breaking hit, `PoiseManager` MUST call `consume(uuid, POISE, Math.min(poiseDmg, currentPoise))` when `currentPoise > 0`!
     - **If `POISE > 0` after hit:** Cast succeeds uninterrupted! Heavy skills (`Heavy Strike`) may grant temporary `+Poise` bonus during windup.
     - **If `POISE == 0` (`POISE BREAK`):**
       1. Active cast is **INTERRUPTED** immediately.
       2. Caster suffers **STAGGER (`1.0s` action lockout: cannot move quickly `-70%`, cannot cast, cannot basic attack, cannot Dodge)**.
       3. **Interrupt Penalty:** Caster pays **`50%` of skill resource cost** (clamped to current available resource) and a **`2.0s` Fizzle Cooldown** on that skill (not the full cooldown, keeping punishment fair).
       4. After `1.0s` Stagger ends, `POISE` immediately rebounds to **`100% Max POISE`** (standard Soulslike Poise reset after Guard Break, preventing infinite Poise-stagger locking!).
3. **Baseline Resource Consume Pitfall (`CharacterResources.java` L118):**
   - `CharacterResources.consume(type, amount)` returns `INVALID_AMOUNT` if `amount <= 0.0`.
   - **Rule:** `SkillExecutor` must explicitly skip `ResourceManager.consume(...)` for any skill or basic attack with `cost <= 0.0`.

---

### 1.6 Global Stacking, Shield, Mitigation & CC Guardrails (`PROPOSED`)

To prevent synergistic invulnerability or infinite shield stacking across Classes and Races:
1. **Damage Reduction (`DR`) Hard Cap:**
   - Multiplicative/additive skill DR buffs (`Iron Wall`, `Mountain Stance`, `Divine Sanctuary`, `Unbreakable`, `Guardian Bond`) are capped at **`65%` total non-Ultimate skill DR**, and **`75%` total including an Ultimate** (before `DEF`/`RES` armor formula `C`). **100% damage immunity is strictly prohibited** outside `0.4s` Dodge i-frames and `Shadow Step` `0.25s` blink-phase.
2. **Absorb Shield Rules (`Arcane Shield`, `Sacred Shield`, `Celestial Blessing`, `Unbreakable`):**
   - Active shields are stored per-UUID as a typed `ShieldEntry(sourceId, remainingAmount, expiresAtNano)`.
   - **Same-source recast:** Refreshes duration and sets `remaining = Math.max(oldRemaining, newAmount)` (no self-stacking).
   - **Cross-source stacking cap:** Total combined active Absorb Shield across all sources on any player is capped at **`50%` of `Max HP`** (`100%` of `Max HP` only if `Unbreakable` is active, still decaying at expiration).
   - **Shield Priority:** Lowest remaining duration shield absorbs incoming damage first (so short shields don't get wasted behind long shields).
3. **CC Diminishing Returns (DR) Compatibility:**
   - Hard CC (`Stun/Stagger`, `Root/Freeze`) within a `12.0s` window per target follows `100% -> 50% -> 25% -> Immune (3s)` duration scaling. Soft CC (`Slow`) does not trigger hard-CC immunity, and multiple `Slow` effects take the **strongest slow** (non-additive).

---

## 2. Combat Scaling Baseline Assumptions (`PROPOSED` Reference Frame)

Because `stats.yml` currently sets `scaling.* = 0.0` (`PLACEHOLDER`), the `B` and `M` values in Sections 3–4 use the following **explicitly `PROPOSED` reference frame** so every skill's relative power, resource cost, and TTK cadence are mathematically comparable (and easily re-scaled via `config/skills.yml` in Phase 2/4):

- **Reference Formula (`CONFIRMED` structure):** $\text{Damage} = B \times (1 + S \times R) \times M \times C$
- **Reference Scaling Factor (`PROPOSED`):** $R = 0.025$ per stat point (e.g., at `S = 10` Lv1: `1 + 10 × 0.025 = 1.25x`; at `S = 60` Mid-game: `2.50x`; at `S = 140` Endgame: `4.50x`).
- **Healing / Shield Formula (`PROPOSED`):** $\text{Heal or Shield} = B \times (1 + S \times R) \times M$ (not reduced by target `DEF`/`RES`; healing received modified by Umbrakin `-3%` passive).
- **Skill Cost Basis:** Tuned against `stats.yml` Lv1 base budgets (`MP = 50`, `STA = 100`, `POISE = 50`) assuming passive in-combat regen (~`2–3 MP/s`, `6–8 STA/s` `Estimated` placeholder) plus Slot 1 basic attack micro-recovery (`+2 MP` or `+2 STA` on hit).

---

## 3. Master Skill & Slot 1 Weapon Summary Table

*(All numeric values `Cost`, `CD`, `Cast`, `Dur`, `Range`, `B`, `M`, `Poise Dmg` are `PROPOSED`; exact names and qualitative racial/class effects from Blueprint are `CONFIRMED`.)*

### 3.1 Slot 1 Basic Weapon Profiles (Left-Click)

| ID / Class | Weapon Archetype | Targeting & Range | Cost | Interval | `B` | `M` | `S` | Element | On-Hit Bonus & Poise |
|---|---|---|---:|---:|---:|---:|---|---|---|
| `basic_initiate` (No Class) | Initiate Sword | Melee Cone (`3.0m`, `50°`) | `0` | `0.55s` | `8` | `1.00` | `STR` | Physical | `6` Poise dmg |
| `basic_vanguard` (Vanguard) | Broadsword & Buckler | Melee Cleave (`3.2m`, `70°`, max 3) | `0` | `0.60s` | `10` | `1.00` | `STR` | Physical | `8` Poise dmg; restores `+2 STA` on hit |
| `basic_arcanist` (Arcanist) | Arcane Focus Bolt | Line Projectile (`14.0m`, `0.4m` rad) | `0` | `0.55s` | `9` | `0.95` | `INT` | Arcane | `4` Poise dmg; restores `+2 MP` on hit |
| `basic_ranger` (Ranger) | Quick Arrow Shot | Fast Projectile (`22.0m`, `0.3m` rad) | `0` | `0.50s` | `9` | `1.00` | `DEX` | Physical | `5` Poise dmg; restores `+2 STA` on hit |
| `basic_warden` (Warden) | Radiant Scepter Pulse | Line Bolt (`10.0m`, `0.4m` rad) | `0` | `0.60s` | `8` | `0.90` | `WIS` | Holy | `5` Poise dmg; restores `+2 MP` on hit |

*(Interval scales slightly faster with `AGI` up to a hard floor of `0.35s` to prevent click-macro DPS exploits.)*

---

### 3.2 Twenty Class Skills (Slots 2–5 & Slot 7)

| Class | Slot | Skill Name (`CONFIRMED`) | Targeting & Range/Rad | Res & Cost | CD | Cast / Dur | `B` | `M` | `S` | Elem | Key Effects / Poise / Combo |
|---|---|---|---|:---:|---:|---:|---:|---:|---|---|---|
| **Vanguard** | 2 | `Shield Bash` | Dash + Cone (`4.5m` / `2.5m`, `90°`) | `15 STA` | `7.0s` | `0.15s` / `1.2s` Stun | `12` | `1.25` | `DEF` | Phys | `35` Poise (Interrupt); `1.2s` Stun; sets up `Heavy Strike` |
| **Vanguard** | 3 | `Heavy Strike` | Cone Cleave (`3.5m`, `110°`) | `22 STA` | `9.0s` | `0.55s` / `5.0s` Debuff | `18` | `2.00` | `STR` | Phys | `+25` Hyper-Armor Poise; `30` Poise dmg; `-15% DEF`; `+25%` vs Stunned |
| **Vanguard** | 4 | `Iron Wall` | Self + PBAoE Taunt (`6.0m`) | `20 STA` | `16.0s` | `0s` / `5.0s` | `0` | `0.00` | — | Buff | `+35% DEF`, `+20% RES` (DR cap `65%`), Knockback Res, PvE Taunt |
| **Vanguard** | 5 | `Counter Stance` | Counter-Window -> PBAoE (`3.5m`) | `15 STA` | `12.0s` | `0s` / `1.5s` Win | `16` | `1.90` | `STR` | Phys | Negates `75%` next hit -> Riposte (`40` Poise + `1.0s` Stagger + `+7.5 STA`) |
| **Vanguard** | 7 | `Unbreakable` *(Ult)* | Self + PBAoE Shock (`5.0m`) | `40 STA` | `55.0s` | `0.25s` / `6.0s` | `20` | `1.60` | `STR` | Phys | Shield `25% MaxHP + 1.5*DEF`, `-30%` DMG taken (cap `75%`), CC/Poise Immune |
| **Arcanist** | 2 | `Arcane Bolt` | Line Proj (`22.0m`, `0.45m` rad) | `10 MP` | `2.5s` | `0.20s` / `4.0s` Mark | `12` | `1.35` | `INT` | Arcane | Applies **Arcane Mark** (detonated by Fire/Frost for `+35% B` + `+4 MP`) |
| **Arcanist** | 3 | `Flame Burst` | Ground/Aimed AoE (`16m` / `3.5m`) | `20 MP` | `8.0s` | `0.45s` / `3.0s` Burn | `16` | `1.75` | `INT` | Fire | `18` Poise; `3s` Burn DoT (`20%` hit); `+20%` Thermal Shock vs Chilled |
| **Arcanist** | 4 | `Frost Nova` | PBAoE Ring (`5.0m` rad) | `18 MP` | `12.0s` | `0.15s` / `1.25s+3s` | `12` | `1.20` | `INT` | Frost | `20` Poise; `1.25s` Root + `3.0s` Chill (`-35%` SPD); slight peel push |
| **Arcanist** | 5 | `Arcane Shield` | Self Shield + Break Pulse (`3.0m`) | `22 MP` | `16.0s` | `0s` / `5.0s` | `25` | `1.00` | `INT` | Arcane | Shield `25 + 1.8*INT + 1.2*WIS`; break pulse `B=8, M=0.80, INT` |
| **Arcanist** | 7 | `Meteor Fall` *(Ult)* | Ground AoE (`20m` / `5.5m` rad) | `45 MP` | `50.0s` | `0.90s` + `0.80s` fall | `30` | `2.85` | `INT` | Fire | `45` Poise + `1.0s` Stun core (`3m`); `4.0s` Scorched Ground DoT |
| **Ranger** | 2 | `Precise Shot` | Fast Line Proj (`28.0m`, `0.35m`) | `14 STA` | `6.0s` | `0.50s` / — | `15` | `1.85` | `DEX` | Phys | `+25%` bonus CRIT chance; `25` Poise; `+20%` DMG vs Snared targets |
| **Ranger** | 3 | `Rapid Volley` | 5-Arrow Cone (`14.0m`, `35°`) | `18 STA` | `9.0s` | `0.30s` chan / — | `5×5` | `0.55` | `DEX` | Phys | `5` hits (`5` Poise each); independent CRIT rolls; rewards close-mid aim |
| **Ranger** | 4 | `Hunter Trap` | Thrown Ground (`8m` / `1.8m` trig) | `15 STA` | `14.0s` | `0s` + `0.6s` arm / `20s` | `10` | `1.10` | `DEX` | Phys | Max `1` trap; `1.8s` Root + `4.0s` Exposed (`+15%` CRIT DMG taken); `20` Poise |
| **Ranger** | 5 | `Shadow Step` | Directional Blink (`8.0m`) + Buff | `16 STA` | `11.0s` | `0s` / `0.25s` phase | `0` | `1.25` | — | Buff | Raycast-safe `8m` blink; `0.25s` phase; `+30%` SPD `2s`; `+25%` next attack |
| **Ranger** | 7 | `Rain of Arrows` *(Ult)* | Ground AoE (`22m` / `5.5m` rad) | `35 STA` | `50.0s` | `0.50s` / `3.5s` (7x) | `7×7` | `0.65` | `DEX` | Phys | `7` waves (`0.5s` each); `-25%` Slow in zone; synergizes with `Hunter Trap` |
| **Warden** | 2 | `Healing Light` | Ally Ray (`16m`) / **Solo: Self** | `15 MP` | `5.0s` | `0.40s` / — | `18` | `1.40` | `WIS` | Holy | Heals ally (+25% self in M6) OR **100% Self in M2.2 Solo** |
| **Warden** | 3 | `Sacred Shield` | Ally Ray (`16m`) / **Solo: Self** | `20 MP` | `10.0s` | `0s` / `5.0s` | `22` | `1.30` | `WIS` | Holy | Absorb Shield (`50% MaxHP` cap); **100% Self in M2.2 Solo** |
| **Warden** | 4 | `Purifying Wave` | PBAoE (`6.0m` rad) | `22 MP` | `14.0s` | `0s` / `1.5s` Imm | `14` | `1.30` | `WIS` | Holy | Cleanses 2 debuffs + minor heal (`B=8,M=0.6`) on Self/Allies; Holy dmg + KB enemies |
| **Warden** | 5 | `Guardian Bond` | Tether (`16m`) / **Solo: Vow** | `24 MP` | `20.0s` | `0s` / `8.0s` | `0` | `0.00` | `WIS` | Buff | M6: `25%` dmg redirect + `+15% DEF/RES`; **Solo: `+20% DEF/RES`, `+20` Poise, `2.5% HP/s`** |
| **Warden** | 7 | `Divine Sanctuary` *(Ult)* | Ground/PBAoE (`10m` / `6.5m` rad) | `50 MP` | `60.0s` | `0.50s` / `6.0s` (6x) | `10×6` | `0.70/0.75` | `WIS` | Holy | `6` pulses: Heal (`M=0.70`) + `-20%` DR for Self/Allies; Holy dmg (`M=0.75`) + `-20%` Slow enemies |

---

### 3.3 Seven Racial Skills (Slot 6)

| Race | Skill Name (`CONFIRMED`) | Targeting & Range | Res & Cost | CD | Cast / Dur | `B` | `M` | `S` | Elem | Blueprint Effect & M2.2 Mechanics |
|---|---|---|---|---:|---:|---:|---:|---|---|---|
| **Human** | `Human Resolve` | Self | `12 STA` | `24.0s` | `0s` / `5.0s` | `0` | `—` | — | Buff | **`+8%` Outgoing Damage** for `5.0s` (`CONFIRMED` effect) |
| **High Elf** | `Elven Focus` | Self (`8.0s` ready) | `12 MP` | `22.0s` | `0s` / `8.0s` | `0` | `—` | — | Buff | **`-15%` CD on next Class/Ult Skill** (`CONFIRMED` effect); min `1.5s` floor |
| **Dwarf** | `Mountain Stance` | Self | `15 STA` | `25.0s` | `0s` / `4.0s` | `0` | `—` | — | Buff | **`-20%` Incoming Damage** for `4.0s` (`CONFIRMED`) + Knockback Immune; DR cap `65%` |
| **Drakari** | `Dragon Roar` | PBAoE (`5.5m` rad) | `15 STA` | `24.0s` | `0.25s` / `3.0s` | `14` | `1.35` | `max(STR,INT)` | Fire | **AoE Fire DMG + `-30%` Slow `3.0s`** (`CONFIRMED` frame); `25` Poise; gets `+4% Fire` |
| **Beastfolk** | `Predator Instinct` | Self | `15 STA` | `25.0s` | `0s` / `6.0s` | `0` | `—` | — | Buff | **`+12%` CRIT** (`+12.0` flat CRIT, clamped `100%`) for `6.0s` (`CONFIRMED` effect) |
| **Umbrakin** | `Veil of Shadow` | Self Stealth | `15 MP` | `28.0s` | `0s` / `3.5s` | `0` | `—` | — | Shadow | **Short Stealth `3.5s`**; breaks on damage/cast; `+15%` ambush hit; `0.5s` trail |
| **Seraphim** | `Celestial Blessing` | Party Aura (`8.0m`) / **Solo: Self** | `18 MP` | `28.0s` | `0s` / `5.0s` | `18` | `1.25` | `max(WIS,INT)` | Holy | **Party Shield** (floor `15% MaxHP`); **Solo Fallback: Self Shield `1.25x`** |

---

## 4. Detailed Per-Skill Specifications, Counterplay & Paper 1.21.4 VFX/SFX

### 4.1 Vanguard (`STR, VIT, DEF`)

#### `Shield Bash` (Slot 2)
- **Activation & Targeting:** Instant (`0.15s` quick lunge) forward dash (`4.5m` velocity burst, stops on collision) culminating in a `2.5m` radius, `90°` frontal cone slam.
- **Cost & Cooldown:** `15 STA` | `7.0s` CD.
- **Damage & Scaling:** `B = 12.0`, `M = 1.25`, `S = DEF` (Physical). *Design intent:* Rewards tanky `DEF` investment directly.
- **Effects & Combos:** Inflicts **`35` Poise damage** (instant interrupt on most enemy windups) and **`1.2s` Stun/Stagger** (obeys CC DR) + `0.4` block knockback. Primes target for **`Heavy Strike`** (`+25%` bonus damage against Staggered/Stunned targets).
- **Counterplay:** Short `2.5m` impact cone; lateral Dodge during the `0.15s` forward rush avoids both damage and stun.
- **VFX / SFX (Paper 1.21.4):** `Particle.CRIT` + `Particle.BLOCK` (`IRON_BLOCK` dust) arc at impact; `Sound.ITEM_SHIELD_BLOCK` layered with `Sound.ENTITY_IRON_GOLEM_ATTACK` (pitch `1.2`).

#### `Heavy Strike` (Slot 3)
- **Activation & Targeting:** `0.55s` Windup (`-40%` movement speed) -> `3.5m` radius, `110°` frontal cleave.
- **Cost & Cooldown:** `22 STA` | `9.0s` CD.
- **Damage & Scaling:** `B = 18.0`, `M = 2.00` (`2.50` if target is Staggered/Stunned), `S = STR` (Physical).
- **Effects & Combos:** Grants **+25 Temporary Poise (Hyper Armor)** during the `0.55s` windup. Deals `30` Poise damage and applies **Armor Sunder (`-15% DEF` for `5.0s`)**.
- **Counterplay:** Unmistakable `0.55s` telegraph; enemies can walk out of `3.5m`, time a `0.4s` Dodge through the cleave, or break Vanguard's Poise with heavy hits (`> 25 + current Poise`).
- **VFX / SFX:** Windup sparks (`Particle.SMOKE` + `Particle.FLAME` around blade), release crescent (`Particle.SWEEP_ATTACK` × 3 points); `Sound.BLOCK_ANVIL_PLACE` (windup, pitch `1.5`) -> `Sound.ENTITY_PLAYER_ATTACK_STRONG` + `Sound.ENTITY_ZOMBIE_BREAK_WOODEN_DOOR` (pitch `0.7`).

#### `Iron Wall` (Slot 4)
- **Activation & Targeting:** Instant Self-buff + `6.0m` PBAoE Taunt pulse.
- **Cost & Cooldown:** `20 STA` | `16.0s` CD | `5.0s` Duration.
- **Mechanics:** Applies `StatModifierSource.BUFF` granting `+35% DEF`, `+20% RES`, and **Knockback Immunity**. Forces PvE threat/aggro in `6.0m` (MythicMobs M4 hook). Total incoming damage reduction from buffs strictly capped at `65%` (non-Ult).
- **Counterplay:** Vanguard still takes magic/chip damage and can be kited while `Iron Wall` is active (`5.0s`).
- **VFX / SFX:** 12-point rotating iron-white ring (`Particle.END_ROD` / `Particle.WAX_OFF`) around feet on activation + subtle `Particle.ENCHANTED_HIT` aura every `0.5s`; `Sound.BLOCK_ANVIL_LAND` (pitch `0.85`).

#### `Counter Stance` (Slot 5)
- **Activation & Targeting:** Instant defensive guard (`1.5s` Counter-Window, `-50%` move speed). Ignores standard Skill GCD (`0.25s` micro-GCD).
- **Cost & Cooldown:** `15 STA` | `12.0s` CD.
- **Mechanics:** Negates **`75%`** of the **first single incoming direct attack or projectile** during the `1.5s` window (does **not** trigger on ground AoE DoTs). On parry trigger: stance ends immediately, unleashes a `3.5m` PBAoE **Riposte Shockwave** (`B = 16.0`, `M = 1.90`, `S = STR`, Physical, **`40` Poise damage + `1.0s` Stagger** on attacker), and refunds **`+7.5 STA`**.
- **Counterplay:** Clear glowing guard posture; attacker simply pauses swings for `1.5s` or drops a ground AoE (`Flame Burst`, `Rain of Arrows`).
- **VFX / SFX:** Glowing golden/white front shield arc (`Particle.CRIT` + `Particle.TOTEM_OF_UNDYING` sparingly) during window; parry explosion uses `Particle.EXPLOSION` (single) + `Sound.ITEM_SHIELD_BLOCK` + `Sound.BLOCK_BELL_USE` (pitch `1.4`).

#### `Unbreakable` (Slot 7 – Ultimate)
- **Activation & Targeting:** `0.25s` Activation flourish -> `6.0s` Self-Buff + `5.0m` PBAoE Shockwave.
- **Cost & Cooldown:** `40 STA` | `55.0s` CD.
- **Mechanics:**
  - Initial `5.0m` shockwave: `B = 20.0`, `M = 1.60`, `S = STR` (Physical), `35` Poise damage, `2.0` block knockback.
  - Self-Buff (`6.0s`): Grants **Absorb Shield = `25% Max HP + 1.5 × DEF`** (raises global Shield Cap to `100% Max HP` while active), **`-30%` Incoming Damage** (global Ultimate DR cap `75%`), and **Full Poise-Break & Hard-CC Immunity**.
- **Counterplay:** Never grants 100% invulnerability; sustained DPS breaks the Absorb Shield, or enemies disengage for `6.0s` until `Unbreakable` expires.
- **VFX / SFX:** Vertical pillar of golden-iron particles (`Particle.FLAME` + `Particle.END_ROD`, 24 particles) + ground ring (`Particle.CAMPFIRE_COSY_SMOKE`); `Sound.ENTITY_WITHER_SPAWN` (volume `0.6`, pitch `1.3`) + `Sound.ITEM_TOTEM_USE` (pitch `0.9`).

---

### 4.2 Arcanist (`INT, WIS`)

#### `Arcane Bolt` (Slot 2)
- **Activation & Targeting:** `0.20s` quick cast -> Line Projectile (`22.0m` max range, `0.45m` collision radius, speed `28 m/s`).
- **Cost & Cooldown:** `10 MP` | `2.5s` CD.
- **Damage & Scaling:** `B = 12.0`, `M = 1.35`, `S = INT` (Element: `Arcane`, mitigated by `RES`), `12` Poise damage.
- **Combo ("Arcane Resonance"):** Applies **`Arcane Mark` (`4.0s`)** on target. Hitting an Arcane-Marked target with `Flame Burst` or `Frost Nova` consumes the Mark to deal **`+35%` of `Arcane Bolt`'s base hit** as bonus Arcane damage and restore **`+4 MP`** to the Arcanist.
- **Counterplay:** Linear `28 m/s` projectile can be sidestepped or Dodged at mid/long range.
- **VFX / SFX:** Purple-cyan spiral trail (`Particle.WITCH` + `Particle.ELECTRIC_SPARK`, 3 particles/tick); `Sound.ENTITY_EVOKER_CAST_SPELL` (pitch `1.4`) -> `Sound.ENTITY_EXPERIENCE_ORB_PICKUP` (pitch `0.7`) on mark detonation.

#### `Flame Burst` (Slot 3)
- **Activation & Targeting:** `0.45s` Cast Time -> Ground/Entity-aimed Raycast Explosion (`16.0m` cast range, `3.5m` AoE blast radius).
- **Cost & Cooldown:** `20 MP` | `8.0s` CD.
- **Damage & Scaling:** `B = 16.0`, `M = 1.75`, `S = INT` (Element: `Fire`), `18` Poise damage.
- **Status & Combos:** Applies **Burn DoT** (`3` ticks over `3.0s`, total `20%` of initial hit damage). Detonates `Arcane Mark`. If target has **Chill** from `Frost Nova`, consumes Chill for **Thermal Shock (`+20%` instant Fire burst)**.
- **Counterplay:** `0.45s` cast telegraph + warning ring at target coordinate allows Dodge out of the `3.5m` blast.
- **VFX / SFX:** Ground indicator circle (`Particle.FLAME`), detonation burst (`Particle.LAVA` + `Particle.EXPLOSION` × 1); `Sound.ENTITY_BLAZE_SHOOT` (cast) -> `Sound.ENTITY_GENERIC_EXPLODE` (pitch `1.2`, volume `0.7`).

#### `Frost Nova` (Slot 4)
- **Activation & Targeting:** `0.15s` snap cast -> `5.0m` PBAoE Ring centered on Arcanist.
- **Cost & Cooldown:** `18 MP` | `12.0s` CD.
- **Damage & Scaling:** `B = 12.0`, `M = 1.20`, `S = INT` (Element: `Frost`), `20` Poise damage.
- **Effects & Combos:** Applies **`1.25s` Freeze/Root** (subject to CC DR) + **`3.0s` Chill (`-35%` Move Speed)** + light `0.5` block peel push. Detonates `Arcane Mark`; primes target for `Flame Burst` Thermal Shock.
- **Counterplay:** `5.0m` self-centered range; ranged enemies stay outside `5m`, and melee divers can i-frame the snap wave.
- **VFX / SFX:** Expanding frost ring (`Particle.SNOWFLAKE` + `Particle.CLOUD`, 20 points along circumference); `Sound.BLOCK_GLASS_BREAK` (pitch `0.8`) + `Sound.ENTITY_PLAYER_HURT_FREEZE`.

#### `Arcane Shield` (Slot 5)
- **Activation & Targeting:** Instant Self-buff (`0.25s` micro-GCD).
- **Cost & Cooldown:** `22 MP` | `16.0s` CD | `5.0s` Duration.
- **Shield Formula:** `Shield = 25.0 + (1.8 × INT) + (1.2 × WIS)` (capped by `50% Max HP` global shield limit).
- **Effects:** Absorbs incoming damage before HP. When broken by damage or expired naturally, discharges a `3.0m` Arcane pulse (`B = 8.0`, `M = 0.80`, `S = INT`, Arcane, `10` Poise damage + tiny knockback).
- **Counterplay:** Wait `5.0s` for decay or burst through the barrier from outside `3.0m` so the shatter pulse whiffs.
- **VFX / SFX:** Orbiting amethyst barrier sparks (`Particle.ENCHANT` + `Particle.END_ROD`, 8 particles/0.5s); shatter uses `Particle.SPELL_WITCH` burst + `Sound.BLOCK_AMETHYST_BLOCK_CHIME` (break: `Sound.BLOCK_AMETHYST_CLUSTER_BREAK`).

#### `Meteor Fall` (Slot 7 – Ultimate)
- **Activation & Targeting:** `0.90s` Cast Time (`-60%` move speed) -> locks `5.5m` Ground AoE target (`20.0m` range) -> **`0.80s` Meteor Descent Delay** -> Impact + `4.0s` **Scorched Ground** zone.
- **Cost & Cooldown:** `45 MP` | `50.0s` CD.
- **Damage & Scaling:**
  - Impact: `B = 30.0`, `M = 2.85`, `S = INT` (Element: `Fire`), `45` Poise damage + `1.0s` Knockdown/Stun inside `3.0m` inner core.
  - Scorched Ground (`4.0s`, `4` ticks at `1.0s`): `B = 6.0`, `M = 0.40`, `S = INT` (Fire DoT per second).
- **Counterplay:** Total `1.70s` telegraph (`0.90s` cast + `0.80s` descent) with glowing `5.5m` ground perimeter gives enemies clear time to Dodge or sprint out unless locked by `Frost Nova` / `Shield Bash` / `Hunter Trap`.
- **VFX / SFX:** Ground perimeter ring (`Particle.DUST` red-orange + `Particle.FLAME`), falling meteor trail (`Particle.CAMPFIRE_SIGNAL_SMOKE` + `Particle.LAVA` descending from `Y+14`), impact (`Particle.EXPLOSION_EMITTER` × 1); `Sound.ENTITY_ENDER_DRAGON_GROWL` (cast, pitch `1.2`) -> `Sound.ENTITY_FIREWORK_ROCKET_LAUNCH` (descent) -> `Sound.ENTITY_GENERIC_EXPLODE` (pitch `0.6`).

---

### 4.3 Ranger (`DEX, AGI, CRIT`)

#### `Precise Shot` (Slot 2)
- **Activation & Targeting:** `0.50s` Aimed Draw (`-25%` move speed) -> Ultra-fast Line Projectile (`28.0m` range, `0.35m` hit radius, `42 m/s`).
- **Cost & Cooldown:** `14 STA` | `6.0s` CD.
- **Damage & Scaling:** `B = 15.0`, `M = 1.85`, `S = DEX` (Element: `Physical`), `25` Poise damage.
- **Effects & Combos:** Grants **`+25%` bonus CRIT Chance** on this shot (capped at `100%`). Deals **`+20%` damage (`M = 2.22`)** if target is **Snared/Rooted** by `Hunter Trap` or **Exposed**.
- **Counterplay:** `0.50s` bow-draw laser-line cue warns targets; strafing or Dodging perpendicular evades the narrow `0.35m` projectile.
- **VFX / SFX:** Draw glint (`Particle.CRIT`), straight white-gold trajectory trace (`Particle.END_ROD` spaced every `1.0m`); `Sound.ITEM_CROSSBOW_LOADING_END` -> `Sound.ENTITY_ARROW_SHOOT` (pitch `1.35`) + `Sound.ENTITY_ARROW_HIT_PLAYER` on CRIT.

#### `Rapid Volley` (Slot 3)
- **Activation & Targeting:** `0.30s` rapid burst channel firing **`5` arrows** in a `35°` horizontal fan (`14.0m` range, slight arc spread).
- **Cost & Cooldown:** `18 STA` | `9.0s` CD.
- **Damage & Scaling:** Per arrow: `B = 5.0`, `M = 0.55`, `S = DEX` (Physical), `5` Poise damage per arrow (`25` max if all 5 connect at close-mid range).
- **Effects:** Each arrow rolls CRIT independently; excels at shredding large Boss hitboxes or punishing melee divers who close within `6m` (where 4–5 arrows overlap).
- **Counterplay:** Spread widens rapidly past `10m` (only 1–2 arrows hit a human-sized target at `12–14m`), and Vanguard `Counter Stance` / `Iron Wall` mitigates multi-hit Physical pressure.
- **VFX / SFX:** 5 rapid `Particle.CRIT` arrow trails; 5 staggered `Sound.ENTITY_ARROW_SHOOT` (pitch `1.1` → `1.5`, `1 tick` apart).

#### `Hunter Trap` (Slot 4)
- **Activation & Targeting:** Instant lob (`8.0m` throw range) -> places ground trap (`0.60s` arming delay, `20.0s` lifespan, `1.8m` trigger radius). **Max `1` active trap per Ranger** (deploying a new trap removes the previous one).
- **Cost & Cooldown:** `15 STA` | `14.0s` CD.
- **Damage & Scaling:** `B = 10.0`, `M = 1.10`, `S = DEX` (Physical), `20` Poise damage.
- **Effects & Combos:** Snaps shut on first enemy entering `1.8m`, applying **`1.8s` Root/Snare** (CC DR applies) and **`4.0s` Exposed (`+15%` incoming CRIT DMG taken)** — directly amplifying `Precise Shot` and `Rain of Arrows`.
- **Counterplay:** `0.60s` arming delay prevents dropping it directly on top of a target for instant zero-counterplay root; trap emits a subtle visible metallic ring on the ground (`1.8m` radius) so observant enemies can skirt or Dodge-trigger it cleanly.
- **VFX / SFX:** Ground trap ring (`Particle.CRIT` + `Particle.SMOKE` low-profile), snap (`Particle.BLOCK` iron + `Particle.DAMAGE_INDICATOR`); `Sound.BLOCK_IRON_TRAPDOOR_CLOSE` + `Sound.ENTITY_EVOKER_FANGS_ATTACK` (pitch `1.3`).

#### `Shadow Step` (Slot 5)
- **Activation & Targeting:** Instant directional blink (`8.0m` along horizontal/look direction, raycast-clamped 0.5m before solid blocks — **zero wall-clipping!**). Leaves an afterimage at origin (`0.25s` micro-GCD).
- **Cost & Cooldown:** `16 STA` | `11.0s` CD.
- **Effects & I-frames:** Grants **`0.25s` (`5 ticks`) blink-phase grace** (strictly shorter than Dodge's `0.4s`), **`+30%` Movement Speed for `2.0s`**, and empowers the next Basic Attack or `Precise Shot` within `4.0s` with **`+25%` damage (`M × 1.25`)**.
- **Anti-Exploit Guardrails:** Raycast checks full `Player` bounding-box clearance (`1.8m` height) along the path; never teleports vertically into ceilings or across closed dungeon gates/WorldGuard barriers.
- **VFX / SFX:** Origin/destination burst (`Particle.LARGE_SMOKE` + `Particle.PORTAL`, 12 particles); `Sound.ENTITY_ENDERMAN_TELEPORT` (volume `0.7`, pitch `1.4`).

#### `Rain of Arrows` (Slot 7 – Ultimate)
- **Activation & Targeting:** `0.50s` skyward shot windup -> locks `5.5m` Ground AoE (`22.0m` range) -> **`0.50s` initial descent** -> **`3.5s` Arrow Storm** (`7` waves every `0.50s`).
- **Cost & Cooldown:** `35 STA` | `50.0s` CD.
- **Damage & Scaling:** Per wave: `B = 7.0`, `M = 0.65`, `S = DEX` (Physical), `6` Poise damage per wave. Total theoretical `7` waves = `4.55 × B_7` (`49` base × `0.65` ≈ `31.85` effective base if target stands inside all 7 waves).
- **Effects:** Applies **`-25%` Slow** while standing inside the `5.5m` zone; each wave rolls CRIT independently.
- **Counterplay:** Initial `1.0s` total warning (`0.5s` windup + `0.5s` fall) plus persistent perimeter ring lets mobile targets escape after 1–2 waves unless pinned via `Hunter Trap` / team CC.
- **VFX / SFX:** Perimeter ring (`Particle.WHITE_ASH` + `Particle.CRIT`), falling streaks from `Y+10` (`Particle.CRIT` downward velocity vectors, capped at 10 particles/wave for client FPS); `Sound.ENTITY_ARROW_SHOOT` + `Sound.ENTITY_ARROW_HIT` (soft rhythmic volley every `0.5s`).

---

### 4.4 Warden (`WIS, VIT, RES`)

*(All solo/no-party behaviors are explicitly covered in Section 5 below.)*

#### `Healing Light` (Slot 2)
- **Activation & Targeting:** `0.40s` Cast Time -> Raycast/Cone (`16.0m` range, `2.5m` forgiveness cone) preferring injured party ally (M6); **M2.2 Solo Fallback -> Self**.
- **Cost & Cooldown:** `15 MP` | `5.0s` CD.
- **Heal Formula:** `Heal = B × (1 + WIS × R) × M`, where `B = 18.0`, `M = 1.40`, `S = WIS`. (In M6 ally-heal mode, also heals Warden for `25%` of the amount; in M2.2 Solo mode, heals Warden for `100%`).
- **Counterplay:** `0.40s` cast time can be Poise-broken by aggressive rushers.
- **VFX / SFX:** Golden beam/bloom on recipient (`Particle.HEART` × 3 + `Particle.HAPPY_VILLAGER` / `END_ROD`); `Sound.BLOCK_AMETHYST_BLOCK_RESONATE` + `Sound.ENTITY_PLAYER_LEVELUP` (pitch `1.8`, volume `0.4`).

#### `Sacred Shield` (Slot 3)
- **Activation & Targeting:** Instant (`0.0s` cast) -> Ally-targeted (`16.0m` range, M6) or **M2.2 Solo Fallback -> Self**.
- **Cost & Cooldown:** `20 MP` | `10.0s` CD | `5.0s` Duration.
- **Shield Formula:** `Shield = B × (1 + WIS × R) × M`, where `B = 22.0`, `M = 1.30`, `S = WIS` (subject to global `50% Max HP` Shield Cap; same-source recast refreshes without stacking).
- **Counterplay:** `5.0s` duration decays if attacker holds burst or focuses an unshielded target.
- **VFX / SFX:** Golden octagonal aura burst (`Particle.GLOW` + `Particle.TOTEM_OF_UNDYING`, 12 particles); `Sound.BLOCK_BEACON_ACTIVATE` (pitch `1.6`, volume `0.6`).

#### `Purifying Wave` (Slot 4)
- **Activation & Targeting:** Instant `6.0m` PBAoE centered on Warden.
- **Cost & Cooldown:** `22 MP` | `14.0s` CD.
- **Effects & Scaling:**
  - **Enemies in `6.0m`:** `B = 14.0`, `M = 1.30`, `S = WIS` (Element: `Holy`, mitigated by `RES`), `25` Poise damage + `1.2` block knockback.
  - **Self (M2.2 Solo) & Party Allies in `6.0m` (M6):** Cleanses up to **`2` active negative Status Effects** (Burn, Bleed, Poison, Chill/Slow, Armor Sunder), grants **`1.5s` Debuff Immunity**, and applies minor heal (`B = 8.0`, `M = 0.60`, `S = WIS`).
- **Counterplay:** `14.0s` CD creates a clear punish window for DoT/CC builds immediately after `Purifying Wave` is spent.
- **VFX / SFX:** Expanding white-gold horizontal shockwave (`Particle.END_ROD` + `Particle.CLOUD`, 24 points); `Sound.ENTITY_ILLUSIONER_CAST_SPELL` (pitch `1.3`) + `Sound.BLOCK_BELL_RESONATE`.

#### `Guardian Bond` (Slot 5)
- **Activation & Targeting:** Instant (`16.0m` ally target in M6; **M2.2 Solo Fallback -> Self-Bastion "Solitary Vow"**).
- **Cost & Cooldown:** `24 MP` | `20.0s` CD | `8.0s` Duration.
- **Mechanics:**
  - **M6 Party:** Tethers Warden to target ally (`20.0m` break leash) for `8.0s`; redirects `25%` of ally's incoming post-mitigation damage to Warden (stops redirecting if Warden falls `< 15% HP`) and grants both `+15% DEF` & `+15% RES`.
  - **M2.2 Solo Fallback:** Activates **Solitary Vow** on Self for `8.0s`: grants **`+20% DEF` & `+20% RES`**, **`+20` temporary Max & Current Poise**, restores **`2.5% Max HP/s`** (`8` ticks), and empowers next `Healing Light` by `+20%`.
- **Counterplay:** In M6, focus-fire Warden directly or push >`20m` to snap the tether; in Solo, kite out the `8.0s` defensive window.
- **VFX / SFX:** M6: golden particle tether (`Particle.END_ROD`) between Warden and ally; Solo: orbiting golden shield runes (`Particle.TOTEM_OF_UNDYING` / `ENCHANT`); `Sound.BLOCK_CONDUIT_ACTIVATE` (pitch `1.2`).

#### `Divine Sanctuary` (Slot 7 – Ultimate)
- **Activation & Targeting:** `0.50s` Cast Time -> Consecrated Ground Zone (`10.0m` cast range, `6.5m` radius, `6.0s` duration, `6` pulses at `1.0s`).
- **Cost & Cooldown:** `50 MP` | `60.0s` CD.
- **Mechanics per `1.0s` pulse (`6` pulses):**
  - **Self (M2.2 Solo) & Party Allies inside (M6):** Heals `B = 10.0`, `M = 0.70`, `S = WIS` per pulse + grants **`-20%` Incoming Damage** (counted in global DR cap) and **Knockback Immunity** while standing inside.
  - **Enemies inside:** Deals `B = 10.0`, `M = 0.75`, `S = WIS` (Element: `Holy`) per pulse + **`-20%` Slow**.
- **Counterplay:** Stationary `6.5m` zone; enemies simply disengage out of the glowing circle for `6.0s` or Poise-break the `0.50s` invocation.
- **VFX / SFX:** Ground perimeter ring (`Particle.END_ROD` + `Particle.TOTEM_OF_UNDYING`, 24 static ring particles refreshed every `0.5s`) + gentle rising light motes (`Particle.GLOW`); `Sound.BLOCK_BEACON_POWER_SELECT` + `Sound.UI_TOAST_CHALLENGE_COMPLETE` (softened volume `0.5`).

---

### 4.5 Seven Racial Skills (Slot 6)

1. **`Human Resolve` (Human):**
   - `12 STA` | `24.0s` CD | Instant Self-Buff (`5.0s`).
   - Grants **`+8%` Outgoing Damage** (`CONFIRMED` Blueprint spec) applied as a clean final `+0.08` offensive modifier across Basic Attacks and Skills.
   - *Counterplay:* `5.0s` burst window; clearly signaled by golden aura.
   - *VFX / SFX:* `Particle.FLAME` + `Particle.CRIT` brief burst (10 particles); `Sound.ENTITY_PLAYER_ATTACK_CRIT` + `Sound.ITEM_TRIDENT_RETURN` (pitch `1.3`).
2. **`Elven Focus` (High Elf):**
   - `12 MP` | `22.0s` CD | Instant Self-Buff (`8.0s` ready window; `0.25s` micro-GCD).
   - Reduces the cooldown of the **next Class Skill (Slots 2–5) or Ultimate (Slot 7)** cast within `8.0s` by **`15%`** (`CONFIRMED` Blueprint spec), floored at `1.5s`. Cannot trigger on Slot 1, Dodge, or itself.
   - *Counterplay:* `22.0s` CD prevents rapid back-to-back Ultimate loops (`50s -> 42.5s`, then `Elven Focus` itself is on `22s` CD!).
   - *VFX / SFX:* `Particle.ENCHANT` + `Particle.END_ROD` swirl around hands; `Sound.BLOCK_AMETHYST_BLOCK_CHIME` (pitch `1.5`).
3. **`Mountain Stance` (Dwarf):**
   - `15 STA` | `25.0s` CD | Instant Self-Buff (`4.0s`).
   - Reduces all incoming damage by **`20%`** for `4.0s` (`CONFIRMED` Blueprint spec; obeys global `65%` non-Ult / `75%` Ult DR cap) and grants **Knockback Immunity** for `4.0s`.
   - *Counterplay:* `4.0s` window; Dwarf's passive slight move-speed reduction makes kiting out `Mountain Stance` effective.
   - *VFX / SFX:* `Particle.BLOCK` (`STONE`) ring around feet + `Particle.WAX_OFF` shimmer; `Sound.BLOCK_STONE_PLACE` + `Sound.BLOCK_ANVIL_LAND` (pitch `0.7`, volume `0.6`).
4. **`Dragon Roar` (Drakari):**
   - `15 STA` | `24.0s` CD | `0.25s` windup -> `5.5m` PBAoE centered on Drakari.
   - `B = 14.0`, `M = 1.35`, `S = max(STR, INT)` (Element: `Fire` — benefits from Drakari's `+4% Fire DMG` passive!), `25` Poise damage + **`-30%` Move Speed Slow for `3.0s`** (`CONFIRMED` qualitative Blueprint spec: AoE damage + slow).
   - *Counterplay:* `0.25s` inhale roar cue + `5.5m` close radius can be Dodged or out-ranged.
   - *VFX / SFX:* Expanding `5.5m` flame/ash shockwave (`Particle.FLAME` + `Particle.SMOKE`, 20 particles); `Sound.ENTITY_ENDER_DRAGON_GROWL` (volume `0.65`, pitch `1.35`).
5. **`Predator Instinct` (Beastfolk):**
   - `15 STA` | `25.0s` CD | Instant Self-Buff (`6.0s`).
   - Grants **`+12.0` flat `CRIT`** (`+12%` crit chance, clamped to `100.0%` per `StatType.CRIT` bounds) for `6.0s` (`CONFIRMED` Blueprint spec) via `StatModifierSource.BUFF`.
   - *Counterplay:* `6.0s` offensive steroid; defensive stances (`Counter Stance`, `Iron Wall`, `Mountain Stance`) blunt the crit spike.
   - *VFX / SFX:* Crimson-gold eye/claw flash (`Particle.DAMAGE_INDICATOR` + `Particle.CRIT` brief burst); `Sound.ENTITY_WOLF_GROWL` (pitch `1.1`).
6. **`Veil of Shadow` (Umbrakin):**
   - `15 MP` | `28.0s` CD | Instant Self-Stealth (`3.5s` Duration; `0.25s` micro-GCD).
   - Grants **Stealth** (`INVISIBILITY` + hidden armor/weapon visuals; clears/suppresses normal PvE mob aggro; Bosses in M4 may retain true-sight or loose tracking). **Immediately breaks** upon dealing damage, casting any offensive/targeted skill, or taking direct hit damage. Attacking out of `Veil of Shadow` grants **`+15%` Ambush Bonus Damage** on that single breaking hit.
   - *Counterplay:* Emits a subtle `Particle.SMOKE` wisp at player feet every `0.5s` visible within `6m`; any AoE hit (`Frost Nova`, `Purifying Wave`, `Dragon Roar`) instantly breaks stealth; `3.5s` short ceiling + `28s` CD prevents permanent invisibility kiting.
   - *VFX / SFX:* Activation smoke burst (`Particle.LARGE_SMOKE` + `Particle.SQUID_INK`); `Sound.ENTITY_PHANTOM_FLAP` (pitch `0.7`) + `Sound.BLOCK_FIRE_EXTINGUISH` (volume `0.4`).
7. **`Celestial Blessing` (Seraphim):**
   - `18 MP` | `28.0s` CD | Instant Aura (`8.0m` radius around Seraphim, `5.0s` Shield Duration).
   - Shield Value: `Shield = max(B × (1 + S × R) × M, 0.15 × CasterMaxHP)`, where `B = 18.0`, `M = 1.25`, `S = max(WIS, INT)` (`15% MaxHP` floor guarantees usefulness for Seraphim Vanguard/Ranger!). Obeys `50% Max HP` global Shield Cap.
   - **M2.2 Solo Fallback -> Self Shield (`1.25x` solo bolster).**
   - *Counterplay:* `28.0s` CD; burst pressure breaks the `5.0s` shield or forces a retreat.
   - *VFX / SFX:* Feathered light ring (`Particle.END_ROD` + `Particle.CLOUD`, 16 particles); `Sound.ENTITY_ALLAY_AMBIENT_WITH_ITEM` + `Sound.BLOCK_AMETHYST_BLOCK_RESONATE` (pitch `1.4`).

---

## 5. Explicit M2.2 Solo / No-Party Fallback Matrix (Pre-M6 `PartyManager`)

In Milestone 2.2, `PartyManager` (Milestone 6) does not exist yet. To ensure **Warden** and **Seraphim** are 100% functional, engaging, and bug-free in solo play and M2.2 testing without touching M6 dependencies, `SkillTargetResolver` checks `PartyService.isPartyAvailable()` (returns `false` in M2.2):

| Skill | Class / Race | M6 Party Behavior (Future Hook) | M2.2 Solo / No-Party Fallback (`MANDATORY`) | Transition Rule when M6 Lands |
|---|---|---|---|---|
| `Healing Light` | Warden (Slot 2) | Raycast/cone `16m` prioritizes injured Party ally (`100%` heal) + `25%` self-heal | Heals **Self (`Caster`) for `100%`** of heal amount | Automatically checks ally target first; falls back to Self if solo or no ally in aim |
| `Sacred Shield` | Warden (Slot 3) | Applies Absorb Shield to targeted Party ally (`16m`) | Applies Absorb Shield (`100%`) to **Self (`Caster`)** | Same: ally in crosshair if in party, else Self |
| `Purifying Wave` | Warden (Slot 4) | `6.0m` PBAoE: Cleanses + minor heals Self & nearby Party allies; damages/knocks back enemies | Cleanses `2` debuffs + `1.5s` immunity + minor heal on **Self**, and **full Holy AoE damage + knockback** to nearby enemies | Zero behavior loss; M6 simply adds nearby party members to the friendly list |
| `Guardian Bond` | Warden (Slot 5) | `16m` Tether to Party ally (`8.0s`): redirects `25%` damage to Warden + `+15% DEF/RES` both | **Solitary Vow (`Self`, `8.0s`):** `+20% DEF`, `+20% RES`, `+20` Poise, `2.5% Max HP/s` regen, `+20%` next `Healing Light` | If `partyAlliesInRange == 0` (always true in M2.2) or no ally targeted, triggers Solitary Vow |
| `Divine Sanctuary` | Warden (Slot 7) | `6.5m` Zone (`6.0s`): Heals & grants `-20%` DR to Party allies inside; Holy dmg + Slow to enemies | Heals & grants `-20%` DR + Knockback Immune to **Self**, and deals full pulsing **Holy AoE dmg + Slow** to enemies | M6 simply extends friendly zone ticks to party members inside the `6.5m` circle |
| `Celestial Blessing` | Seraphim (Slot 6) | Grants Absorb Shield to Self + up to 4 Party allies in `8.0m` | Grants Absorb Shield to **Self with `1.25x` Solo Bolster** (`+25%` stronger shield when `affectedAllies == 0`) | Automatic: checks `nearbyPartyAllies.isEmpty()` -> applies `1.25x` to Self; if `>= 1` ally -> `1.0x` to group |

**PvP Safety Rule (`PENDING_OWNER`):** Until the Project Owner defines Open-World / Duel PvP rules, friendly AoE skills (`Purifying Wave`, `Divine Sanctuary`, `Celestial Blessing`) **must never heal or shield non-party hostile/neutral players**, and offensive AoE skills (`Dragon Roar`, `Flame Burst`, `Meteor Fall`, `Rain of Arrows`) should check a central `CombatTargetPolicy.canHarm(caster, target)` hook (defaulting to PvE-safe: mobs/MythicMobs targetable; PvP gated by config flag `pvp.enabled: false` until Owner specifies Duel/Arena rules).

---

## 6. Architecture & Config Integration Notes (`combat/` & `config/skills.yml`)

### 6.1 Proposed Package Contracts (`com.ashenrealms.rpg.combat`)
1. `SkillDefinition` (immutable record loaded from `config/skills.yml`): `id`, `displayName`, `ownerType` (CLASS/RACE/BASIC), `ownerId`, `slot`, `material`, `customModelData`, `targetingType`, `range`, `radius`, `angleDegrees`, `resourceType`, `cost`, `cooldownSeconds`, `gcdSeconds`, `castTimeSeconds`, `durationSeconds`, `basePower` (`B`), `multiplier` (`M`), `scalingStat` (`S`), `element`, `poiseDamage`, `statusEffects`.
2. `SkillManager`: Loads `config/skills.yml`, maps `(PlayerClass, Race)` -> Hotbar Slots 1–7, builds PDC-tagged `ItemStack` icons using `ItemBuilder` + `UseCooldownComponent`, and cleans up transient cast/stealth/bond state on `PlayerQuitEvent`.
3. `SkillExecutor`: Runs all pre-cast guards (Main Thread check, not Dead/Staggered/Dodging/Casting, `CooldownManager`, `ElvenFocus`, `ResourceManager`), schedules windup `CastSession` with Poise-break interrupt hook, calls `DamageCalculator`, applies shields/status/VFX/SFX.
4. `CooldownManager`: Thread-safe `ConcurrentHashMap<UUID, Map<String, Long>>` using `System.nanoTime()`, preserving unexpired cooldowns across relogs, enforcing `0.50s` / `0.25s` GCD and `Elven Focus` `-15%` next-skill reduction with `1.5s` minimum floor.

### 6.2 Technical Risks Flagged for Council Review
1. **`CharacterResources.consume(type, amount)` (`CharacterResources.java` L118):** Rejects `amount <= 0.0` with `INVALID_AMOUNT` and returns `INSUFFICIENT_RESOURCE` without partial-draining if `amount > current`. `SkillExecutor` and `Poise` logic **must** guard `cost > 0` and clamp Poise drain to `Math.min(poiseDmg, currentPoise)`.
2. **Hotbar Re-sync on Reload / Class Select:** `SkillManager.syncHotbar(Player)` must run strictly on Paper Main Thread (avoiding the `G1` async worker issue seen in `PlayerConnectionListener.completeJoinAsync`).
3. **Particle / Display Entity Budget:** All VFX use lightweight Paper `world.spawnParticle(...)` with explicit per-cast caps (`<= 25` particles per burst, `<= 10` per tick for zones) and **zero persistent `ArmorStand`/`BlockDisplay` entities** without strict `remove()` on chunk unload / plugin disable (`onDisable()`).
