# BetterModel 2.2.0 API Evidence

Inspected the installed `plugins/BetterModel-2.2.0-paper.jar` with `jar tf` and `javap`, plus its live `config.yml`; bytecode excerpt is retained as `evidence/bettermodel_220_javap.txt`.

- `Tracker.hide(PlatformPlayer)`, `show(PlatformPlayer)` and `isHide(PlatformPlayer)` are present. Bytecode delegates to `RenderPipeline.hide/show/isHide`.
- `RenderPipeline.hide` adds the viewer UUID to its `hidePlayerSet` and sends a viewer packet when spawned. `show` removes that UUID. This supports the existing owner-scoped command.
- `EntityTracker.hideOption(EntityHideOption)` exposes equipment/fire/visibility/glowing flags, but it is a tracker property, not a per-perspective client-camera API. Its default enables all four flags. Changing it globally was not used as an owner-only workaround.
- `PlayerTracker` extends `EntityTracker`; inspected public API and installed config do not expose a perspective query, F5 event, or first-person hand-restoration method.
- Installed config has `module.player-animation: true` and `player-hide-delay: 3`, but no perspective-aware setting.

These findings are specific to the installed 2.2.0 JAR. They do not claim that no undocumented packet technique exists. The project issue discussion about camera-distance GLSL mitigation also warns of broad rendering impact and shader-pack incompatibility; see <https://github.com/toxicity188/BetterModel/issues/104>. No shader changes were made.
