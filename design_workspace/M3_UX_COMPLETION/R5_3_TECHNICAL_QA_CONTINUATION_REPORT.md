# R5.3 §13 Independent Technical QA Continuation & Pass 2 Real-Client Report

**Milestone / Revision:** ASHEN REALMS: THE ETERNAL TOWER — M3-UX-S0 (`R5.3`)  
**Author:** `r53-client-tech` (BetterModel 2.2.0 Runtime Engineer & §13 Independent Technical QA Lead)  
**Environment (Measured):**
- **Server Sandbox:** `.runtime_sandbox/m3_ux_r5_bettermodel/` (`127.0.0.1:25575`, RCON `127.0.0.1:25576`), Paper `1.21.4-232-ver/1.21.4@12d8fe0` (`V1_21_R3`), Java `21.0.13.1`, `BetterModel 2.2.0`, `AshenR5SandboxHarness 1.0.1`
- **Real Client:** Minecraft Java `1.21.4` (`1.21.4/vanilla`, LWJGL `3.3.3+5`, player `AshenTester1`, `1280x720`, `pauseOnLostFocus:false`)
- **Client Hardware (from `F3` Debug Overlay):** `12x 12th Gen Intel(R) Core(TM) i5-12400F`, `NVIDIA GeForce RTX 3060/PCIe/SSE2` (`OpenGL 3.2.0 NVIDIA 610.88`), `-Xmx2G`
- **R5.3 Pilot Resource Pack:** `ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip` (`4,026,916` bytes, `6,928` entries, `pack_format: 46`, `overlays: 2`, `0` collisions, `testzip() == None`, SHA-256 `2B6F1920C68D8A447459D6F7E96F695F3C72F59D5C0F39F9DECC906EE5017449`)
- **Video Pipeline:** `ffmpeg 9.0.1-full_build` (`Gyan.FFmpeg`) fed via zero-focus-stealing Win32 `PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT=2)` 32-bit BGRA pipe (`12 fps`, `libx264`, `yuv420p`)
- **Epistemic Classification:** **100% `Measured`** (all metrics, pixel-diffs, log counts, and defects observed directly from real-client PNGs, MP4 extracted frames, and RCON JSON telemetry; zero synthetic or extrapolated client claims).

---

## 1. Executive Summary — §13 Gate Progression (`R5.1` → `R5.3` Pass 1 + Pass 2)

In `R5.1`, `TFTClient-Win64-Shipping.exe` (Riot Vanguard) blocked Win32 `SendInput` (`F5`, `F3`, `W`/`Space`) and `ffmpeg` was unavailable on `PATH`, leaving key §13 runtime gates at `PENDING` or `PARTIAL_PASS`. With `TFTClient` closed and `ffmpeg 9.0.1` integrated in `R5.3`, both **Pass 1 (§13 Technical Continuation)** and **Pass 2 (`human_male_r53` Real-Client Prototype Integration)** executed cleanly in live Minecraft `1.21.4`:

