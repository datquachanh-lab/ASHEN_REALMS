"""M4 QA on a disposable localhost copy. No clients, generation or production access."""
import sys,hashlib,shutil,json,socket,subprocess,time,re
from pathlib import Path
from clearance import load
if not __debug__:raise RuntimeError('checks require assertions')
sandbox=Path('.runtime_sandbox').resolve(strict=True)
src=sandbox/'m4_rallyjoin/play'
dst=sandbox/'m4_valthera_frame02'
server=dst/'server'
floor=sandbox/'m5_floor05'
world='floor_01_valthera'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preflight():
    assert not dst.exists() and 'All dimensions are saved' in (src/'restart.log').read_text(errors='replace')
    assert all(not (p.stat().st_file_attributes & 1024) for p in (src/'server').rglob('*'))
    assert not list((src/'server/plugins/AshenRPG').glob('ashen_realms.db-*'))
    props=set((src/'server/server.properties').read_text().splitlines())
    assert {'server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false','resource-pack='}<=props
    assert 'eula=true' in (src/'server/eula.txt').read_text().splitlines()
    assert (src/'hosts').read_text().strip()=='127.0.0.1 localhost'
    assert sha(src/'server/paper-1.21.4.jar')=='5ee4f542f628a14c644410b08c94ea42e772ef4d29fe92973636b6813d4eaffc'
    assert sha(src/'server/plugins/AshenRPG.jar')=='cea2b0d9b3c05758cdc7ec1dd1d51a62a6dd644a8020acd119701fe93bd611a5'
    assert shutil.disk_usage(sandbox).free>2_300_000_000
    with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
