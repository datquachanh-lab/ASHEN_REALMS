# R5_PERFORMANCE_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#195`, `board:#204`, `R5_BETTERMODEL_INSTALLATION_MANIFEST.json`, `R5_RUNTIME_AND_PERFORMANCE_METRICS.json`  
**QA Status (`PERFORMANCE_QA`):** `PASS` (Headless Server Benchmarks Measured)

---

## 1. Baseline vs. R5 (10 Loaded Models) Server Metrics

All measurements were recorded in `.runtime_sandbox/m3_ux_r5_bettermodel` on Paper `1.21.4-232` (`Java 21.0.13.1+2-LTS`, `0` other plugins):

| Metric | Baseline (2 Default Models) | R5 (10 Models Loaded: 2 Default + 8 R5) | Delta / Notes |
| :--- | :--- | :--- | :--- |
| **Paper Boot (`Done`)** | `9.601s` (warm) / `24.069s` (cold) | `14.543s` | `+4.942s` vs warm baseline |
| **BetterModel Load Time** | `802 ms` (warm) / `2,483 ms` (cold) | `1,193 ms` | `+391 ms` for 8 additional `.bbmodel` rigs |
| **`/bm reload` Total** | — | `403 ms` (`134 ms` assets + `270 ms` packing) | Sub-second live reload |
| **`build.zip` Size / Entries** | `6,087` entries | `3,039,947` bytes (`2.899 MB`), `6,287` entries | `+200` entries |
| **RAM Working Set** | `1,364.75 MB` | `1,325.92 MB` (at Done) -> `1,347.57 MB` (after cmds) | Within baseline envelope |
| **CPU Time** | — | `48.44s` (at Done) -> `53.86s` (after cmds) | Clean |
| **MSPT (`5s / 10s / 1m`)** | `0.9/0.2/5.6`, `1.6/0.2/134.2`, `0.3/0.2/134.2` | `0.6/0.2/6.6` (before kill) -> `0.9/0.2/38.1` (after `kill @e[type=!player]`, 13 entities) | Healthy `< 1.0 ms` avg MSPT |
| **Shutdown Exit Code** | `0` | `0` | Clean disable |

---

## 2. Client FPS & Rendering Performance

Client-side FPS, frame-time impact of Display Entities, and 3D worn armor rendering cost are **not** measurable in headless server QA and remain **`REAL_CLIENT_QA: PENDING`**.
