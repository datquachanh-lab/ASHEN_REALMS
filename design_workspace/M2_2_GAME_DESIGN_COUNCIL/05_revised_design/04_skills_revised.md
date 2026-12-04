# 04 – REVISED SKILL MECHANICS & EXECUTION SPECIFICATION (M2.2)
**Document ID:** `04_skills_revised.md`  
**Author:** Agent 04 – Skill Designer (`skill-designer`)  
**Phase:** Phase 5 – Revised Design & Final Council Synchronization  
**Synchronized With:** Phase 3 Locked Rulings (`DEC-01`–`DEC-09`), Phase 4 V2 Tuned Run (`P5-01`–`P5-06`, `#32`/`#34`/`#35`), `skill_balance_calculated.csv` (93 rows), `balance_model.py`, and QA Guardrails `G-01`–`G-15`.

> **Epistemic Status Legend:**
> - `CONFIRMED`: Frozen in M2.1 baseline (`MILESTONE_2_1_BASELINE_FREEZE.md`) or explicitly mandated in `MASTER_BLUEPRINT.md`.
> - `PROPOSED`: Council-locked M2.2 specification awaiting Project Owner final sign-off for implementation.
> - `PENDING_OWNER`: Explicit policy/option choice requiring Project Owner decision.
> - `Calculated`: Deterministic output from `balance_model.py` (`skill_balance_calculated.csv`). *No live Paper 1.21.4 runtime simulation was executed.*

---

## 1. Revised Skill Execution Architecture & Hotbar UX

### 1.1 Hotbar 1–7 Binding & Pre-Class Tutorial State
Per `MASTER_BLUEPRINT.md` (II.2, `CONFIRMED` framework) and `config.yml` (`require-tutorial-for-class: true`):

| Bukkit Index | UI Slot | Bound Function | Activation | Pre-Class Tutorial State (`hasRace() && !hasPlayerClass()`) |
|---:|---:|---|---|---|
| `0` | **Slot 1** | **Primary Weapon** | **Left-Click Only** | Protected Tutorial Initiate Blade (`B_weapon`, `STR`, `1.00s` base) |
| `1`–`4` | **Slots 2–5** | **Class Skills 1–4** | **Right-Click** | Locked placeholder icons (`ashenrpg:skill_locked = true`) |
| `5` | **Slot 6** | **Racial Skill** | **Right-Click** | **Unlocked immediately** after Race selection |
| `6` | **Slot 7** | **Class Ultimate** | **Right-Click** | Locked placeholder icon (`ashenrpg:skill_locked = true`) |
| `7`–`8` | **Slots 8–9** | **Utility / Consumables** | Vanilla / Item | Unlocked for normal player inventory usage |

- **Safe Item Evacuation (`G-01`):** Before `SkillManager.syncHotbar(Player)` populates Slots 1–7 on join or `selectClass(...)`, any non-skill items currently occupying Slots 1–7 are safely evacuated to empty backpack slots (or dropped/stashed if full — **never deleted**).
- **Pre-Race Lock (`G-14`):** If `!data.hasRace()`, all combat, Dodge, and skill casting are locked (`PlayerConnectionListener` opens Race GUI).

### 1.2 Unified Left-Click Slot 1 & Right-Click Slots 2–7 (`DEC-02`, `P5-01`, `G-05`)
1. **Slot 1 Unification (Left-Click Only, `0` Resource Cost):**
   - **All 4 Classes** execute Slot 1 Basic Attacks via **Left-Click** (`PlayerInteractEvent` `LEFT_CLICK_AIR` / `LEFT_CLICK_BLOCK` + `EntityDamageByEntityEvent` intercepted and Vanilla damage cancelled).
   - **No Vanilla Bow Draw (`Ranger`) & Zero Arrow Consumption:** Ranger `Quick Arrow Shot` fires an AshenRPG projectile/raycast immediately on Left-Click; `RIGHT_CLICK_*` Vanilla bow drawing on Slot 1 is cancelled.
   - **Caster/Support Basic Attacks (`Arcanist`, `Warden`):** `Arcanist` fires `12.0m` `ARCANE` Focus Bolt; `Warden` strikes in `3.5m` melee (`WIS`, `HOLY/MAGICAL`) restoring **`+3 MP` on hit (`1.5s` ICD)**. `Vanguard`, `Arcanist`, and `Ranger` Slot 1 restore **`0` MP/STA**.
   - **Server-Side Anti-Macro Rate Gate (`G-05`):** Enforced per-UUID via monotonic `CombatClock` (`nextBasicAttackNano`), **never trusting Vanilla swing cooldown alone**:
     $$\text{AttackInterval}(AGI) = \max\!\left(0.60,\; \frac{\text{BaseInterval}}{1 + \frac{0.45 \times AGI}{AGI + 150}}\right)$$
     where `BaseInterval` = `1.00s` (Vanguard) / `0.95s` (Arcanist, Warden) / `0.90s` (Ranger).
   - **M2.2 Level-Clamped Weapon Tier `B` (`P5-01`, `G-05`):** Unarmed = `6.0`; Tier 1 (Lv 1–4) = `10.0`; Tier 2 (Lv 5–16) = `13.0`; Tier 3 (Lv 17–30) = `18.0`; Tier 4 (Lv 31–44) = `24.0`; Tier 5 (Lv 45–50+) = `30.0`. Capped by player level in M2.2 to prevent Lv 1 Netherite smuggling.
