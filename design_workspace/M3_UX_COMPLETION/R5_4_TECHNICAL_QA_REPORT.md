# ASHEN REALMS — R5.4 Real-Client & Technical QA Report (§16, §17 & §20)

## 1. Real Minecraft 1.21.4 Client Evidence (§16 & §17)
- **Pack:** `ASHEN_REALMS_M3_UX_S0_R5_4_HUMAN_MALE_PILOT_PACK.zip` (`4,207,105` bytes, `7,192` entries, SHA-256: `B8E6522B85E85FCCD0B60177501F08EB6EADF099A273DC8D8AF805A9986001DB`).
- **Client Log (`.minecraft/logs/latest.log`):** Loaded `vanilla, file/ASHEN_REALMS_M3_UX_S0_R5_4_HUMAN_MALE_PILOT_PACK.zip` with `0` warnings and `0` errors.
- **All 11 Required Screenshots Captured (`asset_workspace/m3_ux/r5_4/client_qa/screenshots/`):**
  `R54_FRONT_FACE.png`, `R54_THREE_QUARTER_FACE.png`, `R54_LEFT_SIDE.png`, `R54_RIGHT_SIDE.png`, `R54_BACK_HAIR.png`, `R54_ELEVATED_VIEW.png`, `R54_FULLBODY_FRONT.png`, `R54_FULLBODY_THREE_QUARTER.png`, `R54_GAMEPLAY_DISTANCE.png`, `R54_HELMET_T1.png`, `R54_HELMET_T7.png`.

## 2. Technical QA Continuation (§20)
1. **Player Locomotion (Actual BetterModel Disguise — NOT Vanilla Skin):**
   - Verified `R54_PLAYER_F5_DISGUISE.png` shows `AshenTester1` disguised as `human_male_r54` in `F5` 3rd-person view (`selfhide=off`).
   - Recorded `asset_workspace/m3_ux/r5_4/client_qa/videos/r5_4_player_locomotion.mp4` (`2,173,502` B) covering player-controlled **walking (`W`)**, **running (`Ctrl+W`)**, **jumping (`Space`)**, **sneaking (`LShift`)**, and **turning (mouse yaw)**: `16` extracted frames, `15/15` non-zero frame transitions, `max_mad = 6.063`, visually verified in `R54_PLAYER_LOCOMOTION_STRIP.png` (`PASS`).
2. **Animation `turn` Posture Hotfix:**
   - Root cause: `human_male_r53.bbmodel`'s `turn` clip exported Blender Z-roll (`-35°/-70°`) instead of Blockbench Y-yaw.
   - Fix: Created separately versioned `human_male_r54_turn_hotfix.bbmodel` converting `root` & `chest` `turn` keyframes to Y-yaw while preserving all 11 other clips untouched. Verified upright turn posture in live MC 1.21.4 (`R54_TURN_HOTFIX_POSTURE.png`, `PASS`).
3. **First-Person Camera (`R5-BM-003`):**
   - `selfhide=on` hides the BetterModel tracker in 1st-person cleanly, but Vanilla Paper receives no `F5` camera-mode packet, so `selfhide=on` also hides the player's own model in `F5` until toggled off (`PARTIAL_PASS` / known Vanilla-client protocol limitation).
4. **Dynamic Armor (`TogglePart`):**
   - `human_male_r54_dynamic_armor.bbmodel` (`96` elements) equips T1/T7 helmets cleanly (`R54_HELMET_T1.png`, `R54_HELMET_T7.png`); outer R5.4 side/back hair tufts slightly poke past helmet sides because harness `TogglePart` hides `hair_crown` only.
5. **Multiplayer Synchronization:**
   - `PENDING` (single local test client `AshenTester1`; not fabricated).
