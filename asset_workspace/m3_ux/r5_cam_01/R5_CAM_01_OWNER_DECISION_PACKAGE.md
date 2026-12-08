# R5-CAM-01 Owner Decision Package

## Current result

The existing owner-scoped selfhide removes custom geometry from first person, but BetterModel 2.2.0 disguise still removes Vanilla hand/held items, and F5 does not automatically toggle the server's viewer state. The requested normal Vanilla first-person gameplay therefore cannot be accepted on this build. Movement, relog and other-player cases remain unverified.

## Concrete options

1. **Keep the current partial fallback.** Use `/r5cam selfhide on AshenTester1` for a clear first-person inspection camera and `/r5cam selfhide off AshenTester1` for third-person inspection. This retains current assets and JAR but has no automatic F5 and no Vanilla hand/items while disguised.
2. **Commission a separate client integration proposal.** A client-side perspective signal and hand-render path could be investigated in a new authorized scope, with compatibility and multiplayer acceptance tests before implementation. No client mod or dependency is installed by this package.
3. **Review an isolated shader proposal.** Only after explicit Owner approval, investigate whether 1.21.4 resource-pack shaders can target the owner without hiding nearby NPCs/players or breaking shader packs. No shader edit has been applied.

Recommended gate: retain `PARTIAL`, do not grant technical freeze or artistic lock, and do not deploy. The sandbox was rolled back with `/r5cam selfhide off AshenTester1` and `/r5exec AshenTester1 bm undisguise`; `evidence/CAM_ROLLBACK.json` records zero trackers and both visibility flags false. Historical JAR SHA-256 is in `evidence/PROTECTED_HASHES.json`.