2. **Slots 2–7 Activation (Right-Click Only):**
   - Both `PlayerInteractEvent` (`RIGHT_CLICK_AIR`/`RIGHT_CLICK_BLOCK`, `EquipmentSlot.HAND` only) and `PlayerInteractEntityEvent` (`HAND` only) cancel Vanilla item/block behavior (`DENY`) and route to `SkillExecutor`, guarded by a `1-tick (50 ms)` input deduplication lock.
   - Left-Click on Slots 2–7 cancels `EntityDamageByEntityEvent` and `BlockBreakEvent` (zero Vanilla fist damage or griefing).
   - **Vanilla Combat Isolation (`G-03`, `G-05`):** Cancel Vanilla `noDamageTicks` suppression on RPG hits, Vanilla armor/Protection, enchantments, jump-crits, Strength/Regen/Resistance potions, Golden Apple absorption, and `EntityResurrectEvent` (Totem of Undying).
   - **Optional Quick-Cast (`PENDING_OWNER`):** Select Slot 2–7 + Right-Click is the locked M2.2 baseline; `/ashen quickcast` toggle reserved as optional UX enhancement.

### 1.3 Soulslike Dodge (`F` / Double-`Shift`) & Windup Conflict Resolution (`DEC-08`, `G-02`, `G-04`)
- **Input Binding:** `F` (`PlayerSwapHandItemsEvent`, always cancelled) = **Primary Dodge**; Double-Tap `Shift` (`PlayerToggleSneakEvent`, rising edges within `300ms`) = **Secondary Dodge** (configurable `/ashen dodge <f|double-shift|both>`). Single-hold `Shift` remains safe Vanilla crouch.
- **Offhand Shield Protection:** Disable Vanilla offhand shield blocking (`EquipmentSlot.OFF_HAND` cancelled) so `Slot 40` visuals never block Slots 2–7 Right-Click casts.
- **Dodge Mechanics (`CombatClock` `System.nanoTime()`):**
  - Cost: **`25.0 STA`** (`22.5 STA` for Umbrakin Option B, `DEC-07`); Base CD **`1.20s`** (AGI floor **`1.10s`**); i-frames **`0.40s` (`8 ticks` equivalent on monotonic `CombatClock`)**; XZ-only horizontal vector (preserves `fallDistance`, coyote `<= 0.10s`, rejects air/ladder/vehicle, excludes `FALL`/`VOID`/`DROWNING`/`SUFFOCATION`/`UNBLOCKABLE_WIPE`).
  - **Full `0.40s` Post-Dodge Cast Lockout:** Rejects all skill casts and basic attacks during the `0.40s` i-frame window (eliminates invulnerable AoE casting).
  - **Dodge-Cancel During Cast Windup (`DEC-08`):** Pressing Dodge during an active windup immediately cancels the cast (`0` skill resource/CD spent), **strips all windup Hyper-Armor**, and applies a **`1.50s` cancel mini-cooldown** on that skill (prevents VFX/Hyper-Armor spam).

### 1.4 Soulbound Hotbar Protection & Paper 1.21.4 Cooldown Sync (`G-01`)
- **Authoritative Check:** `SkillExecutor` authorizes strictly by `(CharacterData, slotIndex)` — **never** trusting item PDC alone.
- **PDC Keys (via `ItemBuilder`):** `ashenrpg:protected` (`BYTE 1`), `ashenrpg:skill_icon` (`BYTE 1`), `ashenrpg:skill_id` (`STRING`), `ashenrpg:hotbar_slot` (`INT 1..6`), `ashenrpg:owner_uuid` (`STRING`).
- **Event Locks:** Cancel `PlayerDropItemEvent`, `InventoryClickEvent` (`NUMBER_KEY` `0..6`, `SHIFT_CLICK`, `SWAP_OFFHAND`), `InventoryDragEvent`, `PlayerSwapHandItemsEvent`, `PrepareItemCraftEvent`, `InventoryMoveItemEvent`, `PlayerArmorStandManipulateEvent`, and strip `ashenrpg:skill_icon` from `PlayerDeathEvent#getDrops()` (re-sync on `PlayerRespawnEvent` on Main Thread).
- **Paper 1.21.4 Visual Cooldowns:** Assign distinct per-skill `UseCooldownComponent` (`setCooldownGroup(NamespacedKey)` -> `ashenrpg:skill_<id>`) alongside throttled ActionBar HUD (`♥ HP (+🛡) | ✦ MP | ⚡ STA | ⛨ POISE`) dispatched strictly on Main Thread (`G-13`).

### 1.5 `CooldownManager`, `POISE` Interrupts & Global Stacking Guardrails (`G-04`, `G-06`, `G-07`, `G-09`, `G-10`, `G-14`)
- **Single Monotonic Clock (`G-04`):** All cooldowns, i-frames, buffs, shields, DoTs, ICDs, and CC DR windows use `CombatClock` (`System.nanoTime()`).
- **GCD:** **`0.50s`** standard Skill GCD; **`0.25s`** micro-GCD (ignores standard GCD) for `Counter Stance`, `Arcane Shield`, `Elven Focus`, `Mountain Stance`, `Predator Instinct`, `Veil of Shadow`, `Human Resolve`.
- **Relog & Death Persistence (`G-14`, Schema v2 Compatible):** `CooldownManager` stores `expiresAtNano` in a bounded RAM `ConcurrentHashMap<UUID, Map<String, Long>>` **retained across `PlayerQuitEvent`** (lazy/periodic expiry pruning prevents relog Ultimate resets without Schema v3). On Death, cooldowns **`> 15.0s`** are preserved; `<= 15.0s` reset. Transient states (windup, `Counter Stance`, `Guardian Bond`, `Elven Focus`, `Veil of Shadow`) clean up on quit/death.
- **`Elven Focus` & Global CDR Cap (`G-06`):** `10 MP` base, `22.0s` CD starting **on consumption or `8.0s` expiry**, consumes atomically at **cast completion** of next Class Skill (Slots 2–5) or Ultimate (Slot 7, shave hard-capped at **`-4.0s` max**). Excludes Slot 1, Dodge, and self. Global multiplicative CDR cap = **`35%`** (`>= 65%` base CD remaining, hard floor `>= 1.5s` for skills / `>= 0.5s` global action floor).
- **`POISE` Interrupts & `CLAMP_CURRENT` Safety (`G-10`, `CharacterResources.java` L118–124):**
  - `SkillExecutor` **skips** `ResourceManager.consume(...)` when `cost <= 0.0` (avoids `INVALID_AMOUNT`), and drains Poise via `consume(uuid, POISE, Math.min(poiseDmg, currentPoise))`.
  - Hyper-Armor uses transient **`50%` Poise Damage Reduction** (never mutates `MaxPoise` under `CLAMP_CURRENT`).
  - Poise Break (`POISE == 0`) interrupts active cast -> **`1.0s` Stagger** (`50%` fizzle resource + `2.0s` fizzle CD) -> immediately resets `POISE` to **`100% MaxPoise`** with **`2.5s` (`>= 2.5s`) Poise-Break Immunity**.
