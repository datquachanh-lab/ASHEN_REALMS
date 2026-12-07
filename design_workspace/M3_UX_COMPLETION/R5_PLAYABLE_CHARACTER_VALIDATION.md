# R5_PLAYABLE_CHARACTER_VALIDATION.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#195`, `board:#204`, `R5_BETTERMODEL_INSTALLATION_MANIFEST.json`, `R5_RUNTIME_AND_PERFORMANCE_METRICS.json`  
**QA Statuses:** `PLAYABLE_CHARACTER_QA: PENDING_CLIENT_TEST` | `REAL_CLIENT_QA: PENDING`

---

## 1. Honest Verification Boundary

- **What WAS Verified (Headless Server):**
  - BetterModel `2.2.0` loaded all 8 R5 `.bbmodel` files (`human_male`, `umbrakin_female`, `seraphim_male`, plus 5 armor/equipped variants) from `plugins/BetterModel/models/` alongside the 2 default models (`10/10` loaded, `0` errors, `build.zip` = `3,039,947` bytes).
  - `plugins/BetterModel/players/steve.bbmodel` was confirmed as BetterModel's separate player-limb animation registry for `/bm play`.
- **What Was NOT Verified (Blocked on Live Client):**
  - `CommandsKt` in BetterModel `2.2.0` registers `/bm spawn`, `/bm test`, `/bm disguise`, `/bm undisguise`, and `/bm play` with `CommandContext<AudiencePlayer>`.
  - Invoking these commands from the headless server console returns `Incorrect argument for command` because no live `Player` entity is connected.
  - Therefore, **no in-game player disguise, first-person/third-person camera sync, limb animation playback, or client-side rendering has been observed yet.**

---

## 2. Required Live Client Validation Checklist

To transition `PLAYABLE_CHARACTER_QA` from `PENDING_CLIENT_TEST` to `PASS` or `FAIL`, execute the following in a live Minecraft Java `1.21.4` client connected to `127.0.0.1:25575` with `ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip` enabled:

1. `/bm disguise human_male_vanguard_t7` and `/bm disguise umbrakin_female_vanguard_t1` — verify third-person (`F5`) model visibility, head tracking, and no first-person view obstruction.
2. `/bm undisguise` — verify clean restoration of vanilla player model and hitbox.
3. `/bm play steve idle` — verify `players/` limb animation playback.
4. `/bm test <player> human_male rpg_skill` — verify live animation playback on a disguised/spawned target.
