# R5.4.2 Player Locomotion Real-Client Report (`R542-TECH-003`)

- Verified real client displacement + live BetterModel `arm_r.runningAnimation()` playback in `R542_PLAYER_LOCOMOTION.mp4`:
  - `idle_start`: `bmRunning=idle(LOOP)`
  - `walk_A_D`: `x=0.50->3.26`, `bmRunning=walk(LOOP)` (ROI MAD `12.325`)
  - `sprint_Ctrl_W`: `z=6.00->12.14`, `sprint=true`, `bmRunning=run(LOOP)` (ROI MAD `12.734`)
  - `jump_fall_land`: `bmRunning=jump(HOLD_ON_LAST)` -> `fall(LOOP)` -> `landing(PLAY_ONCE)`
  - `sneak_moving_W`: `sneak=true`, `bmRunning=sneak(LOOP)`
  - `W` after `defeat` stop: `z=13.42->17.78`, `bmRunning=walk(LOOP)`
- Honest note: standalone `walk_W` immediately after F5 focus restore remained `pos=0.50` before subsequent `A`/`W` keys displaced the player.
