"""Original 9x9 service sprites. Pack and map tests are restricted to a fresh Summit109 copy."""
from copy import copy
from shutil import copyfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import io, json, os, subprocess, sys
import yaml
from PIL import Image
import summit109 as prev

s, check, smoke = prev.s, prev.check, prev.smoke
folder = s.QA / 'm4_landmarks110'
server = folder / 'server'
kit = s.QA / 'Summit110b-private.zip'
base = json.loads((s.ROOT / 'review/m4/journey109-paper.json').read_bytes())
tools = Path(__file__).resolve().parent
sprites = {
    'blacksmith': [
        '....####.', '####WWW#.', '#WSSSSS#.', '.#ssRs#..', '..##O#...', '..#sR#...',
        '.#SSSS#..', '.#ssss#..', '.######..'],
    'auctioneer': [
        '..#####..', '.#WYYGo#.', '#WYGGGo#.', '#YGYoGo#.', '#GYoGGo#.', '#oGGGo#..',
        '.#ooo#...', '..###....', '.........'],
    'guild_registrar': [
        '....#....', '.###Y###.', '#YYWWWYY#', '#GBBWBBo#', '#GbBWBbo#', '.#GbWbo#.',
        '..#Gbo#..', '...#o#...', '....#....'],
    'guide': [
        '..#####..', '.#WCCcC#.', '.#Cc##c#.', '..##.Cc#.', '....Cc#..', '...#c#...',
        '....#....', '...#W#...', '....#....'],
    'faction_envoy': [
        '....#....', '...#L#...', '..#WLl#..', '.#PLYPp#.', '#PLYYYLp#', '.#pPYPp#.',
        '..#pPl#..', '...#p#...', '....#....'],
    'relic_keeper': [
        '..####...', '.#WWWW#..', '#WYooY##.', '#YWWWYo#.', '#YooGYo#.', '#YWWWYo#.',
        '.#YYYo#..', '#WGGGo#..', '.#####...'],
    'portal_master': [
        '....#....', '...#W#...', '..#WEe#..', '.#WEEee#.', '#WEe#eeE#', '###e#e###',
        '..#e#e#..', '..#e#e#..', '..#####..']
}
palette = dict(zip('#WSsROYG oBbCcLPpleE'.replace(' ',''), (
    '191321','fff8d9','bed9f6','617292','ea4220','ff9324','ffdf65','efa02c','aa501c',
    '459afa','263d9f','4feafb','128598','e9a5ff','bf53f2','5d2386','9029b1','128054','63ef93'),strict=True))


def sprite(name):
    pattern = sprites[name]
    check(len(pattern)==9 and all(len(line)==9 for line in pattern), name)
    image = Image.new('RGBA',(9,9))
    image.putdata([(0,0,0,0) if ch=='.' else (*bytes.fromhex(palette[ch]),255) for ch in ''.join(pattern)])
    data = io.BytesIO()
    image.save(data, format='PNG')
    return data.getvalue()


def routes(out):
    cp = [out, server/s.JAR, *sorted((server/'libraries').rglob('*.jar'))]
    args = out/'core.args'
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,tools/'MapRoutes99.java',
                    tools/'Nexus110.java'],check=True)
    rows = subprocess.check_output(['java','@'+str(args),'com.ashenrealms.rpg.listeners.Nexus110',
                                    server/'plugins/AshenRPG'],text=True).splitlines()
    previous = json.loads((s.ROOT/'review/m5/markers99.json').read_bytes())
    points = {}
    for line in rows:
        name,icon,world,x,y,z = line.split()
        check(name not in points,name)
        marker = dict(world=world,x=int(x),y=int(y),z=int(z),icon=icon)
        if name in previous:
            check(marker==previous[name],name)
        if name.startswith('npc_'):
            suffix = name.removeprefix('npc_nexus_') if world=='world_nexus' else 'blacksmith'
            check(suffix in sprites,suffix)
            marker['icon']='ashen_'+suffix
        points[name]=marker
    check(len(points)==30 and set(previous)<=points.keys(),'coverage')
    return points


def settings(data,points):
    cfg=yaml.safe_load(data)
    check(cfg['static-markers']==json.loads((s.ROOT/'review/m5/markers99.json').read_bytes()),'baseline')
    cfg['static-markers']=points
    for key in sprites:
        cfg['markers']['sizes']['ashen_'+key]={'height':7,'width':7,'keep-upright':True}
    check(not cfg['markers']['another-players-marker'] and not cfg['markers']['mob-radar']['enable'],'privacy')
    return yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False,width=256).encode()


