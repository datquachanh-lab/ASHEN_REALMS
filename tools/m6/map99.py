"""Install only verified route metadata on an empty localhost copy of Summit98."""
from pathlib import Path
import sys,os,subprocess,json
import yaml
from zipfile import ZipFile
import summit98 as s
def extract(out):
    server=out.parent/'server'
    core=server/s.JAR
    s.check(s.digest(core.read_bytes())==s.CORE,'core')
    cp=os.pathsep.join(p.as_posix() for p in [out,core,*sorted((server/'libraries').rglob('*.jar'))])
    args=out/'map.args'
    args.write_text('-cp "'+cp+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,s.ROOT/'tools/m6/MapRoutes99.java'],check=True)
    rows=subprocess.check_output(['java','@'+str(args),'com.ashenrealms.rpg.listeners.MapRoutes99',server/'plugins/AshenRPG'],text=True).splitlines()
    return rows

ROOT=s.ROOT
DIR=s.QA/'m4_map99'
SERVER=DIR/'server'
MARK='map99 complete worlds=9 gates=16 forges=8'
ROUTES=ROOT/'review/m5/markers99.json'
CONFIG_PIN='ba801c7a825602c48a1dfe1fec22a08c77e77d370c60184bbee8332aa7eae9a8'
KIT99=s.QA/'Summit99-private.zip'
PIN99='02d6c8fb3faa718fe78f45af41da97b8cc9c0b66ccface6ae1fdf6b3ce748cbe'
CLEAN=s.QA/'m4_summit99'


def settings(rows):
    markers={}
    for line in rows:
        name,icon,world,x,y,z=line.split()
        s.check(name not in markers and icon in ('white_banner','red_marker'),name)
        markers[name]=dict(world=world,x=int(x),y=int(y),z=int(z),icon=icon)
    s.check(len(markers)==24 and len({r['world'] for r in markers.values()})==9,'marker scope')
    return markers


def prepare():
    server=s.smoke.prepare(DIR,archives=[(s.KIT,s.KIT_PIN)])
    out=DIR/'probe'
    out.mkdir()
    rows=extract(out)
    markers=settings(rows)
    s.check(json.loads(ROUTES.read_bytes())==markers,'Core drift')
    (server/'routes.txt').write_text('\n'.join(rows)+'\n',encoding='ascii')
    cfg=server/s.MAP_CFG
    cfg.write_bytes(overlay(cfg.read_bytes(),markers))
    source=ROOT/'tools/m6/Map99Probe.java'
    args=out/'probe.args'
    cp=[server/s.JAR,server/'plugins/NMinimap.jar',server/'plugins/AnvilORM.jar',*sorted((server/'libraries').rglob('*.jar'))]
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','--release','21','-encoding','UTF-8','@'+str(args),'-d',out,source],check=True)
    with ZipFile(server/'plugins/Map99Probe.jar','x') as z:
        z.writestr('plugin.yml',"name: Map99Probe\nmain: qa.Map99Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG, NMinimap, AnvilORM]\n")
        z.write(out/'qa/Map99Probe.class','qa/Map99Probe.class')


def overlay(old,markers):
    s.check(s.digest(old)==s.MAP_SHA and old.count(b'static-markers: {}')==1,'base config')
    data=old.replace(b'static-markers: {}',yaml.safe_dump({'static-markers':markers},sort_keys=False).strip().encode())
    s.check(yaml.safe_load(data)==dict(yaml.safe_load(old),**{'static-markers':markers}),'changed settings')
    s.check(s.digest(data)==CONFIG_PIN,'untested config')
    return data


def stage():
    from zipfile import ZipInfo, ZIP_DEFLATED
    tmp=KIT99.with_suffix('.partial')
    s.check(not KIT99.exists() and not tmp.exists(),'refusing overwrite')
    with ZipFile(s.KIT) as base:
        data=overlay(base.read(s.MAP_CFG),json.loads(ROUTES.read_bytes()))
        with ZipFile(tmp,'x') as z:
            for name in base.namelist():
                z.writestr(ZipInfo(name),data if name==s.MAP_CFG else base.read(name),compress_type=ZIP_DEFLATED)
        verify_kit(base,tmp)
    tmp.rename(KIT99)


