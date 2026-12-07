# Phase 15 Performance Report

| Active Models | TPS | MSPT | Server Heap | MC Client WS (MB) | Server WS (MB) |
|---|---|---|---|---|---|
| 0 | 20.00 | 4.54ms | 777/2048MB | 1066.3 | 1352 |
| 1 | 20.00 | 4.55ms | 779/2048MB | 1066.3 | 1349.5 |
| 3 | 20.00 | 4.56ms | 781/2048MB | 1066.3 | 1349.7 |
| 7 | 20.00 | 0.81ms | 816/2048MB | 1066.6 | 1349.8 |
| 14 | 20.00 | 0.66ms | 827/2048MB | 1066.6 | 1350.2 |

**Note:** Client FPS via `F3` overlay is `PENDING` (Vanguard blocked `SendInput` `F3`). Server MSPT remained `0.66–4.56 ms` at `20.00 TPS` across `0..14` active models (`PERFORMANCE_QA: PARTIAL_PASS`).
