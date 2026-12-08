# Camera Visibility Architecture

The historical R5.4.3.1 harness remains unchanged. `selfHidePlayers` stores an owner UUID for explicit first-person mode. `setSelfHide` visits only managed trackers in that owner's `EntityTrackerRegistry` and calls `tr.hide(BukkitAdapter.adapt(owner))` or `tr.show(...)`. `initializeTracker` reapplies the state to newly adopted trackers. The replacement test changed tracker identity while retaining `selfHidden=true`.

`entityScopedHideHead` and `VisibilityComposer` are separate entity-level bone/equipment controls and were not used for this fix. Equipment and animation state were preserved across owner `hide/show` in the sampled `r5state` observations. The harness already closes/recreates owned trackers on transfer/respawn and reapplies selfhide at tracker initialization; relog, world change and respawn were not revalidated in this camera run. Quit clears selfhide, so a fresh session needs an explicit first-person command.

## Safe manual operation

In first person: `/r5cam selfhide on AshenTester1`. For third-person inspection: `/r5cam selfhide off AshenTester1`. Run `/r5cam status AshenTester1` to check state. These commands do not follow F5 automatically. Turning it off while still in first person brings the obstruction back. This is a limited inspection workflow, not a gameplay release solution because the Vanilla hand/items remain absent while disguised.

No production source, POM, R5.4.2 art, resource pack, camera position, hitbox, movement physics or historical JAR was modified. No candidate build was needed for the existing fallback.
