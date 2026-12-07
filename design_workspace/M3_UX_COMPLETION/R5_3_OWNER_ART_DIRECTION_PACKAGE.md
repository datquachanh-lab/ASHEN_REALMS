# R5.3 Owner Art Direction Decision & Review Package — `human_male_r53`

**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone M3-UX-S0 (`Revision R5.3`)  
**Status:** **`AWAITING OWNER ART DIRECTION APPROVAL`** (`OWNER_ART_DIRECTION_APPROVAL = PENDING`, `OWNER_FINAL_VISUAL_ACCEPTANCE = PENDING`)  
**Scope:** Strictly **ONE** single-character artistic benchmark — `human_male_r53` ([Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp)). **Zero** changes were made to the other 13 characters, `src/`, `pom.xml`, databases, or prior `R5.1`/`R5.2` packs.  
**Portable Review Archive:** [ASHEN_REALMS_M3_UX_S0_R5_3_ART_DIRECTION_REVIEW.zip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/ASHEN_REALMS_M3_UX_S0_R5_3_ART_DIRECTION_REVIEW.zip)  
**Separate R5.3 Minecraft 1.21.4 Pilot Pack:** [ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip) (`SHA-256: 2B6F1920C68D8A447459D6F7E96F695F3C72F59D5C0F39F9DECC906EE5017449`)

---

## 1. Why R4–R5.2 Failed & What Changed Fundamentally in R5.3

In `R4`, `R5`, `R5.1`, and `R5.2`, scripts attempted procedural shortcuts without decomposing [Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp) at pixel level — resulting in bald flesh head sides and horizontal wood-plank stripes (`R5.1`, `045841.png`), followed by unshaded 1-color `solid()` sky-blue blocks, fingerless blue arm stumps, startled 1-row brow gaps, anime white eye dots, and 18 accidentally exported test-armor slabs (`R5.2`), all hidden behind tiny `212×232` thumbnails and rubber-stamped internal QA scores.

**R5.3 banned every procedural shortcut and rebuilt `human_male_r53` from direct reference decomposition:**
1. **Pixel-Level Reference Decomposition First:** Extracted 10 high-zoom nearest-neighbor crops and calibrated both raw viewport hexes (`R:#...`) and Minecraft-cardinal-lighting sRGB albedo ramps (`A:#...`) ([R5_3_HUMAN_MALE_REFERENCE_BOARD.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/reference_board/R5_3_HUMAN_MALE_REFERENCE_BOARD.png)).
2. **3 Deliberate Facial Pixel-Art Candidates (`cand_1`, `cand_2`, `cand_3`):** Eliminated the startled brow-to-eye gap (`0` blank skin rows), removed floating `#FFFFFF` iris sparkle dots in favor of `Human-Male.webp`'s crisp outer warm-ivory sclera + inner chestnut-espresso iris, and preserved all 3 variants as `.png`, `.blend`, and `.bbmodel` files for Owner selection.
3. **24-Cluster Sculpted 3D Hairstyle & Shaded 3D Ears (`0%` Bald Skin):** Built 4 shingled swept crown ridges (`max z = 33.15`), asymmetric stepped forehead bangs, slim `1.18 px` forward sideburns, compact `1.55×2.15 px` 3D shaded ears inside inverted-U hair pockets, and multi-tier tapered back/nape hair with planar 5-tone espresso-chestnut lock UVs.
4. **Full Bespoke Royal-Knight Costume (`59` Pure Cuboids, `31` Dedicated UV Islands, `0` Test Armor Cubes):** Reconstructed beveled steel+gold pauldrons, deep royal-navy open V-collar exposing throat skin, brushed-steel chest plastron with 2 antique-gold studs, 3D dark-leather war belt with raised gold buckle, split gold-hemmed royal-blue hip tassets, gold elbow cuffs, steel/leather forearm bracers, `1.42 px` dark fingerless leather gloves + warm voxel fingers, articulated steel knee/shin greaves, cuffed mahogany leather war boots, and a gold-bordered draped royal-navy cape.
5. **Adversarial Fresh-Context Verification (`#242` Rejection Gate):** `r53-art-verifier` held Stage 1 and forced 7 concrete pixel/geometry fixes (eliminating pillow-shaded hair box borders, overhanging left temple lock, oversized ear block, `cand_2` jaw bleed, `cand_3` goggle brow rims, gold collar z-fighting, and thin glove cuffs) before clearing Stage 2 for real Minecraft `1.21.4` verification.

