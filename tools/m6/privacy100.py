"""Compare Summit99 with self and static markers only, on a new local Paper copy."""
import json
from uuid import UUID
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import yaml
import map99 as m

s=m.s
DIR=s.QA/'m4_privacy100'
SERVER=DIR/'server'
CFG=SERVER/s.MAP_CFG
PROBE=SERVER/'plugins/Privacy100Probe.jar'
KIT=s.QA/'Summit100-private.zip'
KIT_PIN='23f441d021bc2f2aa134d370f3a99a2b56d56a9a93116180a197d748c93a8555'
PIN='4e4c76fc63dd833e8cae6c33a5c7e36ea8b9aae8b0bae54e26b7637621fff995'


def restricted(data):
    s.check(s.digest(data)==m.CONFIG_PIN,'expected Summit99 config')
    before=yaml.safe_load(data)
    s.check(before['markers']['another-players-marker']=='player_small' and
            before['markers']['mob-radar']['enable'] is True,'control markers')
    before['markers']['another-players-marker']=''
    before['markers']['mob-radar']['enable']=False
    # Use Bukkit's canonical spelling of the empty string so restart preserves the hash.
    changed=data.replace(b'  another-players-marker: player_small\n',b"  another-players-marker: ''\n").replace(
        b'  mob-radar:\n    enable: true\n',b'  mob-radar:\n    enable: false\n')
    s.check(yaml.safe_load(changed)==before,'unexpected changes')
    s.verify_map(changed)
    s.check(s.digest(changed)==PIN,'unexpected private config')
    return changed


def verify_kit(path):
    with ZipFile(m.KIT99) as old, ZipFile(path) as new:
        s.check(len(new.namelist())==741 and old.namelist()==new.namelist(),'members')
        for name in old.namelist():
            data=old.read(name)
            s.check(new.read(name)==(restricted(data) if name==s.MAP_CFG else data),name)


def stage():
    tmp=KIT.with_suffix('.partial')
    s.check(not KIT.exists() and not tmp.exists(),'refusing overwrite')
    with ZipFile(m.KIT99) as old, ZipFile(tmp,'x') as new:
        for name in old.namelist():
            data=old.read(name)
            new.writestr(ZipInfo(name),restricted(data) if name==s.MAP_CFG else data,compress_type=ZIP_DEFLATED)
    verify_kit(tmp)
    tmp.rename(KIT)


def prepare():
    server=s.smoke.prepare(DIR,archives=[(m.KIT99,m.PIN99)])
    probe=DIR/'probe'
    probe.mkdir()
    cp=[server/'plugins/NMinimap.jar',server/'plugins/AnvilORM.jar',*sorted((server/'libraries').rglob('*.jar'))]
    args=DIR/'probe.args'
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','--release','21','-encoding','UTF-8','@'+str(args),'-d',probe,
                    s.ROOT/'tools/m6/Privacy100Probe.java'],check=True)
    with ZipFile(PROBE,'x') as z:
        z.writestr('plugin.yml',"name: Privacy100Probe\nmain: qa.Privacy100Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG, NMinimap, AnvilORM]\n")
        for f in probe.rglob('*.class'):
            z.write(f,f.relative_to(probe).as_posix())


def marker(phase):
    if phase=='clean':
        return ''
    return 'privacy100 peers='+('9' if phase=='control' else '0')+' owners=9 landmarks=24'


def verify(phase):
    log=(DIR/(phase+'.log')).read_bytes()
    text=log.decode(errors='replace')
    s.smoke.check_log(text)
    result=json.loads((DIR/(phase+'.json')).read_bytes())
    s.check(result['log_sha256']==s.digest(log) and result['exit']==0
            and result['players']==result['character_rows']==0,'lifecycle')
    s.check(text.count('AuthMe admission active:')==text.count('Enabling NMinimap v')==1,'plugin hooks')
    if phase=='clean':
        s.check('Privacy100Probe' not in text and 'Initialized 7 plugins' in text,'production plugin list')
    else:
        s.check(text.count(marker(phase))==1,phase)
    with ZipFile(m.KIT99) as z:
        ids={p.split('/')[0]:str(UUID(bytes=z.read(p))) for p in z.namelist() if p.endswith('/uid.dat')}
        s.check(len(ids)==9 and result.pop('map_ids')=={k:v for k,v in ids.items() if k!='world_nexus'},'map ids')
    return result


