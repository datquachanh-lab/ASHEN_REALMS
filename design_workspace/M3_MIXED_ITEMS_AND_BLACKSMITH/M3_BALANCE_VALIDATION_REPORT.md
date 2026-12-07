# M3_BALANCE_VALIDATION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Test Suite:** `M3AdversarialAndBalanceTest.bal01` (`#29`)
> **Date:** 2026-12-06
> **Status:** `PASS` (All `28` Race × Class combinations × `3` Stages = `84` `[M3-BALANCE]` rows finite, positive, and strictly increasing)

---

## 1. Evaluation Methodology (`#29`)

- **Matrix:** `7` Races (`Human`, `High Elf`, `Dwarf`, `Beastfolk`, `Umbrakin`, `Seraphim`, `Drakari`) × `4` Classes (`Vanguard`, `Arcanist`, `Ranger`, `Warden`) × `3` Gear Stages:
  - `EARLY`: `T1 Common`
  - `MID`: `T4 Rare`
  - `LATE`: `T7 Mythic` (full `7`-slot loadout + runes + `6`-piece set bonus)
- **Pipeline:** Real `StatManager` + `EquipmentStatProvider` + `DamageCalculator` + `SkillDefinition`.
- **Note on Tuning:** Numeric item/rune/set parameters in `config/{items,runes}.yml` remain tagged `# PROPOSED / PENDING_OWNER` (`P05`).

---

## 2. Measured `[M3-BALANCE]` Highlights (`#29`)

| Class | Representative Weapon | Weapon Power (`EARLY -> MID -> LATE`) | `EARLY` DPS Range | `MID` DPS Range | `LATE` DPS Range | EHP Notes |
|---|---|---|---|---|---|---|
| **Vanguard** | `wpn_vanguard_greatsword` | `18.00 -> 32.28 -> 74.03` | `20.53..20.64` | `49.18..49.48` | `211.05..212.81` | `118.58..121.72 -> 126.10..129.72 -> 148.07..153.10` |
| **Arcanist** | `wpn_arcanist_staff` | `16.00 -> 28.70 -> 65.80` | `15.21..15.29` | `37.76..37.99` | `167.71..169.10` | Finite positive scaling across all 7 races |
| **Ranger** | `wpn_ranger_longbow` | `16.00 -> 28.70 -> 65.80` | `19.67..19.79` | `43.06..43.41` | `173.04..175.24` | Finite positive scaling across all 7 races |
| **Warden** | `wpn_warden_tower_mace` | `15.00 -> 26.90 -> 61.69` | `16.74..16.83` | `41.61..41.87` | `184.72..186.26` | `LATE` EHP up to `177.86` |

---

## 3. Invariants Verified

- `EARLY (T1 Common) < MID (T4 Rare) < LATE (T7 Mythic)` holds strictly for `WeaponPower`, `DPS`, and `EHP` across all `28` Race × Class combinations.
- `0` `NaN`, `0` `Infinity`, and `0` non-positive values across all `84` evaluated `[M3-BALANCE]` rows.