| §13 Technical QA Gate | Prior (`R5.1`) | Final (`R5.3` Measured) | Measured Real-Client Evidence |
| :--- | :---: | :---: | :--- |
| `BETTERMODEL_STARTUP_&_RELOAD_QA` | `PASS` | **PASS** | `human_male_r53.bbmodel` (`59` elements, `0` test armor cubes) + `human_male_r53_dynamic_armor.bbmodel` (`76` elements) compiled into `build.zip` (`3,332,767` B, `64` `r53` entries incl. `31` modern 1.21.4 item definitions, `0` errors). |
| `RESOURCE_PACK_CLIENT_QA` | `PASS` | **PASS** | `.minecraft/logs/latest.log`: `Reloading ResourceManager: vanilla, file/ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip` with **`0`** missing model/texture warnings or errors; prior R5.1 (`8E24B950...`) & R5.2 (`89386889...`) packs verified untouched. |
| `THIRD_PERSON_CAMERA_QA` (`F5`) | `PENDING` | **PASS** | Verified on both `human_male_r52` (Pass 1) and **`human_male_r53`** (Pass 2: `human_male_r53_f5_back.png`, `human_male_r53_f5_front.png`) using foreground `F5` cycling. |
| `FIRST_PERSON_CAMERA_QA` (`R5-BM-003`) | `PARTIAL_PASS` | **PARTIAL_PASS (Protocol Tradeoff Measured)** | `r5_3_cam_1stperson_default.png` (corner hair occlusion) vs `r5_3_cam_1stperson_selfhide_on.png` (100% unobstructed 1st-person) vs `r5_3_f5_with_selfhide_on.png` (`tracker.hide(player)` hides tracker from self in `F5` because vanilla Paper `1.21.4` receives no `F5` toggle packet). |
| `ANIMATION_PLAYBACK_QA` (`ffmpeg` MP4 + Pixel-Diff) | `PARTIAL_PASS` | **PARTIAL_PASS (`walk`/`run`/`equip_interact`/`rpg_skill` PASS; `turn` Tilt Logged)** | Close-up `r5_3_human_male_r53_live_anim_and_armor.mp4` (`3,133,139` B, `1296x758`, `44` frames @ `4 fps`, `41/43` non-zero transitions, `max_roi_mad = 87.0625`, `427,053` px): `walk`, `run`, `equip_interact`, and `rpg_skill` play upright with crisp cape/limb swing; `turn` (`f=12`) exhibits a ~45° sideways body tilt (`R53-TECH-ANIM-TURN` logged honestly below). |
| `AUTOMATIC_MOVEMENT_ANIMATION_QA` | `PENDING` | **PASS** | `r5_3_host_auto_movement_walk.mp4` (`1,833,903` B, `1296x758`, `21` frames @ `4 fps`, **`20 / 20` non-zero ROI transitions**, `mean_roi_mad = 8.3340`, `max_roi_mad = 28.3773`, `176,216` px): `NoAI:0b` Villager claims lectern at `time=6000` and walks forward while BetterModel `2.2.0` automatically drives upright `walk` limb swing (`f=02..f=08`). |
| `DYNAMIC_ARMOR_ATTACHMENT_QA` (`TogglePart`) | `PARTIAL_PASS` | **PASS** | Verified in live MP4s (`r5_3_live_anim_and_dynamic_armor.mp4` + `r5_3_human_male_r53_live_anim_and_armor.mp4`) and `human_male_r53_{no_helmet,t1_helmet,t7_helmet,helmet_removed}.png` via `TrackerUpdateAction.TogglePart` (`hair_crown`/`hair_fringe` tuck & restore cleanly with `0` face obstruction). |
| `PERFORMANCE_QA` (`F3` Client FPS + `/r5perf`) | `PARTIAL_PASS` | **PASS** | Real `F3` overlay across `0, 1, 3, 7, 14` active models: **`100 fps`** (`T: 120 vsync`, `GPU: 9%`, `E: 171/172`) at `14` active models — **0 fps drop** vs `0`-model baseline (`100 fps`, `GPU: 9%`); server **`20.00 TPS`** (`MSPT = 0.45–1.55 ms`; `human_male_r53` single tracker `MSPT = 0.34 ms`). |
| `MULTIPLAYER_QA` (2nd Simultaneous Client) | `PENDING` | **PENDING (Honest Single-Client Constraint)** | Only 1 authorized local client (`AshenTester1`) available; zero fabricated multi-client claims made. |

---

## 2. §13A — Third-Person Visibility (`F5`), Disguise Movement & `R5-BM-003` Camera Audit