def empty():
    for name,table in [('NMinimap/database.db','nminimap_players'),('AuthMe/authme.db','authme')]:
        path=SERVER/'plugins'/name
        s.check(path.is_file() and not list(path.parent.glob(path.name+'-*')),name)
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            s.check(db.execute('pragma integrity_check').fetchall()==[('ok',)],name)
            s.check(db.execute('SELECT COUNT(*) FROM '+table).fetchone()==(0,),table)


def release_copy(run):
    target=s.QA/'m4_summit100'
    s.check(s.digest(KIT.read_bytes())==KIT_PIN,'Summit100')
    s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    if run:
        server=s.smoke.prepare(target,archives=[(KIT,KIT_PIN)])
        with ZipFile(KIT) as archive:
            for name in archive.namelist():
                s.check((server/name).read_bytes()==archive.read(name),name)
        for phase in ('fresh','restart'):
            s.smoke.run(server,phase,core_hash=s.CORE)
            s.check(s.digest((server/s.MAP_CFG).read_bytes())==PIN,'settings changed')
    result=s.smoke.report(target,core_hash=s.CORE,bundle=(KIT,KIT_PIN))
    for phase in ('fresh','restart'):
        text=(target/(phase+'.log')).read_text(errors='replace')
        s.check('Initialized 7 plugins' in text and 'Privacy100Probe' not in text,'plugin list')
        s.check(text.count('AuthMe admission active:')==1 and text.count('Enabling NMinimap v')==1,'hooks')
        warnings=[i for i,line in enumerate(text.splitlines()) if 'for static marker' in line]
        ready=next(i for i,line in enumerate(text.splitlines()) if 'Done (' in line)
        s.check(all(i<ready for i in warnings),'late marker warnings')
        result[phase]['early_marker_warnings']=len(warnings)
    s.check(s.digest((target/'server'/s.MAP_CFG).read_bytes())==PIN,'final settings')
    result.update(kit=KIT_PIN,config=PIN,client_map='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


def main():
    if sys.argv[1:] in (['--kit-run'],['--kit-report']):
        return release_copy(sys.argv[1]=='--kit-run')
    s.check(sys.argv[1:] in (['--run'],['--finish-clean'],['--report-only'],['--stage']),'mode')
    s.check(s.digest(m.KIT99.read_bytes())==m.PIN99,'kit')
    with ZipFile(m.KIT99) as z:
        config=restricted(z.read(s.MAP_CFG))
    s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    run=sys.argv[1]=='--run'
    if run:
        prepare()
    result={}
    for phase in ('control','private','clean'):
        if run or (phase=='clean' and sys.argv[1]=='--finish-clean'):
            if phase=='clean':
                s.smoke.local(SERVER)
                s.check(not (DIR/'clean.log').exists() and CFG.read_bytes()==config,'clean preflight')
                empty()
            if phase=='private':
                s.check(restricted(CFG.read_bytes())==config,'control baseline')
                CFG.write_bytes(config)
            if phase=='clean':
                PROBE.rename(DIR/PROBE.name)
            s.smoke.run(SERVER,phase,core_hash=s.CORE,wait_for=marker(phase))
            empty()
            stamp=s.digest(CFG.read_bytes())
            (DIR/(phase+'.sha')).write_text(stamp)
        stamp=(DIR/(phase+'.sha')).read_text()
        s.check(stamp==(m.CONFIG_PIN if phase=='control' else s.digest(config)),'settings drift')
        result[phase]=dict(**verify(phase),config=stamp,probe=marker(phase) or 'removed')
    empty()
    s.check(CFG.read_bytes()==config and not PROBE.exists(),'final state')
    s.check(s.digest((SERVER/s.JAR).read_bytes())==s.CORE,'jar')
    if sys.argv[1]=='--stage':
        stage()
    output=None
    if KIT.exists():
        verify_kit(KIT)
        output=dict(sha256=s.digest(KIT.read_bytes()),bytes=KIT.stat().st_size,unchanged=740,
                    clean_config_matches=True,archive_runtime='see summit100-paper.json')
    print(json.dumps(dict(kit=m.PIN99,core=s.CORE,paper=s.smoke.PIN,runs=result,output=output,
        input='NMinimap listener methods with synthetic viewer, peers at 6 and 130 blocks in nine simulated views',
        other_player_markers='disabled for everyone',mob_radar='disabled',client='NOT_RUN',
        auth_flow='NOT_RUN',packet_delivery='NOT_RUN',release='HOLD'),indent=2))


if __name__=='__main__':
    main()
