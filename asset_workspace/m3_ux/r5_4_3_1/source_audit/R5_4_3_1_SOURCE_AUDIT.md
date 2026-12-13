# Reviewed R5.4.3 source

**R543-RES-01 · Playback acceptance.** TrackerDriver.playOneShotOrHold returns void; historical probe records an active Dash after an inert backend. Historical client report lines 170–185 distinguish requested and sampled values.

**R543-RES-02 · Duplicate and invalid requests.** requestOverride accepts duplicate and unknown clips in baseline-probe.log.

**R543-RES-03 · Callback concurrency and shutdown.** recordRawCallbackThread mutates a LinkedHashSet and a plain counter before scheduling. The historical client log identifies worker threads. A lost update in that client run is unproven.

**R543-RES-04 · NPC ownership indexes.** BaselineProbe shows an unreachable old UUID and both cleanup indexes emptied after a throwing sink.

**R543-RES-05 · Tracker lifecycle.** handleAnim registers without a hook. tickController attaches only if isNew. Historical stress explicitly calls onTrackerClosed after close.

**R543-RES-06 · Scoped resource ownership.** Historical cleanup closes the entity registry at harness line 353; tickController iterates every player tracker. Ownership of each exact tracker is unverified.

**R543-RES-07 · Diagnostic isolation.** handleState accumulates acceptedRunning outside the loop at line 595 and reuses it at line 610. The nine-test suite does not call handleState.

EquipmentLoadout owns one EnumMap entry per slot. VisibilityComposer derives helmet and hair groups from that state. The historical nine tests exercised those primitives. Historical live input runner removed its original frames at exit, and emitted COMPLETE without requiring all scenarios to pass. See source_audit/BaselineProbe.java and baseline-probe.log for fixture reproductions, and the original r543_qa_run.json for observed backend samples. No reproduction here implies a player-visible effect unless original frames and telemetry support it.
