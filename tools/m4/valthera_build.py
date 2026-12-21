"""Produce the floor 1 builder contract. Never open a save or write to the server."""
from pathlib import Path
from math import dist, ceil
import hashlib,json,re,zipfile,sys,yaml
root=Path(__file__).resolve().parents[2]
out=root/'review/m4'
jar=root/'.runtime_sandbox/m4_rebirth/target/AshenRPG.jar'
sha=lambda b:hashlib.sha256(b).hexdigest()
if not __debug__:raise RuntimeError('run with assertions')
assert sha(jar.read_bytes())=='f07eb5a29c3d4a01a6ebc678a9e380d7eef251f49b6eb444dc89d6431ac23368'
def source(name):
    data=(root/'src/main/resources/config'/name).read_bytes()
    with zipfile.ZipFile(jar) as z:assert data==z.read('config/'+name)
    return yaml.safe_load(data)
v=source('valthera.yml')
a=source('hunting_atlas.yml')['world_01']
zones=[dict(x) for x in source('terrain_v4.json') if x['floor']==1]
assert len(zones)==len(a['zones'])==6
assert a['center']==v['world']['safe_city']['center']==[95,66,175]
limit=v['world']['world_border_size']//2
assert limit==1000
svg=(out/'FARM_ROUTE_V4.html').read_text(encoding='utf8').split('id="t1"')[1].split('</svg>')[0]
assert 'viewBox="-1250 -1250 2500 2500"' in svg
def points(s):return [list(map(int,p.split(','))) for p in s.split()]
coast=points(re.search('<polygon points="([^"]+)',svg)[1])
bay,*paths=[points(s) for s in dict.fromkeys(re.findall('<polyline points="([^"]+)',svg))]
assert len(paths)==16 and paths[-1][-1]==[480,472]
draft_coast=coast[:10]+[[15,583],[-91,599],[-187,600],[-214,550],[-277,415],[-344,351],[-440,350]]+coast[13:]
draft_bay=[[-740,260],[-555,214],[-425,156],[-320,148],[-228,211],[-222,333],[-149,389],[-76,416],[100,464],[290,588]]
def inside(p):
    x,z=p
    return sum((b>z)!=(d>z) and x<a+(c-a)*(z-b)/(d-b) for (a,b),(c,d) in zip(coast,coast[1:]+coast[:1]))%2==1
def segment(p,q):
    n=max(1,ceil(dist(p,q)))
    for i in range(n+1):yield tuple(round(x+(y-x)*i/n) for x,y in zip(p,q))
def walk(line):
    for p,q in zip(line,line[1:]):yield from segment(p,q)
def near_water(p):
    for (x,z),(u,v) in zip(bay,bay[1:]):
        dx,dz=u-x,v-z
        t=max(0,min(1,((p[0]-x)*dx+(p[1]-z)*dz)/(dx*dx+dz*dz)))
        if dist(p,(x+t*dx,z+t*dz))<=26.5:return True
    return False
def extent(cells):
    cells=list(cells)
    return [[min(q),max(q)] for q in zip(*cells)] if cells else None
def footprint(cells):
    cells=set(cells)
    assert cells and all(max(abs(x),abs(z))<limit for x,z in cells)
    return dict(outside_coast_xz=extent(p for p in cells if not inside(p)),
                bay_overlap_xz=extent(p for p in cells if near_water(p)))
def disk(x,z,r):
    return [(i,j) for i in range(x-r,x+r+1) for j in range(z-r,z+r+1) if (i-x)**2+(j-z)**2<=r*r]
connected={(95,175)}
for _ in paths:
    for line in paths:
        if any(tuple(p) in connected for p in line):connected.update(map(tuple,line))
