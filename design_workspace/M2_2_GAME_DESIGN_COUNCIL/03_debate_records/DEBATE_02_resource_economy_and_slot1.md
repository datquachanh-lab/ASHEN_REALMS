# DEBATE 02 – Resource Economy, Regen Rate, Hybrid Costs & Slot 1 Unification

**Status:** `CONSENSUS` (Minority preference logged on Vanguard `Iron Wall` resource type)  
**Cycles Run:** 1 (Numerical dispute resolved between `0.015/0.018` vs `0.030/0.035` cost growth)  
**Participants:** `@combat-designer`, `@skill-designer`, `@class-designer`, `@balance-analyst`, `@qa-exploit-analyst`, `@coordinator`

---

## 1. Disputed Mechanic
1. **Lv 50 Infinite MP/STA Loops (`NUM-02`, `CR-01`, `CR-QA-03`):** High `%Max` combat regen (`14+4% STA`, `2+1.5% MP`), free Slot 1 STA/MP refunds, and flat skill costs caused `T_OOM > 60s` and `T_OOS > 60s` (breaking `G3`: pure spam without weaving MUST exhaust in `12–22s`), plus a net-positive MP loop on `Warden`.
2. **Slot 1 Mechanics:** `01` used Vanilla right-click bow draw for Ranger (violating Blueprint II.2 Left-Click Slot 1); `02` / `04` differed on Slot 1 MP/STA restores and Warden `WIS` vs `STR`.
3. **Level-Scaled Cost Rate (`01/02` vs `04/05`):** Even with tightened regen (`1.5 + 0.5% MaxMP/s`), `0.015/lv` (`1.735×` at Lv 50) left Lv 50 Arcanist `T_OOM ~30s` and Warden `~40s`, above `G3`'s `12–22s` cap.

## 2. Competing Proposals & Compromise
- **Slot 1 Left-Click Unification (`UNANIMOUS`):**
  - All 4 classes use **Left-Click Slot 1** (`0` cost, no Vanilla Bow draw; `draw windup` reserved for Slot 2 `Precise Shot`).
  - Vanguard (`STR, Phys, M=1.00`), Ranger (`DEX, Phys, M=1.00`), Arcanist (`INT, Arcane, 12m Bolt, M=0.75`, weaker than Slot 2 `Arcane Bolt`), Warden (`WIS, Holy, 3.5m Melee, M=0.80`).
  - Slot 1 resource restore removed from Vanguard, Ranger, and Arcanist (Arcanist keeps `Arcane Resonance` detonation `+4/+8 MP` setup loop). Retained ONLY on **Warden Slot 1 (`+3 MP`, `1.5s ICD`)** + `Shield Rebuke (+4 MP)`, alongside `Healing Light` CD raised to **`7.5s`**, preventing infinite backline heal-bot spam while keeping melee battle-cleric weaving viable.
- **Combat Regen & Delays (`UNANIMOUS`):**
  - `MP`: **`1.5 + 0.5% MaxMP/s`** (`2.5s` spend delay; `OOC 6.0% MaxMP/s`).
  - `STA`: **`8.0 + 2.5% MaxSTA/s`** (`1.2s` Dodge delay / `0.5s` skill delay; `OOC 25 + 10% MaxSTA/s`).
  - `HP`: **`0/s`** in combat (`OOC 3.0% MaxHP/s`); `POISE`: **`12%/s`** (`4.0s` delay; `OOC 25%/s`).
  - Option A Dirty-Flush Hygiene: Never call `ResourceManager.restore(...)` when `current >= max`.
- **Level-Scaled Skill Costs & Vanguard `Iron Wall` Resource (`RULING`):**
  - Lock **MP skill cost:** `MP_cost(L) = round(baseCost * (1 + 0.030 * (L - 1)))` (`2.47×` at Lv 50; Lv 1 bases Arcanist `10/20/18/22/45`, Warden `18/22/22/24/50`). (`0.030/lv` sits tightly within `05`'s calculated `14–22s` window and avoids `0.035/lv` over-starving Hybrid builds; Phase 4 `balance_model.py` will verify exact `T_OOM`).
  - Lock **STA skill cost:** `STA_cost(L) = round(baseCost * (1 + 0.008 * (L - 1)))` (`1.39×` at Lv 50, matching `agi-to-sta=1.0`), keeping **Dodge fixed at `25.0 STA`** for muscle memory.
  - Lock **Vanguard `Iron Wall` on `MP` (`22 MP` scaled, `18s` CD, `4.5s`, `-35%` incoming DR, KB Immune, `6m` Taunt)** so Lv 5 Vanguard doesn't instant-OOS when combining skills + Dodge, while giving Vanguard a meaningful MP budget (note: Phase 4 will verify `High Elf Vanguard` doesn't dominate because `Iron Wall` still leaves `Unbreakable`, `Shield Bash`, `Heavy Strike`, `Counter Stance`, and `Dodge` on STA).

## 3. Exploit & Feasibility Check
- Eliminates infinite spam (`G3`) and Warden net-positive MP healing loops (`TM-B04`), keeps zero-cost Slot 1 compliant with `CharacterResources.consume` (`skip <= 0`), zero SQLite changes.

## 4. Minority Opinion Recorded
- `@combat-designer` & `@skill-designer` noted a preference for keeping `Iron Wall` on `20 STA` (`+35% DEF / +20% RES`) to preserve pure-martial theme if Vanguard STA budget holds; retained on `22 MP` (`-35% DR`) per `@class-designer` & `@balance-analyst` math to prevent `K=150` weak returns and Lv 5 STA lock, subject to Phase 4 `balance_model.py` verification across all 7 Vanguard races.
