# R5.4.2 Animation Priority & Arbitration Report (`R542-TECH-005`)

- Priority order: `defeat:1 > rpg_skill:2 > dash:3 > equip_interact:4 > landing:5 > turn:5 > jump/fall:6 > sneak:7 > run:8 > walk:9 > idle:10`.
- Runtime evidence (`r542_qa_run.json` & `R542_ANIMATION_PRIORITY.mp4`): `rpg_skill(PLAY_ONCE)`, `equip_interact(PLAY_ONCE)`, `dash(PLAY_ONCE)`, and `defeat(HOLD_ON_LAST)` all verified via BetterModel `arm_r.runningAnimation()`, with `defeat` blocking `W` walk interruption until `/r5anim stop` -> `walk(LOOP)`.