---

## 2. Master High-Resolution Visual Boards for Owner Inspection

Open these 6 large boards directly (also bundled at the root of `ASHEN_REALMS_M3_UX_S0_R5_3_ART_DIRECTION_REVIEW.zip`):

| Board # | Visual Deliverable | Resolution | What to Inspect |
| :---: | :--- | :---: | :--- |
| **0** | [R5_3_HUMAN_MALE_REFERENCE_BOARD.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/reference_board/R5_3_HUMAN_MALE_REFERENCE_BOARD.png) | `3200 × 2240` | `Human-Male.webp` 4×–8× nearest-neighbor part-by-part breakdown & sampled vs. calibrated sRGB color ramps. |
| **1** | [R5_3_HUMAN_MALE_FACE_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FACE_COMPARISON.png) | `3210 × 1938` | `Human-Male.webp` 8× face vs. Owner R5.1 (`045841.png`) vs. Rejected R5.2 vs. R5.3 `cand_1`, `cand_2`, `cand_3` (Flat 2D, 3D Front, 3D 3/4). |
| **2** | [R5_3_HUMAN_MALE_HAIR_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HAIR_COMPARISON.png) | `2732 × 2354` | `Human-Male.webp` 6× hair vs. R5.1/R5.2 vs. R5.3 Pure Sculptural Clay & 5-Tone Espresso-Chestnut Textured across Front, 3/4, Side, Back. |
| **3** | [R5_3_HUMAN_MALE_HEAD_CANDIDATES.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HEAD_CANDIDATES.png) | `3020 × 2488` | Side-by-side Owner selection matrix for **`cand_1`**, **`cand_2`**, and **`cand_3`** across Flat, Front, 3/4, Side, Full-Body 3/4, and Gameplay Scale (`1×` GUI & `4–8` block distance). |
| **4** | [R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png) | `2888 × 1696` | Original `Human-Male.webp` vs. Owner R5.1 vs. Rejected R5.2 vs. `human_male_r53` 3/4 Hero, Front, Side, Back & Cape, Sculptural Clay, `256×256` UV Atlas (`31` islands), and Upright Rig Poses. |
| **5** | [R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png) | `3080 × 2668` | **Live Minecraft Java `1.21.4` (`BetterModel 2.2.0`) Proof:** Concept vs. R5.1 vs. R5.2 vs. live in-game `human_male_r53` 3/4, Face/Hair Zoom, Front, Side, Back, Gameplay Distance + `2.5×` inset, `F5` Third-Person Disguise, and T1/T7 Helmet `TogglePart` fit. |

---

## 3. Face & Head Candidate Selection Guide (`cand_1` vs. `cand_2` vs. `cand_3`)

| Candidate | Grid & Geometry | Strengths | Honest Tradeoff / Nuance | Preserved Assets (`asset_workspace/m3_ux/r5_3/`) |
| :--- | :--- | :--- | :--- | :--- |
| **`cand_1`**<br>**[INTERNAL RECOMMENDATION]** | **`16×16` Authentic Voxel-Knight** (`3×3` integer texels on `48×48` `UV_FACE`, `59` total cuboids) | Closest 1:1 pixel-grid fidelity to `Human-Male.webp`'s native 8-column voxel cadence; boldest, cleanest eye/brow readability at `4–8` block Minecraft combat distance; canonical face baked into `human_male_r53.bbmodel`. | At extreme macro zoom, the `2px` nose bridge shadow (`y=10`) + `4×2` warm terracotta mouth/shadow bar (`y=11..12`) reads slightly fuller vertically than a thin 1-pixel mouth line. | `textures/human_male_r53_cand_1.png`<br>`blender/human_male_r53_cand_1.blend`<br>`bbmodel/human_male_r53_cand_1.bbmodel` |
| **`cand_2`**<br>*(Option 2)* | **`24×24` High-Craft Fantasy RPG** (`2×2` integer texels on `48×48` `UV_FACE`, `59` total cuboids) | Coherent `3`-sub-px/col clusters cleanly separate a subtle `1`-step warm nose contour from a composed `6×2` horizontal knight mouth without semi-realistic portrait noise. | Slightly smoother/higher-density facial resolution than strict `16×16` vanilla-adjacent Minecraft skins when viewed up close. | `textures/human_male_r53_cand_2.png`<br>`blender/human_male_r53_cand_2.blend`<br>`bbmodel/human_male_r53_cand_2.bbmodel` |
| **`cand_3`**<br>*(Option 3)* | **`16×16` + 3D Micro-Voxel Brow & Fringe Relief** (`62` total cuboids) | Adds physical `0.20 MC-px` 3D angled eyebrow cuboids and deeper foreground micro-fringe tips for stronger oblique 3/4 silhouette relief, paired with a slimmer `4×1` mouth line. | Adds `+3` head cuboids (`62` vs. `59`) and produces heavier physical brow shadow from steep overhead lighting angles. | `textures/human_male_r53_cand_3.png`<br>`blender/human_male_r53_cand_3.blend`<br>`bbmodel/human_male_r53_cand_3.bbmodel` |

