# BetterModel 2.2.0 API Audit (R5.4.3)

## 1. Threading & Callback Execution (`R543-AUDIT-07`)
- **Bytecode Inspection:** `javap -cp BetterModel-2.2.0-paper.jar -p kr.toxicity.model.api.tracker.Tracker`
- `Tracker` maintains `private static final java.util.concurrent.ScheduledExecutorService EXECUTOR;`.
- `Tracker.schedule(...)` executes `lambda$schedule$23` on `Tracker.EXECUTOR` (off-main worker thread).
- `Tracker.animate(String, AnimationModifier, Runnable)` attaches the `Runnable` callback inside `RenderedBone` / `AnimationProgress` which triggers during `Tracker` tick execution on `Tracker.EXECUTOR`.
- **Conclusion:** Any `Runnable` passed to `Tracker.animate(...)` runs on a BetterModel worker thread, NOT the Paper/Bukkit main server thread. Calling Bukkit API or mutating unguarded plugin state directly inside the callback is unsafe. All callbacks MUST be marshaled via `Bukkit.getScheduler().runTask(plugin, ...)` and validated against `(trackerInstance, trackerGeneration, playbackGeneration, pluginEnabled)`.

## 2. Per-Viewer Visibility (`R543-AUDIT-05`)
- `Tracker.hide(PlatformPlayer)` / `Tracker.show(PlatformPlayer)` / `Tracker.isHide(PlatformPlayer)` operate on `RenderPipeline` at the **whole-tracker** level per viewer.
- `Tracker.update(TrackerUpdateAction, BonePredicate)` has **no** `PlatformPlayer` overload in BetterModel 2.2.0.
- **Conclusion:** Per-viewer whole-tracker hiding (`hide(PlatformPlayer)`) is supported, while per-viewer single-bone (`head`) toggling is NOT supported natively by BetterModel 2.2.0 API (`ENTITY_SCOPED_DEBUG_HIDEHEAD` remains entity-scoped debug mode and `FIRST_PERSON_CAMERA` is honestly classified `PARTIAL_PASS` / `BLOCKED` pending BetterModel API or first-person arm/head split).

## 3. Tracker Identity & Lifecycle (`R543-AUDIT-02`, `R543-AUDIT-03`)
- `ModelRenderer.create(PlatformEntity)` / `getOrCreate(PlatformEntity)` returns an `EntityTracker`.
- `Tracker.isClosed()` and `Tracker.handleCloseEvent(BiConsumer<Tracker, Tracker.CloseReason>)` allow exact instance lifecycle tracking and immediate pruning from plugin state maps (`IdentityHashMap<Object, ManagedTrackerState>`).
- `EntityTrackerRegistry.registries()` enumerates **all** server trackers globally; `/r5clear` MUST NEVER iterate it, and instead must track strictly owned UUIDs/trackers in `OwnedResourceRegistry`.
