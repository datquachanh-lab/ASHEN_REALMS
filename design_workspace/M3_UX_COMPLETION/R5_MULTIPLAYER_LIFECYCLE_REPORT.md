# R5_MULTIPLAYER_LIFECYCLE_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#195`, `board:#204`, `R5_BETTERMODEL_INSTALLATION_MANIFEST.json`, `R5_RUNTIME_AND_PERFORMANCE_METRICS.json`  
**QA Status:** `PAPER_SANDBOX_RUNTIME_QA: PASS` (Server Lifecycle) | `PLAYABLE_CHARACTER_QA: PENDING_CLIENT_TEST` (Multiplayer Visibility & Sync)

---

## 1. Server Lifecycle & Cleanup Verification (Headless Sandbox)

| Lifecycle Phase | Observed Behavior | Status |
| :--- | :--- | :--- |
| **Plugin Enable** | `[BetterModel] Plugin is loaded. (1,193 ms)` on Paper `1.21.4-232` (`V1_21_R3`), `0` errors | `PASS` |
| **Live Reload (`/bm reload`)** | `Reload completed. (403ms)` (`134ms` assets + `270ms` packing), `10 of models are loaded successfully. (2.899 MB)` | `PASS` |
| **Entity Cleanup** | `kill @e[type=!player]` -> `Killed 13 entities`; MSPT stabilized at `0.9/0.2/38.1` (5s) | `PASS` |
| **Graceful Shutdown** | `[BetterModel] Disabling BetterModel v2.2.0`, clean exit code `0` | `PASS` |

---

## 2. Multiplayer & Player-Lifecycle Gates Pending Live Client

Because `/bm spawn`, `/bm disguise`, `/bm undisguise`, `/bm play`, `/bm hide`, and `/bm show` require live `AudiencePlayer` sessions (and multi-client visibility testing requires 2+ connected clients or a client + server), the following remain **`PENDING_CLIENT_TEST`**:
- Join/quit persistence and automatic cleanup of BetterModel entity trackers on disconnect.
- Multi-player visibility sync (`/bm hide` / `/bm show`) and `/bm disguise` broadcast across nearby clients.
- Hitbox (`b_hitbox`) and nameplate (`tag_name`) alignment during movement, sneaking, and combat skill animations.
