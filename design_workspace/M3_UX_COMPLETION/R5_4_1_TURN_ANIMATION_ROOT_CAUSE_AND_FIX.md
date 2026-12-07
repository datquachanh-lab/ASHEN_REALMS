# R5.4.1 Turn Animation Root Cause & Fix (`R541-TECH-002`)

- **Root Cause 1 (Axis Mapping):** R5.3 `turn` exported Blender Z-up yaw (`-35`, `-70` on `root`; `-14` on `chest`; `-10` on `head`) into Blockbench `z` (roll) instead of `y` (yaw).
- **Root Cause 2 (R5.4 Scaling & Chat Artifact):** R5.4 multiplied `root` yaw by `1.25` (`-43.75`/`-87.5`) and captured `R54_TURN_HOTFIX_POSTURE.png` with a leftover `Unable to find this model: model` chat error.
- **R5.4.1 Fix:** Mapped `z -> y` with exact unscaled angles (`root`: `-35/-70`, `chest`: `-14`, `head`: `-10`) in `human_male_r541_turn_hotfix.bbmodel` and validated with `bm test human_male_r541_turn_hotfix turn AshenTester1 0.5 -60 8.5` (`R541_TURN_POSTURE.png` + `R541_TURN_VALIDATION.mp4`, zero chat errors).