- **Global Defensive & CC Caps (`G-07`, `G-09`, `G-10`, `G-11`):**
  - **Multiplicative Buff-DR Cap:** `65%` Non-Ult / `75%` Ult (`1 - ∏(1 - DR_i)`), combined Armor `C * BuffDR` hard floor **`0.12`** (`88%` max total DR).
  - **Unified Shield Cap:** **`45% MaxHP`** universally (**NO `100%` Unbreakable override**); same-source recast sets `max(old, new)`; drains shortest-remaining-duration first.
  - **Merged CC DR (`12.0s` window):** `HARD_CC` (Stun/Silence) + `ROOT` share ONE DR bucket (`100% -> 50% -> 25% -> IMMUNE`). Bosses convert Hard-CC/Root/KB into **Poise damage** (`Shield Bash` cast-interrupt still fires on non-Boss mobs even at Stun DR immune!). `SLOW` is **strongest-wins** (non-additive), capped at **`<= 50%`** (`<= 30%` on Bosses).

---

## 2. Synchronized Scaling & Resource Formulas (`DEC-01`–`DEC-09`, `P5-01`–`P5-06`)

All values in Section 3 match `balance_model.py` V2 and `skill_balance_calculated.csv` bit-for-bit:

- **Damage Formula:** $\text{FinalDamage} = \max\!\big(1.0,\; B_{\text{eff}} \times (1 + S \times 0.025) \times M \times C \times E_{\text{elem}} \times K_{\text{crit}} \times D_{\text{mod}}\big)$, where $C = \max(0.20, 150 / (150 + A_{\text{eff}}))$, $K_{\text{crit}} = 1.50$ (`1.47` Seraphim), and `% Damage Bonus` buffs (`Human Resolve`, `Thermal Shatter`, `Precise Shot vs Trapped`) sum additively in `D_mod` (`G-11`).
- **Level Scaling of `B` & `Poise`:**
  - Damage Skills: $B_{\text{dmg}}(L) = \text{base\_b} \times (1 + 0.05 \times (L - 1))$ (`1.20x` Lv 5, `2.20x` Lv 25, `3.45x` Lv 50).
  - Healing & Shield `B` (`P5-05`): $B_{\text{heal}}(L) = \text{base\_b} \times (1 + 0.030 \times (L - 1))$ (`1.12x` Lv 5, `1.72x` Lv 25, `2.47x` Lv 50).
  - Poise Damage: $\text{PoiseDmg}(L) = \text{poise\_base} \times (1 + 0.030 \times (L - 1))$.
- **Hybrid Cost Scaling (`P5-06` / `#34`):**
  - `MP`: $\text{Cost}_{\text{MP}}(L) = \text{round}\big(\text{base\_cost} \times (1 + 0.030 \times (L - 1)) + 0.020 \times \max(0,\; \text{BaseClassMaxMP} - 220)\big)$ *(pre-racial `BaseClassMaxMP` ensures High Elf `+5% MaxMP` is never taxed!)*.
  - `STA`: $\text{Cost}_{\text{STA}}(L) = \text{round}\big(\text{base\_cost} \times (1 + 0.015 \times (L - 1))\big)$.
- **In-Combat Regen:** `MP = 1.5 + 0.5% MaxMP/s` (`2.5s` delay); `STA = 8.0 + 2.5% MaxSTA/s` (`1.2s` Dodge delay / `0.5s` Skill delay); `HP = 0.0` in combat (`3.0% MaxHP/s` OOC after `6.0s`); `POISE = 12.0% MaxPoise/s` (`4.0s` delay).

---

## 3. Master Synchronized Skill Tables (Bit-for-Bit with `skill_balance_calculated.csv` V2)

*(Reference Tiers from `skill_balance_calculated.csv` Track A: **Early Lv 5** [`Weapon B=13`], **Mid Lv 25** [`Weapon B=18`], **Late Lv 50** [`Weapon B=30`].)*

### 3.1 Slot 1 Basic Weapon Profiles (Left-Click, `0` Cost)

