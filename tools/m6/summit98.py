"""Assemble and verify a local-only, empty, guarded Paper sandbox. No account copy."""
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import json
import sqlite3
import yaml
import auth89 as a

QA, ROOT, check, digest, smoke = a.QA, a.ROOT, a.check, a.digest, a.smoke
DIR = QA / 'm4_summit98'
KIT = QA / 'Summit98-private.zip'
KIT_PIN = '8e45acea05f4ee9d8f6d70b544c30ccde4d39b078a6416bcf2be8328a58253e0'
CORE = '40a29e74d21b0c6129710fe7d378b0b1e8f03a87cae97daf64827ce52ff0e08b'
BUILD = QA / 'm4_townwalk97'
EXTRA = ['AnvilORM.jar','AuthMe.jar','NMinimap.jar','packetevents-spigot-2.15.1.jar']
MAP_CFG = 'plugins/NMinimap/config.yml'
MAP_SHA = '07a9d85d1baeb30214da03884ac1f43047319efcecdb4d853ee3e47780cf2f86'
CACHE = '9b2c788e82e9ed727f8516dab618e4865aa9f82829ec480af1555872c9ca95b9'
CONFIG = 'plugins/AshenRPG/config.yml'
JAR = 'plugins/AshenRPG.jar'
PACK = 'plugins/' + a.REGALIA


def verify_map(data):
    cfg = yaml.safe_load(data)
    defaults = cfg['default-settings']
    check(defaults['side']=='left' and defaults['style']=='round' and not defaults['enable-mob-radar'], 'map style')
    check(not cfg['cache']['allow-file-cache'] and not cfg['updates']['check-for-updates'], 'map cache')


def contents():
    info = json.loads((ROOT/'review/m4/windows97-offline.json').read_bytes())
    jar = (BUILD/'target/AshenRPG.jar').read_bytes()
    check(info['jar']==digest(jar)==CORE, 'Core 97')
    for name, count in [('focused',126),('regression',2113)]:
        row = info[name]
        check(row['tests']==count and not any(row[k] for k in ('failure','error','skipped')),name)
        check(digest((BUILD/(name+'.log')).read_bytes())==row['log'],name+' log')
    check(digest(a.BASE.read_bytes())==a.BASE_SHA,'Summit82')
    with ZipFile(a.BASE) as z:
        check(len(z.namelist())==len(set(z.namelist()))==476,'base members')
        check(digest(z.read(JAR))=='28ae28c0aed5aeab85788ee150a7855df1b07ec77a90c4d0514ca6b473068534','old core')
        check(digest(z.read(PACK))==smoke.PROOF['pins'][a.REGALIA],'base pack')
        config = z.read(CONFIG)
        check('authme-required' not in yaml.safe_load(config),'unexpected gate')
        updated = config+b'\nauthme-required: true\n'
        check(yaml.safe_load(updated)=={**yaml.safe_load(config),'authme-required':True},'config drift')
        for name in z.namelist():
            if name==JAR:
                yield name,jar
            elif name==CONFIG:
                yield name,updated
            elif name==PACK:
                pack=(a.PREV/name).read_bytes()
                check(digest(pack)==a.PINS['pack'],'round pack')
                yield name,pack
            else:
                yield name,z.read(name)
    for name in EXTRA:
        data=(a.PREV/'plugins'/name).read_bytes()
        check(digest(data)==a.PINS['plugins'][name],name)
        yield 'plugins/'+name,data
    cfg=(a.PREV/MAP_CFG).read_bytes()
    check(digest(cfg)==MAP_SHA,'map defaults')
    verify_map(cfg)
    yield MAP_CFG,cfg
    libs={}
    for path in sorted((a.PREV/'libraries').rglob('*')):
        key=path.relative_to(a.PREV).as_posix()
        if path.is_file() and path.suffix in ('.jar','.pom','.sha1') and not (smoke.SRC/key).exists():
            data=path.read_bytes()
            check(data==(a.DEST/'server'/key).read_bytes(),'library mismatch '+key)
            libs[key]=digest(data)
            yield key,data
    check(len(libs)==260 and digest(json.dumps(libs,sort_keys=True).encode())==CACHE,'library pins')


def stage():
    tmp=KIT.with_suffix('.partial')
    check(not KIT.exists() and not tmp.exists(), 'refusing overwrite')
    with ZipFile(tmp,'x') as z:
        for name,data in contents():
            check(name not in z.NameToInfo,'duplicate '+name)
            z.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
    check(verify(tmp)==KIT_PIN,'archive differs from approved QA input')
    tmp.rename(KIT)


