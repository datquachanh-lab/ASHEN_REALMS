# M3_UX_45_REVISION_AND_DEFECT_HISTORY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Revision Policy:** Non-destructive `_r1.blend` → `_r2.blend` preservation (`40` weapon `_r1`, `14` character `_r1`, `16` armor `_r1` preserved; R1 reports archived in `design_workspace/M3_UX_COMPLETION/archive_r1/`).

---

## 1. R1 Defect History (Closed in R1)

| Ticket | Severity | Summary | Resolution |
|---|---|---|---|
| `DEF-UX-S0-WPN-FALLBACK-01` | `MEDIUM` | 2D weapon fallback alpha/padding check in Domain A | Fixed & verified `INTERNAL_QA_PASSED` in `#66` |

---

## 2. R2 Defect Register (`11` `DEF-R2-*` Tickets + Blacksmith Tab Alignment)

| Ticket ID | Severity | Domain | Defect Summary (`#92`) | R2 Fix & `_r1` → `_r2` Evidence | Re-QA Status |
|---|---|---|---|---|---|
| `DEF-R2-WPN-01` | `CRITICAL` | Weapons | Generic/recolored Human broadsword geometry reused across `dwarf_vanguard_t1`, `beastfolk_vanguard_t1`, `seraphim_vanguard_broadsword_t1` | Rebuilt distinct racial silhouettes in `build_domain_a_weapons_r2.py` (`*_r2.blend`): Dwarf Runeforge Cleaver, Beastfolk jagged bone-fang cleaver, Seraphim winged crossguard + haloed pommel | `VERIFIED_FIXED` (`#113`, `92–93/100`) |
| `DEF-R2-WPN-02` | `HIGH` | Weapons | Simplified focus/mace/bow geometry on `drakari_arcanist_t1`, `umbrakin_warden_t1`, `high_elf_ranger_t1` | Added glowing magma orb + dragon-claw cage, 8-pointed star sigil + crystal spikes, and curved elven bow limbs + leaf/wing motifs | `VERIFIED_FIXED` (`#113`, `92–94/100`) |
| `DEF-R2-WPN-03` | `HIGH` | Weapons | Weak T1–T7 tier evolution & detached floating vertical sticks on `human_vanguard_t7` & `seraphim_vanguard_broadsword_t7` | Removed floating detached sticks; integrated blade flanges, fuller filigree, and multi-tiered crossguards across T1–T7 | `VERIFIED_FIXED` (`#113`, `93/100`) |
| `DEF-R2-CHR-01` | `HIGH` | Characters | 45-degree diagonal UV stretching on hair/pelt top & side faces across all 14 characters | Added `box_uv=True` proportional 1:1 pixel-to-texel projection in `ashen_blender_kit.py` + vertical-strand hair/pelt textures (`14/14` `*_r2.blend`) | `VERIFIED_FIXED` (`#103`, `93/100` avg) |
| `DEF-R2-CHR-02` | `HIGH` | Characters | Simplified silhouettes & missing signature ornaments vs `VREF-UI-MAIN/*.webp` | Rebuilt Umbrakin obsidian crown + white bangs + tattered cape, Seraphim layered feathered wings + draped hood, Beastfolk wolf-pelt hood/ears + bone pauldrons, Drakari swept horns + segmented tail, Dwarf twin braids | `VERIFIED_FIXED` (`#103`, `92–94/100`) |
| `DEF-R2-ARM-01` | `CRITICAL` | Armor | Generic closed helmet clipping horns, ears, hair, and faces on non-human equipped renders | Authored race-specific open-face/diadem/horn-slotted/ear-slotted helmets (`16/16` `*_r2.blend`) | `VERIFIED_FIXED` (`#118`, `91–93/100`) |
| `DEF-R2-ARM-02` | `CRITICAL` | Armor | Generic Human Vanguard template + 6–8 floating detached diamond cubes across races & T7 | Removed all floating detached cubes; modeled distinct silhouettes (`human_arcanist` hood + coat tails, `human_vanguard_t1..t7` integrated gorget/pauldrons/tassets/anchored wings) | `VERIFIED_FIXED` (`#118`, `92–93/100`) |
| `DEF-R2-ARM-03` | `HIGH` | Armor | Missing Female Slim-3px arm / `tunic_skirt` equipped renders | Produced & visually verified `16/16` `*_equipped_female.png` alongside `16/16` `*_equipped.png` on `_r2` characters | `VERIFIED_FIXED` (`#118`) |
| `DEF-R2-TTP-01` | `HIGH` | Tooltips | `item_comparison_stacked.png` (`370x410`) falsely labeled `1280x720 Scale 3/4 Safe`; 360px single cards exceed 320px @ Scale 4 | Labeled `item_comparison_stacked.png` as `OVERFLOW_DEMO_ONLY`; added `compact_scale4_300px.png` (`296x144`), `item_comparison_compact_320x180.png` (`300x164`), `item_comparison_paginated_420x230.png` (`416x224`); updated `tooltip_viewport_matrix.json` (`41` PNGs) | `VERIFIED_FIXED` (`#97`, `#112`) |
| `DEF-R2-TTP-02` | `MEDIUM` | Tooltips | Internal Java identifiers (`EquipmentManager.previewEquip`, `Non-mutating ThreadLocal`, `0 DB/Cache Mutation`) leaked in player-facing PNGs | Replaced with player-facing copy (`Stat Comparison Preview` / `Preview Only`) across all tooltip PNGs | `VERIFIED_FIXED` (`#97`) |
| `UX-TAB-ALIGN-R2` | `HIGH` | UI (Blacksmith) | `FORGE_CRAFT` & `SOCKET_REPAIR` appeared as primary tabs instead of exact 6-tab contract | Removed `FORGE_CRAFT` & `SOCKET_REPAIR` primary tabs; restored exact 6 primary tabs (`CRAFT_T1`, `TIER_UPGRADE`, `REPAIR`, `RUNE_INFUSION`, `STONE_FUSION`, `STAT_PREVIEW`) + `rune_infusion/action_socket_repair.png` sub-action | `VERIFIED_FIXED` (`#90`, `#97`, `#112`) |
