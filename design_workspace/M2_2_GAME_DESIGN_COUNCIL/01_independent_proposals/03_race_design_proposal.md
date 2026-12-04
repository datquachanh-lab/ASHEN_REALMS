# PHASE 1 PROPOSAL – RACE DESIGN & 28-COMBO SYNERGY MATRIX
**Agent:** Agent 03 – Race Designer  
**Milestone:** M2.2 – Combat & Skill Foundation  
**Target Output:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/01_independent_proposals/03_race_design_proposal.md`  
**Isolation Status:** Authored independently in Phase 1 from baseline sources only (no cross-reading of other Phase 1 proposals).

---

## 0. Epistemic Labels, Baseline Sources & Constraints

### 0.1. Baseline Status Tags
- **`CONFIRMED`**: Frozen in M2.1 (`MILESTONE_2_1_BASELINE_FREEZE.md`), implemented in M2.1 Java classes, or explicitly fixed in `MASTER_BLUEPRINT.md`.
- **`PLACEHOLDER`**: Present in YAML/code as `0.0`, `{}` or temporary defaults awaiting balancing (`TODO/UNCONFIGURED`).
- **`PROPOSED`**: Concrete M2.2 design mechanics, numbers, or rules proposed by Agent 03 for Council review in Phases 2–4.
- **`PENDING_OWNER`**: Decision requiring explicit Project Owner sign-off before M2.2 implementation.

### 0.2. Evidence Tags
- **`Measured`**: Directly observed in frozen M2.1 files (`Race.java`, `races.yml`, `CharacterStats.java`, `StatType.java`, `StatConfig.java`, `RaceModifierRegistry.java`).
- **`Calculated`**: Derived deterministically from M2.1 formulas (e.g., `CharacterStats.calculate()`).
- **`Estimated`**: Analytical balance estimate (no live combat simulation executed).
- **`Unverified Hypothesis`**: Gameplay feel/meta prediction requiring Paper 1.21.4 runtime playtesting in M2.2+.

### 0.3. Read-Only Baseline Sources Cited
1. `MASTER_BLUEPRINT.md` — Part I.5 (7 Tower Floors & Home Regions), Part II.1–II.6 (Stats, Hotbar 1–7, Damage Formula, Soulslike Dodge, 4 Classes, 7 Races), Part V.3 (Party System: Seraphim shield priority).
2. `src/main/java/com/ashenrealms/rpg/race/Race.java` — Exact enum IDs, display names, home floors (`1..7`), home regions, passive & Slot 6 skill descriptions.
3. `src/main/resources/config/races.yml` & `src/main/java/com/ashenrealms/rpg/stats/RaceModifierRegistry.java` — Existing percent modifiers and `deferred-combat-notes`.
4. `src/main/java/com/ashenrealms/rpg/stats/CharacterStats.java`, `StatType.java`, `StatConfig.java` — Exact modifier order `clamp((base + sumFlat) * max(0.0, 1.0 + sumPercent))`, `CRIT ∈ [0.0, 100.0]`, and `stats.yml` Lv 1 placeholders (`10.0` all stats except `CRIT = 5.0`; `HP=100, MP=50, STA=100, POISE=50`).
5. `design_workspace/M2_2_GAME_DESIGN_COUNCIL/00_project_baseline/PROJECT_BASELINE_AUDIT.md` & `docs/MILESTONE_2_2_HANDOVER_NOTES.md`.

---

## 1. Resolution of Phase 0 Racial Baseline Warnings & Global Slot 6 Architecture

Before detailing the 7 races, this section directly resolves the five Phase 0 racial warnings and establishes shared mechanical rules for Slot 6 (`Kỹ năng chủng tộc`).

### 1.1. Warning 1 – Human `+3% chỉ số phụ` Power vs Other Races
- **`Measured` Baseline:** `races.yml` (L9–15) temporarily maps Human's `+3% chỉ số phụ` to `def: 0.03, crit: 0.03, res: 0.03` (percent modifiers), marked `# TODO/CONFIRM`.
- **`Calculated` Impact under `CharacterStats.java`:**
  - At Lv 1 placeholder base (`DEF=10.0, RES=10.0, CRIT=5.0`):
    - `DEF`: `10.0 * 1.03 = 10.3` (`+0.30 DEF`)
    - `RES`: `10.0 * 1.03 = 10.3` (`+0.30 RES`)
    - `CRIT`: `5.0 * 1.03 = 5.15` (`+0.15` percentage points of crit chance).
  - At Late-game gear/runes (assuming e.g. `40.0` total base+flat `CRIT`, `200 DEF`, `200 RES`):
    - `DEF`: `+6.0`, `RES`: `+6.0`, `CRIT`: `+1.20` percentage points (`40.0 -> 41.2%`).
- **Analysis:**
  - At Lv 1, `+0.15%` CRIT appears tiny on paper. However, unlike all 6 non-Human races, **Human is the ONLY race with zero negative passive penalty** (no `-2% HP`, no speed reduction, no `-3% Healing Received`, no `-3% CRIT DMG`).
  - Compared to Dwarf (`+5% DEF`, `-3%` speed) or Seraphim (`+4% RES`, `-3% CRIT DMG`), Human gains `+3% DEF` AND `+3% RES` AND `+3% CRIT` simultaneously with zero downside, plus a universal `+8%` damage active (`Human Resolve`).
  - Changing Human's `CRIT` from `percent: 0.03` to flat `+3.0` would violate the `+3%` Blueprint wording and overpower Lv 1 Human (`8.0%` CRIT vs everyone else's `5.0%`).
- **`PROPOSED` (`PENDING_OWNER`):** Keep `races.yml` mapping `def: 0.03, crit: 0.03, res: 0.03` (`percent`) as the canonical M2.1 confirmation for "chỉ số phụ" (all 3 non-class-exclusive mitigation/crit secondary stats). Human's early-game punch comes from `Human Resolve` (`+8% DMG / 5s`), while its passive scales gracefully with M3 gear & Amethyst Runes without making Human mandatory.

### 1.2. Warning 2 – Umbrakin `+4% Né tránh` vs Soulslike Dodge System
- **`Measured` Baseline:** `MASTER_BLUEPRINT.md` (II.6) states `+4% Né tránh, -3% Hồi máu nhận vào`; `races.yml` L46 defers `"+4% Dodge, -3% Healing Received"` to M2.2+. Meanwhile, `MASTER_BLUEPRINT.md` (II.3) defines Soulslike Dodge (`Shift`/`F`, STA cost, `0.4s` = 8 ticks i-frames, cooldown).
- **`Calculated` Tick Constraint:** At Paper's 20 TPS (`0.05s/tick`), `+4%` of `0.4s` i-frames is `0.016s` (`0.32 ticks`), which cannot be cleanly represented as an i-frame duration increase (`+1 tick` = `+12.5%`, over 3x the Blueprint budget!).
- **Design Options Evaluated:**
  - **Option A (`PROPOSED` Primary – Dual-Meaning Operationalization: Passive Evasion + Micro Dodge Efficiency? No, avoid double-dipping; evaluate single clean rule):**
    - **Sub-Option A1 (`PROPOSED` Primary):** Define `Evasion` (`Né tránh`) as a capped **Passive Evasion Chance** (`4.0%` base for Umbrakin, hard-capped across all sources e.g. at `25%`–`30%` if AGI contributes later) against direct single-target/melee/projectile hits. **Strict Guardrails:** Passive Evasion **NEVER** triggers against DoT ticks, self-inflicted costs, fall/environmental damage, or flagged Boss Wipe / Unblockable Arena Mechanics. `Calculated` EHP gain against direct hits = `1 / (1 - 0.04) = +4.17%`, cleanly offsetting `-3%` Healing Received (`0.97x`).
    - **Sub-Option A2 (Zero-RNG Soulslike Alternative for Phase 2 Debate):** If the Council/Owner rejects passive RNG evasion in favor of 100% manual Soulslike dodging, translate `+4% Né tránh` into **`-8%` Dodge STA Cost** (e.g. `20.0 -> 18.4 STA`, supported natively because `ResourceManager` stores `STA` as `double`) **or** `-4%` Dodge Cooldown in ms (if cooldown uses wall-clock ms). Note: `-4%` Dodge STA (`0.8 STA` saved per roll) alone is weak compared to `-3%` Healing Received, whereas `-8%` to `-10%` Dodge STA is balanced.
  - **Recommendation:** Adopt **Sub-Option A1 (`+4.0%` Passive Evasion on direct non-wipe hits)** as primary because it literally matches `MASTER_BLUEPRINT.md` (`+4% Né tránh`) and `AGI` ("Tốc độ đánh và né tránh") without breaking the `0.4s` (8-tick) i-frame baseline, while presenting **Sub-Option A2** explicitly for Phase 2 alignment with Combat Designer.

