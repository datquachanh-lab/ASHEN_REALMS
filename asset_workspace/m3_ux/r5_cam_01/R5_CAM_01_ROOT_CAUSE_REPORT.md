# R5-CAM-01 Root Cause

## Reproduction

The authorized 1.21.4 client at `127.0.0.1:25575` showed opaque custom model geometry crossing the first-person view after the R5.4.2 Human Male disguise was applied (`CAM_BEFORE_OBSTRUCTION.png`). T7 geometry covered both sides after owner movement (`CAM_AFTER_OWNER_MOVEMENT.png`). The undisguised Vanilla view had a clear crosshair and normal hand (`CAM_VANILLA_BASELINE.png`, `CAM_VANILLA_WITH_SWORD.png`).

`/r5cam selfhide on AshenTester1` removed the custom geometry from the owner camera (`CAM_FIRST_PERSON_IDLE.png`, `CAM_FIRST_PERSON_T7_CLEAN.png`). This isolates the obstruction to the owner's own BetterModel tracker. The command did not change eye height, hitbox, physics, equipment or model geometry.

## Separate failure: Vanilla hand

With the disguise active and `selfhide` on, the client displayed neither hand nor iron sword/shield; the hotbar also lacked the selected sword in the captured frame (`CAM_FIRST_PERSON_WEAPON.png`). The server reported `SelectedItem` as `minecraft:iron_sword`. After `/r5exec AshenTester1 bm undisguise`, the same client showed the hand, sword, shield and selected hotbar item (`CAM_VANILLA_WITH_SWORD.png`). The visible evidence ties this failure to the disguise path; the exact packet path was not fully traced.

## Scope of finding

`selfhide` is a viewer-scoped fallback, not an automatic camera fix. F5 is a client-side perspective change; the server-side state stayed unchanged until a command was issued. With `selfhide` on, third person had no custom owner model (`CAM_F5_OWNER_PRESSED.png`). With it off, the model returned in third person (`CAM_THIRD_PERSON_BACK.png`, `CAM_THIRD_PERSON_FRONT_HAIR.png`) and first person obstructed again. The requested full behavior is unresolved.
