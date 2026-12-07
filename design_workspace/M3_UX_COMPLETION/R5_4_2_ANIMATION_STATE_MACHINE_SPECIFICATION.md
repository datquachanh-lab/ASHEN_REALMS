# R5.4.2 Animation State Machine Specification (`R542-TECH-004`)

- Implemented deterministic 2-tick controller in `AshenR5SandboxHarness.tickController()` tracking per-tracker `TrackerAnimState`.
- States supported: `idle`, `walk`, `run`, `jump`, `fall`, `landing` (one-shot on `!prevOnGround && onGround`), `sneak`, plus explicit overrides (`rpg_skill`, `dash`, `equip_interact`, `defeat`, `turn`).
- Includes 2-tick idle hysteresis and `suppressUntilMs` guards on `PlayerTeleportEvent`, `PlayerRespawnEvent`, `PlayerChangedWorldEvent`.
