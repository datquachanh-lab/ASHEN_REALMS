# ASHEN REALMS — R5.4 Face & Hair Texture Report (Phase 4 & Phase 5)

- **Atlas:** `asset_workspace/m3_ux/r5_4/textures/human_male_r54.png` (`256×256` RGBA, `5,275` bytes, `Closest` nearest-neighbor filtering).
- **Preservation:** Rows `y = 96..256` are copied bit-identically from `human_male_r53.png` (R5.3 body, armor, gloves, boots, cape).
- **New R5.4 Facial Artwork (`UV_FACE = (0, 0, 48, 48)` at `24×24` pixel grid = `2×2` texels/cell):**
  - **Zero R5.3.1 Reuse:** Authored fresh from `REF_FRONT.png` (`human_male_r54_face_flat.png`).
  - **Skin Palette:** Warm peach-sand `#ECAF86` lit plane, `#E4A57B` / `#DC9A70` mid, `#D18D62` / `#C27C52` jaw/chin shadow (calibrated so neither Blender studio nor MC noon daylight blows out).
  - **Brows & Eyes:** Crisp dark espresso brows (`#1E100A`, `0`-row gap above eyes), outer `3`-sub-px warm-white sclera (`#F5F0EB` / `#DDD3CC`), inner `3`-sub-px chestnut-amber iris (`#6E3314` / `#3D1908`) + dark pupil (`#1A0A05`) + crisp `1`-sub-px `#FFFFFF` catchlight glint.
  - **Nose & Mouth:** Flat ultra-subtle `6×2` warm-peach nose shadow (`#D8966C`) and thin horizontal calm-smile line (`#9E5E3E` / `#BE7F5B`).
- **Dedicated Hair & Head Islands (`y = 0..96`):** Separate planar directional dark-brown hair islands (`#5E3925`..`#26130A`) for crown, left/right side locks, fringe, and back tiers, plus matching peach-sand head sides, 3D ear recess, and neck shadow.
