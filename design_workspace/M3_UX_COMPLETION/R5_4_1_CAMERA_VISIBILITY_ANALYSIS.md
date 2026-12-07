# R5.4.1 Camera Visibility Analysis (`R541-TECH-004` / `R5-BM-003`)

- Verified in real MC 1.21.4 (`R541_FIRST_PERSON_CAMERA.png`, `R541_PLAYER_F5_BACK.png`, `R541_PLAYER_F5_FRONT.png`, `R541_CAMERA_TRANSITION_DEMO.mp4`).
- With `selfhide off` on a Vanilla client, 3D hair locks (`hair_fringe`, `hair_side_r/l`) visibly obstruct the upper/side edges of the 1st-person camera.
- Server-side mitigation (`r5cam selfhide on` or `r5cam hidehead on`) clears 1st-person view cleanly while keeping 3rd-person `F5` visible when `selfhide off`.
- Optional client-side mods (e.g., First-person Model) remain `OPEN_OWNER_DECISION`.
