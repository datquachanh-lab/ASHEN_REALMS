# M3_UX_46_CHARACTER_PROFILE_FINAL_GALLERY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Scope:** `14/14` Character Profiles (`13` preserved `VREF-UI-MAIN` profiles + `1` R2-recomposited `character_profile_umbrakin_female.png`) & `14/14` Domain B `_r2` Character Models (`98` renders).

---

## 1. Domain C — `umbrakin_female` Profile Card (`R2 Recomposited`)

- **Output Path:** `asset_workspace/m3_ux/textures/ui/character_profile_umbrakin_female.png`
- **Dimensions:** `1448x1086` (exact `VREF-UI-MAIN` frame parity: gold corner filigree, parchment panel, `#49352D` headers, `HP/MP/STA/Poise` bars, 9-stat layout).
- **R2 Update (`#102`):** Recomposited using the fixed `_r2` render `asset_workspace/m3_ux/renders/characters/umbrakin_female/umbrakin_female_transparent.png` (`121x278` on pedestal), featuring the spiked obsidian crown + purple crystal, white bangs, orthogonal silver hair UVs, and tattered shadow cape (`DEF-R2-CHR-01`, `DEF-R2-CHR-02` fixed).

---

## 2. Complete 14-Variant Character Gallery (`7 Races × 2 Genders`)

| Race | Male (`_r2.blend` / Profile) | Female (`_r2.blend` / Profile) | R2 Visual QA (`#103`) |
|---|---|---|---|
| **Human** | `human_male` (`4px` Classic) + `VREF-UI-MAIN` | `human_female` (`3px` Slim) + `VREF-UI-MAIN` | `93/100` (`human_male` inspected) |
| **Dwarf** | `dwarf_male` (`4px` Classic) + `VREF-UI-MAIN` | `dwarf_female` (`3px` Slim, twin braids) + `VREF-UI-MAIN` | `93/100` (`dwarf_female` inspected) |
| **High Elf** | `high_elf_male` (`4px` Classic) + `VREF-UI-MAIN` | `high_elf_female` (`3px` Slim) + `VREF-UI-MAIN` | `INTERNAL_QA_PASSED` |
| **Drakari** | `drakari_male` (`4px` Classic) + `VREF-UI-MAIN` | `drakari_female` (`3px` Slim, swept horns + tail) + `VREF-UI-MAIN` | `93/100` (`drakari_female` inspected) |
| **Umbrakin** | `umbrakin_male` (`4px` Classic) + `VREF-UI-MAIN` | `umbrakin_female` (`3px` Slim, obsidian crown) + **NEW `character_profile_umbrakin_female.png`** | `92/100` (`umbrakin_female` inspected) |
| **Beastfolk** | `beastfolk_male` (`4px` Classic, wolf-pelt hood + ears) + `VREF-UI-MAIN` | `beastfolk_female` (`3px` Slim, fox ears) + `VREF-UI-MAIN` | `93/100` (`beastfolk_male` inspected) |
| **Seraphim** | `seraphim_male` (`4px` Classic) + `VREF-UI-MAIN` | `seraphim_female` (`3px` Slim, layered feathered wings) + `VREF-UI-MAIN` | `94/100` (`seraphim_female` inspected) |

- **Render Views per Character (`7 × 14 = 98` PNGs):** `front`, `back`, `left`, `right`, `three_quarter`, `transparent`, `uv` under `asset_workspace/m3_ux/renders/characters/<char_id>/`.
