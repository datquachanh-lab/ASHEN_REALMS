# R5.4.1 Facial Art Correction Report

Upgraded `UV_FACE` `(0,0,48,48)` from 24x24 (2x upscaled) to native **48x48** crisp pixel art in `build_r541_textures.py`:
- `R541-FACE-001`: Eyes reshaped to 3:2 horizontal ratio (`12x8` @ 48x48) with crisp 1px lash, outer sclera, chestnut iris+pupil, 2x2 catchlight.
- `R541-FACE-002`: Tapered dark-espresso brows (`#22120A`) with a clean 2px skin gap above eyes.
- `R541-FACE-003`: Eliminated central dark nose block; replaced with `<5%` luminance delta warm peach `#ECC095`.
- `R541-FACE-004`: Thinned mouth to a 1px-tall horizontal line (`#A36645`) with soft `#CA906B` corner tips.
- `R541-FACE-005/006`: Removed horizontal chin banding and calibrated sunlit skin albedo (`#F6C9A0` / `#F1BF94`) for MC daylight.