### 1.3. Warning 3 – Dwarf `giảm nhẹ tốc chạy` Penalty
- **`Measured` Baseline:** `Dwarf` has `+5% DEF` (`races.yml`) and `deferred-combat-notes: "Giam nhe toc chay"`.
- **`PROPOSED` Operationalization:**
  - Apply **`-3%` (`-0.03`) Ground Movement Speed** (`MULTIPLY_SCALAR_1` on `Attribute.MOVEMENT_SPEED` or walk-speed scalar `0.97x`).
  - **Rationale (`Estimated`):** Mirrors Beastfolk (`+4%` speed / `-2% DEF`) at a fair ratio (`+5% DEF` / `-3%` speed). Severe penalties (`-8%` to `-10%`) feel awful during Tower traversal and make avoiding telegraphed AoEs frustrating in a Soulslike game.
  - **Mandatory Guardrails:**
    1. Applies **only** to walking/sprinting movement speed; **does NOT reduce Soulslike Dodge dash velocity/distance or `0.4s` i-frames**.
    2. Enforce a **minimum movement speed floor** (e.g. `>= 40%` of baseline `0.2f`) when stacked with enemy slows (`Dragon Roar`, `Frost Nova`) so Dwarf cannot be accidentally rooted.

### 1.4. Warning 4 – Drakari `+4% DMG Lửa, -3% Kháng băng` & Non-Arcanist Viability
- **`Measured` Baseline:** `races.yml` L34 defers `"+4% Fire DMG, -3% Frost RES"` to `DamageCalculator`. Looking at the 4 Classes (`PlayerClass.java`), only `Arcanist` has native Fire skills (`Flame Burst`, `Meteor Fall`), while `Vanguard`, `Ranger`, and `Warden` have Physical/Holy kits.
- **`PROPOSED` Operationalization:**
  1. **`ElementType` Hook in `DamageCalculator`:** Add elemental tag support (`PHYSICAL`, `ARCANE`, `FIRE`, `FROST`, `LIGHT`, `SHADOW`, `TRUE`). Drakari gains **`+4%` (`×1.04`) outgoing `FIRE` damage** and **`+3%` (`×1.03`) incoming `FROST` damage taken** (applying a direct `1.03x` Frost vulnerability multiplier is cleaner and more consistent from Lv 1–50 than `-3%` off a small Lv 1 `RES` stat).
  2. **`Dragon Roar` (Slot 6) Universal Viability:** Tag `Dragon Roar` as **`ElementType.FIRE`** AND give it **Adaptive Primary Stat Scaling (`S = max(STR, INT, DEX, WIS)`)**. Thus, every Drakari regardless of class automatically benefits from `+4% Fire DMG` on `Dragon Roar` (and future M3 Fire weapons/Runes), without forcing Drakari into Arcanist only!

### 1.5. Warning 5 – Seraphim `-3% CRIT DMG` & `Celestial Blessing` Solo Fallback
- **`Measured` Baseline:** `Seraphim` has `+4% RES` (`races.yml`), `-3% CRIT DMG` (`deferred-combat-notes`), and `Celestial Blessing – Tạo khiên cho nhóm` (`MASTER_BLUEPRINT.md` L1183: *"Seraphim ưu tiên tạo khiên cho thành viên Party"*).
- **`PROPOSED` Operationalization:**
  1. **`-3% CRIT DMG` Hook:** Subtract `0.03` from the Crit Damage Multiplier in `DamageCalculator` (e.g., if base Crit Multiplier is `1.50x`, Seraphim uses `1.47x`, clamped `>= 1.05x`). At `25%` CRIT, `1.50x -> 1.47x` is only a `~0.67%` sustained DPS reduction (`Calculated`), keeping offensive Seraphim builds viable while discouraging pure crit-stacking synergy.
  2. **Solo / Pre-M6 `PartyManager` Fallback:** Since `PartyManager` is Milestone 6, in M2.2 when the caster is solo (or `PartyManager` is not yet implemented), `Celestial Blessing` **always shields the caster (`100%` shield value)** and never silently fails or buffs neutral strangers. When M6 `PartyManager` exists, it shields the caster (`100%`) plus up to `4` nearby party members within `10.0m` (`75%` shield value, prioritizing lowest `HP%` members).

### 1.6. Shared Rules for All 7 Racial Skills (Slot 6) (`PROPOSED`)
- **Hotbar Slot 6 Protection:** Bound to Hotbar Slot 6 (0-indexed slot `5`); cannot be dropped (`PlayerDropItemEvent`), moved (`InventoryClickEvent`), or swapped to offhand (`PlayerSwapHandItemsEvent` — protecting `F` Dodge).
- **Resource Philosophy:** Racial Skills cost a modest `10–15` of `STA` or `MP` (`12–15 STA` for martial/primal racials; `10–15 MP` for arcane/shadow/celestial racials) so **all 4 classes** can weave Slot 6 comfortably even at Lv 1 (`HP 100 / MP 50 / STA 100`).
- **Power Budget Ceiling:** Slot 6 Racial Skills are **tactical identity tools** (`20s–30s` cooldown), deliberately weaker than Slot 7 Ultimates (`45s–60s` CD) and non-replaceable of Slot 2–5 Class Kits.
- **Anti-Exploit Guardrails:**
  - **Multiplicative DR + 75% Hard Cap:** Damage-reduction buffs (`Mountain Stance` + `Iron Wall` / `Unbreakable`) stack **multiplicatively** (`1 - Π(1 - DR_i)`), hard-capped at `75%` total active DR.
  - **Shield Cap:** Temporary RPG shields (`Celestial Blessing` + `Sacred Shield` + `Arcane Shield`) share a capped Shield Buffer (`<= 50%` Max HP total active shield) and do not stack from duplicate casts of `Celestial Blessing`.
  - **No CDR Self-Loop:** `Elven Focus` cannot reduce `Elven Focus`, Slot 1 Basic Attack, or `Dodge` cooldowns.

---

## 2. Unified 7-Race Summary Matrix (`CONFIRMED` Baseline + `PROPOSED` M2.2 Specs)

