# M3_UX_53_TOOLTIP_STAT_DATA_MAPPING.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (`VIS-10`, **Revision 2 — R2**)  
> **Scope:** Read-only stat mapping from M2.2/M3 domain models to player-facing tooltip lines (zero M2.2 formula changes).

---

## 1. Stat & Attribute Mapping Table

| Player-Facing Label | Source Domain / Field | Formatting & Rounding | Notes |
|---|---|---|---|
| **Item Tier** | Equipment `tier` (`1..7`) | `[T1]` .. `[T7]` | Color-coded by tier |
| **Attack Power / DMG** | Weapon `baseDamage` + tier scaling | Integer or `1` decimal | Vanilla `ATTRIBUTE_MODIFIERS` cleared |
| **Defense / DEF** | Armor `baseDefense` + tier scaling | Integer | Combined with `DamageCalculator` |
| **Max HP / MP / STA / Poise** | `StatManager` bonus modifiers | `+N` (`#55FF55`) | Matches `VREF-UI-MAIN` 9-stat panel |
| **Crit Chance / Crit DMG** | `critChance`, `critDamage` | `+X.X%` | Displayed in secondary stat block |
| **Rune Sockets** | `unlockedSockets`, `maxSockets` (`1..3`), `brokenSockets` | `◆` Filled / `◇` Empty / `✖` Broken / `🔒` Locked | Mirrors `RuneInfusionService` state |
| **Enhancement Pity** | `pityCount` / `pityMax` | `Pity: X/Y` | Shown on Tier Upgrade / Equipment lore |

---

## 2. Forbidden Leaks (`DEF-R2-TTP-02`)

- Never render `EquipmentManager.previewEquip`, `ThreadLocal`, `DB/Cache Mutation`, `mat_floor_*`, `stone_t*`, `rune_*`, or `wpn_*` in any player-facing tooltip line.