| ID & Exact Name | Class | Interval (Base / Lv5 / Lv25 / Lv50) | `M` | `S` | Elem | Base Poise (`Lv5/25/50`) | Range / Cleave | Calc Mit Normal (`Lv5/25/50`) | Mechanics |
|---|---|---|---:|---|---|---|---|---|---|
| `basic_vanguard` (*Broadsword Cleave*) | Vanguard | `1.00s` (`0.95/0.89/0.84s`, floor `0.60s`) | `0.72` | `STR` | `PHYSICAL` | `8.0` (`9.0/13.8/19.8`) | `3.2m`, `70°`, max 3 | `13.6 / 26.3 / 54.2` | `0.72` primary + `0.40` splash (max 2 secondary); `0` restore |
| `basic_arcanist` (*Arcane Focus Bolt*) | Arcanist | `0.95s` (`0.91/0.84/0.80s`, floor `0.60s`) | `0.65` | `INT` | `ARCANE` | `4.0` (`4.5/6.9/9.9`) | `12.0m` line (`0.4m`) | `12.9 / 25.1 / 52.0` | `0` MP cost; `0` restore |
| `basic_ranger` (*Quick Arrow Shot*) | Ranger | `0.90s` (`0.85/0.79/0.75s`, floor `0.60s`) | `0.80` | `DEX` | `PHYSICAL` | `5.0` (`5.6/8.6/12.3`) | `22.0m` line (`0.3m`) | `16.2 / 31.8 / 67.0` | Left-Click shot; no Vanilla arrows; `0` restore |
| `basic_warden` (*Radiant Strike*) | Warden | `0.95s` (`0.91/0.84/0.80s`, floor `0.60s`) | `0.75` | `WIS` | `HOLY` | `5.0` (`5.6/8.6/12.3`) | `3.5m` melee | `14.6 / 28.1 / 58.0` | `WIS` `MAGICAL/HOLY` melee; **`+3 MP` on hit (`1.5s` ICD)** |

### 3.2 Twenty Class Skills (Slots 2–5 & Slot 7)

| Class | Slot | Skill Name (`CONFIRMED`) | Res & Base Cost (`Lv5/25/50`) | CD | Cast / Dur | Base `B` (`Lv5/25/50`) | `M` | `S` / Elem | Poise (`Lv5/25/50`) | Calc Output (`Lv5/25/50` Normal) |
|---|---|---|---:|---:|---:|---|---:|---|---|---|
| **Vanguard** | 2 | `Shield Bash` | `18 STA` (`19/24/31`) | `7.0s` | `0.15s` / `1.2s` | `10.0` (`12.0/22.0/34.5`) | `1.05` | `DEF` / `PHYS` | `35` (`39.2/60.2/86.4`) | Dmg `19.4 / 50.3 / 98.4` |
| **Vanguard** | 3 | `Heavy Strike` | `26 STA` (`28/35/45`) | `9.0s` | `0.55s` / `5.0s` | `14.0` (`16.8/30.8/48.3`) | `1.70` | `STR` / `PHYS` | `30` (`33.6/51.6/74.1`) | Dmg `41.6 / 106.1 / 206.1` |
| **Vanguard** | 4 | `Iron Wall` | `22 MP` (`25/39/60`) | `18.0s` | `0.0s` / `4.5s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | `-35%` DR (`+35% DEF/+20% RES`), KB Imm, `6m` Taunt |
| **Vanguard** | 5 | `Counter Stance` | `18 STA` (`19/24/31`) | `12.0s` | `0.0s` / `1.5s` | `13.0` (`15.6/28.6/44.85`) | `1.55` | `STR` / `PHYS` | `40` (`44.8/68.8/98.8`) | Riposte `35.2 / 89.9 / 174.5` (`+9 STA`) |
| **Vanguard** | 7 | `Unbreakable` *(Ult)* | `40 STA` (`42/54/69`) | `55.0s` | `0.25s` / `6.0s` | `20.0` (`24.0/44.0/69.0`) | `1.60` | `STR` / `PHYS` | `35` (`39.2/60.2/86.4`) | Dmg `56.0/142.7/277.1`; Shield `98.0/224.5/382.7` |
| **Arcanist** | 2 | `Arcane Bolt` | `10 MP` (`11/21/34`) | `2.5s` | `0.20s` / `4.0s` | `12.0` (`14.4/26.4/41.4`) | `1.35` | `INT` / `ARCANE` | `12` (`13.4/20.6/29.6`) | Dmg `29.6 / 76.3 / 148.9` (+Mark) |
| **Arcanist** | 3 | `Flame Burst` | `20 MP` (`22/38/59`) | `8.0s` | `0.45s` / `3.0s` | `16.0` (`19.2/35.2/55.2`) | `1.75` | `INT` / `FIRE` | `18` (`20.2/31.0/44.5`) | Dmg+Burn `61.1 / 157.3 / 306.3` |
| **Arcanist** | 4 | `Frost Nova` | `18 MP` (`20/35/54`) | `12.0s` | `0.15s` / `3.0s` | `12.0` (`14.4/26.4/41.4`) | `1.20` | `INT` / `FROST` | `20` (`22.4/34.4/49.4`) | Dmg `26.3 / 67.8 / 132.4` (`1.25s` Root + `3s` Chill) |
| **Arcanist** | 5 | `Arcane Shield` | `22 MP` (`25/42/64`) | `16.0s` | `0.0s` / `5.0s` | `8.0` (`8.96/13.76/19.76`)* | `0.80` | `INT` / `ARCANE` | `10` (`11.2/17.2/24.7`) | Shield `50.2 / 121.0 / 209.6` + `50%` Poise DR |
| **Arcanist** | 7 | `Meteor Fall` *(Ult)* | `45 MP` (`50/81/121`) | `50.0s` | `0.90s` / `4.0s` | `24.0` (`28.8/52.8/82.8`) | `2.45` | `INT` / `FIRE` | `45` (`50.4/77.4/111.1`) | Total `124.6 / 320.5 / 624.4` (incl. `4` DoT ticks) |
| **Ranger** | 2 | `Precise Shot` | `18 STA` (`19/24/31`) | `6.0s` | `0.50s` / `—` | `15.0` (`18.0/33.0/51.75`) | `1.85` | `DEX` / `PHYS` | `25` (`28.0/43.0/61.7`) | Dmg `58.2 / 150.7 / 298.1` (`+25%` CRIT) |
| **Ranger** | 3 | `Rapid Volley` | `22 STA` (`23/30/38`) | `9.0s` | `0.30s` / `—` | `5×6.5` (`7.8/14.3/22.43`) | `0.72` | `DEX` / `PHYS` | `5×5` (`28.0/43.0/61.7`) | 5-hit `43.9 / 113.8 / 225.3` |
| **Ranger** | 4 | `Hunter Trap` | `18 STA` (`19/24/31`) | `14.0s` | `0.0s` / `4.0s` | `10.0` (`12.0/22.0/34.5`) | `1.10` | `DEX` / `PHYS` | `20` (`22.4/34.4/49.4`) | Dmg `20.6 / 53.5 / 105.9` (`1.8s` Root + `4s` Exposed) |
| **Ranger** | 5 | `Shadow Step` | `20 STA` (`21/27/35`) | `12.0s` | `0.0s` / `2.0s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | `7m` LOS blink, **`0.0s` i-frames**, `+15%` SPD `2s` |
| **Ranger** | 7 | `Rain of Arrows` *(Ult)* | `40 STA` (`42/54/69`) | `50.0s` | `0.50s` / `3.5s` | `7×9.5` (`11.4/20.9/32.77`) | `0.80` | `DEX` / `PHYS` | `7×6` (`47.0/72.2/103.7`) | 7-wave `99.7 / 258.7 / 512.2` (`-25%` Slow) |
| **Warden** | 2 | `Healing Light` | `18 MP` (`20/35/54`) | `7.5s` | `0.40s` / `—` | `18.0` (`20.16/30.96/44.46`) | `1.40` | `WIS` / `HOLY` | `0` | Solo Heal `46.1 / 120.6 / 262.7` |
| **Warden** | 3 | `Sacred Shield` | `22 MP` (`25/42/63`) | `10.0s` | `0.0s` / `5.0s` | `22.0` (`24.64/37.84/54.34`) | `1.30` | `WIS` / `HOLY` | `0` | Shield `52.3 / 136.9 / 298.1` (`+4 MP` Rebuke) |
| **Warden** | 4 | `Purifying Wave` | `22 MP` (`25/42/63`) | `12.0s` | `0.0s` / `1.5s` | `16.0` (`19.2/35.2/55.2`) | `1.45` | `WIS` / `HOLY` | `25` (`28.0/43.0/61.7`) | Dmg `41.7/106.3/206.4`; Heal `8.8/23.0/50.0` |
| **Warden** | 5 | `Guardian Bond` | `24 MP` (`27/45/68`) | `20.0s` | `0.0s` / `8.0s` | `0.0` | `0.00` | `WIS` / `HOLY` | `0` | Solo Heal `43.5 / 99.9 / 170.5` (`1.5% HP/s`) |
| **Warden** | 7 | `Divine Sanctuary` *(Ult)* | `50 MP` (`56/90/133`) | `60.0s` | `0.50s` / `6.0s` | `6×12` (`14.4/26.4/41.4`) | `0.85` | `WIS` / `HOLY` | `0` | Dmg `110.0/280.5/544.4`; Heal `76.8/201.0/437.8` |

