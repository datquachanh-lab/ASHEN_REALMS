"""Validate the matching Summit115 backend, visual bridge and pack together on loopback."""
from audit115 import audit, expected
from pack115 import kit as base_kit, base, model, modelkey, pack
from copy import copy
from zipfile import ZipFile
import json
import sys
import yaml
from landmarks110 import s, check, prev, smoke, verify_late

dest=s.QA/'m4_summit115'
kit=s.QA/'Summit115-private.zip'
jar=s.QA/'m4_townwalk115/target/AshenRPG.jar'
bridge=jar.parent.parent/'ValtheraVisuals.jar'
offline=json.loads((s.ROOT/'review/m4/aetherion115-offline.json').read_bytes())
regalia=json.loads((s.ROOT/'review/m5/landmarks110-paper.json').read_bytes())['regalia']


def bundle(create):
    check(s.digest(jar.read_bytes())==offline['jar'],'core')
    with ZipFile(bridge) as z:
        check(expected.encode() in z.read('com/ashenrealms/valtheravisuals/TowerPack.class'),'bridge')
    with ZipFile(base_kit) as src:
        check(len(set(src.namelist()))==len(src.namelist())==755,'inventory')
        check(s.digest(src.read(s.JAR))==base['core'],'previous core')
        cfg=yaml.safe_load(src.read(s.CONFIG))
        check(cfg['authme-required'] is True and cfg['eternal-council']['aetherion-raid'] is True,'settings')
        changed={s.JAR:jar.read_bytes(),'plugins/ValtheraVisuals.jar':bridge.read_bytes(),
                 'plugins/BetterModel/build.zip':pack.read_bytes(),
                 'plugins/BetterModel/.cache/zip-hash.txt':(pack.parent/'.cache/zip-hash.txt').read_bytes()}
        check(changed.keys()<=set(src.namelist()) and modelkey not in src.namelist(),'delta')
        if create:
            with ZipFile(kit,'x') as out:
                for entry in src.infolist():
                    key=entry.filename
                    out.writestr(copy(entry),changed[key] if key in changed else src.read(key),compresslevel=6)
                out.write(model,modelkey,compress_type=8)
        with ZipFile(kit) as ready:
            check(src.namelist()+[modelkey]==ready.namelist(),'order')
            check(ready.read(modelkey)==model.read_bytes(),'model')
            for key in src.namelist():
                check(ready.read(key)==(changed[key] if key in changed else src.read(key)),key)
            check(s.digest(ready.read(s.PACK))==regalia,'regalia')
            return (kit,s.digest(kit.read_bytes())),yaml.safe_load(ready.read(s.MAP_CFG))['static-markers']


def main(create):
    check(not create or not dest.exists(),'sandbox occupied')
    art=audit()
    data,points=bundle(create)
    smoke.PROOF['pins'][smoke.TOWER]=expected
    smoke.PROOF['pins']['ValtheraVisuals.jar']=s.digest(bridge.read_bytes())
    smoke.PROOF['pins'][s.a.REGALIA]=regalia
    if create:
        snapshot=prev.directory.preflight()
        server=smoke.prepare(dest,archives=[data])
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=offline['jar'],papi_checks=True,expected_models=162)
    report=smoke.report(dest,core_hash=offline['jar'],bundle=data)
    server=dest/'server'
    with ZipFile(kit) as src:
        for key in ('plugins/BetterModel/build.zip',modelkey):
            check(src.read(key)==(server/key).read_bytes(),key)
        plugins=list((server/'plugins').glob('*.jar'))
        check(len(plugins)==10,'unexpected plugin')
        for p in plugins+[server/s.CONFIG]:
            check(src.read(p.relative_to(server).as_posix())==p.read_bytes(),p.name)
    check(yaml.safe_load((server/'plugins/PlaceholderAPI/config.yml').read_bytes())['detect_malicious_expansions'] is True,'PAPI')
    for phase in ('fresh','restart'):
        verify_late(dest,phase,points)
        log=(dest/(phase+'.log')).read_text(errors='replace')
        for text in ('Initialized 10 plugins','AuthMe admission active:', 'Enabling NMinimap v',
                     'Verified seven empty Ashen fields without a viewer.', 'Enabling TAB v6.3.0'):
            check(log.count(text)==1,text)
        check('Aetherion suspended' not in log and 'Raid113Probe' not in log,'unexpected failure or probe')
    report.update(kit=data[1],base=base['kit'],unchanged=751,art=art,bridge=s.digest(bridge.read_bytes()),plugins=10,release='HOLD',login='NOT_RUN',
                  raid_combat='NOT_RUN',ballots_on_paper='NOT_RUN',early_marker_warnings_per_start=15,
                  safety_preflight=json.loads((dest/'preflight.json').read_bytes()))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    main(sys.argv[1]=='--run')
