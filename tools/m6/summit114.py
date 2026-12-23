"""Assemble a private, empty Aetherion trial kit from the pinned Summit110b bundle."""
from copy import copy
from zipfile import ZipFile
import json
import sys
import yaml
from landmarks110 import s, check, kit as base_kit, prev, smoke, verify_late

dest=s.QA/'m4_summit114'
kit=s.QA/'Summit114-private.zip'
jar=s.QA/'m4_townwalk114b/target/AshenRPG.jar'
base=json.loads((s.ROOT/'review/m5/landmarks110-paper.json').read_bytes())
offline=json.loads((s.ROOT/'review/m4/aetherion114-offline.json').read_bytes())


def bundle(create):
    check(s.digest(base_kit.read_bytes())==base['kit'] and s.digest(jar.read_bytes())==offline['jar'],'candidate inputs')
    with ZipFile(base_kit) as src:
        check(len(set(src.namelist()))==len(src.namelist())==755,'inventory')
        check(s.digest(src.read(s.JAR))==base['core'],'previous core')
        original=src.read(s.CONFIG)
        cfg=yaml.safe_load(original)
        check(cfg['authme-required'] is True and cfg['eternal-council']['enabled'] is True,'admission')
        check('aetherion-raid' not in cfg['eternal-council'],'already enabled')
        cfg['eternal-council']['aetherion-raid']=True
        new=original.replace(b'eternal-council:',b'eternal-council:\n  aetherion-raid: true')
        check(yaml.safe_load(new)==cfg,'configuration delta')
        changed={s.JAR:jar.read_bytes(),s.CONFIG:new}
        if create:
            with ZipFile(kit,'x') as out:
                for entry in src.infolist():
                    key=entry.filename
                    out.writestr(copy(entry),changed[key] if key in changed else src.read(key),compresslevel=6)
        with ZipFile(kit) as ready:
            check(src.namelist()==ready.namelist(),'order')
            for key in ready.namelist():
                check(ready.read(key)==(changed[key] if key in changed else src.read(key)),key)
            check(s.digest(ready.read(s.PACK))==base['regalia'],'regalia')
            return (kit,s.digest(kit.read_bytes())),yaml.safe_load(ready.read(s.MAP_CFG))['static-markers']


def main(create):
    check(not create or not dest.exists(),'sandbox occupied')
    data,points=bundle(create)
    smoke.PROOF['pins'][s.a.REGALIA]=base['regalia']
    if create:
        snapshot=prev.directory.preflight()
        server=smoke.prepare(dest,archives=[data])
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=offline['jar'],papi_checks=True)
    report=smoke.report(dest,core_hash=offline['jar'],bundle=data)
    server=dest/'server'
    with ZipFile(kit) as src:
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
    report.update(kit=data[1],base=base['kit'],unchanged=753,plugins=10,release='HOLD',login='NOT_RUN',
                  raid_combat='NOT_RUN',ballots_on_paper='NOT_RUN',early_marker_warnings_per_start=15,
                  safety_preflight=json.loads((dest/'preflight.json').read_bytes()))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    main(sys.argv[1]=='--run')