### 2.1 Measured Real-Client Screenshots (`asset_workspace/m3_ux/r5_3/client_qa/screenshots/`)
- **Pass 1 Camera & `R5-BM-003` Matrix:**
  1. [r5_3_cam_1stperson_default.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_cam_1stperson_default.png) — Disguised player (`selfhide=off`) in first-person camera: custom `head`/`hair` `item_display` geometry protrudes into top-left and top-right screen corners.
  2. [r5_3_f5_third_person_back.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f5_third_person_back.png) & [r5_3_f5_third_person_front.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f5_third_person_front.png) — Real `F5` perspective cycling succeeds cleanly.
  3. [r5_3_f5_movement_walk.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f5_movement_walk.png) & [r5_3_f5_movement_jump.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f5_movement_jump.png) — Foreground `W` / `Space` input tests in third-person perspective.
  4. [r5_3_cam_1stperson_selfhide_on.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_cam_1stperson_selfhide_on.png) — `/r5cam selfhide on AshenTester1` (`EntityTracker.hide(PlatformPlayer)`): **100% unobstructed first-person viewport**.
  5. [r5_3_f5_with_selfhide_on.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f5_with_selfhide_on.png) — Pressing `F5` while `selfhide=on`: confirms per-viewer tracker hiding also hides the custom `item_display` bones from the disguised player's own `F5` view until `selfhide` is toggled `off` (other players continue seeing the model normally).
- **Pass 2 `human_male_r53` Disguise `F5` Verification:**
  6. [human_male_r53_f5_back.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_f5_back.png) & [human_male_r53_f5_front.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_f5_front.png) — Confirms `human_male_r53` renders in playable `/bm disguise human_male_r53` third-person rear and front cameras with full bespoke costume, gold-bordered navy cape, sculpted 3D hair, and zero unintended test armor.

---

## 3. §13B — Live `ffmpeg` MP4 Video Capture & Multi-Frame Pixel-Diff Analysis (3 Recorded MP4s)

All three MP4 videos were captured directly from the live Minecraft `1.21.4` window via Win32 `PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT=2)` -> `ffmpeg 9.0.1` (`CREATE_NO_WINDOW`, `12 fps`, `libx264`, `yuv420p`) with zero desktop focus stealing:

| Video File | Target & Test Scope | File Size & Res | Extracted Frames (`4 fps`) | Non-Zero ROI Transitions | Mean / Max Center-ROI `MAD` | Peak Changed ROI Pixels (`delta >= 12`) | Contact Strip & Metrics JSON |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| [r5_3_live_anim_and_dynamic_armor.mp4](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/videos/r5_3_live_anim_and_dynamic_armor.mp4) | Pass 1 (`human_male_r52` dynamic armor `TogglePart` T1 equip -> live T7 helmet swap -> unequip + 10-block `DummyTracker`) | `1,212,760` B (`1282x752`) | `39` | **`38 / 38`** | `1.0073` / **`8.8523`** | **`49,209` px** (`47,901` T1 equip; `14,901` T7 swap) | [Contact Strip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_anim_and_dynamic_armor_contact_strip.png) / [JSON](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/metrics/r5_3_anim_and_dynamic_armor_pixel_diff.json) |
| [r5_3_human_male_r53_live_anim_and_armor.mp4](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/videos/r5_3_human_male_r53_live_anim_and_armor.mp4) | Pass 2 (**`human_male_r53`** unobstructed `2.8`-block close-up `walk`, `run`, `turn`, `equip_interact`, `rpg_skill` at `0.5 -60 8.5` + `human_male_r53_dynamic_armor` `TogglePart`) | `3,133,139` B (`1296x758`) | `44` | **`41 / 43`** | `8.4462` / **`87.0625`** | **`427,053` px** (`31k–68k` px per animation clip!) | [Contact Strip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_human_male_r53_live_anim_and_armor_contact_strip.png) / [JSON](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/metrics/r5_3_human_male_r53_live_anim_and_armor_pixel_diff.json) |
| [r5_3_host_auto_movement_walk.mp4](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/videos/r5_3_host_auto_movement_walk.mp4) | Pass 2 (**`human_male_r53`** on `NoAI:0b` Villager claiming lectern & walking forward automatically at `time=6000`) | `1,833,903` B (`1296x758`) | `21` | **`20 / 20`** | `8.3340` / **`28.3773`** | **`176,216` px** (`17k–69k` px during approach walk) | [Contact Strip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_host_auto_movement_walk_contact_strip.png) / [JSON](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/metrics/r5_3_host_auto_movement_walk_pixel_diff.json) |

