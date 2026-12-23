"""Build the seven-floor atlas on a disposable, playerless copy. Never ship the probe."""
import io, os, sys, subprocess, json, re, hashlib, math
from copy import copy
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import yaml
from PIL import Image
from landmarks110 import s, check, prev, smoke, sprite, sprites, tools
from rest116 import base as visuals

review=s.ROOT/'review/m5'
base=json.loads((s.ROOT/'review/m4/hunt122-paper.json').read_bytes())
source=s.QA/'Summit122-private.zip'
dest=s.QA/'m4_map123'
server=dest/'server'
port=25757
marker='atlas123 checked 46 sites in 9 worlds'
pack=s.QA/'Regalia123.zip'
kit=s.QA/'Summit123-private.zip'
styles={
    'quest':['..#####..','.#WYYYo#.','.#WYGYo#.','..#YGo#..','..#YGo#..','...###...','..#WYo#..','..#YGo#..','...###...'],
    'gatekeeper':['...###...','..#WCc#..','.#WCcCc#.','#WCc#cCc#','#Cc###Cc#','#Cc#.#Cc#','#Cc#.#Cc#','#cc#.#cc#','####.####'],
    'merchant':['..#####..','.#GYWYG#.','..#ooo#..','.#YGGGo#.','#WYGGGGo#','#YGWYYGo#','#oGGGGoo#','.#ooooo#.','..#####..'],
    'vault':['.........','.#######.','#WYYYYYG#','#GBBBBBo#','###WWW###','#GB#Y#Bo#','#Gb###bo#','#GGooooo#','#########']}
frame='plugins/NMinimap/frames/default_round.png'

def rim():
    # 400 samples per turn, outer edge first. Width is the angular coordinate.
    img=Image.new('RGBA',(400,6))
    for x in range(400):
        d=abs((x+50)%100-50)
        col=['1d1422','ffdc84','a55925','492436','d69746','211724']
        if x%25 in (0,1,24): col[1:5]=['fff4b9','ffc052','ee9135','fff1a4']
        if d<=6: col[1:5]=['f4bc64','391f22','391f22','b06029']
        if d<=3: col[1:5]=['fff4b9','f1a53b','c0742a','ffdf84']
        if d<=2: col[2:4]=['78faff','147090'] if d else ['eeffff','43d5ee']
        for y,c in enumerate(col): img.putpixel((x,y),(*bytes.fromhex(c),255))
    data=io.BytesIO()
    img.save(data,'PNG')
    return data.getvalue()

def extras():
    sprites.update(styles)
    return {frame:rim(),**{'plugins/NMinimap/markers/ashen_'+k+'.png':sprite(k) for k in styles}}

def prepare():
    check(s.digest(source.read_bytes())==base['kit'],'parent')
    snapshot=prev.directory.preflight()
    smoke.prepare(dest,archives=[(source,base['kit'])],port=port)
    (dest/'preflight.json').write_text(json.dumps(snapshot))
    out=dest/'check'
    out.mkdir()
    cp=[out,server/s.JAR,server/'plugins/NMinimap.jar',server/'plugins/AnvilORM.jar',*sorted((server/'libraries').rglob('*.jar'))]
    args=out/'core.args'
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,tools/'MapRoutes99.java',tools/'Nexus110.java',tools/'Landmarks110Probe.java'],check=True)
    rows=subprocess.check_output(['java','@'+str(args),'com.ashenrealms.rpg.listeners.Nexus110',server/'plugins/AshenRPG','--residents'],text=True)
    config=server/s.MAP_CFG
    cfg=yaml.safe_load(config.read_bytes())
    old=cfg['static-markers']
    points={}
    for line in rows.splitlines():
        key,icon,w,x,y,z=line.split()
        if key in old: icon=old[key]['icon']
        else:
            kind=key.rsplit('_',1)[1]
            check(kind in styles and key.startswith('npc_world_'),key)
            icon='ashen_'+kind
        point=dict(world=w,x=int(x),y=int(y),z=int(z),icon=icon)
        check(key not in points and (key not in old or old[key]==point),key)
        for k,p in points.items():
            if w==p['world'] and (k not in old or key not in old):
                check(math.hypot(p['x']-int(x),p['z']-int(z))>=7,(key,k))
        points[key]=point
    check(len(old)==30 and old.keys()<=points.keys() and len(points)==46,'routes')
    cfg['static-markers']=points
    m=cfg['markers']
    check(not m['another-players-marker'] and not m['mob-radar']['enable'],'privacy')
    for key in styles: m['sizes']['ashen_'+key]=dict(m['sizes']['ashen_guide'])
    config.write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False,width=256),encoding='utf8')
    (dest/'config.yml').write_bytes(config.read_bytes())
    for name,data in extras().items():
        path=server/name
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as f: f.write(data)
    (server/'routes.txt').write_text(''.join(f"{k} {p['icon']} {p['world']} {p['x']} {p['y']} {p['z']}\n" for k,p in points.items()))
    with ZipFile(server/'plugins/Landmarks110Probe.jar','x') as z:
        z.writestr('plugin.yml',"name: Landmarks110Probe\nmain: qa.Landmarks110Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG, NMinimap, AnvilORM]\n")
        z.write(out/'qa/Landmarks110Probe.class','qa/Landmarks110Probe.class')
    pins(base['regalia'])
    smoke.run(server,'probe',port=port,core_hash=base['core'],papi_checks=True,expected_models=162,wait_for=marker)

