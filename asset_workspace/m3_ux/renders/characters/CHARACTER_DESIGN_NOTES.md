# ASHEN REALMS — Domain B Character Design & Inferred Geometry Notes

**Source References:** `asset_workspace/m3_ux/staging/VREF-UI-MAIN/<Race>-<Gender>.webp` (14 front/3-quarter UI portraits).  
**Builder Script:** `asset_workspace/m3_ux/scripts/build_domain_b_characters.py` (using `ashen_blender_kit.py` in Blender 5.3.0).  
**Scale:** `1 px = 0.0625 m` (`1.0 m = 1 block`). All transforms applied (`rotation = (0,0,0)`, `scale = (1,1,1)`), `Closest` sRGB 64×64 atlases, zero z-fighting.

## Inferred Back & Side Geometry (From 2D Front / 3-Quarter Refs)

Because `VREF-UI-MAIN` provides 2D isometric 3/4 front-left views only, the following back and right-side details were inferred consistently with Medieval RPG + Minecraft block conventions:

1. **Human (`human_male`, `human_female`)**
   - *Proportions:* Standard 32 px tall (`8×8×8` head, `8×4×12` torso, `4×4×12` legs). `human_male` uses Classic `4×4×12` arms; `human_female` uses Slim `3×4×12` arms.
   - *Inferred Back/Side:* `human_male` royal-blue cape extends cleanly down the back (`z: 4..24 px`) with full back hair coverage; `human_female` high ponytail extends down the back of the head (`z: 19..31 px`) over the navy tunic skirt without a cape, matching the clean silhouette in `Human-Female.webp`.

2. **High Elf (`high_elf_male`, `high_elf_female`)**
   - *Proportions:* 32 px tall; `high_elf_male` Classic 4px arms with gold pauldrons, `high_elf_female` Slim 3px arms.
   - *Attachments:* Modular `Ear_L`, `Ear_R` (pointed elf ears, `4..8.5 px` outward).
   - *Inferred Back/Side:* Long pale-blonde hair flows down the back (`z: 19..30.5 px`); tattered teal-green noble cloak (`Cape`) splits at the lower hem (`z: 1..3 px`) to match the trailing cloak tips visible in `High Elf-Male.webp` and `High Elf-Female.webp`.

3. **Dwarf (`dwarf_male`, `dwarf_female`)**
   - *Proportions:* Stout 28 px tall (`10 px` legs, `10 px` torso, `8 px` head) with Classic 4px arms for both genders.
   - *Inferred Back/Side:* Full ginger-copper hair coverage on back/sides; `dwarf_male` layered 3-tier ginger beard (`z: 14..22.5 px`) on front; `dwarf_female` twin front braids (`z: 15.5..21.5 px`) plus back hair and royal-blue cape (`z: 3..20 px`) on both variants.

4. **Drakari (`drakari_male`, `drakari_female`)**
   - *Proportions:* 32 px tall; `drakari_male` Classic 4px arms, `drakari_female` Slim 3px arms.
   - *Attachments:* Modular `Horn_L`, `Horn_R` (swept crimson dragon horns) and segmented `Tail_01` (4-block curved crimson dragon tail exiting back-hip at `y: +2..+13.5 px`).
   - *Inferred Back/Side:* Asymmetric crimson dragon-scale right arm (`Arm_R`) and pauldron wrap cleanly around the right side/back; tattered crimson wing-cape (`z: 2..24 px`) drapes behind the torso above the tail anchor.

5. **Beastfolk (`beastfolk_male`, `beastfolk_female`)**
   - *Proportions:* 32 px tall; `beastfolk_male` Classic 4px arms, `beastfolk_female` Slim 3px arms.
   - *Attachments:* Modular `Ear_L`, `Ear_R` (grey-brown wolf ears on male; taller orange-cream fox ears on female) and `Tail_01` (3-block bushy wolf/fox tail with pale tip).
   - *Inferred Back/Side:* Wolf mane / long wild fox hair covers the back of the head and upper shoulders; feral leather harness straps wrap across the back torso above the tail root.

6. **Umbrakin (`umbrakin_male`, `umbrakin_female`)**
   - *Proportions:* 32 px tall; `umbrakin_male` Classic 4px arms, `umbrakin_female` Slim 3px arms.
   - *Attachments:* `umbrakin_male` has modular `Horn_L`, `Horn_R` (swept dark obsidian horns); `umbrakin_female` features an obsidian void crown with silver-white bob hair and clean anatomical pivots (`Head`, `Torso`, `Arm_L`, `Arm_R`, `Leg_L`, `Leg_R`, `Cape`) ready for Domain C rigging.
   - *Inferred Back/Side:* Full obsidian plate back and tattered void-purple cape (`z: 1..24 px`).

7. **Seraphim (`seraphim_male`, `seraphim_female`)**
   - *Proportions:* 32 px tall; `seraphim_male` Classic 4px arms, `seraphim_female` Slim 3px arms.
   - *Attachments:* Modular `Wing_L`, `Wing_R` (4-tier feathered ivory wings spanning `±15.5 px`) and floating `Halo` (`z: 34.5..35.5 px`).
   - *Inferred Back/Side:* Ivory hood wraps the back and sides of the head cleanly; wing roots anchor symmetrically at `(±1.5, +2.5, 23 px)` behind the shoulder blades with zero z-fighting against the back torso.
