# R5.4.3 Real-Client Adversarial QA Report

- **Walk W (`walk_W`):** `horiz_disp=4.92` (`z=6.00 -> 10.92`, `bmRunning=walk(LOOP)`).
- **Strafe (`walk_A_D`):** `horiz_disp=3.20` (`x=0.50 -> 3.70`, `bmRunning=walk(LOOP)`).
- **Sprint (`sprint_Ctrl_W`):** `horiz_disp=6.14` (`z=10.96 -> 17.10`, `sprint=true`, `bmRunning=run(LOOP)`).
- **Jump/Fall/Land:** `y=-60.00 -> -58.98 -> -59.88`, `fall(LOOP)` -> `landing(PLAY_ONCE)`.
- **Moving Sneak (`sneak_moving_W`):** `horiz_disp=1.43` (`z=17.13 -> 18.56`, `sneak=true`, `bmRunning=sneak(LOOP)`).
- **Priority Rejection:** `rpg_skill` (`acceptedTrackers=1`) rejected `dash` (`acceptedTrackers=0`).
- **Scoped Cleanup:** `[R5CLEAR] strictlyScopedOwnedRemoved=1 (was 1) unownedTrackersPreserved=2`.