---

## 4. Transparent Accounting of Remaining Reference Discrepancies & Technical Items

Per `concept-target-visual-gate` rules, no discrepancy is hidden or rationalized away:

1. **Handheld Broadsword Omitted from Base Character Mesh (Intentional Design Boundary):** `Human-Male.webp` shows an iron broadsword held in the right hand; `human_male_r53` models both unarmed fingerless-gloved skin hands cleanly because weapons in ASHEN REALMS are separate dynamic item models.
2. **Inferred Rear Anatomy (`Rear Hair Nape`, `Back Surcoat`, `Gold-Bordered Cape`):** Because `Human-Male.webp` is a single front-left 3/4 isometric render, the rear hair taper (`z = 23.95..31.55`) and full gold-bordered royal-navy cape (`z = 4.80..23.45`) were reconstructed by cross-referencing the visible lower-left cape corner in `Human-Male.webp` against `ACB-01` (`Bảng thiết kế giáp Vanguard Human.png` Male Multi-View Back). Owner may request either keeping this antique-gold perimeter cape trim or simplifying to a plain/bottom-only navy cape hem.
3. **Minor `turn` Clip Root-Axis Tilt (`R53-TECH-ANIM-TURN`):** Live `ffmpeg` video inspection (`r5_3_human_male_r53_live_anim_and_armor_contact_strip.png`, `f=12`) caught that while `idle`, `walk`, `run`, `equip_interact`, `rpg_skill`, and automatic Villager host locomotion are **100% upright**, the standalone `PLAY_ONCE` `turn` clip maps Blender Z-yaw onto Blockbench `z` (roll) instead of `y` (yaw), tilting the body ~`45°` sideways during `/bm test ... turn`. Fix is a 1-line Euler axis remap in `export_r5_bbmodel.py` during the post-approval pass.
4. **First-Person vs. `F5` Camera Protocol Tradeoff (`R5-BM-003`):** Vanilla Minecraft `1.21.4` sends no packet when a player presses `F5`. With `selfhide=off`, custom 3D hair corners appear at the top edges of 1st-person view while `F5` renders the full custom character (`human_male_r53_f5_front.png`); with `selfhide=on`, 1st-person combat view is 100% clear while `F5` hides the self-tracker until toggled off (or `/r5cam hidehead on` can hide only `head`+hair while keeping body/cape visible).
5. **Separate Dynamic-Helmet Test File Note:** Canonical `human_male_r53.bbmodel` contains **`0` test armor cubes**. The separate `human_male_r53_dynamic_armor.bbmodel` file used only to verify `TogglePart` open-visor helmet clearance (`Panels 11–12` of `REAL_CLIENT_COMPARISON`) uses legacy R5.1 placeholder helmet textures, which will be replaced when Vanguard 3D armor sets undergo their own dedicated artistic pass.

---

## 5. §13 Independent Real-Client Technical QA Summary ([Full Report](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_TECHNICAL_QA_CONTINUATION_REPORT.md))

