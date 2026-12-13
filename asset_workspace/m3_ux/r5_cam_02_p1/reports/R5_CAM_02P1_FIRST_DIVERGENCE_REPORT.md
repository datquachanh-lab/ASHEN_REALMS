# R5-CAM-02P.1 first divergence

**Status: UNKNOWN for the historical post-correction failure.** The B9 log proves that the server had sword/shield, BetterModel masked them, and the adapter constructed a corrected packet. The B9 screenshot shows the client empty after automatic sync, but the old run did not observe S4/S5 or C0–C3. Therefore the earliest point where the intended restoration was lost cannot be identified from the failed run.

The P1 diagnostic runs observed three clean connections and generations 2, 4 and 6 in each connection. For all nine automatic triggers:

| Boundary | Observed diagnostic result |
|---|---|
| S0 | Server-thread selected slot 0, iron sword and shield at trigger. |
| S1 | Original player-container packets contained the items. |
| S2 | BetterModel output masked relevant fields to EMPTY. |
| S3 | Adapter forwarded a new truthful packet; write promise succeeded. |
| S4 | Exact forwarded object reached encoder input with the items. |
| S5 | Copied encoded bytes decoded with Paper PLAY codec to the same items; no trailing bytes. |
| C0 | Fabric received decoded container-0 inventory/slot packets with the items. |
| C1/C2 | Main-thread handler saw the items; after application player inventory and screen-handler slots held them. |
| C3/C4 | Subsequent sampled inventory and held-item renderer entry retained them. |

The client briefly became empty around tracker creation or undisguise before corrected automatic packets arrived. That transient masking is distinct from B9's **persistent post-correction** empty state. The exact successful-run line references are in `manifests/R5_CAM_02P1_AUTOMATIC_SYNC_RESULTS.json` and the trace index. There is no verified RC-A through RC-K classification for the historical failure; it remains RC-UNKNOWN. No packet-state or timing hypothesis is promoted to root cause.
