# ASHEN REALMS: THE ETERNAL TOWER — R5.4 Reference Decomposition Report

**Work Package:** M3-UX-S0 R5.4 (`OPTION F — FULL HEAD RECONSTRUCTION`)  
**Primary Head & Hair Authority:** `asset_workspace/m3_ux/r5_4/references/OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png` (`1024×768`, SHA-256 `A58DCB84E2D5C9E4BB5F6C0490DA98BE66578772D67B6DB2DA5BF03A1BF3EFF0`)  
**Body & Costume Authority:** `asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp` + preserved `human_male_r53` body/rig.

---

## 1. Extracted Reference Views (`asset_workspace/m3_ux/r5_4/reference_analysis/`)

- `REF_FRONT.png` (`352×304`): Primary facial composition, hairline notch, brow slant, eye artwork, subtle nose shadow, horizontal smile line, 3D ears, and front fringe locks.
- `REF_THREE_QUARTER.png` (`354×304`): Depth relationship between elevated crown clusters, central swept fringe, left/right side locks, ear pocket, and neck/collar junction.
- `REF_SIDE.png` (`352×350`): Side silhouette showing high crown (`+3.5 MC-px` above skull), forward fringe overhang (`~1.2 MC-px` ahead of face plane), 2-tier stepped sideburn in front of the ear, `3D` ear block, and voluminous swept-back rear hair tiers extending `~2.4 MC-px` behind the skull.
- `REF_BACK_HAIR.png` (`354×350`): Rear multi-tier cascading voxel locks (`~16–20` distinct stepped columns) tapering to an asymmetric V/layered nape hairline (`z ≈ 23.6..25.0`), framing both ears cleanly from behind.
- `REF_FULLBODY_CONTEXT.png` (`270×450`): Contextual guidance confirming head-to-body ratio (`~1:3` total height, standard Minecraft `8×8×8` head proportions with thick voluminous hair silhouette).
- `REF_PALETTE.png` (`36×202`): Reference swatch strip (`#503225` / `#43281D` dark espresso-brown hair, `#F5C49D` warm peach-sand skin, plus contextual navy/gold/steel armor).

---

## 2. Structural & Proportion Breakdown (Direct vs. Inferred)

### A. Head & Facial Plane (`8×8×8` MC-px base skull: `x ∈ [-4,+4], y ∈ [-4,+4], z ∈ [24,32]`)
1. **Skin Palette (Direct from `REF_FRONT.png`):**
   - Lit face plane: `#F6C39B` | Mid/cheek & forehead shading: `#EDB18C` / `#E8AE84` | Chin/neck underside shadow: `#D4966D` / `#C4825A`.
2. **Hairline (Direct):**
   - Viewer-left (character's right): 3–4 cascading fringe locks reach down to `z ≈ 29.0..30.0`, covering most of the right forehead.
   - Center-right (character's left): High squared forehead notch (`z ≈ 29.8..31.5`), framed on the center by a signature swept lock dipping to `z ≈ 28.8`.
3. **Eyebrows (Direct):**
   - Dark espresso-black (`#1E100A` / `#2B170E`), `~2.2 MC-px` wide each, angled slightly inward-down (`~6°` determined hero slant), touching the top of the eyes directly (**0-row skin gap**).
4. **Eyes (Direct):**
   - Centered at `z ≈ 26.8..28.2`, separated by `~2.0 MC-px` of nose-bridge skin.
   - **Outer half:** Clean warm-white sclera (`#F5F0EB` with subtle `#DDD2C9` top-lid shadow).
   - **Inner half:** Rich chestnut-amber iris (`#6E3314` / `#58260C`) + dark pupil (`#1E0B05`) + **crisp `1`-sub-px white catchlight** at the upper-right of each pupil.
5. **Subtle Nose Shading & Mouth (Direct):**
   - Nose: Flat, ultra-subtle warm-peach rectangle (`#E5A87E`, `~1.6 × 0.7 MC-px`) centered at `z ≈ 25.9` — **zero** dark brown snout block.
   - Mouth: Clean, thin horizontal line (`#9E6040`, `~2.2 × 0.25 MC-px`) centered at `z ≈ 25.0`, calm slight-smile expression.
6. **Ears & Neck (Direct):**
   - `3D` blocky ears (`x = ±4.0..±4.55, y = -0.8..+1.0, z = 25.6..27.8`) with recessed inner shadow (`#DFA075`), nestled inside an inverted-U hair pocket.
   - Neck cylinder/block (`x ∈ [-2.0,+2.0], y ∈ [-1.6,+1.6], z ∈ [22.4,24.4]`) connecting cleanly into the R5.3 royal-blue V-collar without gap.

### B. 3D Layered Voxel Hair Architecture (Direct + Perspective-Resolved)
- **Perspective Resolution Note:** `REF_FRONT.png` and `REF_THREE_QUARTER.png` are perspective renders (~50mm equivalent); minor lock-tip angle differences between `REF_SIDE.png` and `REF_BACK_HAIR.png` are resolved to a unified `3D` voxel volume that preserves all four silhouettes simultaneously (`Front`, `3/4`, `Side`, `Back`).
- **Crown Mass (`z ≈ 31.6..35.8`):** Multi-tiered stepped blocks rising `~3.8 MC-px` above the `z=32` skull, parted slightly right-of-center (`x ≈ -1.2`) with overlapping angled crown ridges.
- **Front Fringe (`y ≈ -4.0..-5.3`):** Signature central-right swept lock (`z ≈ 28.8..33.6`), 3–4 stepped left-side locks (`x = +1.0..+4.8`), and outer temple lock framing the forehead notch (`x = -3.8..-5.0`).
- **Side Locks & Swept Rear Tiers (`y ≈ -1.8..+6.5`):** 2-tier stepped sideburns in front of each ear (`x = ±4.2..±5.0`), thick upper side-sweep ridges, and 18+ tiered rear cascading locks covering the occiput down to an asymmetric nape (`z ≈ 23.6..25.0`).