assert all(tuple(p) in connected for path in paths for p in path)
for i,(r,b) in enumerate(zip(zones,a['zones']),1):
    assert r['zone']==i and r['elite']==b['elite'] and tuple(r['gate']) in connected
    assert (r['low'],r['high'])==[(1,3),(4,6),(7,8)][(i-1)//2]
    assert len(b['normal'])==4 and all(n.startswith('valthera_') for n in b['normal']+[r['elite']])
    r.update(name=b['name'],normal=b['normal'],elite_pct=b['elite_pct'])
    paths.append([r['gate'],r['center']])
    r['shore']=footprint(walk(r['polygon']+r['polygon'][:1]))
roads=[dict(path=line,**footprint(walk(line))) for line in paths]
pads=re.findall(r'^\| 1 \| (valthera_\w+) \| ([-\d ]+) \| (\d+) \| (\d+)x(\d+) \| (\d+) \|',(out/'MINI_PADS.md').read_text(encoding='utf8'),re.M)
bosses=[]
for key,pos,base,w,h,air in pads:
    x,y,z=map(int,pos.split())
    assert a['lairs'][key]==[x,y,z] and int(base)==y-1 and w==h
    area=a['territories'][key]
    bosses.append(dict(id=key,feet=[x,y,z],base_y=y-1,pad_width=int(w),air_height=int(air),**area,
                       **footprint(disk(x,z,area['radius']))))
assert len(bosses)==4 and len(v['npcs'])==6
x,y,z=a['arena']
guardian=dict(id=a['guardian'],feet=a['arena'],radius=a['radius'],**footprint(disk(x,z,a['radius'])))
portal=(out/'PORTAL_HANDOFF.md').read_text(encoding='utf8')
assert '| floor_01_valthera | −36, 100, 50 | 95, 66, 175 | 95, 66, 212 |' in portal
data=dict(world='floor_01_valthera',preset='V4',jar_sha256=sha(jar.read_bytes()),plan_side=2500,
          config_side=limit*2,coast_xz=coast,bay_axis_xz=bay,bay_drawing_width=53,
          arrival_xyz=a['center'],return_xyz=[95,66,212],city=v['world']['safe_city'],npc=v['npcs'],
          zones=zones,minis=bosses,guardian=guardian,roads_xz=roads)
coast,bay=draft_coast,draft_bay
data['proposed_coast_xz']=coast
data['proposed_bay_axis_xz']=bay
for boss in bosses+[guardian]:
    x,_,z=boss['feet']
    assert not any(footprint(disk(x,z,boss['radius']+5)).values()),boss['id']
for r in zones:
    assert not any(footprint(walk(r['polygon']+r['polygon'][:1])).values()),r['zone']
for i,line in enumerate(paths,1):
    sample=footprint(walk(line))
    assert not sample['outside_coast_xz']
    if sample['bay_overlap_xz']:print('bridge',i,sample['bay_overlap_xz'])
data['bridge_sections']=[dict(road=i,axis=line) for i,line in enumerate(paths,1) if any(near_water(p) for p in walk(line))]
assert data['bridge_sections']==[dict(road=13,axis=[[-27,393],[-67,452]])]
def draw(line,fill,stroke,width,tag='polyline',extra=''):
    coords=' '.join(f'{x},{z}' for x,z in line)
    return f'<{tag} points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" {extra}/>'
def pin(x,z,label,color):
    return f'<circle cx="{x}" cy="{z}" r="17" fill="#10232a" stroke="{color}" stroke-width="2"/><text x="{x}" y="{z+6}" fill="{color}" text-anchor="middle" font-size="17">{label}</text>'
fig=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 870" width="1440" height="870" font-family="Segoe UI, sans-serif" font-weight="600">',
     '<rect width="1440" height="870" fill="#101c23"/><g fill="#f7e6bb"><text x="40" y="54" font-size="30">VALTHERA   /   01</text><text x="40" y="86" font-size="18">Bờ vịnh phía nam   ·   Phương án dựng địa hình</text></g>']
for i,(shore,water,title) in enumerate([(data['coast_xz'],data['bay_axis_xz'],'A   /   Bản V4 ban đầu'),(coast,bay,'B   /   Bờ đề xuất')]):
    x=40+700*i
    fig.append(f'<text x="{x}" y="137" font-size="22" fill="#f1c37e">{title}</text><svg x="{x}" y="157" width="660" height="580" viewBox="-540 100 660 580"><rect x="-540" y="100" width="660" height="580" fill="#17435a"/>')
    fig.append(draw(shore,'#324e41','#96b586',3,'polygon'))
    fig.append(draw(water,'none','#17435a',53))
    fig.append('<circle cx="-340" cy="260" r="60" stroke="#ff9277" stroke-width="3" fill="#d66f4d" fill-opacity=".2"/>')
    fig.append(draw(zones[3]['polygon'],'#eac78744','#ffda87',3,'polygon'))
    for line in paths:fig.append(draw(line,'none','#eee2be',3))
    if i:fig.append(draw(paths[12],'none','#ffd25b',10))
    fig.extend([pin(-340,260,'B3','#ffab93'),pin(-113,520,'4','#ffda87'),pin(95,175,'C','#e9f8cd')])
    fig.append('<text x="-515" y="649" fill="#d4e8ea" font-size="16">BẮC ↑   ·   −Z</text></svg>')
fig.append('<g fill="#f2e6ca" font-size="18"><text x="40" y="784">B3   /   Gilded Warhound      ·      4   /   Bến cảng      ·      C   /   Dawnwatch</text><text x="40" y="820">Cầu vàng trên sơ đồ B nối (−27, 393) với (−67, 452). Giữ nguyên tâm bãi và sân boss.</text></g></svg>')
diagram=out/'valthera-shore.svg'
image=''.join(fig).encode()
if sys.argv[1:]==['--write']:diagram.write_bytes(image)
else:assert diagram.read_bytes()==image
dest=out/'valthera-build.json'
raw=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
if sys.argv[1:]==['--write']:dest.write_bytes(raw)
else:assert dest.read_bytes()==raw
for k,rows in [('road',roads),('zone',[r['shore'] for r in zones]),('arena',bosses+[guardian])]:
    for i,r in enumerate(rows,1):
        if r['outside_coast_xz'] or r['bay_overlap_xz']:print(k,i,r['outside_coast_xz'],r['bay_overlap_xz'])
print(sha(raw))