def verify(path):
    with ZipFile(path) as z:
        keys=[]
        for name,data in contents():
            check(z.read(name)==data,name)
            keys.append(name)
        check(z.namelist()==keys and len(keys)==741,'kit layout')
    return digest(path.read_bytes())


def evidence(phase):
    server=DIR/'server'
    text=(DIR/(phase+'.log')).read_text(errors='replace')
    smoke.check_log(text)
    markers=['AuthMe 6.1.0 build n.2795 successfully enabled',
             'AuthMe admission active: login signal and API verification required.',
             'AshenRPG v1.0.0-SNAPSHOT enabled successfully']
    check(all(text.count(m)==1 for m in markers) and text.index(markers[0])<text.index(markers[1])<text.index(markers[2]),'login gate')
    for plugin in ['NMinimap','AuthMe','AnvilORM','packetevents']:
        enabled='Enabling '+plugin+' v'
        disabled='Disabling '+plugin+' v'
        check(text.count(enabled)==text.count(disabled)==1 and
              text.index(enabled)<text.index('Done (')<text.index(disabled),plugin)
    check(yaml.safe_load((server/CONFIG).read_bytes())['authme-required'] is True,'gate flag')
    verify_map((server/MAP_CFG).read_bytes())
    files=[JAR,PACK,*['plugins/'+p for p in EXTRA]]
    with ZipFile(KIT) as z:
        for name in files:
            check((server/name).read_bytes()==z.read(name),name)
    for db,table in [('AuthMe/authme.db','authme'),('NMinimap/database.db','nminimap_players')]:
        path=server/'plugins'/db
        check(path.is_file() and not list(path.parent.glob(path.name+'-*')),db)
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as con:
            check(con.execute('pragma integrity_check').fetchall()==[('ok',)],db)
            check(con.execute('select count(*) from '+table).fetchone()==(0,),table)
    return dict(login_gate='registered',settings='round left',authme_rows=0,minimap_rows=0,
                plugin_databases='ok',log_sha256=digest((DIR/(phase+'.log')).read_bytes()))


def main():
    cli=argparse.ArgumentParser()
    mode=cli.add_mutually_exclusive_group(required=True)
    for arg in ('stage','run','report-only'):
        mode.add_argument('--'+arg,action='store_true')
    opt=cli.parse_args()
    if opt.stage:
        stage()
        print(KIT.name,digest(KIT.read_bytes()),KIT.stat().st_size)
        return
    pin=digest(KIT.read_bytes())
    check(pin==KIT_PIN,'changed kit')
    with ZipFile(KIT) as z:
        check(len(z.namelist())==741 and digest(z.read(JAR))==CORE,'archive contents')
        check(digest(z.read(PACK))==a.PINS['pack'] and digest(z.read(MAP_CFG))==MAP_SHA,'pack config')
        for name in EXTRA:
            check(digest(z.read('plugins/'+name))==a.PINS['plugins'][name],name)
    smoke.PROOF['pins'][a.REGALIA]=a.PINS['pack']
    if opt.run:
        server=smoke.prepare(DIR,archives=[(KIT,pin)])
        with ZipFile(KIT) as z:
            for name in z.namelist():
                check((server/name).read_bytes()==z.read(name),name)
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=CORE)
            (DIR/(phase+'-guard.json')).write_text(json.dumps(evidence(phase)))
    result=smoke.report(DIR,core_hash=CORE,bundle=(KIT,pin))
    for phase in ('fresh','restart'):
        text=(DIR/(phase+'.log')).read_text(errors='replace')
        check('Verified tower models: 161' in text and 'R4 local enabled, 28 skins' in text,'model registry')
        check('There are 0 of a max of 2 players online' in text,'unexpected player count')
        result[phase].update(tower_models=161,local_skins=28)
        guard=json.loads((DIR/(phase+'-guard.json')).read_bytes())
        check(guard==evidence(phase),phase)
        result[phase]['guard']=guard
    result.update(kit_sha256=pin,bytes=KIT.stat().st_size,base=a.BASE_SHA,files=741,
                  added_libraries_manifest=CACHE,pack=a.PINS['pack'],map_config=MAP_SHA,
                  extra_plugins={p:a.PINS['plugins'][p] for p in EXTRA},release='HOLD',
                  minimap_client='NOT_RUN',login='NOT_RUN',tab_papi='EXCLUDED')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
