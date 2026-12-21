"""Export measured city departures with quest species and base stats from the same build."""
from pathlib import Path
import json,hashlib,yaml,itertools,math

assert __debug__
root=Path('review/m5/summit05')
build=Path('.runtime_sandbox/m4_townwalk35')
cfg=Path('src/main/resources/config')
def read(p):return json.loads(p.read_bytes())
def config(name):
    p=cfg/name
    assert (build/p).read_bytes()==p.read_bytes()
    return yaml.safe_load(p.read_bytes())
def traces(report,run,tag,offset):
    data=read(root/report)
    log=(build/run/'fit.log').read_bytes()
    assert hashlib.sha256(log).hexdigest()==data['hashes']['fit.log']
    assert data['verified_columns']==data['checked']==len(data['routes'])
    out=[]
    for line in log.decode().splitlines():
        if tag not in line:continue
        a=line.split(tag)[1].split()
        assert int(a[0])==len(out)
        coords=[p for p,_ in itertools.groupby(list(map(int,c.split(','))) for c in a[offset:])]
        r=data['routes'][len(out)]
        assert coords[0]==r['start'][::2] and coords[-1]==r['finish'] and r['first_unverified'] is None
        out.append((r,coords))
    assert len(out)==data['checked']
    return out
hunt=traces('hunt-trails.json','summit-trails01','[HuntTrailProbe] hunt-trail ',7)
town=traces('objective-columns.json','summit-quests01','[ObjectiveProbe] objective-route ',5)
stats=config('tower_mobs.json')
def track(entry,goal):
    row,pts=entry
    assert row['floor']==i and pts[0]==d['city'][::2] and math.dist(pts[-1],goal)<=1.5
    corners=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]):corners.append(b)
    corners.append(pts[-1])
    return dict(xz=goal,line=corners,length=round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))))
def mob(key,targets):
    m=stats[key]
    assert m['floor']==i
    return [m['name'],m['hp'],m['damage'],m['defense'],key in targets]
floors=[]
for i,d in enumerate(read(root.parent.parent/'m4/grade-book.json')['floors'],1):
    name=['valthera.yml','sylvaris_quests.yml','khazrund_quests.yml'][i-1] if i<=3 else f'world_0{i}_hunts.json'
    q=config(name)['progression']['main_quests']
    routes=[]
    for j,z in enumerate(d['zones']):
        ids=z['normal']+[z['elite']]
        targets=q[1]['target_mobs']+q[3]['target_elites']
        routes.append(dict(title=z['name'],tag=str(j+1),band=[z['low'],z['high']],zone=z['polygon'],chance=z['elite_pct'],
            mobs=[mob(k,targets) for k in ids],**track(hunt[18*(i-1)+j],z['gate'])))
    for j,b in enumerate(d['minis']):
        routes.append(dict(title=b['name'],tag='B'+str(j+1),y=b['stand'][1],mobs=[mob(b['id'],q[3]['target_mini_bosses'])],
            **track(hunt[18*(i-1)+12+j],b['stand'][::2])))
    boss=d['guardian']
    for j in range(2):
        entry=hunt[18*(i-1)+16+j]
        routes.append(dict(title=boss['name'] if not j else 'Vô Tận',tag=['G','∞'][j],y=boss['rally'][1],
            mobs=[] if j else [mob(boss['id'],[q[4]['target_boss']])],**track(entry,entry[0]['finish'])))
    for j in (0,2,3):
        npc=next(n for n in d['npc'] if n['id']==q[j]['giver_npc'])
        routes.append(dict(title=npc['name'],tag=['N','','R','K'][j],y=npc['pos'][1],mobs=[],
            **track(town[28*(i-1)+7*j],npc['pos'][::2])))
    assert len(routes)==15
    floors.append(dict(name=d['name'],city=d['city'][::2],border=d['border_xz'],routes=routes,
        goals=[q[1]['slay_count'],q[3]['elite_count'],q[3]['mini_boss_count']]))
assert len(floors)==7
template=Path(__file__).with_name('journey.html.in').read_text(encoding='utf8')
payload=json.dumps(floors,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
page=template.replace('/*ATLAS*/',payload)
target=root/'journey.html'
if target.exists():assert target.read_text(encoding='utf8')==page
else:target.write_text(page,encoding='utf8')
print(target,len(page))
