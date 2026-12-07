# R5.4.2 Camera & Equipment Visibility Report (`R542-TECH-006`)

- Separated `equippedByEntity` and `hideHeadByEntity` in `recomputeVisibility(UUID, EntityTracker)`.
- Verified `r5cam hidehead on` -> `r5cam hidehead off` while `helmet_t7` is equipped: `equippedPreserved=[helmet_t7]`, hair stays hidden and inactive T1 stays hidden.
- Vanilla client 1st-person perspective limitation remains (`PARTIAL_PASS`); manual `selfhide`/`hidehead` works cleanly, client mod remains `OPEN_OWNER_DECISION`.
