# M3_RUNTIME_VERIFICATION_REPORT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Verifier:** `@verifier` (Board `#32`)
> **Date:** 2026-12-06
> **Status:** `HEADLESS SANDBOX PASS` (Manual real-client Blacksmith UI checklist remains `PENDING_OWNER`)

---

## 1. Isolated Paper 1.21.4 Headless Sandbox Execution (`#32`)

- **Sandbox Path:** `.runtime_sandbox/m3_s4_sandbox/` (`server-port=25569`, `online-mode=false`, `eula=true`)
- **Server Binary:** `paper-1.21.4-232` (`-Xms512M -Xmx1G --nogui`)
- **Plugin Under Test:** Candidate `target/AshenRPG.jar` (`FA92E76EEA00717D2838A90A5E87C77771283B82D8D492585B828F5FAAF13733`)
- **Lifecycle:**
  - Booted to `Done (14.561s)!`, received `stop`, exited cleanly (`EXIT_CODE=0`, `ELAPSED_S=17.2`).
- **Log Verification (`logs/latest.log`):**
  - `0` `SEVERE` or unhandled exceptions.
  - Confirmed: `Applied database migration v1..v3`, `SQLite database ready ... (schema v3)`, `AshenRPG v1.0.0-SNAPSHOT enabled successfully`, and `AshenRPG v1.0.0-SNAPSHOT disabled cleanly. Resources released.`
- **Sandbox SQLite Verification (`ashen_realms.db`):**
  - `PRAGMA integrity_check` = `ok`
  - `schema_migrations` = `[1, 2, 3]`

---

## 2. Protected Live/Runtime Artifacts (`#32`)

- `server/plugins/AshenRPG.jar` = `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` (`UNCHANGED`)
- `test_runtime_server/plugins/AshenRPG/ashen_realms.db` = `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C` (`UNCHANGED`)

---

## 3. Manual Real-Client Blacksmith UI Checklist (`PENDING_OWNER`)

Because headless Paper boot does not attach a live Minecraft client session, the following interactive checks are queued for Owner/QA real-client verification prior to live deployment:
1. Run `/ashen blacksmith` in-game and verify High Fantasy `#49352D` styling across all 6 tabs (Craft T1, Tier Upgrade, Repair, Rune Infusion, Stone Fusion, Stat Preview).
2. Verify visual display of `Current Tier`, `Next Tier`, `MAX TIER` (`T7`), `Pity` counter, Material/Gold costs, and Success/Failure feedback.
3. Verify full-inventory craft/delivery triggers `COMMITTED_PENDING_DELIVERY` and reconciles cleanly upon freeing a slot or relogging.
4. Verify placeholder Vanilla materials and `modelKey` / `armorLayerKey` hooks render without client errors.
