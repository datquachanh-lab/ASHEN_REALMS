# Performance and stability

The sandbox recorded rolling Paper MSPT, one-minute TPS, heap and active trackers every two seconds. Each complete load used a 30-second warm-up and 60-second sampling window. The animated runs requested a skill every two seconds on the player while remaining NPCs were idle.

| Revision | Models | Rep | Samples | Actual tracker counts | Average sampled MSPT | Average 1m TPS | Mean heap MB |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| r5431 | 0 | 1 | 30 | [0.0] | 0.418 | 20.0 | 629.233 |
| r5431 | 1 | 1 | 30 | [1.0] | 0.41 | 20.0 | 721.9 |
| r5431 | 14 | 1 | 30 | [14.0] | 0.456 | 20.0 | 619.767 |
| r543 | 0 | 1 | 30 | [0.0] | 0.605 | 20.0 | 602.167 |
| r543 | 1 | 1 | 30 | [1.0] | 0.515 | 20.0 | 359.333 |
| r543 | 14 | 1 | 30 | [14.0] | 0.65 | 20.0 | 504.9 |

Evidence classification **INCONCLUSIVE**. The original JSONL holds complete command responses, accepted and rejected requests, heap, tracked states and callback counters. Tick-level P95/P99 and client FPS were unavailable. The archive retains partial runs. See manifests/R5_4_3_1_PERFORMANCE_METRICS.json for window completeness and file paths.
