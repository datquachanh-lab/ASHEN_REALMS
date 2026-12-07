# M3_UX_41_COMPLETE_ASSET_COVERAGE_MATRIX.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Source Manifests:** `weapon_coverage_matrix_588.json`, `armor_coverage_matrix.json`, `tooltip_viewport_matrix.json`, `DOMAIN_E_STATUS.json`

---

## 1. Domain A — Complete Weapon Matrix (`7 Races × 12 Weapon Lines × 7 Tiers = 588 Cells`)

| Coverage Status | Count | Details |
|---|---:|---|
| `PRODUCED_3D_MODEL` | **96** | `28` primary T1 racial weapons + `5` T2..T7 `human_vanguard` (`T2..T7` = 6 incl. T1) + `6` T2..T7 `seraphim_vanguard_broadsword` + `63` secondary T1 racial models (`9` lines × `7` races) — deduplicated across R1/R2 (`82` `_r2.blend` + `14` R1 primary non-rebuilt = `96` unique produced cells) |
| `MODULAR_REUSABLE_VARIANT` | **492** | T2..T7 tier-trim variants mapped modularly from the `12/12` dedicated T1 weapon line geometries across all `7` races |
| `MISSING_GEOMETRY_LINE` | **0** | Resolved in R2 (`dwarf` `arcanist/grimoire` & `ranger/crossbow` now built) |
| `MISSING_CONCEPT` | **0** | Resolved in R2 (`12/12` weapon lines have dedicated 3D voxel geometry) |
| **Total Weapon Matrix Cells** | **588** | **100% covered** (`96` produced + `492` modular variants) |

### 12 Weapon Lines Covered (`4` Classes × `3` Lines)
- **Vanguard:** `broadsword`, `longsword`, `warhammer`
- **Arcanist:** `staff`, `grimoire`, `wand`
- **Ranger:** `bow`, `crossbow`, `twin_daggers`
- **Warden:** `mace`, `halberd`, `runic_blade`

---

## 2. Domain B & C — Characters (`14`) & Character Profiles (`14`)

| Domain | Expected | R2 Produced | Coverage & Status |
|---|---:|---:|---|
| **Domain B (3D Characters)** | **14** (`7` races × `2` genders) | **14** `_r2.blend` (`98` renders: `7` views × `14`) | **14/14** (`INTERNAL_QA_PASSED` — `93/100` avg `#103`) |
| **Domain C (Character Profiles)** | **14** (`13` original in `VREF-UI-MAIN` + `1` missing `umbrakin_female`) | **13** original preserved + **1** `character_profile_umbrakin_female.png` (`1448x1086`, `_r2` render) | **14/14** (`13` preserved + `1` produced) |

---

## 3. Domain D — Complete Armor Matrix (`7 Races × 4 Classes × 2 Genders × 7 Tiers = 392 Cells`)

| Coverage Status | Count | Details |
|---|---:|---|
| `PRODUCED_3D_ARMOR_SET` | **16** | `human_vanguard_t1..t7` (`7`), `human_{arcanist,ranger,warden}` (`3`), plus `6` racial representative sets (`dwarf`, `high_elf`, `drakari`, `umbrakin`, `beastfolk`, `seraphim`) |
| `CONCEPT_APPROVED_MISSING_3D_VARIANT` | **321** | Covered by `ACB-01/03/04/05/06/07` boards; 3D variant not yet built in `M3-UX-S0` |
| `MASTER_SHEET_ONLY_MISSING_ACB02_AND_3D` | **55** | `high_elf` (`ACB-02` missing from `VREF-ARM-3D/`, only master sheet `74a2daea...png` exists) |
| **Total Armor Matrix Cells** | **392** | **16/16** produced sets verified on **both** Male Classic `4px` (`*_equipped.png`) and Female Slim `3px` (`*_equipped_female.png`) `_r2` characters (`male_female_attachment_checks_verified_count: 16`) |

> **Client Limitation Note:** Vanilla Minecraft Java `1.21.4` renders 3D armor geometry in GUI/hand via `items/armor/*.json` + `models/item/armor/*.json`, while worn entity rendering uses `equipment/*.json` 2D `64x32` biped layers (`CLIENT_LIMITATION`; BetterModel `UNAPPROVED`).

---

## 4. Domain E, Domain F, and VIS-10 Coverage

| Domain | Scope | Produced Count | Status |
|---|---|---:|---|
| **Domain E (UI Unblocked)** | `6` Blacksmith primary tabs (`CRAFT_T1`, `TIER_UPGRADE`, `REPAIR`, `RUNE_INFUSION`, `STONE_FUSION`, `STAT_PREVIEW`) + `action_socket_repair.png` + `10` VIS components + sheets | **25** PNGs (`13` Blacksmith tab PNGs) | `INTERNAL_QA_PASSED` (Unblocked); `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` **`BLOCKED`** |
| **Domain F (Skills)** | `31` `skills.yml` icons + `7` state overlays + sheet | **39** PNGs (`31/31` parity) | `INTERNAL_QA_PASSED` (`95/100`) |
| **VIS-10 (Tooltips)** | Mockup PNGs + `ashen:bronze` `1.21.4` nine-slice sprites | **41** tooltip PNGs + **18** `1.21.4` sprite/mcmeta files | `INTERNAL_QA_PASSED` (`tooltip_viewport_matrix.json` 41/41) |
