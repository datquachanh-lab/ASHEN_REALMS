# Playback acceptance and verification

The old sandbox report sampled one arm immediately after each request. Its skill, equipment interaction and dash samples showed the previous loop. The R5.4.3 probe also reproduces unconditional controller acceptance against an inert driver. Neither observation identifies the cause of each historical client pose. See `source_audit/baseline-probe.log` and the original `r543_qa_run.json` entries at lines 167–181.

In the installed BetterModel 2.2.0 Paper JAR, `Tracker.animate(String, AnimationModifier, Runnable)` looks up the named animation, returns false for an empty lookup, and propagates the result of the blueprint overload. `RenderPipeline.matchAnimation` returns true if a bone tree matched. `RenderedBone.addAnimation` chooses the iterator and inserts it into the bone handler. The handler records an update request. `runningAnimation()` reads the current iterator, which is selected during a later update. API acceptance therefore precedes observable playback. The captured bytecode is in `source_audit/BETTERMODEL_PLAYBACK_BYTECODE.txt`.

The sandbox preflights the model animation, propagates the actual boolean from `animate`, and reports one of the following per tracker.

| Result | Meaning |
| --- | --- |
| REQUEST_REJECTED | Policy, duration, ownership, tracker state, or model lookup prevented submission. |
| PLAYBACK_REJECTED | Backend refusal, exception or invalidation prevented the controller from committing usable playback. |
| PLAYBACK_ACCEPTED_PENDING_VERIFICATION | BetterModel accepted insertion. Bone observations and ordered frames establish the runtime result separately. |

A failed replacement preserves the previous valid override where the backend still retains it. A partial same-name mutation clears the cached locomotion, stops the uncertain clip, and allows the next sample to reapply locomotion. A failed stop records the exact outstanding clip and blocks new playback until a subsequent tick succeeds. The tests `rejectedOrThrowingReplacementKeepsPreviousPlayback`, `partialStartWithSameNameAsLocomotionRequiresFreshLoop`, `stopFailureDuringReplacementEntersRetryableSafeState` and `closedBeforeOrDuringPlayback` exercise those paths.

The unchanged model has 12 clips. `source_audit/R5431_ANIMATION_CHANNELS.json` records their authored bone channels, timing, and loop policy. Representative bones include chest/arm_l for skill, chest/head for equipment interaction, hip/chest for dash, hip/head for defeat, leg_l/leg_r for walking and running, and root/chest for turn. Actual client evidence and per-scenario verdicts belong to the runtime matrix and playback trace. The controller tests establish admission only.
