"""Build an evidence-based partial R5-CAM-01 review. Never synthesize test frames."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import zipfile

ROOT = Path(__file__).resolve().parents[4]
REV = ROOT / 'asset_workspace/m3_ux/r5_cam_01'
EV = REV / 'evidence'
BASE = ROOT / 'asset_workspace/m3_ux/r5_4_3_1/manifests/R5_4_3_1_ARTISTIC_PRESERVATION_MANIFEST.json'
JAR = ROOT / 'asset_workspace/m3_ux/r5_4_3_1/sandbox_harness/ASHEN_REALMS_R5_4_3_1_SANDBOX_HARNESS.jar'
EXPECTED_JAR = '26EBEB84831FCAD2CEAA8A78E52136D281E541FA2AB8A9981A98B8487EA175B1'

def sha(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest().upper()

def write(name, data):
    p=REV/name
    p.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(data,str): p.write_text(data,encoding='utf8')
    else: p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def case(id,title,perspective,movement,equipment,expected,actual,evidence,verdict,limitations=''):
    return dict(id=id,title=title,camera_perspective=perspective,actual_movement=movement,current_equipment=equipment,
        expected_visibility=expected,actual_visibility=actual,evidence=evidence,verdict=verdict,remaining_limitations=limitations)

first='first person; selfhide on'
clear='Owner camera clear of custom geometry; Vanilla hand and held items present'
missing='Custom geometry absent from owner camera; Vanilla hand and held items absent while disguised'
matrix=[
case('CAM-01','Idle',first,'stationary, r5state onGround=true','none',clear,missing,['evidence/CAM_FIRST_PERSON_IDLE.png'],'PARTIAL','Vanilla hand missing'),
case('CAM-02','Walk',first,'NOT OBSERVED: synthetic W did not move server position','none',clear,'No verified walking interval',['evidence/CAM_SELFHIDE_MOVEMENT/observations.jsonl'],'NOT_RUN','Physical input unavailable during recording'),
case('CAM-03','Sprint',first,'NOT OBSERVED: sprint=false throughout recorded selfhide interval','none',clear,'No verified sprint interval',['evidence/CAM_SELFHIDE_MOVEMENT/observations.jsonl'],'NOT_RUN','Physical input unavailable during recording'),
case('CAM-04','Strafe/backward',first,'NOT OBSERVED','none',clear,'No verified strafe/backward interval',[],'NOT_RUN','Physical input unavailable'),
case('CAM-05','Jump/fall/landing',first,'NOT OBSERVED: onGround=true throughout recorded selfhide interval','none',clear,'No verified airborne interval',['evidence/CAM_SELFHIDE_MOVEMENT/observations.jsonl'],'NOT_RUN','Physical input unavailable'),
case('CAM-06','Sneak',first,'NOT OBSERVED: sneak=false throughout recorded selfhide interval','none',clear,'No verified sneak interval',['evidence/CAM_SELFHIDE_MOVEMENT/observations.jsonl'],'NOT_RUN','Physical input unavailable'),
case('CAM-07','Look up/down/rotate',first,'Owner rotated camera during a prior first-person interval without selfhide','T7',clear,'Obstruction visible after owner movement; no complete selfhide angle sweep',['evidence/CAM_AFTER_OWNER_MOVEMENT.png','evidence/CAM_GAMEPLAY_MOVEMENT.mp4'],'PARTIAL','Selfhide angle sweep not verified'),
case('CAM-08','RPG Skill/Dash',first,'stationary; server accepted both animation requests','none',clear,'Both override states observed, camera clear; hand missing',['evidence/CAM_SKILL_DASH.json','evidence/CAM_FIRST_PERSON_RPG_SKILL.png','evidence/CAM_FIRST_PERSON_DASH.png'],'PARTIAL','Motion + both clips not observed together'),
case('CAM-09','Empty hand',first,'stationary','none',clear,missing,['evidence/CAM_FIRST_PERSON_IDLE.png','evidence/CAM_VANILLA_BASELINE.png'],'PARTIAL','Vanilla hand missing while disguised'),
case('CAM-10','Held weapon/offhand',first,'stationary','iron_sword + shield in server SelectedItem/offhand',clear,'Disguised screenshot lacks sword, shield and hotbar item; undisguised screenshot shows both',['evidence/CAM_FIRST_PERSON_WEAPON.png','evidence/CAM_VANILLA_WITH_SWORD.png'],'FAIL','Held item rendering requirement unmet'),
case('CAM-11','T1 helmet',first,'stationary','helmet_t1',clear,'Camera clear; hand missing',['evidence/CAM_FIRST_PERSON_HELMET.png'],'PARTIAL','No movement/other viewer test'),
case('CAM-12','T7 helmet',first,'stationary','helmet_t7',clear,'Camera clear; hand missing',['evidence/CAM_FIRST_PERSON_T7_CLEAN.png'],'PARTIAL','No movement/other viewer test'),
case('CAM-13','Helmet removed',first,'stationary','none after unequip helmet_t7',clear,'Runtime unequip confirmed, but the captured frame was invalid and is excluded',[],'NOT_RUN','No valid screenshot after helmet removal'),
case('CAM-14','Third-person back','third person back; selfhide off','stationary','helmet_t1','Complete R5.4.2 custom model','Model body and costume visible from back',['evidence/CAM_THIRD_PERSON_BACK.png'],'PASS','Other viewer not tested'),
case('CAM-15','Third-person front','third person front; selfhide off','stationary','none and helmet_t1','Complete R5.4.2 face, hair, costume','Face/hair and T1 states visible',['evidence/CAM_THIRD_PERSON_FRONT_HAIR.png','evidence/CAM_THIRD_PERSON_FRONT.png'],'PASS','Locomotion in this perspective not tested'),
case('CAM-16','Repeated F5','first > third back > third front > first','stationary','none','Automatic perspective-aware hide/show','F5 changes client perspective; server selfhide remains until command; model disappears in third person when hidden and obstructs first when shown',['evidence/CAM_F5_TRANSITION.mp4','evidence/CAM_F5_OWNER_PRESSED.png','evidence/CAM_AFTER_OWNER_MOVEMENT.png'],'FAIL','No automatic F5 perspective signal in installed API'),
case('CAM-17','Tracker replacement/relog',first,'stationary','none','Viewer hide state re-applied to replacement and after relog','Identity changed 4a7b7dd1 > 5d42caf0; replacement selfHidden=true; relog not run',['evidence/CAM_TRACKER_REPLACEMENT.json'],'PARTIAL','Relog and replacement screenshot unverified'),
case('CAM-18','Other player',first,'NOT OBSERVED','none','Other authorized player sees complete custom model','Only one authorized client connected',[],'PENDING_MULTIPLAYER','No second client; NPC is not substitute')]
write('R5_CAM_01_CLIENT_TEST_MATRIX.json',{'revision':'R5-CAM-01','environment':'Minecraft 1.21.4 / Paper 1.21.4 / BetterModel 2.2.0 / Java 21','artifact_sha256':sha(JAR),'cases':matrix,'verdict_counts':{v:sum(c['verdict']==v for c in matrix) for v in sorted({c['verdict'] for c in matrix})}})

baseline=json.loads(BASE.read_text(encoding='utf8'))['art_and_pack']
art={p:{'expected_sha256':h,'actual_sha256':sha(ROOT/p),'preserved':sha(ROOT/p)==h} for p,h in baseline.items()}
write('R5_CAM_01_ARTISTIC_PRESERVATION_REPORT.md','# R5-CAM-01 Artistic Preservation\n\nNo R5.4.2 art file or resource pack was edited. This review only adds files under `asset_workspace/m3_ux/r5_cam_01/`.\n\n'+ '\n'.join(f'- `{p}`: {"MATCH" if v["preserved"] else "MISMATCH"} `{v["actual_sha256"]}`' for p,v in art.items())+'\n\nHistorical R5.4.3.1 JAR: `'+sha(JAR)+'` ('+('MATCH' if sha(JAR)==EXPECTED_JAR else 'MISMATCH')+').\n')
write('evidence/PROTECTED_HASHES.json',{'art':art,'historical_jar':{'path':str(JAR.relative_to(ROOT)),'expected':EXPECTED_JAR,'actual':sha(JAR),'preserved':sha(JAR)==EXPECTED_JAR}})

write('R5_CAM_01_ROOT_CAUSE_REPORT.md', '''# R5-CAM-01 Root Cause

## Reproduction

The authorized 1.21.4 client at `127.0.0.1:25575` showed opaque custom model geometry crossing the first-person view after the R5.4.2 Human Male disguise was applied (`CAM_BEFORE_OBSTRUCTION.png`). T7 geometry covered both sides after owner movement (`CAM_AFTER_OWNER_MOVEMENT.png`). The undisguised Vanilla view had a clear crosshair and normal hand (`CAM_VANILLA_BASELINE.png`, `CAM_VANILLA_WITH_SWORD.png`).

`/r5cam selfhide on AshenTester1` removed the custom geometry from the owner camera (`CAM_FIRST_PERSON_IDLE.png`, `CAM_FIRST_PERSON_T7_CLEAN.png`). This isolates the obstruction to the owner's own BetterModel tracker. The command did not change eye height, hitbox, physics, equipment or model geometry.

## Separate failure: Vanilla hand

With the disguise active and `selfhide` on, the client displayed neither hand nor iron sword/shield; the hotbar also lacked the selected sword in the captured frame (`CAM_FIRST_PERSON_WEAPON.png`). The server reported `SelectedItem` as `minecraft:iron_sword`. After `/r5exec AshenTester1 bm undisguise`, the same client showed the hand, sword, shield and selected hotbar item (`CAM_VANILLA_WITH_SWORD.png`). The visible evidence ties this failure to the disguise path; the exact packet path was not fully traced.

## Scope of finding

`selfhide` is a viewer-scoped fallback, not an automatic camera fix. F5 is a client-side perspective change; the server-side state stayed unchanged until a command was issued. With `selfhide` on, third person had no custom owner model (`CAM_F5_OWNER_PRESSED.png`). With it off, the model returned in third person (`CAM_THIRD_PERSON_BACK.png`, `CAM_THIRD_PERSON_FRONT_HAIR.png`) and first person obstructed again. The requested full behavior is unresolved.
''')
write('R5_CAM_01_BETTERMODEL_API_EVIDENCE.md', '''# BetterModel 2.2.0 API Evidence

Inspected the installed `plugins/BetterModel-2.2.0-paper.jar` with `jar tf` and `javap`, plus its live `config.yml`; bytecode excerpt is retained as `evidence/bettermodel_220_javap.txt`.

- `Tracker.hide(PlatformPlayer)`, `show(PlatformPlayer)` and `isHide(PlatformPlayer)` are present. Bytecode delegates to `RenderPipeline.hide/show/isHide`.
- `RenderPipeline.hide` adds the viewer UUID to its `hidePlayerSet` and sends a viewer packet when spawned. `show` removes that UUID. This supports the existing owner-scoped command.
- `EntityTracker.hideOption(EntityHideOption)` exposes equipment/fire/visibility/glowing flags, but it is a tracker property, not a per-perspective client-camera API. Its default enables all four flags. Changing it globally was not used as an owner-only workaround.
- `PlayerTracker` extends `EntityTracker`; inspected public API and installed config do not expose a perspective query, F5 event, or first-person hand-restoration method.
- Installed config has `module.player-animation: true` and `player-hide-delay: 3`, but no perspective-aware setting.

These findings are specific to the installed 2.2.0 JAR. They do not claim that no undocumented packet technique exists. The project issue discussion about camera-distance GLSL mitigation also warns of broad rendering impact and shader-pack incompatibility; see <https://github.com/toxicity188/BetterModel/issues/104>. No shader changes were made.
''')
write('R5_CAM_01_CAMERA_ARCHITECTURE.md', '''# Camera Visibility Architecture

The historical R5.4.3.1 harness remains unchanged. `selfHidePlayers` stores an owner UUID for explicit first-person mode. `setSelfHide` visits only managed trackers in that owner's `EntityTrackerRegistry` and calls `tr.hide(BukkitAdapter.adapt(owner))` or `tr.show(...)`. `initializeTracker` reapplies the state to newly adopted trackers. The replacement test changed tracker identity while retaining `selfHidden=true`.

`entityScopedHideHead` and `VisibilityComposer` are separate entity-level bone/equipment controls and were not used for this fix. Equipment and animation state were preserved across owner `hide/show` in the sampled `r5state` observations. The harness already closes/recreates owned trackers on transfer/respawn and reapplies selfhide at tracker initialization; relog, world change and respawn were not revalidated in this camera run. Quit clears selfhide, so a fresh session needs an explicit first-person command.

## Safe manual operation

In first person: `/r5cam selfhide on AshenTester1`. For third-person inspection: `/r5cam selfhide off AshenTester1`. Run `/r5cam status AshenTester1` to check state. These commands do not follow F5 automatically. Turning it off while still in first person brings the obstruction back. This is a limited inspection workflow, not a gameplay release solution because the Vanilla hand/items remain absent while disguised.

No production source, POM, R5.4.2 art, resource pack, camera position, hitbox, movement physics or historical JAR was modified. No candidate build was needed for the existing fallback.
''')
write('R5_CAM_01_VISIBILITY_ISOLATION_REPORT.md', '''# Visibility Isolation

The installed API stores hidden viewers by UUID in the render pipeline. The harness supplies only `BukkitAdapter.adapt(owner)` for an owned tracker; it does not apply global entity visibility or the entity-level `hidehead` debug operation. Owner-only scope is supported by code and the single-client runtime `selfHidden=true` observation. A second client was not available, so actual other-viewer rendering remains `PENDING_MULTIPLAYER` (CAM-18).

Model visibility in third person was directly observed after `/r5cam selfhide off`. F5 with selfhide still on showed no model. `CAM_F5_TRANSITION.mp4` and its per-frame state log retain the manual state changes. No NPC observation is represented as multiplayer proof.
''')
write('R5_CAM_01_OWNER_DECISION_PACKAGE.md', '''# R5-CAM-01 Owner Decision Package

## Current result

The existing owner-scoped selfhide removes custom geometry from first person, but BetterModel 2.2.0 disguise still removes Vanilla hand/held items, and F5 does not automatically toggle the server's viewer state. The requested normal Vanilla first-person gameplay therefore cannot be accepted on this build. Movement, relog and other-player cases remain unverified.

## Concrete options

1. **Keep the current partial fallback.** Use `/r5cam selfhide on AshenTester1` for a clear first-person inspection camera and `/r5cam selfhide off AshenTester1` for third-person inspection. This retains current assets and JAR but has no automatic F5 and no Vanilla hand/items while disguised.
2. **Commission a separate client integration proposal.** A client-side perspective signal and hand-render path could be investigated in a new authorized scope, with compatibility and multiplayer acceptance tests before implementation. No client mod or dependency is installed by this package.
3. **Review an isolated shader proposal.** Only after explicit Owner approval, investigate whether 1.21.4 resource-pack shaders can target the owner without hiding nearby NPCs/players or breaking shader packs. No shader edit has been applied.

Recommended gate: retain `PARTIAL`, do not grant technical freeze or artistic lock, and do not deploy. The sandbox was rolled back with `/r5cam selfhide off AshenTester1` and `/r5exec AshenTester1 bm undisguise`; `evidence/CAM_ROLLBACK.json` records zero trackers and both visibility flags false. Historical JAR SHA-256 is in `evidence/PROTECTED_HASHES.json`.
''')

audit={'revision':'R5-CAM-01','artifact':'R5.4.3.1 historical JAR, unchanged','artifact_sha256':sha(JAR),'gates':{
 'FIRST_PERSON_OBSTRUCTION':'PARTIAL','VANILLA_HAND_RENDERING':'FAIL','VANILLA_GAMEPLAY_CAMERA':'PARTIAL',
 'THIRD_PERSON_MODEL':'PARTIAL','AUTOMATIC_F5_TRANSITION':'BLOCKED_BY_API','OTHER_VIEWER_ISOLATION':'PENDING_MULTIPLAYER',
 'R5.4.2_ARTISTIC_ASSETS':'PRESERVED' if all(x['preserved'] for x in art.values()) else 'FAIL',
 'R5.4.3.1_HISTORICAL_JAR':'PRESERVED' if sha(JAR)==EXPECTED_JAR else 'FAIL',
 'TECHNICAL_FOUNDATION_FREEZE':'NOT_GRANTED','ARTISTIC_LOCK':'NOT_GRANTED','PRODUCTION_INTEGRATION':'NOT_AUTHORIZED'},
 'implementation_changes':[],'tests_total':18,'tests_by_verdict':{v:sum(c['verdict']==v for c in matrix) for v in sorted({c['verdict'] for c in matrix})},
 'missing_requested_visual_evidence':['CAM_FIRST_PERSON_WALK.png','CAM_FIRST_PERSON_SPRINT.png','CAM_FIRST_PERSON_JUMP.png'],
 'reason_for_missing_visuals':'No verified movement/sprint/jump interval with selfhide on; synthetic hold produced no server motion and Owner could not continue physical input.',
 'limitations':['Vanilla hand/items absent while disguised','No automatic F5','No verified movement under selfhide','No second authorized client','Relog not retested','Two invalid window captures excluded from review']}
write('R5_CAM_01_FINAL_AUDIT.json',audit)

font=ImageFont.load_default()
sources=[('Vanilla baseline','CAM_VANILLA_WITH_SWORD.png'),('Disguised: obstructed','CAM_BEFORE_OBSTRUCTION.png'),('Selfhide: clear, no hand','CAM_FIRST_PERSON_IDLE.png'),('Third person: restored','CAM_THIRD_PERSON_FRONT_HAIR.png')]
sheet=Image.new('RGB',(1920,1200),'#182027')
d=ImageDraw.Draw(sheet)
for i,(label,name) in enumerate(sources):
    im=Image.open(EV/name).convert('RGB'); im.thumbnail((920,540))
    x=30+(i%2)*960; y=30+(i//2)*600
    d.text((x,y),label,fill='white',font=font)
    sheet.paste(im,(x,y+28))
sheet.save(REV/'R5_CAM_01_BEFORE_AFTER_COMPARISON.png')

selected=['R5_CAM_01_ROOT_CAUSE_REPORT.md','R5_CAM_01_BETTERMODEL_API_EVIDENCE.md','R5_CAM_01_CAMERA_ARCHITECTURE.md',
 'R5_CAM_01_CLIENT_TEST_MATRIX.json','R5_CAM_01_VISIBILITY_ISOLATION_REPORT.md','R5_CAM_01_ARTISTIC_PRESERVATION_REPORT.md',
 'R5_CAM_01_OWNER_DECISION_PACKAGE.md','R5_CAM_01_FINAL_AUDIT.json','R5_CAM_01_BEFORE_AFTER_COMPARISON.png',
 'scripts/capture_client.py','scripts/capture_f5_sequence.py','scripts/finalize_camera_review.py']
selected += ['evidence/'+n for n in ['PROTECTED_HASHES.json','bettermodel_220_javap.txt','CAM_VANILLA_BASELINE.png',
 'CAM_VANILLA_WITH_SWORD.png','CAM_BEFORE_OBSTRUCTION.png','CAM_AFTER_OWNER_MOVEMENT.png','CAM_FIRST_PERSON_IDLE.png',
 'CAM_FIRST_PERSON_WEAPON.png','CAM_FIRST_PERSON_HELMET.png','CAM_FIRST_PERSON_T7_CLEAN.png',
 'CAM_FIRST_PERSON_RPG_SKILL.png','CAM_FIRST_PERSON_DASH.png','CAM_THIRD_PERSON_BACK.png','CAM_THIRD_PERSON_FRONT.png',
 'CAM_THIRD_PERSON_FRONT_HAIR.png','CAM_THIRD_PERSON_FRONT_T7.png','CAM_F5_OWNER_PRESSED.png',
 'CAM_TRACKER_REPLACEMENT.json','CAM_SKILL_DASH.json',
 'CAM_ROLLBACK.json','CAM_ROLLBACK_VANILLA.png',
 'CAM_GAMEPLAY_MOVEMENT.mp4','CAM_F5_TRANSITION.mp4','CAM_SELFHIDE_MOVEMENT.mp4','F5_VERIFIED_CONTACT_SHEET.png']]
selected += ['evidence/'+n+'/observations.jsonl' for n in ['CAM_GAMEPLAY_MOVEMENT','CAM_F5_TRANSITION_VERIFIED','CAM_SELFHIDE_MOVEMENT']]
manifest={p:sha(REV/p) for p in selected if (REV/p).exists()}
write('REVIEW_FILE_HASHES.json',manifest)
archive=REV/'exports/ASHEN_REALMS_R5_CAM_01_CAMERA_FIX_REVIEW.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in selected+['REVIEW_FILE_HASHES.json']:
        if (REV/p).exists(): z.write(REV/p,arcname=p)
print(json.dumps({'archive':str(archive),'sha256':sha(archive),'entries':len(selected)+1,'verdicts':audit['tests_by_verdict']}))
