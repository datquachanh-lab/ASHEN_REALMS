# M3_UX_47_WEAPON_AND_ARMOR_RENDER_GALLERY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Total Renders:** `824` Weapon PNGs + `272` Armor PNGs (`1,096` PNGs) under `asset_workspace/m3_ux/renders/`

---

## 1. Domain A — Weapon R2 Render Gallery (`824` PNGs)

- **DEF-R2-WPN-01..03 Rebuilt Showcase (`19` models):**
  - `dwarf_vanguard_t1` (**92/100**): Broad Runeforge Cleaver with rune studs & copper/gold trim.
  - `beastfolk_vanguard_t1` (**92/100**): Jagged bone-fang Wildmane Cleaver with emerald crystal teeth.
  - `seraphim_vanguard_broadsword_t1..t7` (**93/100**): Winged crossguard + haloed pommel; integrated T7 cyan/gold blade flanges.
  - `human_vanguard_t1..t7` (**93/100** on T7): Clean T1→T7 progression with integrated multi-tiered crossguard & fuller filigree (zero floating sticks).
  - `drakari_arcanist_t1` (**93/100**): Glowing magma rune orb + spiked dragon-claw cage.
  - `umbrakin_warden_t1` (**94/100**): 8-pointed Twilight Seal star sigil + crystal spikes.
  - `high_elf_ranger_t1` (**92/100**): Sweeping curved elven limbs + emerald leaf/wing motifs.
- **9 Secondary Weapon Lines (`63` models = `9` lines × `7` races at T1, `90–92/100`):**
  - `vanguard_longsword`, `vanguard_warhammer`, `arcanist_staff`, `arcanist_grimoire`, `arcanist_wand`, `ranger_crossbow`, `ranger_twin_daggers`, `warden_halberd`, `warden_runic_blade`.
- **Views per Model:** `front`, `back`, `left`, `right`, `three_quarter`, `gui`, `transparent`, `uv` in `asset_workspace/m3_ux/renders/weapons/<weapon_id>/`.

---

## 2. Domain D — Armor R2 Render Gallery (`272` PNGs, `16` Sets × `64` Pieces)

| Armor Set Group | Sets (`16`) | R2 Visual QA (`#118`) | Male & Female `_r2` Equipped Verification |
|---|---|---|---|
| **Human Vanguard Progression** | `human_vanguard_t1..t7` (`7` sets) | `92/100` (`t1`, `t7` inspected) | `*_equipped.png` (Male `4px`) + `*_equipped_female.png` (Female `3px` + `tunic_skirt`) |
| **Human Class Archetypes** | `human_arcanist`, `human_ranger`, `human_warden` (`3` sets) | `93/100` (`human_arcanist` inspected) | `*_equipped.png` + `*_equipped_female.png` |
| **Racial Representative Sets** | `dwarf_armor`, `high_elf_armor`, `drakari_armor`, `umbrakin_armor`, `beastfolk_armor`, `seraphim_armor` (`6` sets) | `91–93/100` (`drakari`, `seraphim`, `umbrakin`, `beastfolk`, `high_elf` inspected) | Open-face/diadem/horn-slotted/ear-slotted helms clear `_r2` horns, ears, halos, hair |

- **Technical Boundary:** Blender renders (`three_quarter`, `*_equipped.png`, `*_equipped_female.png`) verify 3D modular geometry; Vanilla `1.21.4` worn armor uses `64x32` 2D fallback layers (`CLIENT_LIMITATION`; BetterModel `UNAPPROVED`). See [ARMOR_TECH_NOTES.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/renders/armor/ARMOR_TECH_NOTES.md).