| §13 Technical Capability | Measured Result (`Paper 1.21.4` + `BetterModel 2.2.0` + Real MC `1.21.4`) | Verdict |
| :--- | :--- | :---: |
| **Resource Pack & Client Log (`latest.log`)** | `ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip` (`4,026,916` B, `6,928` entries, `pack_format: 46`, `overlays: 2`, `testzip() == None`): **`0` warnings / `0` missing textures or models**. | **PASS** |
| **Third-Person Disguise (`F5` Back & Front)** | Verified live via foreground `F5` on `/bm disguise human_male_r53` (`human_male_r53_f5_back.png`, `human_male_r53_f5_front.png`). | **PASS** |
| **First-Person Camera (`R5-BM-003`)** | Both `selfhide=off` and `selfhide=on` (`100%` clear 1st-person) measured and documented with exact `V1_21_R3` protocol tradeoff. | **PARTIAL_PASS** |
| **Automatic Host Movement Locomotion (`ffmpeg` MP4)** | `r5_3_host_auto_movement_walk.mp4` (`1,833,903` B, `21` frames @ `4 fps`, **`20/20` non-zero ROI transitions**, `max_roi_mad = 28.3773`, `176,216` px): `NoAI:0b` Villager walks to lectern while `human_male_r53` automatically plays upright `walk` limb swing. | **PASS** |
| **Commanded Clips & Dynamic `TogglePart` (`ffmpeg` MP4)** | `r5_3_human_male_r53_live_anim_and_armor.mp4` (`3,133,139` B, `44` frames @ `4 fps`, **`41/43` non-zero transitions**, `max_roi_mad = 87.0625`, `427,053` px): `walk`, `run`, `equip_interact`, `rpg_skill` + live `TogglePart` armor/helmet swaps verified (`turn` tilt logged as `R53-TECH-ANIM-TURN`). | **PARTIAL_PASS** |
| **Client `F3` FPS & Server MSPT (`0..14` Active Models)** | **`100 fps`** (`T: 120 vsync`, `GPU: 9%`, `E: 171/172`) at **`14` active models** = **`0 fps` drop** vs. `0`-model baseline (`100 fps`); server held **`20.00 TPS`** (`MSPT = 0.45–1.55 ms`; single `human_male_r53` tracker = **`0.34 ms`**). | **PASS** |
| **2nd Simultaneous Client (`MULTIPLAYER_QA`)** | Single local client (`AshenTester1`) authorized on workstation; kept honestly at `PENDING` without fabricated multi-client claims. | **PENDING** |

---

## 6. Owner Quick-Test Instructions & Art Direction Decision Checklist

### Optional Live In-Game Inspection (When Convenient)
1. Copy [ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip) into `%APPDATA%\.minecraft\resourcepacks\` and enable it in Minecraft Java `1.21.4`.
2. Start `.runtime_sandbox/m3_ux_r5_bettermodel/` (`java -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui`, join `127.0.0.1:25575`), where `human_male_r53.bbmodel` is already installed in `plugins/BetterModel/models/`.
3. Run `/bm spawn human_male_r53 villager` (stationary/walking NPC inspection) or `/bm disguise human_male_r53` + press `F5` (playable third-person inspection; spawns **100% pure** with zero unwanted test armor).

### Decisions Requested from Project Owner Before Any Expansion to Remaining 13 Characters
- [ ] **Decision 1 — Face / Head Candidate Selection:** Approve **`cand_1` (`16×16 Authentic Voxel-Knight`, Recommended)**, **`cand_2` (`24×24 High-Craft RPG`)**, **`cand_3` (`16×16 + 3D Micro-Voxel Relief`)**, or request any specific pixel tweak.
- [ ] **Decision 2 — Sculpted 3D Hairstyle & Ear Craft Standard:** Confirm whether the 24-cluster planar-shaded 3D lock + compact 3D ear construction (`R5_3_HUMAN_MALE_HAIR_COMPARISON.png`) satisfies the Eternal Tower benchmark.
- [ ] **Decision 3 — Full Costume & Real-Client Visual Acceptance:** Confirm whether `human_male_r53` (`R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png`) is approved as the reference-driven artistic standard to authorize reconstructing the remaining 13 characters one-by-one from their own `VREF-UI-MAIN` concepts.
