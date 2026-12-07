# R5_BETTERMODEL_COMPATIBILITY_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#195`, `board:#204`, `R5_BETTERMODEL_INSTALLATION_MANIFEST.json`, `R5_RUNTIME_AND_PERFORMANCE_METRICS.json`  
**QA Status (`BETTERMODEL_COMPATIBILITY_QA`):** `PASS` (Headless Server & Bytecode Verified) | **Client Rendering (`REAL_CLIENT_QA`):** `PENDING`

---

## 1. Compatibility Matrix

| Component | Observed Value | Verification Source | Status |
| :--- | :--- | :--- | :--- |
| **Plugin JAR** | `BetterModel-2.2.0-paper.jar` | `sandbox/model-integration/server/plugins/BetterModel-2.2.0-paper.jar` | `PASS` |
| **JAR SHA-256** | `625B96E1E710C530656EBA4973070B4433B349F4636C1FE92F4249D238FF83AF` | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |
| **Main / Loader Classes** | `kr.toxicity.model.paper.BetterModelPaper` / `BetterModelLoader` | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |
| **Bytecode Major Versions** | `[52, 65]` (Java 8 & Java 21) | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |
| **Java Runtime** | OpenJDK `21.0.13.1+2-LTS` (Eclipse Adoptium Temurin) | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |
| **Paper Server** | `1.21.4-232-ver/1.21.4@12d8fe0` (`1.21.4-R0.1-SNAPSHOT`) | `R5_RUNTIME_AND_PERFORMANCE_METRICS.json` | `PASS` |
| **NMS Target** | `V1_21_R3` | `[BetterModel] Minecraft version: 1.21.4, NMS version: V1_21_R3` | `PASS` |
| **Folia Support** | `true` | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |
| **Isolated Sandbox** | `.runtime_sandbox/m3_ux_r5_bettermodel` (`127.0.0.1:25575`, `0` other plugins) | `R5_BETTERMODEL_INSTALLATION_MANIFEST.json` | `PASS` |

---

## 2. Configuration & Command Surface Verification

The isolated R5 sandbox applies the following verified settings in `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel/config.yml`:
- `debug.exception: true`
- `pack.use-obfuscation: false`
- `pack.generate-modern-model: true`
- `pack.generate-legacy-model: true`
- `pack-type: zip`
- `build-folder-location: BetterModel/build`

### Verified Command Registry (`/bettermodel`, alias `/bm`)
- **Console-Executable:** `/bm reload` (`re`, `rl`), `/bm version` (`v`), `/bm hide`, `/bm show`
- **Player-Only (`CommandContext<AudiencePlayer>` in `CommandsKt`):** `/bm spawn` (`s`), `/bm test` (`t`), `/bm disguise` (`d`), `/bm undisguise` (`ud`), `/bm play` (`p`). Console invocation returns `Incorrect argument for command`, confirming these commands require a live in-game `Player` sender (`PLAYABLE_CHARACTER_QA: PENDING_CLIENT_TEST`).

---

## 3. Model Directory Separation (`models/` vs `players/`)

- **`plugins/BetterModel/models/`**: Entity, mob, armor, and disguised-character `.bbmodel` / `.ajmodel` models (used by `/bm spawn`, `/bm disguise`, `/bm test`). R5 loaded **10/10** models (`2` defaults + `8` R5 `.bbmodel` files) with **0 load errors** in `403ms` (`bm reload`).
- **`plugins/BetterModel/players/`**: Separate player-limb animation registry (`steve.bbmodel`) used by `/bm play <limb> <animation> [loop_type]`.
- **BoneTag Prefix Rules (`kr.toxicity.model.api.bone.BoneTagRegistry.parse`):** `h_` / `hi_` (head / head with children), `b_` / `ob_` (hitbox — NOT `hitbox_`), `p_` / `sp_` (seat / sub-seat), `pri_` / `ri_` (right item), `pli_` / `li_` (left item), `tag_` / `mtag_` / `ptag_`, `glow_`, `cape_`, and player limb tags (`ph`, `pra`, `prfa`, `pla`, `plfa`, `phip`, `pw`, `pc`, `prl`, `prfl`, `pll`, `plfl`).

---

## 4. Boundary & Production Non-Touch Verification

- Existing production/repo server configs, Java `src/`, SQLite databases, and M2.1 baseline artifacts remain completely untouched.
- All runtime tests ran strictly inside `.runtime_sandbox/m3_ux_r5_bettermodel` via `R5_BETTERMODEL_SANDBOX_START.ps1` and `R5_BETTERMODEL_SANDBOX_STOP.ps1` with clean shutdown (`exit code 0`).