def prepare():
    check(s.digest(prev.kit.read_bytes())==base['kit'],'Summit109')
    prev.directory.preflight()
    smoke.prepare(folder, archives=[(prev.kit,base['kit'])])
    out=folder/'compile'
    out.mkdir()
    points=routes(out)
    (folder/'points.json').write_text(json.dumps(points,indent=2))
    (server/'routes.txt').write_text(''.join(f"{k} {p['icon']} {p['world']} {p['x']} {p['y']} {p['z']}\n" for k,p in points.items()))
    config=server/s.MAP_CFG
    cfg=settings(config.read_bytes(),points)
    config.write_bytes(cfg)
    markers=server/'plugins/NMinimap/markers'
    markers.mkdir()
    for name in sprites:
        (markers/('ashen_'+name+'.png')).write_bytes(sprite(name))
    cp=[server/s.JAR, server/'plugins/NMinimap.jar', server/'plugins/AnvilORM.jar', *sorted((server/'libraries').rglob('*.jar'))]
    args=out/'probe.args'
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,tools/'Landmarks110Probe.java'],check=True)
    with ZipFile(server/'plugins/Landmarks110Probe.jar','x') as z:
        z.writestr('plugin.yml',"name: Landmarks110Probe\nmain: qa.Landmarks110Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG, NMinimap, AnvilORM]\n")
        z.write(out/'qa/Landmarks110Probe.class','qa/Landmarks110Probe.class')
    smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    smoke.run(server,'probe',core_hash=base['core'],wait_for='landmarks110 checked 30 sites in 9 worlds',papi_checks=True)


def fonts(path):
    with ZipFile(path) as z:
        font='assets/nminimap/font/default.json'
        providers=json.loads(z.read(font))['providers']
        check(len(providers)==len({v['chars'][0] for v in providers})==74,'glyph count')
        files={'assets/'+v['file'].replace(':','/textures/') for v in providers}
        check(len(files)==74,'textures')
        expected={f'assets/nminimap/textures/font/ashen_{name}_{side}{shape}.png'
                  for name in sprites for side in ('l','r') for shape in ('','_round')}
        check(expected<=files,'service shapes')
        for key in expected:
            name=next(n for n in sprites if '/ashen_'+n+'_' in key)
            original=Image.open(io.BytesIO(sprite(name))).convert('RGBA')
            glyph=Image.open(io.BytesIO(z.read(key))).convert('RGBA')
            check(glyph.size==(11,9) and all(glyph.getpixel((x+1,y))==original.getpixel((x,y))
                  for x in range(9) for y in range(9)),key)
        return {k:z.read(k) for k in files|{font}}


def pack():
    generated=fonts(server/'plugins/NMinimap/built-pack.zip')
    out=io.BytesIO()
    with ZipFile(server/s.PACK) as previous,ZipFile(out,'w') as new:
        for name in previous.namelist():
            if name in generated and name.endswith('.png'):
                check(previous.read(name)==generated[name],name)
            data=generated.pop(name) if name in generated else previous.read(name)
            new.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
        check(len(generated)==28,'new textures')
        for name,data in sorted(generated.items()):
            new.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
    return out.getvalue()


def verify_late(dest,phase,points,probe=False):
    import re
    log=(dest/(phase+'.log')).read_bytes()
    text=log.decode(errors='replace')
    row=json.loads((dest/(phase+'.json')).read_bytes())
    smoke.check_log(text)
    check(row['log_sha256']==s.digest(log) and row['exit']==row['character_rows']==row['players']==0
          and row['db_integrity']=='ok',phase)
    late=re.findall(r'World (\w+) for static marker (\w+) is not loaded',text)
    check(len(late)==15 and set(late)=={(v['world'],k) for k,v in points.items() if v['world']!='world_nexus'},'late worlds')
    for world,key in late:
        check(text.index('for static marker '+key+' ') < text.index('Tower map ready '+world+' '),key)
    if probe:
        check(text.count('landmarks110 checked 30 sites in 9 worlds')==1,'marker coverage')
    else:
        check('Landmarks110Probe' not in text,'unexpected test plugin')
    return s.digest(log)


