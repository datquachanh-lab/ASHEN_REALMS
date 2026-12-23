"""Verify the new Core against the rest of the accepted private kit without any player login."""
from copy import copy
from zipfile import ZipFile
import json, sys, yaml
from landmarks110 import s, check, prev, smoke, verify_late
from summit115 import kit as source, regalia

base=json.loads((s.ROOT/'review/m4/aetherion115-paper.json').read_bytes())
offline=json.loads((s.ROOT/'review/m4/rest116-offline.json').read_bytes())
jar=s.QA/'m4_townwalk116/target/AshenRPG.jar'
dest=s.QA/'m4_rest116'
kit=s.QA/'Summit116-private.zip'


def assemble(create):
    check(s.digest(jar.read_bytes())==offline['jar'] and s.digest(source.read_bytes())==base['kit'],'inputs')
    with ZipFile(source) as original:
        check(len(set(original.namelist()))==len(original.namelist())==756,'inventory')
        check(s.digest(original.read(s.JAR))==base['core'],'previous core')
        cfg=yaml.safe_load(original.read(s.CONFIG))
        check(cfg['progression']['passive-recovery'] is True and cfg['authme-required'] is True,'configuration')
        if create:
            with ZipFile(kit,'x') as out:
                for entry in original.infolist():
                    out.writestr(copy(entry),jar.read_bytes() if entry.filename==s.JAR else original.read(entry),compresslevel=6)
        with ZipFile(kit) as built:
            check(original.namelist()==built.namelist(),'order')
            for key in built.namelist():
                check(built.read(key)==(jar.read_bytes() if key==s.JAR else original.read(key)),key)
            return (kit,s.digest(kit.read_bytes())),yaml.safe_load(built.read(s.MAP_CFG))['static-markers']


def pins():
    smoke.PROOF['pins'].update({smoke.TOWER:base['art']['tower'],s.a.REGALIA:regalia,'ValtheraVisuals.jar':base['bridge']})


def run(create):
    check(not create or not dest.exists(),'occupied sandbox')
    data,points=assemble(create)
    pins()
    if create:
        snapshot=prev.directory.preflight()
        server=smoke.prepare(dest,archives=[data])
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=offline['jar'],papi_checks=True,expected_models=162)
    report=smoke.report(dest,core_hash=offline['jar'],bundle=data)
    server=dest/'server'
    with ZipFile(kit) as src:
        plugins=list((server/'plugins').glob('*.jar'))
        check(len(plugins)==10,'unexpected plugin')
        for path in plugins+[server/s.CONFIG,server/'plugins/BetterModel/build.zip']:
            check(src.read(path.relative_to(server).as_posix())==path.read_bytes(),path.name)
    check(yaml.safe_load((server/'plugins/PlaceholderAPI/config.yml').read_bytes())['detect_malicious_expansions'] is True,'PAPI')
    for phase in ('fresh','restart'):
        verify_late(dest,phase,points)
        log=(dest/(phase+'.log')).read_text(errors='replace')
        for marker in ('Initialized 10 plugins','AuthMe admission active:', 'Verified tower models: 162',
                       'Verified seven empty Ashen fields without a viewer.', 'Enabling TAB v6.3.0'):
            check(log.count(marker)==1,marker)
    report.update(kit=data[1],base=base['kit'],unchanged=755,plugins=10,release='HOLD',login='NOT_RUN',
                  hunger_player='NOT_RUN',hp_player='NOT_RUN',relics_player='NOT_RUN',early_marker_warnings_per_start=15,
                  safety_preflight=json.loads((dest/'preflight.json').read_bytes()))
    with (s.ROOT/'review/m4/rest116-paper.json').open('x') as out:json.dump(report,out,indent=2)
    print(report['kit'])


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    run(sys.argv[1]=='--run')