| Race | Home Floor (`CONFIRMED`) | Passive (`CONFIRMED` / `PROPOSED` Operationalization) | Slot 6 Skill (`CONFIRMED`) | Proposed Cost & CD | Proposed Cast / Duration | Core Tactical Role |
|---|---|---|---|---|---|---|
| **Human** | F1 – `Valthera` (Lv 1–8) | `+3% DEF, CRIT, RES` (`races.yml` `PENDING_OWNER`) | `Human Resolve` (`+8% DMG / 5s`) | `12 STA`, `25s CD` | Instant / `5.0s` | Zero-downside universal burst & flexibility |
| **High Elf** | F2 – `Sylvaris` (Lv 9–16) | `+5% Max MP, -2% Max HP` (`CONFIRMED`) | `Elven Focus` (`-15%` next skill CD) | `10 MP`, `20s CD` | Instant / `8.0s` buff window | Cooldown tempo & sustained mana pool |
| **Dwarf** | F3 – `Khaz Drumm` (Lv 17–23) | `+5% DEF` (`CONFIRMED`), `-3% Move Speed` (`PROPOSED`) | `Mountain Stance` (`-20%` incoming DMG / 4s) | `15 STA`, `28s CD` | Instant / `4.0s` | Physical durability & emergency tanking |
| **Drakari** | F4 – `Drak'Thar` (Lv 24–30) | `+4% Fire DMG`, `+3% Frost DMG taken` (`PROPOSED`) | `Dragon Roar` (Fire AoE DMG + Slow) | `15 STA`, `24s CD` | `0.35s` windup / `3.0s` Slow | AoE pressure, Fire synergy & melee peel |
| **Beastfolk** | F5 – `Fenrir` (Lv 31–37) | `-2% DEF` (`CONFIRMED`), `+4% Move Speed` (`PROPOSED`) | `Predator Instinct` (`+12.0` flat CRIT / 6s) | `12 STA`, `26s CD` | Instant / `6.0s` | Mobility, kiting & Crit burst windows |
| **Umbrakin** | F6 – `Noctharis` (Lv 38–45) | `+4% Passive Evasion`, `-3% Healing Received` (`PROPOSED`) | `Veil of Shadow` (Brief invisibility) | `12 MP`, `30s CD` | Instant / `3.0s` (break-on-hit/act) | Disengage, aggro drop & stealth ambush |
| **Seraphim** | F7 – `Aurelion` (Lv 46–50+) | `+4% RES` (`CONFIRMED`), `-0.03 CRIT DMG Mult` (`PROPOSED`) | `Celestial Blessing` (Party / Self Shield) | `15 MP`, `30s CD` | Instant / `5.0s` shield | Anti-magic defense & party/solo barrier |

---

## 3. Detailed Specification of the 7 Races

---

### 3.1. HUMAN (`human`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 1 – `Valthera` (`floor_01_valthera`, Lv 1–8, Boss: *The Fallen Guardian*).
   - **Lore & Fantasy:** Resilient mortal vanguard of the lower realms; adaptable survivors who rely on disciplined resolve rather than extreme biological specialization. Native NPCs in Valthera recognize Human bloodline quests/dialogues (Part I.3).

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED`):** `+3% chỉ số phụ`.
   - **M2.1 Config (`PLACEHOLDER` / `PENDING_OWNER`):** `races.yml` applies `percent: +0.03` to `DEF`, `CRIT`, `RES` via `RaceModifierRegistry`.
   - **Operational Rules (`PROPOSED`):**
     - Applies through `CharacterStats.calculate()` as `(base + sumFlat) * (1.0 + 0.03 + otherPct)` for `DEF`, `CRIT`, and `RES`.
     - Zero negative stat or resource modifiers.
     - **Math Note (`Calculated`):** At Lv 1 (`DEF=10, RES=10, CRIT=5`), grants `+0.30 DEF`, `+0.30 RES`, `+0.15 CRIT`. At Lv 50 with gear (e.g., `150 DEF, 150 RES, 35 CRIT`), grants `+4.5 DEF`, `+4.5 RES`, `+1.05 CRIT`.

3. **Racial Skill (Slot 6): `Human Resolve` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Tăng 8% DMG trong 5 giây."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.IRON_SWORD`), Self-buff.
   - **Resource Cost & Cooldown:** `12 STA`, `25.0s` cooldown (`CooldownManager` keyed by UUID).
   - **Cast Time & Duration:** Instant (`0.0s` windup, usable mid-combo without interrupting movement); lasts `5.0s` (100 ticks).
   - **Mechanical Effect:** Grants a temporary `8.0%` outgoing RPG damage multiplier (`×1.08`) to Slot 1 Basic Attacks, Slots 2–5 Class Skills, and Slot 7 Ultimates (Physical, Magical, and Elemental). Does **not** amplify healing, shields, or True/environmental damage. Does not multiply DoT ticks already applied *before* activation unless snapshotted on skill cast (damage snapshot at cast time).
   - **Tradeoff & Counterplay:** `20%` maximum uptime (`5s / 25s` = `+1.6%` sustained average DPS). In PvP/duels, displays a clear golden determination aura (`VILLAGER_HAPPY` / `END_ROD` pulse + metallic sword-draw SFX), signaling opponents to Dodge, guard (`Counter Stance`/`Iron Wall`), or kite out the `5.0s` window.

4. **Strengths & Weaknesses:**
   - **Strengths:** Zero passive penalties; universal damage amp works on all 4 classes; balanced defensive scaling (`+3% DEF` and `+3% RES`) covers both physical and magical threats.
   - **Weaknesses:** Lowest peak specialization; weak Lv 1 `CRIT` passive perception (`+0.15%`); lacks mobility, CC, stealth, or emergency defensive shield/DR on Slot 6.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Ranger** (`Human Resolve` + `Rapid Volley`/`Rain of Arrows` reliable burst without sacrificing DEF) and **Arcanist** (`+8%` universal damage boosts Arcane, Fire, and Frost simultaneously while `+3% DEF/RES` pads cloth squishiness).
   - **Off-Meta Viability:** **Vanguard** (solid bruiser/off-tank with higher threat/clear speed and zero speed penalty) & **Warden** (helps solo Wardens clear Tower floors faster while keeping both `DEF` and `RES` boosted).

6. **Balance Risks & Exploit Vectors:**
   - **Risk:** If `Human Resolve` (`+8% DMG`) stacks multiplicatively with `Predator Instinct`? (Impossible—players only have 1 race.) However, it *can* stack with Ultimate/Party buffs or `Elven Focus`? No, solo buffs only stack with Class buffs (`Heavy Strike`, `Meteor Fall`). At `+8%` for `5s` (`25s CD`), multiplicative stacking (`×1.08`) stays strictly controlled.
   - **Watchpoint:** If `Human` passive `CRIT +3%` is ever changed to flat `+3.0 CRIT` by Owner request, Human would immediately outclass Dwarf/Beastfolk early game—keep `percent: 0.03` unless total race budget is re-tuned.

---

### 3.2. HIGH ELF (`high_elf`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 2 – `Sylvaris` (`floor_02_sylvaris`, Lv 9–16, Boss: *Ancient Forest Warden*).
   - **Lore & Fantasy:** Arcane-attuned scholars and precision spellweavers of the verdant canopy; vast mana reserves and temporal focus at the expense of frail mortal vitality.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint & `races.yml` (`CONFIRMED`):** `+5% Max MP, -2% Max HP`.
   - **M2.1 Implementation (`Measured`):** `RaceModifierRegistry` applies `ResourceModifier` `mp: +0.05` (`PERCENT`) and `hp: -0.02` (`PERCENT`).
   - **Calculated Values (Lv 1 base):** `Max MP = 50.0 * 1.05 = 52.5`; `Max HP = 100.0 * 0.98 = 98.0`. Scales proportionally as `WIS -> MP` and `VIT -> HP` (`StatConfig`) grow in mid/late game.