*\*`Arcane Shield` break pulse uses `0.030/lv` `B` scaling (`8.0 * 1.12/1.72/2.47`) alongside barrier formula `12 + 0.9*INT + 0.6*WIS`.*

### 3.3 Seven Racial Skills (Slot 6)

| Race | Skill Name (`CONFIRMED`) | Res & Base Cost (`Lv5/25/50`) | CD | Cast / Dur | Base `B` (`Lv5/25/50`) | `M` | `S` / Elem | Poise (`Lv5/25/50`) | Mechanics & Calc Output (`Lv5/25/50`) |
|---|---|---:|---:|---:|---|---:|---|---|---|
| **Human** | `Human Resolve` | `12 STA` (`13/16/21`) | `24.0s` | `0.0s` / `5.0s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | `+8%` Outgoing DMG (`5.0s`, additive in `D_mod`) |
| **High Elf** | `Elven Focus` | `10 MP` (`11/21/34`) | `22.0s` | `0.0s` / `8.0s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | `-15%` next Class/Ult CD (Ult max `-4.0s`; CD starts on consume/expiry) |
| **Dwarf** | `Mountain Stance` | `15 STA` (`16/20/26`) | `25.0s` | `0.0s` / `4.0s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | `-20%` Incoming DR (`4.0s`, multiplicative cap `65%/75%`; **no KB immunity**) |
| **Drakari** | `Dragon Roar` | `15 STA` (`16/20/26`) | `24.0s` | `0.35s` / `3.0s` | `14.0` (`16.8/30.8/48.3`) | `1.15` | `ADAPTIVE` / `FIRE` | `18` (`20.2/31.0/44.5`) | `S=max(STR,INT,DEX,WIS)`; Dmg `29.3/74.6/144.8`; `-25%` Slow `3s` |
| **Beastfolk** | `Predator Instinct` | `14 STA` (`15/19/24`) | `25.0s` | `0.0s` / `6.0s` | `0.0` | `0.00` | `—` / `BUFF` | `0` | **`+12.0` FLAT `CRIT`** (`6.0s`, clamped `<= 100.0%`) |
| **Umbrakin** | `Veil of Shadow` | `15 MP` (`17/30/47`) | `28.0s` | `0.0s` / `3.0s` | `0.0` | `0.00` | `—` / `SHADOW` | `0` | `3.0s` Stealth (`0` ambush, `0` i-frames, `0` Boss reset, breaks on action/hit) |
| **Seraphim** | `Celestial Blessing` | `15 MP` (`17/30/47`) | `30.0s` | `0.0s` / `5.0s` | `0.0` | `0.00` | `WIS` / `HOLY` | `0` | Shield `5% MaxHP + 0.70*WIS` (`30.2/81.4/145.4`); `15s` lockout; `100%` self + `50% × 2` allies |

---

## 4. Revised Per-Skill Mechanics, Combos, Counterplay & Paper 1.21.4 VFX/SFX

### 4.1 Vanguard (`STR, VIT, DEF`)
- **`Shield Bash` (Slot 2):** `4.5m` dash lunge -> `2.5m` `90°` cone (max 2 targets). `B=10.0, M=1.05, S=DEF` (Physical), `35` base Poise + `1.2s` Stun (`HARD_CC+ROOT` DR; converts to Poise dmg on Bosses; cast-interrupt on non-Bosses bypasses Stun DR). Primes `Heavy Strike`. *Counterplay:* Lateral Dodge during `0.15s` rush. *VFX/SFX:* `Particle.CRIT` + `Particle.BLOCK` (`IRON_BLOCK`); `Sound.ITEM_SHIELD_BLOCK` + `Sound.ENTITY_IRON_GOLEM_ATTACK`.
- **`Heavy Strike` (Slot 3):** `0.55s` windup (`50%` Hyper-Armor Poise DR, `-40%` move speed, stripped on Dodge-Cancel) -> `3.5m` `110°` cleave (**max 2 targets**). `B=14.0, M=1.70` (`+20%` vs Stunned), `S=STR`, `30` base Poise + `-15% DEF` for `5.0s`. *Counterplay:* `0.55s` spark/anvil telegraph -> Dodge or out-space `3.5m`. *VFX/SFX:* `Particle.SWEEP_ATTACK` × 3; `Sound.BLOCK_ANVIL_PLACE` -> `Sound.ENTITY_PLAYER_ATTACK_STRONG`.
- **`Iron Wall` (Slot 4):** Instant Self-buff (`4.5s`) + `6.0m` PvE Taunt pulse. Grants `+35% DEF`, `+20% RES` (`-35%` effective DR in model, multiplicative `65%` cap), Knockback Immunity. *Counterplay:* Kite or pressure with magic/DoTs. *VFX/SFX:* `Particle.END_ROD` ring; `Sound.BLOCK_ANVIL_LAND`.
- **`Counter Stance` (Slot 5):** Instant `1.5s` guard (`0.25s` micro-GCD, `-50%` speed). Negates `75%` of **max 1 direct attack/projectile** (ignores DoTs, unblockable wipes, ground ticks, `REDIRECTED_BOND`). Triggers fixed `3.5m` Riposte (max 2 targets, `B=13.0, M=1.55, S=STR`, `40` base Poise + `1.0s` Stun `HARD_CC+ROOT` DR) + **`+9 STA` refund**. *Counterplay:* Pause 1.5s or drop ground AoE. *VFX/SFX:* `Particle.CRIT` arc -> `Particle.EXPLOSION` × 1; `Sound.BLOCK_BELL_USE`.
- **`Unbreakable` (Slot 7 Ult):** `0.25s` flourish -> `5.0m` shockwave (max 3 targets, `B=20.0, M=1.60, S=STR`, `35` Poise) + `6.0s` buff: **`25% MaxHP` Shield** (strictly capped at universal `45% MaxHP`), **`-35%` Incoming DR** (multiplicative `75%` Ult cap), **CC & Poise-Break Immunity**. *Counterplay:* Break shield or disengage `6.0s`. *VFX/SFX:* `Particle.FLAME` + `Particle.END_ROD` pillar; `Sound.ITEM_TOTEM_USE`.

### 4.2 Arcanist (`INT, WIS`)
- **`Arcane Bolt` (Slot 2):** `0.20s` cast -> `22.0m` line projectile (`0.45m` rad, `28 m/s`). `B=12.0, M=1.35, S=INT` (`ARCANE`), `12` base Poise. Applies **`Arcane Mark` (`4.0s`)**; `Flame Burst` or `Frost Nova` detonates Mark for `+35%` Bolt base damage + **`+4 MP`**. *VFX/SFX:* `Particle.WITCH` + `Particle.ELECTRIC_SPARK`; `Sound.ENTITY_EVOKER_CAST_SPELL`.
- **`Flame Burst` (Slot 3):** `0.45s` cast -> `16.0m` range / `3.5m` AoE (max 3 targets). `B=16.0, M=1.75, S=INT` (`FIRE`), `18` base Poise, `20%` hit as `3.0s` Burn DoT (`3` ticks). Detonates `Arcane Mark`; deals **`+20%` Thermal Shatter** vs `Frost Nova` Chill (**strictly excluded from `Dragon Roar` slow**). *VFX/SFX:* `Particle.FLAME` + `Particle.LAVA`; `Sound.ENTITY_GENERIC_EXPLODE` (vol `0.7`).
- **`Frost Nova` (Slot 4):** `0.15s` snap -> `5.0m` PBAoE (max 3 targets). `B=12.0, M=1.20, S=INT` (`FROST`), `20` base Poise, **`1.25s` Root** (`HARD_CC+ROOT` DR; converts to Poise dmg on Bosses) + **`3.0s` `-35%` Chill** (`<= 30%` on Bosses) + `0.5` block peel. Detonates `Arcane Mark`. *VFX/SFX:* `Particle.SNOWFLAKE` ring; `Sound.BLOCK_GLASS_BREAK`.
- **`Arcane Shield` (Slot 5):** Instant `5.0s` barrier (`0.25s` micro-GCD): **`12.0 + 0.90*INT + 0.60*WIS`** (cap `45% MaxHP`) + **`50%` Poise DR** while held (`CLAMP_CURRENT`-safe). On break/expiry: `3.0m` pulse (max 2 targets, `B=8.0` at `0.030/lv`, `M=0.80, S=INT`, `10` Poise). *VFX/SFX:* `Particle.ENCHANT` + `Particle.END_ROD`; `Sound.BLOCK_AMETHYST_BLOCK_CHIME`.
- **`Meteor Fall` (Slot 7 Ult):** `0.90s` cast (`-60%` speed) + `0.80s` descent (`1.70s` total telegraph!) -> `20.0m` range / `5.5m` AoE (max 3 targets). Impact **`B=24.0, M=2.45, S=INT` (`FIRE`)**, `45` base Poise + `1.0s` Stun (`3.0m` inner core, `HARD_CC+ROOT` DR), + `4.0s` **Scorched Ground** (`4` ticks × `B=6.0` at `0.050/lv`, `M=0.40`). *VFX/SFX:* `Particle.FLAME` ring + falling `Particle.LAVA` + `Particle.EXPLOSION_EMITTER` × 1; `Sound.ENTITY_ENDER_DRAGON_GROWL` -> `Sound.ENTITY_GENERIC_EXPLODE`.

### 4.3 Ranger (`DEX, AGI, CRIT`)
- **`Precise Shot` (Slot 2):** `0.50s` aim (`-25%` speed) -> `28.0m` projectile (`0.35m` rad, `42 m/s`). `B=15.0, M=1.85, S=DEX` (`PHYSICAL`), `25` base Poise, **`+25%` bonus CRIT chance**, **`+20%` DMG vs `Trapped`/`Exposed`** (additive in `D_mod`). *VFX/SFX:* `Particle.END_ROD` trace; `Sound.ITEM_CROSSBOW_LOADING_END` -> `Sound.ENTITY_ARROW_SHOOT`.
- **`Rapid Volley` (Slot 3):** `0.30s` burst firing **`5` arrows** in `35°` fan (`14.0m`, max 2 targets). Per arrow: **`B=6.5, M=0.72, S=DEX`**, `5.0` base Poise (`P5-03`). Independent CRIT rolls (`Deadeye Rhythm` **`2.0s` ICD** procs max once per volley). *VFX/SFX:* 5 × `Particle.CRIT`; staggered `Sound.ENTITY_ARROW_SHOOT`.
- **`Hunter Trap` (Slot 4):** `8.0m` lob (`0.60s` arming, `20.0s` lifespan, **max `1` active trap**), `1.8m` trigger. `B=10.0, M=1.10, S=DEX`, `20` base Poise, **`1.8s` Root** (`HARD_CC+ROOT` DR) + **`4.0s` `Trapped`/`Exposed` (`+15%` incoming CRIT DMG)** — `Exposed` + Poise dmg apply even to Root-immune Bosses! *VFX/SFX:* Subtle `Particle.CRIT` ring; `Sound.BLOCK_IRON_TRAPDOOR_CLOSE`.
- **`Shadow Step` (Slot 5):** Instant **`7.0m` blink** (`G-08` LOS, full player bounding-box check, `<= 1.5` block vertical delta, WorldGuard-safe), **`0.0s` i-frames**, **`0.8s` post-Dodge lockout**, grants **`+15%` Move Speed for `2.0s`** (`0` next-hit damage buff; `Deadeye Rhythm` capped `+4 STA`, `-0.5s` CD, `2.0s` ICD, max `-3.0s`/cast). *VFX/SFX:* `Particle.LARGE_SMOKE` + `Particle.PORTAL`; `Sound.ENTITY_ENDERMAN_TELEPORT`.
- **`Rain of Arrows` (Slot 7 Ult):** `0.50s` windup + `0.50s` descent -> `22.0m` range / `5.5m` AoE (max 3 targets), `3.5s` (`7` waves every `0.5s`). Per wave: **`B=9.5, M=0.80, S=DEX`** (`P5-03`), `6.0` base Poise, **`-25%` Slow** (`SLOW` DR, Boss `50%`). *VFX/SFX:* `Particle.WHITE_ASH` perimeter + 10 downward `Particle.CRIT`/wave; `Sound.ENTITY_ARROW_SHOOT`.

### 4.4 Warden (`WIS, VIT, RES`) & 7 Racial Skills
- **`Healing Light` (Slot 2):** `0.40s` cast, `16.0m` ray/cone -> `B=18.0` (`0.030/lv`), `M=1.40, S=WIS`. M6 Party: `100%` ally + `25%` self; **M2.2 Solo: `100%` Self**. *VFX/SFX:* `Particle.HEART` + `END_ROD`; `Sound.BLOCK_AMETHYST_BLOCK_RESONATE`.
- **`Sacred Shield` (Slot 3):** Instant, `5.0s` dur -> `B=22.0` (`0.030/lv`), `M=1.30, S=WIS` (cap `45% MaxHP`). M6 Party: ally `16m`; **M2.2 Solo: Self**. `Shield Rebuke` refunds **`+4 MP`** on full absorb/expire. *VFX/SFX:* `Particle.GLOW` + `TOTEM_OF_UNDYING`; `Sound.BLOCK_BEACON_ACTIVATE`.
- **`Purifying Wave` (Slot 4):** Instant `6.0m` PBAoE (max 3 enemies). Enemies: **`B=16.0` (`0.050/lv`), `M=1.45, S=WIS` (`HOLY`)**, `25` base Poise + `1.2` block KB (`#32`). Self/Party: cleanses `2` `cleanseable: true` debuffs + `1.5s` immunity + minor heal `B=8.0` (`0.030/lv`), `M=0.60`. *VFX/SFX:* `Particle.END_ROD` wave; `Sound.BLOCK_BELL_RESONATE`.
- **`Guardian Bond` (Slot 5):** Instant `8.0s`. M6 Party (`16.0m` tether, snaps `>16m` or `Warden HP < 20%`, max 1 incoming bond/target, rejects mutual/cyclic bonds): `25%` **pre-mitigation** split tagged `DamageFlag.REDIRECTED_BOND` (1-hop) + `+15% DEF/RES`. **M2.2 Solo (Solitary Vow):** `+20% DEF/RES`, `20%` Poise DR, **`1.5% MaxHP/s`** regen (`8` ticks, `P5-05`), `+20%` next `Healing Light`. *VFX/SFX:* `Particle.END_ROD` tether/aura; `Sound.BLOCK_CONDUIT_ACTIVATE`.
- **`Divine Sanctuary` (Slot 7 Ult):** `0.50s` cast -> `10.0m` range / `6.5m` zone, `6.0s` (`6` pulses at `1.0s`), non-stacking across zones (`max 3` enemy targets). Self/Allies: Heal `B=10.0` (`0.030/lv`), `M=0.70`, `-20%` DR (Ult cap `75%`), Knockback Immune. Enemies: Holy DMG **`B=12.0` (`0.050/lv`), `M=0.85`** (`#32`), `-20%` Slow. *VFX/SFX:* `Particle.END_ROD` + `GLOW` ring; `Sound.BLOCK_BEACON_POWER_SELECT`.
- **Racial Skills (Slot 6):** `Human Resolve` (`12 STA, 24s CD, 5s +8% DMG`), `Elven Focus` (`10 MP, 22s CD on consume/expiry, 8s ready, -15% next Class/Ult CD, Ult max -4s, 35% global CDR cap`), `Mountain Stance` (`15 STA, 25s CD, 4s -20% DR, no KB immunity`), `Dragon Roar` (`15 STA, 24s CD, 0.35s windup w/ >=40% speed floor, 5.0m PBAoE, B=14.0, M=1.15, S=max(STR,INT,DEX,WIS), FIRE, 18 Poise, -25% Slow 3s, no Thermal Shatter`), `Predator Instinct` (`14 STA, 25s CD, 6s +12.0 FLAT CRIT`), `Veil of Shadow` (`15 MP, 28s CD, 3.0s Stealth, 0 ambush, 0 i-frames, 0 Boss reset, breaks on cast-start/Dodge/Shadow Step/Trap/attack/hit, 0.3s smoke trail`), `Celestial Blessing` (`15 MP, 30s CD, 5s Shield = 5% MaxHP + 0.70*WIS, 15s Celestial Grace lockout, 100% self + 50% × up to 2 lowest-HP% allies in 10m; M2.2 Solo: 100% self`).