def assemble(points,create):
    check(s.digest(prev.kit.read_bytes())==base['kit'],'Summit109')
    data=pack()
    check(s.digest(data)=='c7d2fdd3cf108f05bfde49c49a07e89d19afdeae57e7df608ceae14da36adb29','Regalia pin')
    core=(s.QA/'m4_townwalk110/target/AshenRPG.jar').read_bytes()
    check(s.digest(core)==json.loads((s.ROOT/'review/m5/landmarks110-offline.json').read_bytes())['jar'],'Core pin')
    with ZipFile(prev.kit) as z:
        cfg=settings(z.read(s.MAP_CFG),points)
        extra={'plugins/NMinimap/markers/ashen_'+name+'.png':sprite(name) for name in sprites}
        changed={s.MAP_CFG:cfg,s.PACK:data,s.JAR:core}
        if create:
            with ZipFile(kit,'x') as out:
                for entry in z.infolist():
                    k=entry.filename
                    out.writestr(copy(entry),changed[k] if k in changed else z.read(k),compresslevel=6)
                for k,v in extra.items():
                    out.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)
        with ZipFile(kit) as result:
            check(result.namelist()==z.namelist()+list(extra) and len(set(result.namelist()))==755,'kit inventory')
            for k in z.namelist():
                check(result.read(k)==(changed[k] if k in changed else z.read(k)),k)
            check(all(result.read(k)==v for k,v in extra.items()),'icons')
    return (kit,s.digest(kit.read_bytes())),s.digest(data)


def final(create):
    points=json.loads((folder/'points.json').read_bytes())
    probe_hash=verify_late(folder,'probe',points,True)
    dest=s.QA/'m4_summit110b'
    core=json.loads((s.ROOT/'review/m5/landmarks110-offline.json').read_bytes())['jar']
    bundle,pin=assemble(points,create)
    smoke.PROOF['pins'][s.a.REGALIA]=pin
    if create:
        snapshot=prev.directory.preflight()
        clean=smoke.prepare(dest,archives=[bundle])
        (dest/'preflight.json').write_text(json.dumps(snapshot))
    for phase in ('fresh','restart'):
        if create:
            smoke.run(clean,phase,core_hash=core,papi_checks=True)
            check(fonts(clean/'plugins/NMinimap/built-pack.zip')==fonts(clean/s.PACK),'font mapping drift')
            (dest/(phase+'.font')).write_text(s.digest(fonts(clean/s.PACK)['assets/nminimap/font/default.json']))
        verify_late(dest,phase,points)
    clean=dest/'server'
    result=smoke.report(dest,core_hash=core,bundle=bundle)
    if create:
        # Run the listener check separately after both clean starts. Never ship the QA plugin.
        probe='plugins/Landmarks110Probe.jar'
        check(not (clean/probe).exists() and not (clean/'routes.txt').exists(),'probe collision')
        for path in (probe,'routes.txt'):
            copyfile(server/path,clean/path)
        smoke.run(clean,'measured',core_hash=core,papi_checks=True,wait_for='landmarks110 checked 30 sites in 9 worlds')
        for path in (probe,'routes.txt'):
            (clean/path).rename(dest/Path(path).name)
    loaded=verify_late(dest,'measured',points,True)
    check(fonts(clean/'plugins/NMinimap/built-pack.zip')==fonts(clean/s.PACK),'glyphs')
    font_hash=s.digest(fonts(clean/s.PACK)['assets/nminimap/font/default.json'])
    for phase in ('fresh','restart'):
        check((dest/(phase+'.font')).read_text()==font_hash,'font')
        log=(dest/(phase+'.log')).read_text(errors='replace')
        for token in ('Initialized 10 plugins','AuthMe admission active:', 'Verified seven empty Ashen fields without a viewer.'):
            check(log.count(token)==1,token)
    config=yaml.safe_load((clean/s.MAP_CFG).read_bytes())
    check(config['static-markers']==points and not config['markers']['another-players-marker']
          and not config['markers']['mob-radar']['enable'],'post-restart config')
    check(s.digest((clean/s.PACK).read_bytes())==pin and len(list((clean/'plugins').glob('*.jar')))==10,'clean bundle')
    result.update(base=base['kit'],kit=bundle[1],regalia=pin,unchanged=745,markers=30,early_warnings_per_start=15,
                  loaded_log=loaded,
                  probe_log=probe_hash,scope='Paper marker listener with synthetic viewer on 9 loaded worlds',
                  icons=7,glyphs=74,sprite_variants=28,rgba_pixels_checked=2268,
                  font=font_hash,login='NOT_RUN',live_minimap='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--probe'],['--assemble'],['--report-only']),'mode')
    if sys.argv[1]=='--probe':
        prepare()
    else:
        final(sys.argv[1]=='--assemble')