3. **Racial Skill (Slot 6): `Elven Focus` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Giảm 15% hồi chiêu kỹ năng kế tiếp."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.AMETHYST_SHARD`), Self-buff.
   - **Resource Cost & Cooldown:** `10 MP`, `20.0s` cooldown.
   - **Cast Time & Duration:** Instant (`0.0s` windup, off-GCD). Grants `Elven Focus` buff lasting up to `8.0s` or until **1 active skill** (Slots 2–5 or Slot 7) is successfully executed.
   - **Mechanical Effect:** Multiplies the base/modified cooldown of the **next single Class Skill (Slots 2–5) or Ultimate (Slot 7)** cast within `8.0s` by `0.85` (`-15%` cooldown).
     - *Example (`Estimated`):* If `Meteor Fall` / `Divine Sanctuary` has a `50s` CD, `Elven Focus` reduces it to `42.5s` (`-7.5s`). If `Flame Burst` has an `8s` CD, reduces it to `6.8s` (`-1.2s`).
   - **Tradeoff & Counterplay:**
     - **Strict Non-Stacking & Exclusion Rules:** Does **NOT** apply to `Elven Focus` itself, Slot 1 Basic Attacks, or `Dodge`. Does **NOT** stack with another `Elven Focus` cast. If the player cancels/fails a cast (insufficient MP/STA or Poise-interrupted before cooldown triggers), the `Elven Focus` charge is **not** wasted until a cooldown actually starts—OR if interrupted mid-cast after cooldown starts, it applies to that cooldown.
     - **Hard CDR Floor:** Combined CDR from `Elven Focus` + future M3 gear cannot reduce any skill below `50%` of its base cooldown (`effectiveCD >= 0.50 * baseCD`).
     - **Counterplay:** Casting `Elven Focus` emits an amethyst chime (`BLOCK_AMETHYST_BLOCK_CHIME`) + purple ring particles; opponents know an Ultimate or key CC (`Frost Nova`, `Hunter Trap`) is about to be cycled faster.

4. **Strengths & Weaknesses:**
   - **Strengths:** Highest base `Max MP` multiplier (`+5%`); `Elven Focus` is uniquely flexible—works on **STA skills too**, allowing faster Ultimates (`Unbreakable`, `Meteor Fall`, `Rain of Arrows`, `Divine Sanctuary`) and key CC/defensives.
   - **Weaknesses:** `-2% Max HP` lowers one-shot survival threshold against heavy boss slams; `Elven Focus` grants **zero direct damage/heal/DR** during a 5-second clash if the fight ends before the saved cooldown comes back up.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Arcanist** (synergizes directly with both `+5% Max MP` and `-15%` CD on `Meteor Fall`/`Frost Nova`) and **Warden** (extra MP sustains `Healing Light`/`Sacred Shield` while `-15%` CD speeds `Divine Sanctuary`/`Purifying Wave`).
   - **Off-Meta Viability:** **Ranger** (viable "Tempest/Trap CDR" build cycling `Rain of Arrows`, `Shadow Step`, and `Hunter Trap` faster, though `+5% Max MP` is mostly dormant unless M2.2 gives `Shadow Step` or traps a minor MP cost) & **Vanguard** (viable "Unbreakable/Iron Wall CDR Tank" trading `-2% HP` for higher defensive uptime).

6. **Balance Risks & Exploit Vectors:**
   - **Critical Watchpoint (`QA Vector`):** **Cooldown Reset / Infinite Ultimate Loops.** If any M3 Rune/Set gives flat `-CD` on hit or high `%CDR`, stacking with `Elven Focus` could push `Divine Sanctuary` or `Unbreakable` near permanent uptime. *Mitigation:* Enforce multiplicative CDR stacking + `50%` hard CDR floor + `20s` CD on `Elven Focus`.
   - **Watchpoint:** Confirm `Elven Focus` triggers when cooldown is *applied* (after cast/channel begins), never refunding cooldown retroactively or doubling via rapid double-click macro (`Inventory`/`PlayerInteractEvent` debounce).

---

### 3.3. DWARF (`dwarf`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 3 – `Khaz Drumm` (`floor_03_khaz_drumm`, Lv 17–23, Boss: *The Iron Colossus*).
   - **Lore & Fantasy:** Forge-hardened mountain kin of Khaz Drumm; immovable bulwarks whose dense physique shrugs off crushing blows at the cost of nimble footwork.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED` + `PROPOSED`):** `+5% DEF`, `giảm nhẹ tốc chạy`.
   - **M2.1 Implementation (`Measured`):** `RaceModifierRegistry` applies `StatType.DEF` `percent: +0.05`.
   - **Movement Penalty (`PROPOSED`):** `-3.0%` (`×0.97`) ground walk/sprint speed (`Attribute.MOVEMENT_SPEED` `MULTIPLY_SCALAR_1 = -0.03`).
   - **Guardrails:** Does **NOT** impair Soulslike Dodge dash vector/velocity or `0.4s` i-frames; minimum speed floor `>= 40%` base speed under enemy slows.

3. **Racial Skill (Slot 6): `Mountain Stance` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Giảm 20% sát thương nhận vào trong 4 giây."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.ANVIL`), Self-buff.
   - **Resource Cost & Cooldown:** `15 STA`, `28.0s` cooldown.
   - **Cast Time & Duration:** Instant (`0.0s` windup, usable as a reactive mitigation button); lasts `4.0s` (80 ticks).
   - **Mechanical Effect:** Reduces all incoming RPG damage (Physical, Magical, Elemental, DoT; **excludes** environmental void/fall or scripted wipe damage) by **`20%`** (`×0.80` incoming multiplier, applied **post-DEF/RES**). Also grants **`+20%` Poise damage resistance** (i.e. takes 20% less Poise loss from enemy hits) during the `4.0s` window so the Dwarf isn't trivially staggered out of their stance.
   - **Tradeoff & Counterplay:**
     - **No additional root/snare** on activation (the passive `-3%` move speed already represents Dwarf weight; adding a heavy slow on `Mountain Stance` would trap players in boss AoEs).
     - **Counterplay:** Displays stone/iron anvil particles (`BLOCK_CRACK` stone + `ENTITY_IRON_GOLEM_HURT` metallic clang). In PvP or smart boss phases, attackers can bait `Mountain Stance` and wait `4.0s` (`24s` vulnerability window) or apply True/Armor-shred mechanics if introduced later.

4. **Strengths & Weaknesses:**
   - **Strengths:** Best physical mitigation passive (`+5% DEF`); `Mountain Stance` (`-20%` all-type DR for `4.0s`) is an unconditional panic button against boss bursts when `Dodge` is on cooldown or out of STA (wait—costs `15 STA`, so keep `15 STA` reserve!).
   - **Weaknesses:** `-3%` movement speed slightly shrinks margin for walking out of large AoEs without dodging; zero offensive damage/crit amplification; passive `+5% DEF` provides no protection against pure Magical/Elemental attacks (`RES`).

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Vanguard** (top-tier Main Tank pairing `+5% DEF` with `Iron Wall` & `Mountain Stance`) and **Warden** (resilient frontline Cleric who survives melee dives while casting `Healing Light`).
   - **Off-Meta Viability:** **Arcanist** ("Battlemage" build using `Mountain Stance` to facetank chip damage while finishing `Meteor Fall` casts, relying on `Frost Nova` to offset `-3%` speed) & **Ranger** ("Turret/Siege Archer" sacrificing kiting speed for survival against dive mobs).

