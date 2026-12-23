"""Build and check a private, version-pinned NMinimap companion on loopback."""
import json,os,subprocess,sys
from pathlib import Path
from zipfile import ZipFile
from landmarks110 import s,check,prev,smoke
from rest116 import base as visuals
import atlas123

review=s.ROOT/'review/m4'
base=json.loads((review/'hunt126-paper.json').read_bytes())
pins={'plugins/NMinimap.jar':'3065001f7a398c13d9f923b370664d6621d88978dd1286bbc4164abff0513eb3',
      'plugins/packetevents-spigot-2.15.1.jar':'7574f06ce5bbe2fc6c342c220465eeba4bae95b1aa9765d7ae2c636f370ddd53'}
marker='Frame127 verified 6 directions, map at 8, rotation reserved at 9'
port=25757
def run(suffix):
    check(suffix in ('','b','c','d'),'attempt')
    dest=s.QA/('m4_frame127'+suffix)
    parent=s.QA/'Summit126-private.zip'
    kit=s.QA/('Summit127'+suffix+'-private.zip')
    check(not dest.exists() and not kit.exists(),'occupied')
    smoke.SRC=s.QA/'m4_rest116/server'
    smoke.PROOF['pins'].update({smoke.TOWER:visuals['art']['tower'],s.a.REGALIA:base['regalia'],'ValtheraVisuals.jar':visuals['bridge']})
    snapshot=prev.directory.preflight()
    server=smoke.prepare(dest,archives=[(parent,base['kit'])],port=port,shared_cache=True)
    (dest/'preflight.json').write_text(json.dumps(snapshot))
    for k,v in pins.items():check(s.digest((server/k).read_bytes())==v,k)
    out=dest/'classes'
    out.mkdir()
    args=dest/'build.args'
    cp=[server/k for k in pins]+[server/'versions/1.21.4/paper-1.21.4.jar',*sorted((server/'libraries').rglob('*.jar'))]
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    source=Path(__file__).with_name('Frame127.java')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,source],check=True)
    plugin='plugins/AshenFrame127.jar'
    with ZipFile(server/plugin,'x') as z:
        z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\npaperweight-mappings-namespace: mojang\r\n\r\n')
        z.writestr('plugin.yml',"name: AshenFrame127\nmain: ashen.map.Frame127\napi-version: '1.21.4'\nversion: '1'\ndepend: [NMinimap, packetevents]\n")
        for f in out.rglob('*.class'):z.write(f,f.relative_to(out))
    with ZipFile(parent) as old,ZipFile(kit,'x') as z:
        for k in old.namelist():z.writestr(k,old.read(k),compress_type=8)
        z.write(server/plugin,plugin)
    with ZipFile(parent) as old,ZipFile(kit) as z:
        check(len(z.namelist())==762 and all(old.read(k)==z.read(k) for k in old.namelist()),'kit')
    data=(kit,s.digest(kit.read_bytes()))
    import yaml
    points=yaml.safe_load((server/s.MAP_CFG).read_bytes())['static-markers']
    for phase in ('fresh','restart'):
        smoke.run(server,phase,port=port,core_hash=base['core'],papi_checks=True,expected_models=162,wait_for=marker)
        log=(dest/(phase+'.log')).read_text(errors='replace')
        check(log.count(marker)==1 and 'Initialized 11 plugins' in log and 'AuthMe admission active:' in log,'plugin startup')
        atlas123.verify(dest,phase,points)
        check(atlas123.glyphs(server/'plugins/NMinimap/built-pack.zip')==atlas123.glyphs(server/s.PACK),'map font')
    report=smoke.report(dest,core_hash=base['core'],bundle=data,port=port)
    report.update(kit=data[1],base=base['kit'],unchanged=761,regalia=base['regalia'],release='HOLD',
                  dependencies=pins,adapter=s.digest((server/plugin).read_bytes()),source=s.digest(source.read_bytes()),
                  observed=marker,viewer='NOT_RUN',late_world_warnings=31)
    with (review/'frame127-paper.json').open('x') as f:json.dump(report,f,indent=2)
    print(report['kit'])
if __name__=='__main__':run(*sys.argv[1:])
