"""Package the gender and class panels and verify Paper inventories without a client."""
from copy import copy
from zipfile import ZipFile
import json, io, hashlib, os, subprocess, sys, yaml
from pathlib import Path
from PIL import Image
from landmarks110 import s, check, prev, smoke, verify_late
from steps118 import pack, review
from rest116 import base as visuals
source=s.QA/'Summit117-private.zip'

base=json.loads((review/'origins117-paper.json').read_bytes())
offline=json.loads((review/'steps118-offline.json').read_bytes())
jar=s.QA/'m4_townwalk118/target/AshenRPG.jar'
kit=s.QA/'Summit118-private.zip'
dest=s.QA/'m4_steps118'
port=25757
regalia='39041947bb4414e4c84236dc5d94ad998358f6c92cd98c4b800c7430afaa71d2'
marker='Steps118 verified 1512 gender and class slots across 7 races'


def audit(original):
    check(s.digest(pack.read_bytes())==regalia,'pack')
    with ZipFile(io.BytesIO(original.read(s.PACK))) as before, ZipFile(pack) as now:
        font='assets/ashen/font/royal.json'
        a,b=set(before.namelist()),set(now.namelist())
        check(len(b)==len(now.namelist())==len(a)+96 and a<b,'pack count')
        check([k for k in a if before.read(k)!=now.read(k)]==[font],'pack change')
        old=json.loads(before.read(font))['providers']
        new=json.loads(now.read(font))['providers']
        check(new[:-96]==old,'providers')
        occupied={c for r in old for row in r.get('chars',[]) for c in row}
        canvas=Image.new('RGB',(1792,2592))
        for i,r in enumerate(new[-96:]):
            check(r['height']==54 and r['ascent']==37-54*((i%12)//4) and r['chars']==[chr(0xed10+i)] and chr(0xed10+i) not in occupied,'glyph')
            tile=Image.open(io.BytesIO(now.read('assets/ashen/textures/'+r['file'].split(':')[1])))
            check(tile.size==(224,216),'bounds')
            canvas.paste(tile,((i//12%2)*896+i%4*224,i//24*648+(i%12//4)*216))
        check(canvas.tobytes()==Image.open(review/'steps118.png').tobytes(),'render')
        check(json.loads(now.read('assets/ashen/items/origin_slot.json'))['model']=={'type':'minecraft:empty'},'item')


def bundle(create):
    check(s.digest(jar.read_bytes())==offline['jar'] and s.digest(source.read_bytes())==base['kit'],'inputs')
    with ZipFile(source) as src:
        check(len(set(src.namelist()))==len(src.namelist())==756 and s.digest(src.read(s.JAR))==base['core'],'base')
        audit(src)
        changes={s.JAR:jar.read_bytes(),s.PACK:pack.read_bytes()}
        if create:
            with ZipFile(kit,'x') as out:
                for item in src.infolist():
                    k=item.filename
                    out.writestr(copy(item),changes[k] if k in changes else src.read(k),compresslevel=6)
        with ZipFile(kit) as ready:
            check(ready.namelist()==src.namelist(),'layout')
            for k in ready.namelist():
                check(ready.read(k)==(changes[k] if k in changes else src.read(k)),k)
            return (kit,s.digest(kit.read_bytes())),yaml.safe_load(src.read(s.MAP_CFG))['static-markers']


def instrument(server):
    out=dest/'check'
    out.mkdir()
    args=out/'probe.args'
    cp=[server/s.JAR,*sorted((server/'libraries').rglob('*.jar'))]
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,Path(__file__).with_name('Steps118Probe.java')],check=True)
    probe=server/'plugins/Steps118Probe.jar'
    with ZipFile(probe,'x') as z:
        z.writestr('plugin.yml',"name: Steps118Probe\nmain: qa.Steps118Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG]\n")
        z.write(out/'qa/Steps118Probe.class','qa/Steps118Probe.class')
    return probe


def run(create):
    check(not create or not dest.exists(),'occupied')
    data,points=bundle(create)
    smoke.PROOF['pins'].update({smoke.TOWER:visuals['art']['tower'],s.a.REGALIA:regalia,'ValtheraVisuals.jar':visuals['bridge']})
    if create:
        snapshot=prev.directory.preflight()
        server=smoke.prepare(dest,archives=[data],port=port)
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        probe=instrument(server)
        try:
            smoke.run(server,'fresh',port=port,core_hash=offline['jar'],papi_checks=True,expected_models=162,wait_for=marker)
        finally:
            probe.rename(dest/'check'/probe.name)
        smoke.run(server,'restart',port=port,core_hash=offline['jar'],papi_checks=True,expected_models=162)
    report=smoke.report(dest,core_hash=offline['jar'],bundle=data,port=port)
    for phase in ('fresh','restart'):
        verify_late(dest,phase,points)
        log=(dest/(phase+'.log')).read_text(errors='replace')
        check(log.count(marker)==int(phase=='fresh') and 'AuthMe admission active:' in log,phase)
        check('Initialized '+('11' if phase=='fresh' else '10')+' plugins' in log,'plugin count')
    with ZipFile(kit) as src:
        server=dest/'server'
        plugins=list((server/'plugins').glob('*.jar'))
        check(len(plugins)==10,'probe removed')
        for path in plugins+[server/s.CONFIG,server/s.PACK]:
            check(src.read(path.relative_to(server).as_posix())==path.read_bytes(),path.name)
    report.update(kit=data[1],base=base['kit'],unchanged=754,regalia=regalia,pack_tiles=96,release='HOLD',
                  probe=s.digest((dest/'check/Steps118Probe.jar').read_bytes()),observed=marker,
                  client_clicks='NOT_RUN',login='NOT_RUN',early_marker_warnings_per_start=15)
    with (review/'steps118-paper.json').open('x') as f:json.dump(report,f,indent=2)
    print(report['kit'])


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    run(sys.argv[1]=='--run')
