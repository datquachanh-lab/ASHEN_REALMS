# M3-VF-01-TL01 — TLauncher compatibility QA

**Verdict: TLAUNCHER_SINGLE_CLIENT_PARTIAL**

**Evidence label: OFFLINE_LOCALHOST — TLAUNCHER_MODIFIED_CLIENT**

**Date: 2026-12-09 (Asia/Saigon)**

## Scope and environment

- TLauncher 2.9382 launched one Minecraft Release 1.21.4 client as `VF01Alpha` from `.runtime_sandbox/m3_vf_01/clients/A`. The title screen displayed `Minecraft 1.21.4 (modded)`. The new client log lines 1–3 show `org.tlauncher.tweaker.Tweaker`; line 9 shows `Setting user: VF01Alpha`. No Forge, Fabric, OptiFine, modpack or custom resource pack was selected in the launcher UI. This is **TLauncher compatibility evidence**, not strict Vanilla evidence.
- Paper 1.21.4 build 232 ran with Java 21.0.13.1 in `.runtime_sandbox/m3_vf_01/server`, bound to `127.0.0.1:25641` (listener checked on the first TL01 start), `online-mode=false`, and one plugin, AshenRPG 1.0.0-SNAPSHOT. The sandbox plugin JAR SHA-256 was rechecked before the restart: `974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154`. Both starts reached `Done`; the plugin enabled and disabled cleanly. No second client was opened.
- The first connection and the connection after restart both reported the same offline UUID for `VF01Alpha`: `cb98294b-dc36-314d-9ae5-2b2dca45c17f`. Server logs show the connections from `127.0.0.1`; this does not test account authentication or online UUID ownership.
- Windows displayed a firewall access prompt for the client OpenJDK process. `Cancel` was selected; no firewall permission or public network exposure was granted. The localhost connection then succeeded.

## One-client acceptance results

| Criterion | Status | New observation and limit |
|---|---|---|
| Login | PASS | Client joined `vf01_world` twice without a required mod/channel or resource pack. |
| Character and profile | PASS within one profile | First login opened the race GUI. `/ashen profile` displayed the UUID, race, class state, level, gold, tutorial floor and resources. Rejoin displayed the same profile. Multiple character slots were not tested. |
| Race and class | PARTIAL | Selected Human in the race GUI; profile and SQLite recorded `human`. `/ashen class` was refused until the Floor 1 tutorial completes. Class remains unselected. |
| Stat and resource | PARTIAL | Profile showed HP 250/250, MP 90/90, STA 110/110 initially and HP 250/250, MP 90/90, STA 48/110, Poise 65/65 before logout; the same 48 STA appeared after restart. No controlled action established the reason or regeneration rule for the STA change. |
| Combat and skill | NOT_RUN | Tutorial and movement sequence were not completed; no managed-world combat or skill fixture was reached. |
| Inventory and equipment | PARTIAL | A single shield was issued through the isolated server console (`give VF01Alpha minecraft:shield 1`). It appeared in hotbar, was moved through the inventory GUI to offhand, and remained visible with the tutorial sword in main hand. An empty selected hotbar slot showed an empty main hand while offhand shield stayed visible. After restart, the sword and shield were still displayed in their respective slots. No manual inventory sync was used. Drop/pickup, item consumption and durability were not exercised. |
| Item, crafting and blacksmith | NOT_RUN | No material/gold fixture or unlocked blacksmith transaction was exercised. |
| GUI and tooltip | PARTIAL | Race GUI, Vanilla inventory GUI, `/ashen profile` text and starter sword tooltip were visible. Class and blacksmith GUI were not reached. |
| Death and respawn | NOT_RUN | No authorized fixture or completed tutorial path reached this case. |
| Disconnect and reconnect | PASS within one identity | Client disconnected and rejoined after Paper restart without reopening Minecraft; server logged the same UUID and profile. |
| Character and inventory persistence | PARTIAL | Clean stop, SQLite read-only check, Paper restart and new UI check agreed for UUID, Human, Level 1, Gold 0, resources and one shield in offhand. The saved `playerdata/<UUID>.dat` NBT contains exactly one `minecraft:shield` at slot `-106`, count 1. It does **not** contain the tutorial blade; the blade was visible again after reconnect, so its source/persistence mechanism is not proven by playerdata. No duplication was observed in the checked shield record. |
| Two-player interaction | BLOCKED | TL01 authorizes only client A; client B and multiplayer item transfer were not run. |

## Persistence reconciliation

| Field | Before clean stop | After restart and second clean stop |
|---|---|---|
| Offline UUID | `cb98294b-dc36-314d-9ae5-2b2dca45c17f` | Same in server log, profile and SQLite |
| Core `players` | `VF01Alpha`, `human`, class null, level 1, XP 0, floor 1, gold 0, tutorial incomplete | Same values; exactly one player row |
| Core `character_resources` | HP 250, MP 90, STA 48, Poise 65 | Same read-only SQLite values; profile after restart also showed STA 48 |
| Vanilla inventory | Sword visible hotbar slot 0; shield in offhand | Same UI; final playerdata has one shield, slot `-106`, count 1. Tutorial sword is absent from final playerdata. |
| Core equipment/items | No Core equipment or item-instance row | Still no Core equipment or item-instance row; this shield was a Vanilla console fixture, not a Core item. |

## Evidence and cleanup

- Client: `.runtime_sandbox/m3_vf_01/clients/A/logs/latest.log`; screenshots `2026-12-09_19.28.40.png` (first profile), `19.30.18.png` (inventory/offhand), `19.30.34.png` (before restart), `19.32.00.png` (profile after restart), and `19.32.04.png` (inventory after restart) in `clients/A/screenshots/`.
- Server: `.runtime_sandbox/m3_vf_01/server/logs/latest.log` from the final start, SQLite `plugins/AshenRPG/ashen_realms.db` opened read-only after stops, and `vf01_world/playerdata/cb98294b-dc36-314d-9ae5-2b2dca45c17f.dat` parsed read-only for shield slot/count. Previous start's console output recorded the first UUID and `give` command; the final log records the second join and clean shutdown.
- Cumulative VF-01 budget: **Paper 3/3**, **Minecraft clients 2/2**, builds 0, intentional new downloads 0. No automatic retry. Both TL01 Paper sessions stopped with exit code 0; no listener remained on port 25641. Minecraft exited. TLauncher Directory was restored to `%APPDATA%\.minecraft`, version to Release 1.21.4, original username to `AshenTester1`, and launcher was closed.

**Owner gate:** Strict Vanilla QA remains `VANILLA_BASELINE_BLOCKED`; Server Smoke remains `SERVER_SMOKE_PASS`. TL01 establishes one modified-client login and limited persistence, not full single-client gameplay acceptance or the twelve-case VF-01 acceptance. Multiplayer, online authentication/UUID, anti-impersonation, migration and production remain NOT_TESTED. P0-01 remains PARTIAL and S5 remains HOLD as legacy architecture evidence. No M3-VF-02 work was opened.
