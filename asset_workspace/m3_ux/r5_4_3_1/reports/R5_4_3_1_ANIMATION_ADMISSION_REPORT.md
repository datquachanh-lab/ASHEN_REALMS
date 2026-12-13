# Animation admission

Admission is first-wins within each priority tier. A duplicate, a different equal-priority clip, and a lower-priority clip are rejected before playback generation or deadline changes. A valid higher-priority request can replace the active override. Replaying an active clip requires stopping it first. There is no waiting list.

The sandbox restricts inputs to the 12 clips in its policy and the animations available on the selected tracker. Durations are whole milliseconds from 1 through 60,000. Defeat additionally accepts zero for an indefinite hold. Omitting duration selects 900 ms or an indefinite hold for defeat. A malformed or overflowing integer is rejected at command parsing. Finite defeat explicitly stops the held backend clip upon expiry. A stop or natural completion releases locomotion to the next motion sample.

Priority tiers from highest to lowest are defeat, skill, dash, equipment interaction, landing/turn, jump/fall, sneak, run, walk, and idle. The dynamic JUnit factory exercises all 144 ordered pairs against an independently written ordering. Duplicate skill/dash burst cases check that generation, deadline and backend start count remain stable. The remaining tests cover availability, input bounds, timeout boundaries, explicit stop, finite/indefinite defeat and recovery from failed replacement. The source is in `tests/src/test/java/com/ashenrealms/r5harness/test/AnimationRegressionTest.java`. The actual JUnit results are in `manifests/R5_4_3_1_AUTOMATED_TEST_RESULTS.json`.

R5.4.3's baseline probe demonstrates restart and unknown-clip admission. The new deterministic fixtures reproduce both inputs with rejection and unchanged state. Runtime input and animation evidence is indexed separately in the client matrix.
