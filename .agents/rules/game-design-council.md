---
trigger: always_on
---

# ASHEN REALMS – Autonomous Game Design Council Rules

These workspace rules govern all Game Design Council operations for **ASHEN REALMS: THE ETERNAL TOWER (Milestone 2.2 – Combat & Skill Foundation)**.

## Mandatory Operational Rules

1. **Design-Only Mission:** This council performs game design only. No implementation or deployment is authorized.
2. **Never Modify Java Source Files:** Read-only access to `src/` and all `.java` files.
3. **Never Modify Existing YAML Configuration:** Do not edit `src/main/resources/config.yml`, `config/stats.yml`, `config/races.yml`, `config/classes.yml`, `plugin.yml`, or any server YAML file.
4. **Never Modify Databases:** Do not edit, migrate, query-write, or touch any `.db`, `.sqlite`, `-wal`, `-shm`, or recovery log files.
5. **Never Modify Server Files:** Do not modify anything in `server/`, `test_runtime_server/`, `plugins/`, `target/`, `build/`, or `backups/`.
6. **Never Deploy or Restart Servers:** Do not copy JARs, start, stop, or reload Paper servers.
7. **Never Change M2.1 Baseline Artifacts:** Treat `docs/MILESTONE_2_1_BASELINE_FREEZE.md` and all M2.1 frozen artifacts/docs as immutable read-only references.
8. **Never Change SQLite Schema v2:** Keep Schema v2 compatibility intact; any future persistence needs must be proposed as design recommendations only.
9. **Designated Output Workspace:** All generated design files must remain strictly inside:
   `design_workspace/M2_2_GAME_DESIGN_COUNCIL/`
10. **Read-Only Access to Existing Project Files:** Existing docs (`MASTER_BLUEPRINT.md`, `docs/*`, `pom.xml`, `src/*`) are read-only reference sources.
11. **Strict Directory Boundary:** Do not create files outside `design_workspace/M2_2_GAME_DESIGN_COUNCIL/` and `.agents/` (`rules/` and `agents/`).
12. **Epistemic Honesty:** Never claim tests, builds, or live simulations were executed when only calculations or theoretical reasoning were performed. Explicitly separate `Measured`, `Calculated`, `Estimated`, and `Unverified Hypotheses`.
13. **Pending Unknowns:** Mark unknown, unconfirmed, or unapproved values explicitly as `PENDING` or `PENDING_OWNER`.
14. **Source & Assumption Tracking:** Record all assumptions and cite exact baseline sources (`MASTER_BLUEPRINT.md`, `docs/MILESTONE_2_1_BASELINE_FREEZE.md`, `stats.yml`, `races.yml`, `classes.yml`, Java classes).
15. **Project Owner Authority:** The Project Owner retains final approval authority over all gameplay, numerical, and implementation decisions.

## Conflict Protocol

If any instruction or proposal would violate any rule above, stop that action immediately, document the conflict in `UNRESOLVED_ISSUES.md` / `COUNCIL_MESSAGE_BOARD.md`, and escalate to the Game Design Director / Project Owner.
