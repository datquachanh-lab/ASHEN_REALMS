# ASHEN REALMS: THE ETERNAL TOWER — R5.3.1 Targeted Human Male Facial Artistic Polish Report

**Work Package:** M3-UX-S0 R5.3.1  
**Target Character:** `human_male_r53` (`R531-A`, `R531-B`, `R531-C`) — strictly 1 character; remaining 13 characters untouched.  
**Status:** `R5.3.1 TARGETED FACE POLISH PROCESSED` | `OWNER VISUAL ACCEPTANCE: PENDING` | `FULL CHARACTER EXPANSION: NOT AUTHORIZED`

---

## 1. Preservation Audit (§1)

All successful R5.3 components were preserved 100% unchanged:
- **Geometry & Hair:** Identical `59`-cuboid mesh and `24` hair clusters from `asset_workspace/m3_ux/r5_3/bbmodel/human_male_r53.bbmodel` (`0` default-visible test armor cubes).
- **UV Islands & Costume:** Cloned from `asset_workspace/m3_ux/r5_3/textures/human_male_r53.png` (`256×256` RGBA), modifying **only** `UV_FACE = (0, 0, 48, 48)`. All hair, ear, neck, surcoat, pauldron, bracer, glove, trouser, boot, and cape texels are bit-identical.
- **Rigging, Animations & Overlays:** Identical BetterModel bone hierarchy, `12` animation clips, `pack.mcmeta` `pack_format: 46` + `overlays` (`2` modern 1.21.4 entries), and separate versioned pack `ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip`.
- **Source Files & Prior Packs Untouched:** `asset_workspace/m3_ux/r5_3/*`, `ASHEN_REALMS_M3_UX_S0_R5_1_*.zip`, `ASHEN_REALMS_M3_UX_S0_R5_2_*.zip`, and `ASHEN_REALMS_M3_UX_S0_R5_3_*.zip` remain untouched.

---

## 2. Root-Cause Comparison (§2)

Direct visual inspection of:
- `asset_workspace/m3_ux/r5_3/reference_board/03_face_closeup.png`
- `asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_front_face_zoom.png`
- `asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_three_quarter.png`

identified three specific facial defects in R5.3 `cand_1`:
1. **Excessively Prominent Lower-Face Block:** `cand_1` stacked a `2px`-wide vertical nose hint (`y=10`, `#A66D50`) directly above a heavy `4×2` dark-terracotta mouth block (`y=11..12`, `#844E36`), creating a central snout/mushroom silhouette that does not exist in `03_face_closeup.png` (which has only a subtle, low-contrast horizontal `2×1` macro-cell lower-face shadow bar).
2. **Eyebrow Thickness & Eye Proportions:** `cand_1`'s `2/16` brow thickness compressed the `2/16` eye height in front close-up, whereas `03_face_closeup.png` features a slimmer espresso brow and taller, clearer outer warm-ivory sclera + inner dark iris.
3. **Facial Shading Coherence:** Lower-face cheek/nose-bridge transitions in `cand_1` lacked the smooth planar warm-tan gradient seen in `Human-Male.webp`.

---

## 3. Three Incremental Variants (§3)

| Variant | Model ID | Pixel Grid (`UV_FACE 48×48`) | Targeted Changes Applied |
| :--- | :--- | :--- | :--- |
| **R531-A** | `human_male_r531_a` | `16×16` (`3×3` texels) | **Minimal lower-face correction:** Keeps `cand_1` brows (`y=5..6`) and eyes (`y=7..8`) identical; removes `y=10` vertical nose square and replaces heavy `4×2` `#844E36` mouth block with a subtle low-contrast horizontal `4×1` bar (`#A26B4F`/`#9A6348` at `y=11`). |
| **R531-B** | `human_male_r531_b` | `24×24` (`2×2` texels) | **Reference-matched eye + lower-face correction:** Slimmer `2/24` espresso brows (`y=7..8`, `0` skin gap), taller `3/24` crisp outer-sclera + inner-iris eyes (`y=9..11`), and subtle `6×2` horizontal lower-face bar (`#A36C50`/`#9A6348` at `y=17..18`). |
| **R531-C** | `human_male_r531_c` | `24×24` (`2×2` texels) | **Reference-matched composition & shading refinement:** Builds on `R531-B` proportions with cohesive warm-tan nose-bridge catchlight (`#C48B6A`), smooth malar-to-jaw shading gradient, subtle outer eye-socket crease (`#A87054`), and softly blended lower-face bar edges. |

---

## 4. Real Minecraft 1.21.4 Client Evidence & Deliverables (§4 & §7)