6. **Balance Risks & Exploit Vectors:**
   - **Critical Watchpoint (`QA Vector`):** **Vanguard + Dwarf Near-100% DR Chaining.** If Vanguard `Iron Wall` gives e.g. `40%–50% DR` and `Unbreakable` gives `50%+ DR`, additive stacking with `Mountain Stance` (`+20%`) could hit `90%–100%` invulnerability!
   - **Mandatory Guardrail:** All DR buffs MUST combine **multiplicatively** (`taken = base * (1 - 0.20) * (1 - DR_skill)`) and obey a **global `75%` DR cap** (`taken >= 0.25 * postDefResDamage`). Example: `50%` Iron Wall + `20%` Mountain Stance = `1 - (0.50 * 0.80) = 60% DR`, never `70%` or `100%`.

---

### 3.4. DRAKARI (`drakari`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 4 – `Drak'Thar` (`floor_04_drakthar`, Lv 24–30, Boss: *Crimson Dragon Lord*).
   - **Lore & Fantasy:** Dragonblooded warriors and pyromancers of the volcanic citadel Drak'Thar; fierce draconic fury and innate flame mastery, vulnerable to biting frost.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED` frame / `PROPOSED` hook):** `+4% DMG Lửa, -3% Kháng băng`.
   - **`races.yml` (`Measured`):** `stat-modifiers: {}`, `deferred-combat-notes: "+4% Fire DMG, -3% Frost RES (ap dung o M2.2+ DamageCalculator)"`.
   - **Operational Rules (`PROPOSED`):**
     - **Outgoing Fire Bonus:** Any damage instance tagged `ElementType.FIRE` receives `×1.04` multiplier (`+4% Fire DMG`).
     - **Incoming Frost Vulnerability:** Any damage instance tagged `ElementType.FROST` deals `×1.03` damage to a Drakari target (`+3%` Frost damage taken). *(Note: Using `×1.03` incoming Frost multiplier rather than `RES * 0.97` ensures the `-3%` weakness is consistent at Lv 1 `RES=10` as well as Lv 50 `RES=200`.)*