---

## 5. Explicit M2.2 Solo / Pre-M6 Fallback Summary & PvE Boundary (`G-15`)

`SkillTargetResolver` queries `PartyService.isPartyAvailable()` (`false` in M2.2):
- **`Healing Light` / `Sacred Shield`:** `100%` Self in M2.2 (never targets neutral/stranger players).
- **`Purifying Wave` / `Divine Sanctuary`:** Self-cleanse/heal/DR + full Holy AoE damage/Slow against PvE enemies.
- **`Guardian Bond`:** Triggers **Solitary Vow** on Self (`+20% DEF/RES`, `20%` Poise DR, `1.5% MaxHP/s` for `8s`, `+20%` next `Healing Light`).
- **`Celestial Blessing`:** `100%` Self Shield (`5% MaxHP + 0.70*WIS`, no solo bolster).
- **PvE Target Gate (`CombatTargetFilter`, `G-15`):** M2.2 defaults to `pvp.enabled: false` (`PENDING_OWNER`); blocks friendly fire, Citizens NPCs, and `world_nexus` casts; pre-M6 support interfaces cap allied targets at `<= 5`.

---

## 6. Open `PENDING_OWNER` Decisions & Implementation Checklist

1. **Owner Decisions (`PENDING_OWNER`):**
   - `Umbrakin +4% Né tránh`: Council Primary **Option B** (`-10%` Dodge STA = `22.5`) vs literal **Option A** (`+4%` Passive Evasion).
   - `Human` passive: Keep `races.yml` `+3% DEF/CRIT/RES` (confirmed balanced in Phase 4) vs `+1.5` flat `CRIT`.
   - `OPT-01` (`base-resources.hp: 100 -> 150` to eliminate Early Lv 5 `B5Ult` stationary burst >100%) & `OPT-02` (`Dragon Roar B=11, M=1.05` micro-trim if Early Arcanist `8.15%` RPI spread must also clear `<=7%`).
   - PvP policy (`pvp.enabled: false` default) & optional `/ashen quickcast` mode.
2. **Baseline Code Integration Guardrails:**
   - `CharacterResources.consume`: Skip `<= 0` costs; clamp Poise drain to `Math.min(poiseDmg, currentPoise)`.
   - Dispatch all Bukkit/HUD/Hotbar calls (`SkillManager.syncHotbar`, ActionBar) strictly on Paper Main Thread (`G-13`).
   - Enforce `<= 25` particles/burst, `<= 10`/tick zones, zero leaked display entities on `onDisable()`.
