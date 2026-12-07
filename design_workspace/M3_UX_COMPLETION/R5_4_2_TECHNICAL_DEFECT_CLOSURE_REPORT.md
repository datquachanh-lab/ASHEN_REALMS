# R5.4.2 Technical Defect Closure Report

- **R542-TECH-001** (`RESOLVED`): Removed getNearbyEntities(); strict UUID ownership in equippedByEntity + explicit /r5npc & npc:<tag> targeting verified in R542_TRACKER_ISOLATION.png.
- **R542-TECH-002** (`RESOLVED`): Baked canonical Y-yaw turn fix (-35/-70 root, -14 chest, -10 head) directly into human_male_r542.bbmodel & human_male_r542_dynamic_armor.bbmodel.
- **R542-TECH-003** (`RESOLVED_WITH_HONEST_NOTE`): walk_A_D, sprint_Ctrl_W, jump_fall_land, sneak, and W-after-defeat-stop all displaced coordinates and set bmRunning=(walk|run|jump|fall|landing|sneak); standalone idle->walk_W timed out on initial window focus.
- **R542-TECH-004** (`RESOLVED`): Implemented full deterministic state machine with idle hysteresis (2 ticks), teleport/world suppression, jump/fall velocity & landing transition.
- **R542-TECH-005** (`RESOLVED`): Implemented priority arbitration (defeat:1 > rpg_skill:2 > dash:3 > equip_interact:4 > landing:5 > jump/fall:6 > sneak:7 > run:8 > walk:9 > idle:10) with .override(true) verified via arm_r.runningAnimation().
- **R542-TECH-006** (`RESOLVED_WITH_VANILLA_LIMITATION`): Separated hideHeadByEntity & equippedByEntity into recomputeVisibility(); helmet stays preserved when hidehead toggles; 1st-person auto-perspective remains Vanilla limitation (OPEN_OWNER_DECISION).
- **R542-TECH-007** (`PENDING`): Only one authorized Minecraft client (AshenTester1) available locally.
- **R542-TECH-008** (`RESOLVED`): Hardened onQuit/onRespawn/onWorldChange/onTeleport/onDisable cleanup; scoped /r5clear to registered test NPCs/orphaned test trackers only.
- **R542-TECH-009** (`RESOLVED`): Tracker replacement keys TrackerAnimState by System.identityHashCode(tr), re-applying recomputeVisibility() & initial locomotion pose on replacement.
- **R542-TECH-010** (`RESOLVED`): Isolated versioned v1.1.0-R5.4.2 harness in asset_workspace/m3_ux/r5_4_2/sandbox_harness/ with zero edits to historical r5_1 source.