3. **Racial Skill (Slot 6): `Dragon Roar` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Gây sát thương diện rộng và làm chậm."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.BLAZE_POWDER`), Point-Blank AoE (radius **`5.0m`** around caster, hits up to `8` hostile targets; no friendly fire in PvE).
   - **Resource Cost & Cooldown:** `15 STA`, `24.0s` cooldown. *(Using `STA` keeps `Arcanist`'s `MP` pool free for spells while still costing a modest 15% of Lv 1 base STA for Vanguard/Ranger/Warden.)*
   - **Cast Time & Windup:** `0.35s` (`7 ticks`) roar windup (cancellable only by hard stun/Poise break); instant shockwave detonation at `0.35s`.
   - **Damage & Scaling (`PROPOSED`):**
     - **Element Tag:** **`ElementType.FIRE`** (automatically triggers Drakari's `+4% Fire DMG` passive on ALL 4 classes!).
     - **Adaptive Stat `S`:** `max(STR, INT, DEX, WIS)` so Vanguard (`STR`), Arcanist (`INT`), Ranger (`DEX`), and Warden (`WIS`) all scale cleanly.
     - **Formula Parameters:** `B = 18.0` (placeholder baseline aligned with Lv 1 `HP=100`, calibrated with Combat/Skill Designers in Phase 2), `M = 1.15` (moderate AoE skill multiplier—stronger than a Basic Attack, lighter than Class AoE like `Flame Burst` or Ultimates).
     - **Poise Damage:** Moderate Poise chip (`15.0` Poise damage) — interrupts light mob casts without being a full AoE stun.
   - **Crowd Control (`Slow`):** Applies **`-25%` Movement Speed Slow for `3.0s`** (`60 ticks`) to hit targets. Subject to global CC Diminishing Returns (DR) and Boss CC-resistance multipliers.
   - **Tradeoff & Counterplay:** `0.35s` windup telegraph (`ENTITY_ENDER_DRAGON_GROWL` + expanding `FLAME` ring particles) lets PvP/elite enemies Dodge (`0.4s` i-frames) out of the `5.0m` ring; `24s` CD prevents spam.

4. **Strengths & Weaknesses:**
   - **Strengths:** Only race with an **offensive AoE + CC** Skill on Slot 6, giving single-target classes (Ranger, Warden) valuable AoE peel; natural `+4% Fire DMG` synergy with Fire spells/weapons.
   - **Weaknesses:** `-3%` Frost resistance creates a real tactical hazard against Frost bosses/mobs (e.g. Floor 2/6/7 frost mechanics or `Arcanist Frost Nova` in PvP); passive provides zero value on non-Fire abilities unless using Fire-element weapons/runes (M3) or `Dragon Roar`.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Arcanist** (`+4% Fire DMG` amps `Flame Burst`, `Meteor Fall`, AND `Dragon Roar`, while `Dragon Roar`'s 5m slow keeps melee enemies trapped inside `Meteor Fall` / `Frost Nova`) and **Vanguard** (`Dragon Roar` adds AoE threat/peel alongside `Shield Bash` + `Heavy Strike`).
   - **Off-Meta Viability:** **Ranger** (uses `Dragon Roar` as an emergency 5m melee peel + slow when enemies jump past `Hunter Trap`) & **Warden** (grants solo Wardens faster AoE clear on Tower floors).

6. **Balance Risks & Exploit Vectors:**
   - **Critical Watchpoint (`QA Vector`):** **CC-Lock Chain (`Dragon Roar` + `Frost Nova` + `Shield Bash` + `Hunter Trap`).**
     - *Mitigation:* `Dragon Roar` applies **Movement Slow only (`-25%`)**, NOT Root/Stun/Freeze, and **must obey the global CC Diminishing Returns** table (e.g., repeated slows refresh up to reduced duration or share slow DR category). Bosses with Slow Immunity/Resistance cannot be kite-locked.
   - **Watchpoint:** Ensure Drakari Arcanist's `+4% Fire DMG` stays strictly at `4%` (not `+15%`), so High Elf (`+5% MP`, `-15% CD`) and Human (`+8%` all-elemental Resolve) remain fully competitive Arcanist choices.

---

### 3.5. BEASTFOLK (`beastfolk`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 5 – `Fenrir` (`floor_05_fenrir`, Lv 31–37, Boss: *Ancient Beast King*).
   - **Lore & Fantasy:** Feral hunters of the primordial wilds of Fenrir; unmatched agility and predatory precision, trading heavy plating for relentless pursuit.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED` + `PROPOSED`):** `+4% Tốc chạy`, `-2% DEF`.
   - **M2.1 Implementation (`Measured`):** `RaceModifierRegistry` applies `StatType.DEF` `percent: -0.02`.
   - **Movement Bonus (`PROPOSED`):** `+4.0%` (`×1.04`) ground walk/sprint speed (`Attribute.MOVEMENT_SPEED` `MULTIPLY_SCALAR_1 = +0.04`).

3. **Racial Skill (Slot 6): `Predator Instinct` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Tăng 12% CRIT trong 6 giây."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.RABBIT_FOOT`), Self-buff.
   - **Resource Cost & Cooldown:** `12 STA`, `26.0s` cooldown.
   - **Cast Time & Duration:** Instant (`0.0s` windup); lasts `6.0s` (120 ticks).
   - **Mechanical Effect (`CRITICAL TECHNICAL NOTE`):**
     - Applies **`+12.0` FLAT `CRIT`** (`ModifierOperation.FLAT`, NOT `PERCENT`!) via `StatManager.addCustomModifier` (or combat buff hook), adding **+12 percentage points** of Crit Chance (e.g., `5.0% -> 17.0%`, `30.0% -> 42.0%`), clamped at `StatType.CRIT` max `100.0%`.
     - *(Rationale: Under `CharacterStats.java`, `PERCENT 0.12` at Lv 1 `CRIT=5.0` would only yield `5.6%`, making the skill nearly invisible. Flat `+12.0` matches Blueprint intent across all levels.)*
   - **Tradeoff & Counterplay:** `23%` max uptime (`6s / 26s`); gives zero defensive stats (paired with `-2% DEF` passive, Beastfolk is punished if caught without Dodge). Visual/Audio cue: `ENTITY_WOLF_HOWL` (soft pitch) + crimson `CRIT` particles around hands.

4. **Strengths & Weaknesses:**
   - **Strengths:** Highest base movement speed (`+4%`), improving kiting, melee gap-closing, and boss AoE dodging without spending STA; strong `6.0s` crit window (`+12%` CRIT) pairs with multi-hit skills (`Rapid Volley`, `Rain of Arrows`, `Heavy Strike`).
   - **Weaknesses:** `-2% DEF` increases physical chip damage; `Predator Instinct` relies on Crit Multiplier and multi-hit rolls (less predictable than Human's flat `+8% DMG` on single-hit nukes); over-capping `CRIT` past `100%` wastes value at ultra-late gear levels.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Ranger** (natural fit with `DEX/AGI/CRIT`: `+4%` speed improves kiting alongside `Shadow Step`, and `+12% CRIT` supercharges `Precise Shot`/`Rain of Arrows`) and **Vanguard** (offensive Duelist/Bruiser Vanguard who closes distance quickly and crits with `Heavy Strike`).
   - **Off-Meta Viability:** **Arcanist** (Spell-Crit / Kite Mage using `+4%` speed to space `Arcane Bolt` and `+12% CRIT` before `Meteor Fall`—assuming spells can crit in `DamageCalculator`) & **Warden** (high-mobility field medic chasing fast allies to land `Purifying Wave`/`Healing Light`).

6. **Balance Risks & Exploit Vectors:**
   - **Watchpoint (`Crit Cap Waste & Over-Synergy`):** If Ranger base `CRIT` + gear + `StatConfig.baseStatsForLevel` bug reaches `88%+` CRIT, `Predator Instinct` clips `100%`. Fixing `StatConfig` CRIT level scaling (Phase 0 critical bug) is essential so normal CRIT stays ~`15%–45%` and `+12%` remains meaningful!
   - **Watchpoint (`Speed Kiting`):** `+4%` move speed + `Ranger Shadow Step` + `Dodge` must not exceed boss leap/ranged tracking speeds (handled via enemy AI & `Beastfolk` speed staying strictly at `+4%`, not `+15%`).

---

### 3.6. UMBRAKIN (`umbrakin`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 6 – `Noctharis` (`floor_06_noctharis`, Lv 38–45, Boss: *The Veiled Prophet*).
   - **Lore & Fantasy:** Shadow-touched denizens of Noctharis; elusive phantoms who slip past lethal strikes and vanish into dusk, though their shadow-bound essence resists restorative light.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED` frame / `PROPOSED` operationalization):** `+4% Né tránh, -3% Hồi máu nhận vào`.
   - **`races.yml` (`Measured`):** `stat-modifiers: {}`, `deferred-combat-notes: "+4% Dodge, -3% Healing Received (ap dung o M2.2+ Dodge/Heal)"`.
   - **Operational Rules (`PROPOSED`):**
     - **Primary (`+4% Né tránh`):** `+4.0%` **Passive Evasion Chance** against incoming direct weapon/projectile/spell hits (`DamageCalculator` miss roll -> displays `"EVADED"` feedback, `0` HP/Poise damage). **Excluded:** Does NOT evade DoT ticks, self-costs, fall/environmental damage, or flagged Boss Wipe Mechanics. *(Alternative for Phase 2 zero-RNG vote: `-8%` Dodge STA cost; see §1.2.)*
     - **Drawback (`-3% Hồi máu nhận vào`):** All incoming HP restoration (Warden heals, potions, life-steal, and passive HP regeneration) is multiplied by `0.97` (`×0.97`). Does **NOT** reduce Shield absorption values (`Sacred Shield`, `Arcane Shield`), preserving clean synergy with shield classes!

3. **Racial Skill (Slot 6): `Veil of Shadow` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Tàng hình trong thời gian ngắn."*
   - **Activation & Targeting:** Right-click Slot 6 (`Material.ENDER_PEARL`), Self-buff.
   - **Resource Cost & Cooldown:** `12 MP`, `30.0s` cooldown.
   - **Cast Time & Duration:** Instant (`0.0s` windup); lasts **`3.0s`** (`60 ticks`).
   - **Mechanical Effect & Anti-Exploit Rules (`PROPOSED`):**
     - Applies true invisibility (`PotionEffectType.INVISIBILITY` + hides held item/armor visually via packet or Paper equipment hide if desired, or standard invisibility + suppresses nameplate) for `3.0s`.
     - **Break Conditions (Immediate Cancel):**
       1. Caster performs **any attack** (Slot 1), casts any offensive/healing skill (Slots 2–5, 7), or triggers `Dodge`? *(Allowing Dodge without breaking, OR breaking only on offensive action: keeping Stealth intact during repositioning/walk is core, while attacking/casting breaks stealth immediately!)*
       2. Caster **takes any direct damage** (AoE/cleave/projectile hits still land—`Veil of Shadow` grants **0 i-frames**!).
       3. Duration `3.0s` expires.
     - **PvE Aggro Handling (Crucial Anti-Boss-Reset Rule):**
       - Against normal/elite mobs: temporarily drops target focus for `1.5s` (mobs pause/search last known location rather than tracking invisibly).
       - Against **Bosses** (especially solo!): `Veil of Shadow` causes the boss to lose precision aiming for `1.5s` (strikes last known spot) **WITHOUT resetting the Boss's HP or fight encounter**!
     - **Counterplay:** Emits a faint shadow-smoke burst (`LARGE_SMOKE` + `ENTITY_ENDERMAN_TELEPORT` soft whoosh) on cast, plus faint `ASH` footprint/particle trail every `0.3s` in PvP so observant players can cleave the area to reveal the Umbrakin.

4. **Strengths & Weaknesses:**
   - **Strengths:** Unique disengagement & reposition tool (`Veil of Shadow`) unmatched for solo survival or dropping aggro; `+4%` Evasion adds non-armor avoidance against heavy hits; `-3%` Healing Received does **not** penalize Shields.
   - **Weaknesses:** Zero direct damage or offensive stat boost; `-3%` Healing Received hurts prolonged attrition fights and slightly reduces Warden `Healing Light` efficiency; `Veil of Shadow` provides no i-frames against large AoE attacks.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Ranger** (stealth ambush/disengage pairs seamlessly with `Shadow Step` and `Hunter Trap`, kiting without relying heavily on healing) and **Arcanist** (`Veil of Shadow` + `Arcane Shield` gives cloth mages a reliable escape when cornered; shields bypass `-3%` healing penalty).
   - **Off-Meta Viability:** **Vanguard** (viable "Evasion/Threat-Drop Off-Tank" who uses `Veil` to drop fatal focus to a co-tank or reposition; `-3%` healing is noticeable on high-HP tanks) & **Warden** (healer aggro-dump with `Veil of Shadow`, relying on `Sacred Shield` over self-`Healing Light` so `-3%` healing barely matters).

6. **Balance Risks & Exploit Vectors:**
   - **Critical Watchpoint (`QA Vector`):** **Boss Reset / Infinite Stealth-Kite Abuse.** If `Veil of Shadow` breaks boss combat state, players could reset bosses to heal or cheese mechanics; if combined with `Ranger Shadow Step` + Dodge, players could stay untargetable too long.
   - **Mitigations:** `30s` cooldown (`10%` max uptime: `3s / 30s`), zero i-frames during stealth (AoEs reveal on hit), and explicit **No Boss Encounter Reset** flag on solo/party boss AI.

---

### 3.7. SERAPHIM (`seraphim`)

1. **Identity & Home Floor Connection (`CONFIRMED`):**
   - **Home Floor:** Floor 7 – `Aurelion` (`floor_07_aurelion`, Lv 46–50+, Boss: *Celestial Sentinel*).
   - **Lore & Fantasy:** Radiant celestial-blooded guardians of the highest seal; natural wards against arcane corruption and protectors of allies, tempered by restrained lethal precision.

2. **Passive Ability Exact Interpretation & Modifiers:**
   - **Blueprint Passive (`CONFIRMED` + `PROPOSED`):** `+4% Kháng phép`, `-3% CRIT DMG`.
   - **M2.1 Implementation (`Measured`):** `RaceModifierRegistry` applies `StatType.RES` `percent: +0.04`.
   - **`CRIT DMG` Hook (`PROPOSED`):** Reduces Crit Damage Multiplier by **`0.03` (`-3` percentage points)** in `DamageCalculator` (e.g. `1.50x -> 1.47x`, floored `>= 1.05x`). Does **NOT** reduce base non-crit damage, shield strength, or non-crit healing.

3. **Racial Skill (Slot 6): `Celestial Blessing` (`CONFIRMED` name/hook; `PROPOSED` specs):**
   - **Blueprint Description:** *"Tạo khiên cho nhóm."* (`MASTER_BLUEPRINT.md` L1183: *"Seraphim ưu tiên tạo khiên cho thành viên Party."*)
   - **Activation & Targeting:** Right-click Slot 6 (`Material.FEATHER`), Self + Party AoE (`10.0m` radius).
   - **Resource Cost & Cooldown:** `15 MP`, `30.0s` cooldown.
   - **Cast Time & Duration:** Instant (`0.0s` windup); shield barrier lasts **`5.0s`** (`100 ticks`) or until depleted.
   - **Shield Magnitude (`PROPOSED`):**
     - Scales cleanly with character progression (`Base Shield = 15% of Caster's Max HP`, OR `B_shield + WIS * R_shield` — **`15% Max HP`** is universally useful for Vanguard/Warden/Arcanist/Ranger alike, while WIS-focused Wardens could gain a minor `+WIS` bonus if Class/Skill Designers prefer!). Let's propose **`12% Caster Max HP + 0.5 * WIS`** (with Lv 1 `HP=100, WIS=10` -> `12 + 5 = 17` shield = `17%` EHP buffer; scales fairly for both tanky Vanguards and high-WIS Wardens!).
   - **Solo vs Party Fallback Rules (`MANDATORY M2.2 HOOK`):**
     - **M2.2 Solo / Pre-`PartyManager` Mode:** Grants **`100%` of the shield to the Caster** (`Self`). Never fails when solo and never shields random non-party players.
     - **M6 `PartyManager` Mode (Forward Contract):** Grants **`100%` shield to Caster** + **`75%` shield to up to `4` party members within `10.0m`**, sorted by **lowest current HP%** first (honoring Blueprint priority if party size ever exceeds range/cap).
   - **Tradeoff & Counterplay:**
     - **Shield Cap Rule:** Active total shield on any player (from `Celestial Blessing` + `Sacred Shield` + `Arcane Shield` + `Divine Sanctuary`) is **capped at `50%` of target's Max HP**; casting `Celestial Blessing` refreshes/takes the higher shield value rather than stacking infinitely.
     - **Counterplay:** Visual golden wing/halo burst (`END_ROD` + `BLOCK_BEACON_ACTIVATE` chime); shield absorbs direct damage before HP, while Shield-breaking / heavy burst or waiting `5.0s` (`25s` downtime) exposes the target.

4. **Strengths & Weaknesses:**
   - **Strengths:** Best natural magical defense (`+4% RES`); `Celestial Blessing` provides both clutch solo survivability and premier 5-player party utility; `-3% CRIT DMG` penalty has near-zero impact on non-crit Tanks, Wardens, and raw-INT builds.
   - **Weaknesses:** `-3% CRIT DMG` hurts pure crit-stacking DPS builds; zero offensive stat/damage steroid on Slot 6; `30.0s` cooldown leaves long vulnerability gaps if mis-timed.

5. **Class Synergies & Off-Meta Viability:**
   - **Best Synergies:** **Warden** (premier Support synergy—stacks `+4% RES` with Warden's `RES` primary stat and layers `Celestial Blessing` cleanly with `Healing Light`/`Guardian Bond`) and **Vanguard** (top-tier Anti-Magic Tank—covers Vanguard's low base `RES` while `Celestial Blessing` scales off Vanguard's high `VIT`/`Max HP`!).
   - **Off-Meta Viability:** **Arcanist** (Anti-Mage Control build pairing `+4% RES` with `Arcane Shield` for huge survivability, skipping CRIT runes in favor of flat INT/WIS) & **Ranger** (defensive/utility Ranger trading a tiny `-3%` crit multiplier for survivability against magic bosses—strictly off-meta DPS, yet genuinely sturdy in solo Tower pushes!).

6. **Balance Risks & Exploit Vectors:**
   - **Critical Watchpoint (`QA Vector`):** **Shield Stacking Immortality (`Warden` + `Seraphim` + `Arcanist`).** A Seraphim Warden stacking `Sacred Shield` + `Celestial Blessing` + `Divine Sanctuary` (or 5 Seraphims in one party chaining `Celestial Blessing` every 6 seconds!) could achieve near-permanent barrier uptime.
   - **Mandatory Guardrails:**
     1. **Shared Shield Ceiling:** Total active RPG shield on any character cannot exceed `50%` of their `Max HP`.
     2. **Per-Target Racial Shield Debuff (`Celestial Grace` Cooldown):** An ally who receives `Celestial Blessing` from *any* Seraphim cannot receive another `Celestial Blessing` shield from another Seraphim for `15.0s` (prevents 5-Seraphim party rotation exploits!).

---

## 4. Complete 28 Class × Race Combination Matrix

**Goal:** Ensure **zero mandatory race** for any class (every class has 2–3 distinct top-tier races depending on playstyle) and **zero unplayable/dead combination**.

**Tier Legend:**
- **S (Optimal Synergy):** Race passive + Slot 6 directly amplify the class's primary win condition.
- **A (Strong Competitive):** Strong practical value or shores up a key class weakness; fully competitive in endgame/raids.
- **B (Viable / Niche):** Cohesive off-meta playstyle with clear tactical trade-offs; completely viable for Tower clear.
- **C (Challenging Off-Meta):** Partial stat friction (e.g. `-3% CRIT DMG` on CRIT Ranger, or `-3% Healing` on Warden), yet retains meaningful utility (`Celestial Blessing` / `Veil of Shadow`)—never "dead".

| Race \ Class | **Vanguard** (`STR, VIT, DEF`) | **Arcanist** (`INT, WIS`) | **Ranger** (`DEX, AGI, CRIT`) | **Warden** (`WIS, VIT, RES`) |
|---|---|---|---|---|
| **Human** (`+3% DEF/CRIT/RES`, `+8% DMG`) | **A** – Balanced Bruiser/Off-Tank; faster aggro/clear, zero speed loss | **A** – All-Elemental Mage; `+8%` amps all 3 elements + extra cloth DEF/RES | **A** – Consistent DPS Ranger; boosts DEF/RES/CRIT + reliable `Resolve` burst | **A** – Solo-Friendly Hybrid Warden; solves Warden's low solo damage |
| **High Elf** (`+5% MP, -2% HP`, `-15% CD`) | **B** – CDR Tank (`Unbreakable`/`Iron Wall` uptime; `-2% HP` trade) | **S** – Classic Archmage (`+5% MP` + faster `Meteor Fall`/`Frost Nova`) | **B** – Tempo/Trap Ranger (faster `Rain of Arrows`/`Shadow Step`; MP unused) | **S** – Mana-Sustain Healer (`+5% MP` + faster `Divine Sanctuary`/`Purifying Wave`) |
| **Dwarf** (`+5% DEF, -3% Spd`, `-20% DR`) | **S** – Bulwark Main Tank (highest physical EHP + `Mountain Stance`) | **B** – Battlemage (survives dive to finish `Meteor Fall`; slower kiting) | **B** – Siege/Turret Ranger (trades kiting speed to tank unavoidable hits) | **A** – Frontline Cleric (covers Warden's physical DEF gap + panic DR) |
| **Drakari** (`+4% Fire, -3% Frost`, Fire AoE+Slow) | **A** – AoE Bruiser (`Dragon Roar` adds AoE peel/threat scaling off `STR`) | **S** – Pyromancer (`+4%` on `Flame Burst`, `Meteor Fall` & `Dragon Roar`) | **B** – Skirmish Ranger (`Dragon Roar` scales off `DEX` for melee peel + slow) | **B** – Battle Support (`Dragon Roar` scales off `WIS` for solo clear + peel) |
| **Beastfolk** (`+4% Spd, -2% DEF`, `+12% CRIT`) | **A** – Mobile Crit-Bruiser (fast gap-close + `Heavy Strike` crit burst) | **A** – Kite/Crit Mage (`+4%` speed spacing + spell-crit burst) | **S** – Classic Hunter (synergizes with `AGI/CRIT` + superior kiting) | **B** – Field Medic (`+4%` speed reaches kiting allies quickly; crit heals/DPS) |
| **Umbrakin** (`+4% Eva, -3% Heal`, `3s Stealth`) | **B** – Evasion/Reset Off-Tank (4% evade + aggro drop; `-3%` heal hurts) | **A** – Phantom Mage (`Veil` escape + `Arcane Shield` ignores `-3%` heal) | **S** – Assassin Sniper (`Veil of Shadow` + `Shadow Step` stealth ambush) | **C** – Shadow Cleric (`Veil` drops healer aggro, but `-3%` self-heal friction) |
| **Seraphim** (`+4% RES, -3% CRIT DMG`, `Shield`) | **S** – Anti-Magic Tank (`+4% RES` plugs magic gap; HP-scaled party shield) | **A** – Ward Mage (`+4% RES` + double shield safety; non-crit INT build) | **C** – Sentinel Ranger (very tanky vs mages, but `-3% CRIT DMG` clashes with `CRIT`) | **S** – Celestial Support (stacks `RES` + party shield synergy; near-zero penalty) |

### 4.1. Balance Audit of the 28 Combinations (`Calculated` / `Estimated`)
1. **No Mandatory Race per Class:**
   - **Vanguard:** `Dwarf` (Physical Tank) vs `Seraphim` (Magic/Party Tank) vs `Human`/`Drakari`/`Beastfolk` (Offensive Bruiser).
   - **Arcanist:** `High Elf` (CDR/Mana) vs `Drakari` (Fire AoE Burst) vs `Human`/`Umbrakin`/`Seraphim` (All-element / Survivability).
   - **Ranger:** `Beastfolk` (Kite/Crit) vs `Umbrakin` (Stealth/Evasion) vs `Human` (Sustained Consistency).
   - **Warden:** `Seraphim` (Shield/RES) vs `High Elf` (Mana/CDR) vs `Dwarf`/`Human` (Frontline/Solo).
2. **Every Race Has Clear Identity & Top Homes:**
   - Human (`4× A`), High Elf (`2× S, 2× B`), Dwarf (`1× S, 1× A, 2× B`), Drakari (`1× S, 1× A, 2× B`), Beastfolk (`1× S, 2× A, 1× B`), Umbrakin (`1× S, 1× A, 1× B, 1× C`), Seraphim (`2× S, 1× A, 1× C`).
3. **Why the Two `C` Pairs (`Umbrakin Warden`, `Seraphim Ranger`) Are Acceptable:**
   - Neither is broken or unplayable: `Umbrakin Warden` still provides full party heals/shields (`Sacred Shield` isn't reduced by `-3%` healing) plus stealth aggro-dump; `Seraphim Ranger` trades ~0.7%–1.5% crit DPS for `+4% RES` and an emergency shield. Both represent authentic trade-offs rather than trap dead-ends.

---

## 5. Open Decisions (`PENDING_OWNER`) & Phase 2 Cross-Review Dependencies

1. **`PENDING_OWNER` – Human Secondary Stats (`races.yml`):** Confirm `def: 0.03, crit: 0.03, res: 0.03` (`percent`) as the final M2.2 definition of `+3% chỉ số phụ`.
2. **`PENDING_OWNER` / Phase 2 (`Combat Designer`) – Umbrakin `+4% Né tránh`:** Align between **Primary (`+4%` Passive Evasion on direct non-wipe hits)** vs **Zero-RNG Alternative (`-8%` Dodge STA cost)**.
3. **Phase 2 (`Combat Designer`) – `DamageCalculator` Hooks:**
   - Confirm `ElementType.FIRE` (`×1.04`) and `ElementType.FROST` (`×1.03` incoming) for Drakari.
   - Confirm `-0.03` additive Crit Multiplier (`1.50x -> 1.47x`) for Seraphim.
   - Confirm `Attribute.MOVEMENT_SPEED` (`-3%` Dwarf / `+4%` Beastfolk) is decoupled from Dodge dash velocity and obeys a `>= 40%` movement slow floor.
4. **Phase 2 (`Skill Designer` & `QA Analyst`) – Guardrails:**
   - Confirm Slot 6 adaptive primary-stat scaling (`S = max(STR, INT, DEX, WIS)`) for `Dragon Roar`, and flat `+12.0 CRIT` (`ModifierOperation.FLAT`) for `Predator Instinct`.
   - Confirm **50% global CDR floor**, **75% multiplicative DR cap**, **50% Max HP Shield cap**, **15s `Celestial Grace` anti-chain debuff**, and **No Boss Encounter Reset** on `Veil of Shadow`.
   - Confirm M2.2 Solo Fallback for `Celestial Blessing` (`100%` self-shield) before M6 `PartyManager`.
