# R5.3 Artistic Pipeline Root-Cause & Tool Capability Audit Report

**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone M3-UX-S0 (Revision R5.3)  
**Author:** `r53-ref-analyst` (Reference Decomposition, Tool Audit & Artistic Root-Cause Analyst)  
**Scope:** Strictly ONE character — `human_male_r53` ([Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp), SHA-256 `8E6CF23FFD987330B2443C59E9A44A47AB5F655812CF9821B9FF57E70E16DF4F`, byte-for-byte verified against Google Drive folder `1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e` file ID `1bbE3FKPu_jWO7TaCVkOVUHVhseBi1-Yy`).  
**Owner Acceptance Status of Prior Revisions:** R4, R5, R5.1, and R5.2 **ALL FAILED** Project Owner artistic acceptance.

---

## 1. Executive Summary: Why R4 through R5.2 Failed Artistic Acceptance

Across four consecutive revisions (R4, R5, R5.1, and R5.2), the character pipeline solved **technical transport** (Blender 5.3.0 $\rightarrow$ `.bbmodel` 4.10 $\rightarrow$ `BetterModel 2.2.0` $\rightarrow$ Paper `1.21.4` resource pack) while repeatedly failing **visual and artistic fidelity** against [Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp).

Direct code and pixel inspection of [build_r4_characters.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r4/scripts/build_r4_characters.py), [build_r5_pilot_characters.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5/scripts/build_r5_pilot_characters.py), [build_r5_1_pilot.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_1/scripts/build_r5_1_pilot.py), [build_r5_2_character_pilot.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_2/scripts/build_r5_2_character_pilot.py), [Screenshot 2026-12-07 045841.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_2/owner_evidence/Screenshot%202026-12-07%20045841.png), and [R5_2_CHARACTER_PILOT_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_2_CHARACTER_PILOT_COMPARISON.png) proves six structural root causes:

1. **Zero Reference Decomposition Before Coding:** No revision prior to R5.3 zoomed into `Human-Male.webp` at 4×–8× nearest-neighbor to inventory what the character is actually wearing. Every script assumed Human Male wore a plain blue shirt, grey shoulder blocks, dark pants, and brown shoes — completely missing his **brushed-steel chest plastron**, **open V-neck collar**, **split gold-hemmed hip tassets**, **gold elbow cuffs**, **steel-and-leather forearm bracers**, **fingerless gloves + exposed skin hands**, and **articulated steel knee-guards/shin greaves**.
2. **Regression to `solid()` Single-Color Body Cuboids in R5.2:** In attempting to eliminate R5.1's procedural modulo noise, `build_r5_2_character_pilot.py` (lines 426–465) replaced the entire costume and skin atlas (`UV_SKIN`, `UV_PRIMARY`, `UV_SECONDARY`, `UV_LEGS`, `UV_BOOTS`, `UV_CAPE`) with `solid(hex)` — literally **1-color flat MS-Paint fills** with zero shading, zero bevels, zero folds, and fingerless blue arm stumps.
3. **Facial Proportion & Expression Mismatches:** Both R5.1 and R5.2 (`cand_b`) inserted a full blank skin row between the eyebrow and eye (creating a startled expression), injected a bright `#FFFFFF` pixel inside the top-center of the iris (creating robotic cross-eyed glare instead of `Human-Male.webp`'s crisp outer-column sclera + solid dark-espresso inner iris), and stacked both a nose dot and a mouth bar (plus pink cheek dots in R5.2) instead of the reference's single grounded `2×1` warm-terracotta mouth/nose-shadow bar.
4. **Coarse Box Hair vs. Sculpted Shingled Voxel Locks:** R5/R5.1 used a single 2-box flat hair slab (`hair_top` + `hair_back`) with bald flesh-colored head sides (`east`/`west` mapped to `UV_SKIN`) and `(cx * 7 + cy * 13) % 5` plank/checkerboard textures. R5.2 added 10 coarse rectangular boxes (`build_r5_2_character_pilot.py` lines 626–637) that still read as boxy slabs with flat rectangular temple sideburns and a flat painted ear shadow rather than `Human-Male.webp`'s 4 shingled diagonal crown ridges, asymmetric stepped bangs, 3D sideburn, and sculpted ear arch.
5. **Unintended Export of Hidden Test Armor Cubes into Base `.bbmodel`:** `build_r5_2_character_pilot.py` (lines 803–804 vs. lines 826–843) hid 18 clunky T1/T7 test armor cubes (`t1_helm_*`, `t7_helm_*`, `t1_chestplate`, `t1_gauntlet_*`, `t1_greave_*`, `t1_boot_*`) during Blender studio renders, then set `p.hide_render = False` on all 39 objects right before calling `export_r5_bbmodel.py` — baking all 18 test armor slabs with `"visibility": true` directly into `human_male_r52.bbmodel`!
6. **Compressed, Unreadable QA Strip & Inflated Internal Scores (`95–97/100`):** [build_r5_2_comparison_sheet.py](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_2/scripts/build_r5_2_comparison_sheet.py) (lines 8, 35–40) downscaled 13 columns into tiny `212×232` `Image.BILINEAR`-blurred thumbnails inside a `3000×756` strip, hiding glaring costume omissions and allowing internal QA to rubber-stamp broken builds with `97/100` scores.

---

## 2. Revision-by-Revision Code & Visual Forensics (R4 $\rightarrow$ R5.2)

### 2.1 R4 & R5 (`build_r4_characters.py` & `build_r5_pilot_characters.py`)
- **Facial Over-Rendering (`build_r5_pilot_characters.py` lines 144–234):** `_paint_human_male_face` painted a `32×32` miniature portrait featuring an `8`-pixel-tall vertical two-tone nose column (`ly 14..22, lx 15..16`), `4×6` multi-tone eyes, and `lx % 4 == 0` vertical 1px hair barcode stripes. At Minecraft entity scale, this collapsed into noisy uncanny-valley pixel mush.
- **Bald Flesh Head Sides (`build_r5_pilot_characters.py` line 743):**
  ```python
  add("head", "head_core", (-4, -4, 24), (4, 4, 32),
      {"north": UV_FACE, "east": UV_SKIN, "west": UV_SKIN, "south": UV_HAIR, "up": UV_HAIR, "down": UV_SKIN}, UV_SKIN)
  ```
  Mapping `east` and `west` directly to `UV_SKIN` exposed two giant bald flesh-colored squares on every character's head in 3/4 and side views.
- **2-Box Hair Slab (`build_r5_pilot_characters.py` lines 755–756):** Only two boxes (`hair_top` and `hair_back`) represented the entire hairstyle, completely omitting front bangs, diagonal crown ridges, temple locks, sideburns, and ears.

### 2.2 R5.1 (`build_r5_1_pilot.py` & Owner Evidence `Screenshot 2026-12-07 045841.png`)
- **Inherited R5 Geometry Unchanged (`build_r5_1_pilot.py` line 568):** `build_r51_geometry` called `r5c.build_pilot_geometry(...)` verbatim for `human_male`, retaining the exact bald `east`/`west` head sides and flat 2-box `hair_top` slab captured by the Project Owner in [Screenshot 2026-12-07 045841.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_2/owner_evidence/Screenshot%202026-12-07%20045841.png).
- **Procedural Wood-Plank / Checkerboard Hair (`build_r5_1_pilot.py` lines 130–146):**
  ```python
  cx = lx // 4; cy = ly // 4
  h = (cx * 7 + cy * 13) % 5
  ```
  When stretched across the wide `8.6 × 8.6 × 2.0 px` `hair_top` cuboid, those `4×4` modulo cells elongated horizontally into literal **wood-plank / barcode stripes** across the forehead crown (clearly visible in `045841.png`).
- **Cloned Generic Face Template (`build_r5_1_pilot.py` lines 99–200):** Identical `_paint_mc_eye` (`3×2` with `#FFFFFF` glint at `x+1`), 1-row blank brow gap (`brow` at `y=5`, `eye` at `y=7..8`), `2×1` nose dot (`y=10`), and `4×1` mouth (`y=12`) were stamped across unrelated characters.
- **Uniform Lame Stripes Everywhere:** `_paint_plate_tile` (`lame_y = ly % 8`) stamped identical horizontal metal-plank stripes across pauldrons, waist, trousers, and boots alike (`045841.png`).

### 2.3 R5.2 (`build_r5_2_character_pilot.py` & `R5_2_CHARACTER_PILOT_COMPARISON.png`)
- **Catastrophic Costume Downgrade via `solid()` (`build_r5_2_character_pilot.py` lines 426–465):**
  ```python
  (UV_SKIN, solid(pal["sk_mid"])),
  (UV_CHEST, chest_fn),
  (UV_PRIMARY, solid(pal["pri"])),
  (UV_SECONDARY, solid(pal["sec"])),
  (UV_LEGS, solid(pal["leg"])),
  (UV_BOOTS, solid(pal["boot"])),
  (UV_CAPE, solid(pal["cape"])),
  ```
  Look at [human_male_r52_three_quarter.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_2/client_qa/pilots/human_male_r52_three_quarter.png):
  - **Pauldrons (`pauldron_l`, `pauldron_r`):** Unshaded `solid("#94A3B8")` grey cubes — zero bevels, zero steel ramp, zero antique-gold collar/rim trim.
  - **Torso (`torso_chest`):** Flat `#1E40AF` blue box with three crude `#D97706` orange rectangles (`chest_fn` lines 430–437) — missing the open V-collar throat cutout, missing the entire brushed-steel upper chest plastron and gold studs, and missing cloth fold shading.
  - **Pelvis / Tassets (`pelvis_band` line 695):** Mapped to `UV_CAPE` (`solid("#1D4ED8")`) — a single unshaded blue brick with zero 3D belt geometry, zero split tasset skirts, and zero gold hem border.
  - **Arms & Hands (`arm_l_mesh`, `arm_r_mesh` lines 699–700):** Mapped to `UV_PRIMARY` (`solid("#1E40AF")`) — solid blue rectangular stumps with **no hands, no skin fingers, no dark fingerless gloves, no steel/leather forearm bracers, and no gold elbow cuffs**.
  - **Legs & Boots (`leg_*`, `boot_*` lines 701–704):** Flat `solid("#1E293B")` and `solid("#4A2C1D")` blocks — missing the articulated brushed-steel knee-guards and shin greaves and cuffed leather war boots.
  - **Cape (`cloak_main` line 705):** Flat `solid("#1D4ED8")` slab — zero drapery folds and zero antique-gold border trim.
- **Face & Hair Deficiencies (`build_r5_2_character_pilot.py` lines 248–271, 624–638):**
  - Retained the startled `1`-row blank gap between `brow` (`y=5`) and `eyes` (`y=7..8`), added two pale `#D99D73` cheek highlight blocks (`y=10`) that read like stray blemishes next to the nose dot, and kept the `#FFFFFF` center-top iris pixel.
  - `hair_temple_l`/`r` were rigid vertical rectangles, `UV_HEAD_SIDE_L`/`R` used a flat `8×8` block ear shadow with no 3D ear relief, and `_paint_natural_hair_crown` used uniform `(lx // 6 + (ly // 8) * 2) % 4` bands shared across every hair face rather than directional lock-specific UVs.
- **Hidden Armor Export Bug (`build_r5_2_character_pilot.py` lines 826–843):** Re-enabled all 18 `t1_*` and `t7_*` armor meshes prior to `export_rigged_character_to_bbmodel`, causing `human_male_cand_b.bbmodel` to contain **39 visible elements** (`0` elements with `visibility: false`), burying the base character under overlapping T1 and T7 test helmets/plates unless manually stripped via RCON `TogglePart`.

---

## 3. Side-by-Side Defect Ledger (`Human-Male.webp` vs. R5.1 vs. R5.2)

| Feature Region | `Human-Male.webp` (Authoritative Target) | R5.1 (`045841.png`) | R5.2 (`human_male_r52`) | R5.3 Mandatory Fix |
| :--- | :--- | :--- | :--- | :--- |
| **Head Grid & Brows** | Grounded 8-col proportions; thick espresso brows **directly touching** top of eyes (`0` gap) | 1-row startled gap (`y=5` vs `y=7`) | 1-row startled gap (`y=5` vs `y=7`) | Close brow-to-eye gap (`0` blank skin rows); angle brows with confident knightly poise |
| **Eye Construction** | Crisp 1-col outer off-white sclera + solid 1–2 col inner dark-espresso iris/pupil | `#FFFFFF` glint in middle of iris | `#FFFFFF` glint in middle of iris | Outer sclera + rich 2-tone dark-espresso inner iris/pupil (no floating white center dot) |
| **Nose / Mouth / Neck** | Single `2×1` warm-terracotta mouth/nose-shadow bar + open V-neck throat skin | Separate nose dot + wide mouth; closed neck | Nose dot + pink cheek dots + mouth; closed neck | Clean composed lower-face plane + sculpted V-collar throat skin triangle |
| **3D Hairstyle & Ears** | 4 shingled diagonal crown lock ridges, asymmetric stepped bangs, 3D sideburn, shaded ear in hair arch | 2-box flat slab, wood-plank stripes, **bald skin sides** | 10 boxy slabs, rigid rectangular sideburns, flat painted ear | 18–26 sculpted voxel hair clusters, shingled swept crown, asymmetric bangs, 3D ear + sideburn, dedicated lock UVs |
| **Pauldrons** | Multi-tier beveled steel plates + raised 3D antique-gold collar & bottom rims | Striped grey box (no gold rims) | Unshaded `solid("#94A3B8")` grey cube | Layered 3D beveled steel pauldrons with raised antique-gold upper & lower trim |
| **Torso / Surcoat** | Open V-collar navy surcoat + **brushed-steel chest plastron** + 2 gold studs + gold waist stripes | Blue box with yellow T-stripe | Flat `#1E40AF` box + 3 orange MS-Paint bars | Hand-shaded V-collar surcoat + 3D/shaded brushed-steel chest plastron + gold studs & waist trim |
| **Belt & Hip Tassets** | 3D dark-leather belt + 3D gold buckle + **split gold-hemmed royal-blue hip tassets** | Striped brown band (no split tassets) | Unshaded `solid("#1D4ED8")` blue block | 3D dark-leather belt + raised gold buckle + split left/right gold-trimmed blue tasset skirts |
| **Arms, Bracers & Hands** | Blue upper sleeve + gold elbow cuff + steel/leather bracer + **dark fingerless glove & skin fingers** | Plain blue stump (no bracers, no hands) | Unshaded `solid("#1E40AF")` blue stump | Dedicated upper sleeve, 3D gold cuff, 3D steel/leather vambrace, fingerless glove & skin hand |
| **Legs & War Boots** | Dark charcoal trousers + **steel knee-guards/shin greaves** + cuffed mahogany leather boots | Striped dark cylinders | Unshaded `solid("#1E293B")` & `solid("#4A2C1D")` | Shaded dark trousers + 3D brushed-steel knee/shin greaves + cuffed leather war boots & soles |
| **Base `.bbmodel` Purity** | Pure base character (broadsword is held equipment) | Clean 14-element base | **Contaminated** with 18 default-visible T1/T7 test armor cubes | Export `human_male_r53.bbmodel` 100% pure (zero default-visible test armor covering costume!) |
| **Comparison Sheet** | Native `1376×768` crisp UI render | Small `384×384` cells | Blurred `212×232` bilinear thumbnails in `3000×756` strip | Large `1024×1024`+ crisp nearest/high-res comparison panels |

---

## 4. Exposure & Minecraft Cardinal Shading Root Cause

Pixel-level photometry on [Human-Male.webp](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp) uncovered an additional subtle trap:
- `Human-Male.webp` is rendered inside a moody dark-vignette Race Selection UI (`~0.78×` studio key light), so even the brightest off-white eye sclera peaks at `#D9D2CC` (`RGB 217, 210, 204`) and lit forehead skin measures `#885C47` (`RGB 136, 92, 71`).
- Meanwhile, **Minecraft Java `1.21.4` applies hardcoded directional vertex shading** to entity display cuboids (`1.0×` Top, `0.8×` North/South, `0.6×` East/West, `0.5×` Bottom).
- If raw dark-viewport hexes (`#845640` skin, `#341F0E` hair, `#132457` navy) are pasted directly into an unlit `.bbmodel` PNG, Minecraft multiplies them by `0.8×` / `0.6×`, crushing hair into featureless black and skin into muddy umber. Conversely, R5.2 used oversaturated Tailwind web colors (`#1E40AF`, `#1D4ED8`, `#D97706`) that looked like neon plastic toys.
- **Solution Provided in R5.3:** [human_male_palette_and_metrics.json](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/reference_board/human_male_palette_and_metrics.json) records **both** the exact raw viewport-sampled hexes (`R:#...`) and sclera/ACB-01-calibrated sRGB albedo ramps (`A:#...`, anchored to `ACB-01` Master Human Swatches `#294A82` Royal Blue, `#C3A15E` Warm Gold, `#CCD5D5` Pale Steel, `#49352D` Leather) so live Minecraft `1.21.4` reproduces the exact warmth, contrast, and royal-knight materiality of `Human-Male.webp`.

---

## 5. Mandatory Banned Practices for R5.3 (`ZERO TOLERANCE`)

1. **BANNED:** `solid(hex)` single-color UV tiles on any visible body, hair, armor, cloth, leather, or metal surface.
2. **BANNED:** Procedural hash/modulo texture generators (`(cx * 7 + cy * 13) % 5`, `_hash2`, `ly % 8` uniform plank stripes, `(x + y) % 2` checkerboards).
3. **BANNED:** Reusing R5.2's simplistic blue uniform, fingerless blue arm stumps, unshaded grey shoulder cubes, or solid brown/navy leg blocks.
4. **BANNED:** Exporting default-visible `t1_*` / `t7_*` test armor cubes inside the base `human_male_r53.bbmodel` file.
5. **BANNED:** Downscaling comparison renders into tiny `<250px` bilinear-blurred strips or awarding numerical rubber-stamp QA scores (`95/100`, `97/100`).

---

## 6. Honest Tool Capability Audit (Verified Local Environment)

Every tool available in the workspace was audited read-only on `2026-12-07` to separate **verified capabilities** from **non-existent / fabricated capabilities**:

| Tool / Component | Verified Local Path / Version | What It Genuinely Supports | Honest Limitations & Misuse Guardrails |
| :--- | :--- | :--- | :--- |
| **Blender 5.3.0 (`blender-launcher.exe`)** | `C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\blender-launcher.exe` (Blender `5.3.0`) | Deterministic headless execution (`-b --python <script.py>`), pixel-unit cuboid/voxel mesh construction (`1 px = 0.0625m`), per-face UV mapping, `Closest` sRGB material shading, high-res `1024×1024`+ EEVEE/Workbench daylight & clay renders, armature + Blender 5.3 channelbag Action keyframing, and `.bbmodel` 4.10 export via `export_r5_bbmodel.py`. | Blender's embedded Python **lacks `PIL`/`Pillow`** (stitching/annotation must run in system Python `3.12.10`). Crucially, Blender `bpy` is a **geometry & render engine, not an automatic pixel artist** — sculpting 18–26 hair/armor cuboids and painting dedicated pixel-art UV islands requires explicit, reference-driven coordinate arrays. |
| **Blockbench (`Blockbench.exe`)** | `C:\Users\Admin\AppData\Local\Programs\Blockbench\Blockbench.exe` (`225,648,840` bytes) | Interactive desktop GUI editor for `.bbmodel` (`format_version: "4.10"`, `model_format: "bedrock"`), per-face pixel painting, pivot inspection, and animation preview; full compatibility with files written by `export_r5_bbmodel.py`. | Desktop Electron GUI app — **does NOT expose a headless batch-modeling CLI** for automated agent mesh generation. Do not claim headless CLI builds ran through `Blockbench.exe`; author `.blend` + `.bbmodel` cleanly via Blender/Python while keeping `.bbmodel` 100% valid for Blockbench GUI & BetterModel. |
| **FFmpeg (`ffmpeg.exe`)** | `C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build\bin\ffmpeg.exe` (`v9.0.1-full_build`, `222,229,504` bytes) | Live Win32 desktop/window video capture (`-f gdigrab -framerate 20 -i title="Minecraft 1.21.4..."` or desktop crop), H.264 `.mp4` encoding, and sequential PNG frame extraction for objective multi-frame pixel-diff animation verification. | Located in WinGet package directory (not on default shell `PATH` unless invoked via absolute path). Captures rendered screen/window pixels; requires target window to be unoccluded on desktop. |
| **System Python `3.12.10` (`PIL` + `numpy`)** | `Python 3.12.10`, `Pillow 13.0.0`, `numpy 2.5.5` | Lossless reference cropping, `Image.NEAREST` pixel-grid upscaling, exact native RGB/hex sampling, TrueType high-resolution comparison board compositing, explicit pixel-art sprite/tile array authoring, ZIP integrity (`testzip()`), SHA-256 hashing, and multi-frame `numpy` pixel-diff metrics. | Mathematical noise/modulo functions (`%`, `sin`, hash) produce ugly programmer-art artifacts. Pixel-art UV islands must be authored as deliberate, hand-designed 2D pixel maps or shaded directional planes. |
| **`image-generator` Subagent** | Platform AI 2D image generation subagent | Generating standalone 2D illustrative concept art or moodboards when no visual reference exists. | **Cannot** produce valid UV-mapped `.bbmodel` texture atlases, crisp nearest-neighbor pixel grids (outputs anti-aliased/hallucinated texels), or 3D geometry. **Must NOT** be used to alter, replace, or "re-concept" Owner-locked `Human-Male.webp`. |
| **`cua-driver` (Windows Computer Use)** | Local Windows UI automation MCP/driver (coordinator-level interactive desktop tool) | Launching apps (`launch_app`), bringing windows to foreground (`bring_to_front`), sending foreground key/mouse inputs (`F5`, `F3`, `F3+T`, `W`), and capturing real Minecraft `1.21.4` window screenshots. | Scoped to the coordinator's interactive desktop session (not exposed inside headless swarm worker toolsets, where `ImageGrab.grab()` also runs in Session 0 / non-interactive desktop). Foreground `SendInput` requires OS focus and can be blocked by kernel anti-cheat hooks (previously blocked in R5.1 when `TFTClient-Win64-Shipping.exe` / Riot Vanguard was active; `TFTClient` is currently closed, so `F5`/`F3` must be re-verified honestly without any OS/security bypass). |
| **`BetterModel 2.2.0`** | `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel-2.2.0-paper.jar` (`2,086,790` bytes on Paper `1.21.4`, Java `21`) | Loads `.bbmodel` (`4.10`, `bedrock`, `box_uv: false`), packs modern `1.21.4` display models into `plugins/BetterModel/build.zip` (`pack_format: 46` + `overlays`), runs 12 keyframe animations (`idle`, `walk`, `run`, `turn`, `equip_interact`, `rpg_skill`, etc.), supports `/bm test`, `/bm disguise`, `/bm play`, `/bm undisguise`, and runtime `TogglePart` bone visibility. | **Java 21 version lock:** BetterModel `3.0.0–3.8.0` are compiled with `MajorVersion=69` (JDK 25) and crash on JDK 21; `2.2.0` is mandatory. Also, BetterModel renders **every `visibility: true` element** in a `.bbmodel` out-of-the-box — so test armor bones must NOT be left default-visible in the base character `.bbmodel`. |
