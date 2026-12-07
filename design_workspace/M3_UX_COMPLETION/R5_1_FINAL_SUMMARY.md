# R5_1_FINAL_SUMMARY.md

**Work Package:** M3-UX-S0 (Revision R5.1)  
**Status:** Design, Visual Rework, Command Root-Cause Fix, Headless BetterModel 2.2.0 Reload, & R5.1 Pack Merge **PASS** | Live Client & Owner Acceptance **PENDING**  
**Grounded Evidence:** Board `#213`–`#223`, `R5_1_COMMAND_ROOT_CAUSE_REPORT.md`, `R5_1_FACE_REWORK_AND_QA_REPORT.md`, `asset_workspace/m3_ux/r5_1/manifests/R5_1_SANDBOX_LOG_EVIDENCE.txt`

---

## 1. What Changed in R5.1

1. **BetterModel 2.2.0 Command Root-Cause Fix (`#213`, `R5_1_COMMAND_ROOT_CAUSE_REPORT.md`):**
   - Bytecode disassembly (`javap -c -p`) of `kr.toxicity.model.bukkit.command.CommandsKt` in `BetterModel-2.2.0-paper.jar` confirmed:
     - `/bm test` registers `<model> <animation> [player] [location]` (not `<player> <model> <animation>`).
     - No `/bm stop` command exists; `/bm test` auto-closes on `PLAY_ONCE`, while `/bm undisguise [model]` stops disguises and looping `/bm play` animations.
     - `/bm play steve idle` failed because `plugins/BetterModel/players/steve.bbmodel` only defines `roll` (`once`, `0.66667s`).
     - R5 `/give` weapon commands used plural `ashen:weapons/human_vanguard_broadsword_*` instead of verified singular `ashen:weapon/human_vanguard_t1` and `ashen:weapon/human_vanguard_t7`.
   - Finalized `R5_1_BETTERMODEL_CLIENT_TEST_COMMANDS.txt` with all 19 R5.1 model IDs, verified `ashen:weapon/*` and `ashen:armor/*` item IDs, and R5.1 pack hashes.

2. **Crisp 16x16 Minecraft-Style Blocky Face Rework & Full 19-Model Expansion (`#214`–`#221`):**
   - Reworked all **14 Race/Gender** characters + **5 Armor/Equipped** models (**19 `.bbmodel` files total**, 12 animations each) in `asset_workspace/m3_ux/r5_1/bbmodel/`.
   - Resolved **`R5-ANIM-001`**: `turn`, `equip_interact`, and `rpg_skill` now stand cleanly upright.
   - Independent Visual QA (`r51-visual-qa`) scored **97/100 PASS** on Pilot 6+3 (`#216`) and **97/100 PASS** on All 14 (`#221`).

3. **Headless BetterModel 2.2.0 Reload & R5.1 Resource Pack Merge (`#222`):**
   - Copied all 19 R5.1 `.bbmodel` files into `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel/models/`.
   - Booted Paper `1.21.4-232` (`V1_21_R3`, Java 21) headless; `bm reload` completed in `489ms` (`Assets reload time - 200ms`, `Packing time - 290ms`), loading **21 of 21 models** (`3.068 MB`, **0 model errors**); `mspt` measured `1.1/0.4/4.9ms` (5s avg); server stopped cleanly. Evidence saved to `asset_workspace/m3_ux/r5_1/manifests/R5_1_SANDBOX_LOG_EVIDENCE.txt`.
   - Merged `plugins/BetterModel/build.zip` + `asset_workspace/m3_ux/prototype_pack_r4/` into `ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip`:
     - **Size:** `3,913,481` bytes
     - **Entries:** `6,741` (`0` collisions, `pack_format: 46`, `overlays: 2`, `testzip() == None`)
     - **SHA-256:** `8E24B95022B2AA87DA00C5818D563214F62E9AF508D5D336FDA4C045FD468AA9`
     - **SHA-1:** `b6856bb4a4b81f87faa4c2ecb6d933d3975f5514`
   - Prior R1–R5 ZIPs preserved untouched.

4. **Self-Contained Visual Gallery & Independent Audit (`R5_1_GALLERY/index.html`, `R5_1_FINAL_AUDIT_REPORT.json`):**
   - Built `R5_1_GALLERY/index.html` with all 6 daylight/comparison render PNGs copied locally into `R5_1_GALLERY/assets/` (`./assets/...` relative paths only, `0` broken/absolute paths).
   - Independent audit verified `76/76` originals SHA-256 matched, 4 protected baselines (`git HEAD f150f01`, `target/AshenRPG.jar`, `server/plugins/AshenRPG.jar`, `ashen_realms.db`) matched, `0` edits to `src/`, R1–R5 prior ZIPs untouched, R5.1 pack `testzip() == None`, and `0` fabricated owner-approval, game-readiness, or client-test-pass claims.

---

## 2. Live Client Test Quick-Start (For Project Owner)

1. Start the sandbox server:
   `powershell -ExecutionPolicy Bypass -File .\R5_BETTERMODEL_SANDBOX_START.ps1`
2. Copy `ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip` into `.minecraft/resourcepacks/` and enable it in Minecraft Java `1.21.4`.
3. Connect to `127.0.0.1:25575` and follow `R5_1_BETTERMODEL_CLIENT_TEST_COMMANDS.txt`.
4. Stop the sandbox when finished:
   `powershell -ExecutionPolicy Bypass -File .\R5_BETTERMODEL_SANDBOX_STOP.ps1`

---

## 3. Gate Status Summary

- `R5_1_PILOT_VISUAL_QA`: **PASS (97/100)**
- `R5_1_ALL14_VISUAL_QA`: **PASS (97/100)**
- `R5_ANIM_001_UPRIGHTNESS`: **PASS (98/100)**
- `PAPER_SANDBOX_RUNTIME_QA`: **PASS (21/21 models, 0 errors)**
- `RESOURCE_PACK_COMPATIBILITY_QA`: **PASS (6,741 entries, 0 collisions)**
- `PLAYABLE_CHARACTER_QA`: **PENDING_CLIENT_TEST**
- `REAL_CLIENT_QA`: **PENDING**
- `OWNER_ACCEPTANCE_QA`: **PENDING_OWNER**
