"""Build a separate playtest-only kit. Only write new local copies, never the source worlds."""
from pathlib import Path
from zipfile import ZipFile
from uuid import UUID
import gzip,json,os,re,subprocess,sys,yaml
from landmarks110 import s,check,prev,smoke
from rest116 import base as visuals
import atlas123

review=s.ROOT/'review/m4'
base=json.loads((review/'expedition132-paper.json').read_bytes())
src=Path(__file__).with_suffix('')
port=25757
plugin='plugins/PlaytestInventory.jar'
mode='plugins/PlaytestInventory/mode.txt'
backup='plugins/PlaytestInventory/original.tsv'

def game_rules(server):
    result={}
    for path in server.glob('*/level.dat'):
        data=gzip.decompress(path.read_bytes())
        values=re.findall(rb'\x08\x00\x0dkeepInventory\x00(?:\x04true|\x05false)',data)
        check(len(values)==1,'ambiguous rule in '+path.parent.name)
        result[path.parent.name]=values[0].endswith(b'true')
    check(len(result)==11,'world count')
    return result

def run(suffix):
    check(suffix in ('','b','c'),'attempt')
    dest=s.QA/('m4_inventory133'+suffix)
    parent=s.QA/'Summit132-private.zip'
    kit=s.QA/('Summit133'+suffix+'-playtest-private.zip')
    check(not dest.exists() and not kit.exists(),'occupied')
    smoke.SRC=s.QA/'m4_rest116/server'
    smoke.PROOF['pins'].update({smoke.TOWER:visuals['art']['tower'],s.a.REGALIA:base['regalia'],'ValtheraVisuals.jar':base['bridge']})
    snapshot=prev.directory.preflight()
    server=smoke.prepare(dest,archives=[(parent,base['kit'])],port=port,shared_cache=True)
    (dest/'preflight.json').write_text(json.dumps(snapshot))
    pins={f.parent.name:str(UUID(bytes=f.read_bytes())) for f in server.glob('*/uid.dat')}
    check(len(pins)==9 and len(set(pins.values()))==9,'map identity')
    out=dest/'classes'
    out.mkdir()
    args=dest/'build.args'
    cp=[server/s.JAR,*sorted((server/'libraries').rglob('*.jar'))]
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','--release','21','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,*sorted(src.glob('*.java'))],check=True)
    proof=subprocess.check_output(['java','-cp',out,'qa.inventory.KeepPolicyTest',dest/'synthetic.tsv'],text=True).strip()
    check('corruption and rollback verified' in proof,'offline')
    with ZipFile(server/plugin,'x') as z:
        z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\npaperweight-mappings-namespace: mojang\r\n\r\n')
        z.writestr('plugin.yml',"name: PlaytestInventory\nmain: qa.inventory.PlaytestInventory\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG]\n")
        z.writestr('maps.properties',''.join(k+'='+v+'\n' for k,v in sorted(pins.items())))
        for f in out.rglob('*.class'):
            if 'Test' not in f.name:z.write(f,f.relative_to(out))
    (server/mode).parent.mkdir()
    (server/mode).write_bytes(b'keep\n')
    with ZipFile(parent) as old,ZipFile(kit,'x') as z:
        for k in old.namelist():z.writestr(k,old.read(k),compress_type=8)
        for name in (plugin,mode):z.write(server/name,name)
    with ZipFile(parent) as old,ZipFile(kit) as z:
        check(len(z.namelist())==764 and all(old.read(k)==z.read(k) for k in old.namelist()),'kit')
        check(all(z.read(k)==(server/k).read_bytes() for k in (plugin,mode)),'playtest extras')
    data=kit,s.digest(kit.read_bytes())
    points=yaml.safe_load((server/s.MAP_CFG).read_bytes())['static-markers']
    evidence={}
    for phase,action,count in [('fresh','keep',11),('restart','keep',0),('restore','restore',11)]:
        if phase=='restore':(server/mode).write_bytes(b'restore\n')
        marker=f'Inventory133 verified mode={action} worlds=11 changed={count}'
        row=smoke.run(server,phase,port=port,core_hash=base['core'],papi_checks=True,expected_models=162,wait_for='Inventory133 verified mode=')
        log=(dest/(phase+'.log')).read_text(errors='replace')
        check(log.count(marker)==1 and 'Initialized 12 plugins' in log and 'AuthMe admission active:' in log,'plugin startup '+marker)
        check('Frame127 verified 6 directions' in log,'map')
        atlas123.verify(dest,phase,points)
        check(atlas123.glyphs(server/'plugins/NMinimap/built-pack.zip')==atlas123.glyphs(server/s.PACK),'map font')
        original=(server/backup).read_bytes()
        actually_saved=game_rules(server)
        expected=''.join(f'{name} {UUID(bytes=(server/name/"uid.dat").read_bytes())} false\n' for name in sorted(actually_saved))
        check(original==expected.encode(),'original changed')
        check(set(actually_saved.values())=={action=='keep'},phase)
        evidence[phase]=dict(verified=marker,backup=s.digest(original),stored=actually_saved,exit=row['exit'],
                             log=row['log_sha256'],integrity=row['db_integrity'],players=row['players'])
    report=smoke.report(dest,core_hash=base['core'],bundle=data,port=port)
    check(s.digest(parent.read_bytes())==base['kit'],'parent changed')
    report.update(kit=data[1],base=base['kit'],unchanged=762,regalia=base['regalia'],bridge=base['bridge'],release='HOLD',
                  plugin=s.digest((server/plugin).read_bytes()),sources={p.name:s.digest(p.read_bytes()) for p in src.glob('*.java')},
                  observations=evidence,offline=proof,death_with_inventory='NOT_RUN',late_world_warnings=31)
    with (review/'inventory133-paper.json').open('x') as f:json.dump(report,f,indent=2)
    print(report['kit'])
if __name__=='__main__':run(*sys.argv[1:])