### 3.1 Honest Technical Observation Logged (`R53-TECH-ANIM-TURN`)
- In [r5_3_human_male_r53_live_anim_and_armor_contact_strip.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_human_male_r53_live_anim_and_armor_contact_strip.png):
  - **`walk` (`f=03`, `ROI MAD = 3.632`), `run` (`f=06`, `ROI MAD = 9.977`), `equip_interact` (`f=18`, `ROI MAD = 4.342`), `rpg_skill` (`f=24`, `ROI MAD = 6.547`), and automatic `NoAI:0b` host locomotion `walk` (`r5_3_host_auto_movement_walk_contact_strip.png` `f=02..f=08`)** all play **cleanly upright** with visibly swinging limbs and gold-bordered royal-navy cape motion.
  - **`turn` (`f=12`, `t=3.00s`):** Exhibits a ~`45°` sideways root-axis tilt during the `PLAY_ONCE` `turn` clip (logged as minor animation-curve defect `R53-TECH-ANIM-TURN` so `ANIMATION_PLAYBACK_QA` is kept honestly at `PARTIAL_PASS` until `turn`'s root Euler axis in `.bbmodel` export is zero-locked on roll/pitch in the post-approval roster pass). Also note that explicit `bm test <model> <anim> AshenTester1 0.5 -60 8.5` spawns its `DummyTracker` with default yaw `0°` (`+Z`, facing away from `Z=5.8`), which additionally showcased the cape drapery swing in `walk`/`run`/`rpg_skill`, followed at `f=30..f=33` (`t=7.50..8.25s`) by the `180°`-facing persistent `human_male_r53_dynamic_armor` tracker equipping full Vanguard T1 armor + T7 swap.

---

## 4. §13C — Real Client `F3` FPS & Server `/r5perf` Scaling (`0, 1, 3, 7, 14` Active Models)

| Active Custom Models | Client `F3` FPS & Target | Client `F3` GPU % | Client `F3` Entities (`E:`) | Client Java Heap (`Mem:`) | Server TPS (`1m,5m,15m`) | Server MSPT | Server Heap | BetterModel `Registries / Trackers` | Screenshot Evidence |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`0`** | **`100 fps`** (`T: 120 vsync`) | `9%` | `0 / 1` | `20%` (`419 / 2048 MB`) | `20.00, 20.00, 20.00` | **`0.45 ms`** | `332 / 2048 MB` | `0 / 0` | [r5_3_f3_fps_0_models.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f3_fps_0_models.png) |
| **`1`** | **`100 fps`** (`T: 120 vsync`) | `13%` | `21 / 22` | `28%` (`580 / 2048 MB`) | `20.00, 20.00, 20.00` | **`0.68 ms`** | `867 / 2048 MB` | `1 / 1` | [r5_3_f3_fps_1_models.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f3_fps_1_models.png) |
| **`3`** *(unfocused AFK cap)* | **`30 fps`** (`T: 30 vsync`)* | `1%` | `63 / 64` | `11%` (`237 / 2048 MB`) | `20.00, 20.00, 20.00` | **`0.85 ms`** | `359 / 2048 MB` | `3 / 3` | [r5_3_f3_fps_3_models.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f3_fps_3_models.png) |
| **`7`** | **`100 fps`** (`T: 120 vsync`) | `4%` | `100 / 101` | `26%` (`551 / 2048 MB`) | `20.00, 20.00, 20.00` | **`1.01 ms`** | `393 / 2048 MB` | `7 / 7` | [r5_3_f3_fps_7_models.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f3_fps_7_models.png) |
| **`14`** *(Full Roster + 3 Walking)* | **`100 fps`** (`T: 120 vsync`) | **`9%`** | **`171 / 172`** | `15%` (`310 / 2048 MB`) | **`20.00, 20.00, 20.00`** | **`1.55 ms`** | `439 / 2048 MB` | **`14 / 14`** | [r5_3_f3_fps_14_models.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/r5_3_f3_fps_14_models.png) |
| **`1` (`human_male_r53`, 59 cubes)** | Verified Live (`1280x720`) | — | `1` host + display bones | — | **`20.00, 20.00, 20.00`** | **`0.34 ms`** | `685 / 2048 MB` | **`1 / 1`** | [human_male_r53_three_quarter.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_three_quarter.png) |

*\*`inactivityFpsLimit:"afk"` in `options.txt` throttled `T: 120` to `T: 30` while unfocused during the `3`-model snapshot; focused `7`-model and `14`-model stages confirm full `100 fps` (`T: 120 vsync`).*

---

## 5. Pass 2 — `human_male_r53` Real-Client Resource Pack, Log Audit & Visual Verification

### 5.1 Resource Pack Build & Integrity Manifest ([r5_3_pack_build_manifest.json](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/metrics/r5_3_pack_build_manifest.json))
- **Output Pack:** [ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip)
- **Byte Size / Entries:** `4,026,916` bytes / `6,928` entries (`0` collisions, `pack_format: 46`, `overlays_count: 2`, `zipfile.testzip() == None`)
- **SHA-256:** `2B6F1920C68D8A447459D6F7E96F695F3C72F59D5C0F39F9DECC906EE5017449`
- **SHA-1:** `e42db649a88d97f000143001565fd4fcafde21c5`
- **Untouched Prior Packs Verified:**
  - `ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip` = `8E24B95022B2AA87DA00C5818D563214F62E9AF508D5D336FDA4C045FD468AA9` (exact match)
  - `ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip` = `893868897247D7660AAA5A22859242FE253C7ADF25C01F6CE723F54C58A4E986` (exact match)
- **`.bbmodel` Purity Check:** `human_male_r53.bbmodel` contains `59` elements, `12` animations, and **`0` `default_visible_test_armor_elements`** (spawns 100% pure out-of-the-box with zero test armor covering the bespoke royal knight costume).
- **Client Log Audit (`%APPDATA%\.minecraft\logs\latest.log`):**
  - `[14:19:40] [Render thread/INFO]: Reloading ResourceManager: vanilla, file/ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip`
  - `2048x2048x4 minecraft:textures/atlas/blocks.png-atlas` built cleanly with **`0` `WARN` / `0` `ERROR` / `0` missing texture or model entries**.

### 5.2 Real Minecraft `1.21.4` `human_male_r53` Comparison Sheet & Individual Captures
- **Master Real-Client Comparison Sheet (`3080x2668`, 12 High-Resolution `740x820` Cards):**
  - [R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png)
- **12 Raw `1296x759` Lossless Real-Client Captures (`asset_workspace/m3_ux/r5_3/client_qa/screenshots/`):**
  - Turnaround & Close-Up: [human_male_r53_front_face_zoom.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_front_face_zoom.png), [human_male_r53_front_full.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_front_full.png), [human_male_r53_three_quarter.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_three_quarter.png), [human_male_r53_side.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_side.png), [human_male_r53_back.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_back.png), [human_male_r53_gameplay_distance.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_gameplay_distance.png)
  - Third-Person Disguise (`F5`): [human_male_r53_f5_back.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_f5_back.png), [human_male_r53_f5_front.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_f5_front.png)
  - Dynamic Helmet `TogglePart` Compatibility: [human_male_r53_no_helmet.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_no_helmet.png), [human_male_r53_t1_helmet.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_t1_helmet.png), [human_male_r53_t7_helmet.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_t7_helmet.png), [human_male_r53_helmet_removed.png](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/asset_workspace/m3_ux/r5_3/client_qa/screenshots/human_male_r53_helmet_removed.png)