def pins(digest):
    smoke.PROOF['pins'].update({smoke.TOWER:visuals['art']['tower'],s.a.REGALIA:digest,'ValtheraVisuals.jar':visuals['bridge']})

if __name__=='__main__' and sys.argv[1:]==['--probe']: prepare()

font='assets/nminimap/font/default.json'

def glyphs(path):
    extras()
    with ZipFile(path) as z:
        providers=json.loads(z.read(font))['providers']
        files={'assets/'+v['file'].replace(':','/textures/') for v in providers}
        check(len(providers)==len(files)==len({v['chars'][0] for v in providers})==90,'glyphs')
        frames=[k for k in files if '/default_round_round_rot0_' in k]
        original=Image.open(io.BytesIO(rim()))
        check(len(frames)==4,'frame variants')
        for k in frames:
            img=Image.open(io.BytesIO(z.read(k))).convert('RGBA')
            check(img.size==(256,14) and all(img.getpixel((x%256,1+y+x//256*6))==original.getpixel((x,y))
                  for x in range(400) for y in range(6)),k)
        for key in styles:
            original=Image.open(io.BytesIO(sprite(key))).convert('RGBA')
            for side in ('l','r','l_round','r_round'):
                name=f'assets/nminimap/textures/font/ashen_{key}_{side}.png'
                img=Image.open(io.BytesIO(z.read(name))).convert('RGBA')
                check(img.size==(11,9) and img.crop((1,0,10,9)).tobytes()==original.tobytes(),name)
        return {k:z.read(k) for k in files|{font}}

def merge():
    check(s.digest((server/s.PACK).read_bytes())==base['regalia'],'old pack')
    generated=glyphs(server/'plugins/NMinimap/built-pack.zip')
    buf=io.BytesIO()
    with ZipFile(server/s.PACK) as src,ZipFile(buf,'w') as out:
        for name in src.namelist():
            data=src.read(name)
            if name in generated:
                updated=generated.pop(name)
                check(data==updated or name==font or '/default_round_' in name,name)
                data=updated
            out.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
        check(len(generated)==16,'new icons')
        for name,data in sorted(generated.items()):
            out.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
    data=buf.getvalue()
    with pack.open('xb') as f: f.write(data)
    print(len(data),s.digest(data),hashlib.sha1(data).hexdigest())

if __name__=='__main__' and sys.argv[1:]==['--merge']: merge()

def verify(folder,phase,points):
    log=(folder/(phase+'.log')).read_bytes()
    row=json.loads((folder/(phase+'.json')).read_bytes())
    check(row['log_sha256']==s.digest(log) and row['exit']==row['character_rows']==row['players']==0 and row['db_integrity']=='ok',phase)
    text=log.decode(errors='replace')
    smoke.check_log(text)
    late=re.findall(r'World (\w+) for static marker (\w+) is not loaded',text)
    check(len(late)==31 and set(late)=={(v['world'],k) for k,v in points.items() if v['world']!='world_nexus'},phase)
    for world,k in late:
        check(text.index('for static marker '+k+' ')<text.index('Tower map ready '+world+' '),k)
    check('AuthMe admission active:' in text and text.count(marker)==int(phase=='probe'),phase)
    if phase!='probe': check('Landmarks110Probe' not in text,phase)
    return s.digest(log)

def final(create):
    offline=json.loads((review/'atlas123-offline.json').read_bytes())
    jar=s.QA/'m4_townwalk123/target/AshenRPG.jar'
    regalia=s.digest(pack.read_bytes())
    check(regalia=='1dc4d4dee9134965a0bc95f80224fddd9704fb025f65a92190e70a76648c7888','map pack')
    check(s.digest(source.read_bytes())==base['kit'] and s.digest(jar.read_bytes())==offline['jar'],'inputs')
    cfg=(dest/'config.yml').read_bytes()
    with ZipFile(pack) as archive:
        shader=archive.read('assets/nminimap/shaders/include/config.glsl')
        check(b'MAP_OFFSET vec2(8.0)' in shader and b'MAP_SIZE vec2(86.0)' in shader,'map placement')
    points=yaml.safe_load(cfg)['static-markers']
    proof=verify(dest,'probe',points)
    changes={s.JAR:jar.read_bytes(),s.PACK:pack.read_bytes(),s.MAP_CFG:cfg}
    extra=extras()
    with ZipFile(source) as src:
        check(not set(extra).intersection(src.namelist()) and set(changes)<=set(src.namelist()),'inventory')
        if create:
            with ZipFile(kit,'x') as out:
                for item in src.infolist():
                    k=item.filename
                    out.writestr(copy(item),changes[k] if k in changes else src.read(k),compresslevel=6)
                for k,data in extra.items():out.writestr(ZipInfo(k),data,compress_type=ZIP_DEFLATED)
        with ZipFile(kit) as ready:
            check(ready.namelist()==src.namelist()+list(extra),'layout')
            for k in src.namelist(): check(ready.read(k)==(changes[k] if k in changes else src.read(k)),k)
            for k,data in extra.items(): check(ready.read(k)==data,k)
    bundle=(kit,s.digest(kit.read_bytes()))
    pins(regalia)
    folder=s.QA/'m4_summit123'
    clean=folder/'server'
    if create:
        snapshot=prev.directory.preflight()
        smoke.prepare(folder,archives=[bundle],port=port)
        (folder/'preflight.json').write_text(json.dumps(snapshot))
    for phase in ('fresh','restart'):
        if create:
            smoke.run(clean,phase,port=port,core_hash=offline['jar'],papi_checks=True,expected_models=162)
            check(glyphs(clean/'plugins/NMinimap/built-pack.zip')==glyphs(clean/s.PACK),'font mismatch '+phase)
            (folder/(phase+'.glyphs')).write_text(s.digest(glyphs(clean/s.PACK)[font]))
        check((folder/(phase+'.glyphs')).read_text()==s.digest(glyphs(pack)[font]),phase)
        verify(folder,phase,points)
    result=smoke.report(folder,core_hash=offline['jar'],bundle=bundle,port=port)
    check(yaml.safe_load((clean/s.MAP_CFG).read_bytes())['static-markers']==points,'live routes')
    for k,data in {**extra,s.PACK:changes[s.PACK]}.items():check((clean/k).read_bytes()==data,k)
    result.update(kit=bundle[1],base=base['kit'],unchanged=753,regalia=regalia,
        config=s.digest(cfg),probe_log=proof,probe_core=base['core'],observed=marker,
        viewer='synthetic',early_marker_warnings_per_start=31,glyphs=90,release='HOLD')
    with (review/'atlas123-paper.json').open('x') as f: json.dump(result,f,indent=2)
    with (review/'atlas123-points.json').open('x') as f: json.dump(points,f,indent=2)
    print(result['kit'])

if __name__=='__main__' and sys.argv[1:] in (['--run'],['--report-only']):final(sys.argv[1]=='--run')