def prepare(frame03=False):
    preflight()
    meta=json.loads((floor/'anvil/verified.json').read_bytes())
    assert len(meta['regions'])==36 and all(sha(floor/'anvil'/k)==v for k,v in meta['regions'].items())
    dst.mkdir()
    (dst/'probe').mkdir()
    args=(src/'probe.args').read_text().splitlines()
    args[6]='"'+(dst/'probe').as_posix()+'"'
    source='tools/m5/FrameSurvey.java'
    if frame03:
        upper=int(world.split('_')[1])-1
        assert (dst.name,floor.name,world) in [('m4_draconis_frame04','dracoworld04','floor_06_draconis'),('m4_aetherion_frame04','skyworld04','floor_07_aetherion'),('m4_noctharis_frame04','noctworld04','floor_05_noctharis'),('m4_draconis_frame01','dracoworld01','floor_06_draconis'),('m4_aetherion_frame02','skyworld02','floor_07_aetherion'),('m4_khazrund_frame06','khazworld06','floor_03_khaz_drumm'),('m4_noctharis_frame02','noctworld02','floor_05_noctharis'),('m4_valthera_frame03','m5_floor07','floor_01_valthera'),('m4_sylvaris_frame04','sylworld04','floor_02_sylvaris'),('m4_sylvaris_frame08','sylworld08','floor_02_sylvaris'),('m4_khazrund_frame04b','khazworld04','floor_03_khaz_drumm'),('m4_drakgor_frame04','drakworld04','floor_04_drakgor')]
        assert dst.parent==floor.parent==sandbox
        code=Path(source).read_text().replace('m4_valthera_frame02','m4_valthera_frame03')
        code=code.replace('getLogger().info("frame-end chunks=', 'getLogger().info("grades-end chunks=')
        code=code.replace('                        task.cancel();','                        task.cancel();\n                        if(failures==0)startMeadow();else getLogger().severe("frame-error grade");')
        meadow=Path('review/m4/probe/MeadowProbe.java').read_text()
        meadow=meadow.replace('public void onEnable()', 'void startMeadow()').replace('rows.size()==42','rows.size()==6').replace('++index==42','++index==6')
        meadow=meadow.replace('"m4_bossbook","meadow"','"m4_valthera_frame03"').replace('qa.meadow','qa.frame')
        meadow=meadow.replace('getLogger().info("meadow-finished");','getLogger().info(t==null?"frame-end meadow":"frame-error meadow");')
        code=meadow.split('public final class')[0]+code[code.index('public final class'):].rstrip()[:-1]+meadow[meadow.index('    private Object adapter;'):]
        if upper:
            code=code.replace('m4_valthera_frame03',dst.name).replace('floor_01_valthera',world).replace('FLOORS.get(index/6)',f'FLOORS.get({upper})').replace('upper=index<6?null:','upper=')
            assert 'upper=(UpperHunts)' in code
        source=(dst/'FrameSurvey.java').as_posix()
        Path(source).write_text(code,encoding='utf8')
    (dst/'probe.args').write_text('\n'.join(args[:7]+['"'+source+'"']+(['review/m4/probe/BossHealthProbe.java'] if frame03 else [])),encoding='utf8')
    subprocess.run(['javac','@'+str(dst/'probe.args')],check=True)
    (dst/'probe/plugin.yml').write_text('name: FrameSurvey\nversion: "1"\napi-version: "1.21.4"\nmain: qa.FrameSurvey\ndepend: [AshenRPG]\n')
    def ignore(folder,names):
        omit={'session.lock','logs','.paper-remapped','GroundjoinProbe.jar'}
        if Path(folder)==src/'server'/world:omit.update(['region','poi','entities'])
        return set(names)&omit
    shutil.copytree(src/'server',server,ignore=ignore)
    shutil.copytree(floor/'anvil'/world/'region',server/world/'region')
    shutil.copyfile(src/'hosts',dst/'hosts')
    subprocess.run(['jar','cf',str(server/'plugins/FrameSurvey.jar'),'-C',str(dst/'probe'),'.'],check=True)
    (x,y,z),v,pal=load(floor)
    data=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][int(world.split('_')[1])-1]
    with (server/'frame.tsv').open('x') as f:
        def check(i,k,j,n):print(i,k,j,n,pal[v[k-y,j-z,i-x]].split('[')[0],sep='\t',file=f)
        for j,a,b,k,n,m in data['cross_sections']:
            for i in range(a,b+1):check(i,k-1,j,n)
        for a in data['zones']:
            i,j=a['center']
            if world!='floor_01_valthera':
                r=max(a['spawn_width'],a['elite_width'])//2
                for dx in range(-r,r+1):
                    for dz in range(-r,r+1):check(i+dx,data['city'][1]-1,j+dz,max(a['spawn_air'],a['elite_air']))
                continue
            for dx in range(-1,2):
                for dz in range(-1,2):check(i+dx,65,j+dz,3)
        points=[(0,84),(-14,83),(14,83),(0,921),(286,-96),(413,206),(-355,308),(-205,-688),(638,-401)] if world=='floor_02_sylvaris' else [(480,563),(-280,-390),(412,-280),(329,320),(59,142),(-50,461),(-113,610),(-331,332)]
        if world=='floor_03_khaz_drumm':
            points=[(0,84),(-14,83),(14,83),(0,939),(32,-34),(-32,-34),(-30,-120),(134,377),(0,860)]
        if world in ('floor_06_draconis','floor_07_aetherion'):points=[(0,84),(-19,84),(19,84),(0,994),(0,-80),(32,-34),(-32,-34),(0,860),(0,985)]
        if world=='floor_05_noctharis':points=[(0,84),(-5,84),(0,942),(0,-86),(32,-34),(-32,-34),(0,860),(-163,-815),(215,-737)]
        if floor.name in ('dracoworld04','skyworld04'):
            for i,h,j,m in json.loads((floor/'features.json').read_bytes())['quest']:check(i,h,j,0)
        if floor.name=='noctworld04':
            points.extend([(-24,12),(132,80)])
            for i,h,j in json.loads((floor/'features.json').read_bytes())['stairs']:
                check(i,h-1,j,3)
        if floor.name=='drakworld04':
            points=[(0,84),(-6,77),(8,79),(0,942),(0,-56),(32,-34),(-32,-34),(0,860),(0,59)]
            for ax,az,dx,dz in json.loads((floor/'features.json').read_bytes())['exits']:
                for step in range(18):
                    for side in (-1,0,1):check(ax+dx*step-side*dz,65-step,az+dz*step+side*dx,3)
        if floor.name in ('khazworld04','khazworld06'):
            for az in range(-134,-25):
                for i in (1,9):check(i,62,az,0)
            for az in (-91,-114,-128):
                for i in (-9,5,19):
                    for h in range(61,106):check(i,h,az,0)
        if floor.name=='sylworld08':
            for i,j in [(5,-52),(5,-38),(5,-44),(21,-52),(-11,-52),(5,-40),(5,-36)]:
                for h in range(69,160):check(i,h,j,0)
        for i,j in points:
            for k in (range(61,147) if world=='floor_03_khaz_drumm' else range(64,150)):check(i,k,j,0)
    if frame03:
        data=json.loads(Path('review/m4/course-paper.json').read_bytes())['worlds'][world]
        with (server/'meadow.tsv').open('x') as f:
            for area in data['zones']:
                i,k,j=area['center']
                chunks=[f'{u},{t}' for u in range((i-48)//16,(i+48)//16+1) for t in range((j-48)//16,(j+48)//16+1)]
                tests=[]
                for m in area['mobs']:
                    a,b,c=m['example']
                    if world!='floor_01_valthera':
                        span=range(-(m['width']//2),m['width']//2+1)
                        assert all(v[b-y:b-y+m['air'],c-z+dj,a-x+di].sum()==0 for di in span for dj in span)
                    else:assert all(v[b-y:b-y+3,c-z+dj,a-x+di].sum()==0 for di in (-1,0,1) for dj in (-1,0,1))
                    tests.append(','.join(map(str,[m['id'],a,b,c])))
                print(world,i,k,j,';'.join(chunks),*tests,sep='\t',file=f)
def run(plaza=False):
    file=dst/'paper.log'
    with file.open('x',encoding='utf8') as out:
        proc=subprocess.Popen(['java','-Xms384m','-Xmx1600m','-XX:ActiveProcessorCount=4','-Dfile.encoding=UTF-8','-Djdk.net.hosts.file='+str(dst/'hosts'),'-Dqa.frame=true','-jar','paper-1.21.4.jar','--nogui'],cwd=server,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+300
            while proc.poll() is None and time.monotonic()<deadline:
                time.sleep(1)
                log=file.read_text(errors='replace')
                if 'frame-end' in log or 'frame-error' in log:break
        finally:
            if proc.poll() is None:
                proc.stdin.write(b'stop\n')
                proc.stdin.flush()
            proc.wait()
    lines=file.read_text(errors='replace')
    print([s for s in lines.splitlines() if 'frame-end' in s or 'frame-error' in s or 'mismatch Row' in s][:18])
    assert proc.returncode==0 and 'All dimensions are saved' in lines
    if dst.name=='m4_nexus04':
        assert 'frame-end sites=36' in lines and 'frame-error' not in lines
        return
    if dst.name=='m4_questD':
        assert 'frame-end sites=19' in lines and 'frame-error' not in lines
        return
    if plaza:
        assert 'frame-end plaza=4779' in lines
        return
    if dst.name in ('m4_draconis_frame04','m4_aetherion_frame04','m4_noctharis_frame04','m4_draconis_frame01','m4_aetherion_frame02','m4_khazrund_frame06','m4_noctharis_frame02','m4_sylvaris_frame04','m4_sylvaris_frame08','m4_khazrund_frame04b','m4_drakgor_frame04'):
        count=sum(1 for _ in (server/'frame.tsv').open())
        assert 'frame-end meadow' in lines and f'checks={count} mismatches=0' in lines
        return
    if dst.name=='m4_valthera_frame03':
        assert 'frame-end meadow' in lines and 'grades-end chunks=1096 checks=166613 mismatches=0' in lines
        return
    assert re.search(r'frame-end chunks=\d+ checks=166613 mismatches=0\b',lines)
if __name__=='__main__':
    if sys.argv[1:] in (['--draconis04'],['--aetherion04']):
        sky=sys.argv[1]=='--aetherion04'
        dst=sandbox/('m4_aetherion_frame04' if sky else 'm4_draconis_frame04')
        world='floor_07_aetherion' if sky else 'floor_06_draconis'
        server=dst/'server'
        floor=sandbox/('skyworld04' if sky else 'dracoworld04')
        assert (floor/(world[9:]+'-qa.json')).is_file()
        prepare(True)
    elif sys.argv[1:] in (['--draconis'],['--aetherion']):
        sky=sys.argv[1]=='--aetherion'
        dst=sandbox/('m4_aetherion_frame02' if sky else 'm4_draconis_frame01')
        world='floor_07_aetherion' if sky else 'floor_06_draconis'
        server=dst/'server'
        floor=sandbox/('skyworld02' if sky else 'dracoworld01')
        assert (floor/(world[9:]+'-qa.json')).is_file()
        prepare(True)
    elif sys.argv[1:]==['--khazrund06']:
        dst=sandbox/'m4_khazrund_frame06'
        world='floor_03_khaz_drumm'
        server=dst/'server'
        floor=sandbox/'khazworld06'
        assert (floor/'khazrund-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:]==['--umbrakin']:
        dst=sandbox/'m4_noctharis_frame04'
        world='floor_05_noctharis'
        server=dst/'server'
        floor=sandbox/'noctworld04'
        assert (floor/'noctharis-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:]==['--noctharis']:
        dst=sandbox/'m4_noctharis_frame02'
        world='floor_05_noctharis'
        server=dst/'server'
        floor=sandbox/'noctworld02'
        assert (floor/'noctharis-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:]==['--drakgor']:
        dst=sandbox/'m4_drakgor_frame04'
        world='floor_04_drakgor'
        server=dst/'server'
        floor=sandbox/'drakworld04'
        assert (floor/'drak’gor-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:]==['--khazrund']:
        dst=sandbox/'m4_khazrund_frame04b'
        world='floor_03_khaz_drumm'
        server=dst/'server'
        floor=sandbox/'khazworld04'
        assert (floor/'khazrund-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:] in (['--sylvaris'],['--sylvaris08']):
        version='08' if sys.argv[1]=='--sylvaris08' else '04'
        dst=sandbox/('m4_sylvaris_frame'+version)
        world='floor_02_sylvaris'
        server=dst/'server'
        floor=sandbox/('sylworld'+version)
        assert (floor/'sylvaris-qa.json').is_file()
        prepare(True)
    elif sys.argv[1:]==['--frame03']:
        dst=sandbox/'m4_valthera_frame03'
        server=dst/'server'
        floor=sandbox/'m5_floor07'
        prepare(True)
    elif not sys.argv[1:]:prepare()
    else:raise SystemExit('unknown frame')
    run()
