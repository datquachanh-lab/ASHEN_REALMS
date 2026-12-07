# ASHEN REALMS: THE ETERNAL TOWER — Domain D Armor Technical & Design Notes (R2)

**Scope:** M3-UX-S0 Domain D (Armor & Equipment) — 16 Modular Voxel Armor Sets (64 Pieces: `Helmet`, `Chestplate`, `Leggings`, `Boots`)  
**Tooling:** Blender 5.3.0 headless via `asset_workspace/m3_ux/scripts/build_domain_d_armor_r2.py` + `ashen_blender_kit.py`  
**Revision:** **R2** (`*_r2.blend` saved alongside preserved `*_r1.blend`)  
**Target Pack Format:** Minecraft Java 1.21.4 (`pack_format: 46`)

---

## 1. R2 Defect Fixes Verified (`DEF-R2-ARM-01..03`)

1. **`DEF-R2-ARM-01` (Race-Specific Open-Face / Horn-Slotted / Ear-Slotted Helmets):**
   - `drakari_armor`: Open-crown `dragon_diadem_helm` with brow guard, nose ridge, cheek/jaw plates, and outward temple fins — leaves Drakari swept horns and spiky/wild hair 100% unobstructed.
   - `beastfolk_armor`: Open-crown `beast_totem_diadem` with brow band, totem crest, cheek guards, outward fangs, and fur collar — leaves Male wolf ears and Female fox ears 100% clear.
   - `umbrakin_armor`: Open-face `void_circlet_helm` with obsidian brow circlet, amethyst gem, and swept temple fins — leaves face, eyes, bangs, spiked obsidian crown, and Male horns 100% clear.
   - `seraphim_armor`: Open-face `seraph_diadem_helm` with golden brow diadem and swept celestial temple wings — leaves face, hood, hair, and floating halo 100% clear; chestplate uses a narrow central back-banner so feathered wings emerge cleanly.
   - `high_elf_armor`: Ear-slotted `elf_circlet_helm` leaving pointed elf ears unobstructed.
2. **`DEF-R2-ARM-02` (Zero Floating Cubes & Distinct Racial/Class Silhouettes):**
   - Removed **all** floating detached diamond cubes across all 16 sets and T6/T7 extensions; replaced with physically anchored, overlapping stepped shoulder wings (`t6_wing_*`, `t7_wing_*`), helm temple wings, and boot greave fins.
   - `human_arcanist`: Flowing pointed arcane hood (`hood_crown`, `hood_peak`, `hood_tail`), layered gold-trimmed shoulder mantles, and long split wizard coat tails (`coat_l/r`, `coat_back`, `robe_front_sash`).
   - `human_ranger`: Scout hood, cross-chest leather bandolier, compact pauldrons, leather vambraces.
   - `human_warden`: Sanctum cross-crest crown-helm, heavy ivory/gold pauldrons, long ceremonial tabard & tassets.
   - `human_vanguard_t1..t7`: Progressive T1→T7 evolution with integrated gorget, pauldrons, tassets, knee guards, and anchored T6/T7 shoulder/helm wings.
3. **`DEF-R2-ARM-03` (Male & Female `_r2` Equipped Validation):**
   - All 16 sets are equipped-verified on **both** Male (`*_equipped.png`) and Female (`*_equipped_female.png`) `_r2` characters (`asset_workspace/m3_ux/blender/characters/*_r2.blend`), clearing both Classic `4px` arms and Slim `3px` arms as well as Female `tunic_skirt` (`x: ±4.25, y: ±2.5, z: z_hip-5..z_hip`).

---

## 2. Strict Separation: Blender Compatibility vs. Vanilla MC `CLIENT_LIMITATION`

### A. Blender 5.3.0 Compatibility (100% Verified)
- Each `<set_id>_r2.blend` contains ONLY the 4 modular armor objects (`<set_id>_helmet`, `<set_id>_chestplate`, `<set_id>_leggings`, `<set_id>_boots`) with applied transforms, outward normals, `0.0004 m` z-fight inset, and `64x64` `Closest` sRGB atlases.
- Both `*_equipped.png` (Male `_r2`) and `*_equipped_female.png` (Female `_r2`) are rendered by temporarily appending the corresponding Domain B `_r2` character `.blend` without polluting the armor `.blend` or `_stats.json`.

### B. Vanilla Minecraft Java 1.21.4 (`pack_format: 46`) `CLIENT_LIMITATION`
> **Status:** `CLIENT_LIMITATION` — **BetterModel remains `UNAPPROVED`**

1. **Item / Inventory / Hand Display (Full 3D Supported):**  
   `assets/ashen/items/armor/<piece_id>.json` → `assets/ashen/models/item/armor/<piece_id>.json` renders full 3D voxel geometry (crowns, pauldrons, diadems, hoods, T6/T7 wings) in GUI, ground, and hand display slots.
2. **Worn / Equipped Entity Rendering (2D Layer Limitation):**  
   Vanilla Minecraft Java 1.21.4's `assets/ashen/equipment/<set_id>.json` (`humanoid` and `humanoid_leggings` layers) maps **2D `64x32` texture sheets** onto fixed vanilla biped armor boxes. **Vanilla 1.21.4 cannot render custom 3D voxel worn-armor geometry** (3D pauldrons, diadems, hoods, wizard coats, or T6/T7 wings) on equipped players without Display Entities or a custom renderer (**BetterModel remains `UNAPPROVED`**).
3. **Prototype Pack Mitigation:**  
   `prototype_pack/` includes both 64× 3D item models/definitions (`models/item/armor/` + `items/armor/`) and 16× valid Vanilla 1.21.4 `equipment/<set_id>.json` + `64x32` 2D fallback layer textures (`textures/entity/equipment/humanoid/` and `humanoid_leggings/`) with zero missing references.