- **Resource Pack:** `ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip` (`4,086,780` bytes, `6,997` entries, SHA-256: `27C09A8A36B0C6A9C2B6A4DF4A1B230E753C282F68B83EC06BDBFE5E196D9776`).
- **MC 1.21.4 Log Verification:** `.minecraft/logs/latest.log` loaded `file/ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip` with `0` warnings and `0` errors.
- **Comparison Sheets (`design_workspace/M3_UX_COMPLETION/`):**
  - `R5_3_1_HUMAN_MALE_FACE_VARIANTS.png` (`2590×3036`, `1,650,752` B) — Blender Front, Elevated 3/4, Side & Flat UV comparison vs `Human-Male.webp` & R5.3 `cand_1`.
  - `R5_3_1_REAL_CLIENT_FACE_COMPARISON.png` (`2920×2684`, `2,504,922` B) — Live Minecraft 1.21.4 BetterModel 2.2.0 comparison across all 5 required views (`Front Face Close-Up`, `Elevated 3/4`, `Side Profile`, `Full-Body Front`, `Gameplay Distance`) under identical camera & daylight.
- **Editable Sources (`asset_workspace/m3_ux/r5_3_1/`):**
  - `textures/human_male_r531_{a,b,c}.png`
  - `bbmodel/human_male_r531_{a,b,c}.bbmodel` (`59` cuboids, `12` animations, `0` test armor cubes)
  - `blender/human_male_r531_{a,b,c}.blend`

---

## 5. Independent Visual Discrepancy QA (§5 — Zero Numerical Scores)

- **`R531-A`:** Successfully eliminates the R5.3 lower-face snout protrusion in both Blender and MC 1.21.4. *Remaining discrepancy:* preserves `cand_1`'s slightly heavier `2/16` brow and `2/16` eye height.
- **`R531-B`:** Resolves both the lower-face prominence and the brow/eye proportion mismatch; eyes read clearly with `Human-Male.webp`'s calm expression at both close-up and gameplay distance. *Remaining discrepancy:* slightly flatter mid-cheek/nose-bridge transition than the concept's warm tonal rolloff.
- **`R531-C` (Internal Recommendation for Owner Review):** Closest overall match to `Human-Male.webp` — resolves lower-face prominence, slims brows, opens eye readability, and unifies warm-tan bridge/cheek planar shading while staying 100% pure Minecraft pixel art (no semi-realism, no cartoon features).
- **Owner Decision:** `OWNER VISUAL ACCEPTANCE: PENDING`.

---

## 6. Technical QA Continuation (§6)

1. **First-Person Camera Visibility:** `selfhide=off`/`on` protocol behavior (`R5-BM-003`) remains unchanged; `selfhide=on` clears 1st-person view but hides the player's own BetterModel tracker in `F5` until toggled off.
2. **Automatic Player Movement Animations (Distinct from Villager `NoAI:0b`):** Recorded live player `W` walk (`0.85s`) + `Space` jump on `AshenTester1` in `asset_workspace/m3_ux/r5_3_1/client_qa/videos/r5_3_1_player_locomotion.mp4` (`1,290,263` B, `7/9` non-zero frame transitions, `max_mad=4.9641`). Note: `r531_c_player_f5_idle.png` showed that `selfhide=off` must be re-applied after tracker creation if a disguise command spawns a fresh tracker (`R5.3` `human_male_r53_f5_{back,front}.png` verified `F5` disguise rendering when `selfhide=off` is active on the tracker).
3. **Animation `turn` Posture Root Cause (`R53-TECH-ANIM-TURN`):** Inspected `turn` keyframes in `human_male_r53.bbmodel`: `root` uses Z-axis rotation (`"z": -35.0`, `"z": -70.0`) and `chest` uses `"z": -14.0` (Blender Z-up convention exported directly instead of Blockbench Y-yaw `"y"`), explaining the sideways roll tilt during `PLAY_ONCE` `turn` playback. Preserved untouched per §1 (`Preserve: Existing animation clips`).
4. **Dynamic Equipment Attachment:** `human_male_r53_dynamic_armor.bbmodel` (`TogglePart` T1/T7 helmet swaps) remains intact and compatible.
5. **Multiplayer Synchronization:** `PENDING` (single local test client `AshenTester1`).

---

## 7. Final Stop Gate

- **R5.3.1 TARGETED FACE POLISH PROCESSED.**
- **OWNER VISUAL ACCEPTANCE PENDING.**
- **FULL CHARACTER EXPANSION NOT AUTHORIZED.**