def verify_kit(base,path):
    with ZipFile(path) as z:
        s.check(z.namelist()==base.namelist() and len(z.namelist())==741,'kit members')
        for name in z.namelist():
            if name==s.MAP_CFG:
                s.check(z.read(name)==overlay(base.read(name),json.loads(ROUTES.read_bytes())),'overlay')
            else:
                s.check(z.read(name)==base.read(name),name)


def verify(phase):
    text=(DIR/(phase+'.log')).read_text(errors='replace')
    s.check(text.count(MARK)==1 and text.count('AuthMe admission active:')==1,'marker check or auth')
    cfg=(SERVER/s.MAP_CFG).read_bytes()
    s.verify_map(cfg)
    s.check(yaml.safe_load(cfg)['static-markers']==json.loads(ROUTES.read_bytes()),'markers after stop')
    return s.digest(cfg)


def clean(run):
    s.check(s.digest(KIT99.read_bytes())==PIN99,'private kit')
    if run:
        server=s.smoke.prepare(CLEAN,archives=[(KIT99,PIN99)])
        with ZipFile(KIT99) as z:
            for name in z.namelist():
                s.check((server/name).read_bytes()==z.read(name),name)
        for phase in ('fresh','restart'):
            s.smoke.run(server,phase,core_hash=s.CORE)
    result=s.smoke.report(CLEAN,core_hash=s.CORE,bundle=(KIT99,PIN99))
    for phase in ('fresh','restart'):
        text=(CLEAN/(phase+'.log')).read_text(errors='replace')
        s.check('Map99Probe' not in text and 'Initialized 7 plugins' in text,'plugins')
        s.check(text.count('AuthMe admission active:')==1 and text.count('Enabling NMinimap v')==1,'hooks')
    s.check(s.digest((CLEAN/'server'/s.MAP_CFG).read_bytes())==CONFIG_PIN,'config after restart')
    result.update(kit=PIN99,config=CONFIG_PIN,markers_on_client='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    s.check(sys.argv[1:] in (['--run'],['--stage'],['--report-only'],['--clean-run'],['--clean-report']),'mode')
    if sys.argv[1].startswith('--clean-'):
        s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
        clean(sys.argv[1]=='--clean-run')
        sys.exit()
    s.check(s.digest(s.KIT.read_bytes())==s.KIT_PIN,'Summit98')
    s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    if sys.argv[1]=='--run':
        prepare()
        for phase in ('fresh','restart'):
            s.smoke.run(SERVER,phase,core_hash=s.CORE,wait_for=MARK)
            (DIR/(phase+'.sha')).write_text(verify(phase))
    result=s.smoke.report(DIR,core_hash=s.CORE,bundle=(s.KIT,s.KIT_PIN))
    for phase in ('fresh','restart'):
        s.check((DIR/(phase+'.sha')).read_text()==verify(phase),'configuration drift')
        s.check(verify(phase)==CONFIG_PIN,'tested hash')
    if sys.argv[1]=='--stage':
        stage()
    if KIT99.exists():
        with ZipFile(s.KIT) as base:
            verify_kit(base,KIT99)
        result.update(no_probe_kit=s.digest(KIT99.read_bytes()),unchanged_members=740,
                      no_probe_kit_bytes=KIT99.stat().st_size,no_probe_runtime='see summit99-paper.json')
    result.update(kit=s.KIT_PIN,markers=s.digest(ROUTES.read_bytes()),config=verify('restart'),
                  gates=16,forge_sites=8,world_filters=9,probe='real listener method with synthetic viewers',
                  actual_player='NOT_RUN',map_packets='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))
