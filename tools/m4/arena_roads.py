"""Builder-only A* approaches to M4 arenas. No world generation or server access."""
import hashlib, json, re, sys, zipfile, yaml
from math import ceil, dist
from pathlib import Path
from heapq import heappush, heappop
from PIL import Image, ImageDraw
import numpy as np

if not __debug__: raise RuntimeError('use assertions')
root=Path(__file__).resolve().parents[2]
out=root/'review/m4'
jar=root/'.runtime_sandbox/m4_rebirth/target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='f07eb5a29c3d4a01a6ebc678a9e380d7eef251f49b6eb444dc89d6431ac23368'
with zipfile.ZipFile(jar) as archive:
    def read(name):
        data=archive.read('config/'+name)
        assert data==(root/'src/main/resources/config'/name).read_bytes()
        return yaml.safe_load(data)
    atlas=read('hunting_atlas.yml')
    zones=read('terrain_v4.json')
floor1=json.loads((out/'valthera-build.json').read_bytes())
html=(out/'FARM_ROUTE_V4.html').read_text(encoding='utf8')
names='Valthera Sylvaris Khazrund Drak’Gor Noctharis Draconis Aetherion'.split()
def points(s):
    return [tuple(map(int,p.split(','))) for p in s.split()]
def xy(p):return p[0]+1000,p[1]+1000
def layer():return Image.new('L',(2001,2001))
def line(mask,path,width):
    ImageDraw.Draw(mask).line(list(map(xy,path)),fill=1,width=width,joint='curve')
def polygon(mask,poly):
    ImageDraw.Draw(mask).polygon(list(map(xy,poly)),fill=1)
def disc(mask,center,r):
    x,z=xy(center)
    ImageDraw.Draw(mask).ellipse((x-r,z-r,x+r,z+r),fill=1)
def sample(p,q):
    n=max(1,ceil(dist(p,q)*1.5))
    for i in range(n+1):yield (round(p[0]+(q[0]-p[0])*i/n),round(p[1]+(q[1]-p[1])*i/n))
def clear(a,b,forbid):
    return all(not forbid.getpixel(xy(p)) for p in sample(a,b))
def path_to(center,starts,forbid):
    # Start from any mid/deep gate reachable from town. Never lead a novice route straight into a boss.
    heap=[]
    best={}
    parent={}
    def offer(p,d,prev):
        if d<best.get(p,1e9):
            best[p]=d
            parent[p]=prev
            heappush(heap,(d+dist(p,center),d,p))
    for p in starts:
        assert not forbid.getpixel(xy(p)),p
        offer(p,0,None)
    while heap:
        _,cost,p=heappop(heap)
        if cost!=best[p]:continue
        if dist(p,center)<120 and clear(p,center,forbid):break
        for dx in (-10,0,10):
            for dz in (-10,0,10):
                q=p[0]+dx,p[1]+dz
                if max(map(abs,q))>985 or cost+dist(p,q)>=best.get(q,1e9):continue
                if clear(p,q,forbid):offer(q,cost+dist(p,q),p)
    else: raise ValueError(center)
    path=[center]
    while p is not None:
        path.append(p)
        p=parent[p]
    smooth=[path.pop()]
    while path:
        i=next(i for i,q in enumerate(path) if clear(smooth[-1],q,forbid))
        smooth.append(path[i])
        path=path[:i]
    a,b=smooth[-2:]
    assert dist(a,b)>40
    smooth[-1]=tuple(round(y+31*(x-y)/dist(a,b)) for x,y in zip(a,b))
    assert 30<=dist(smooth[-1],center)<=32
    return smooth

def shape(path):
    return ' '.join(f'{x},{z}' for x,z in path)
def evaluate(i):
    f=atlas[f'world_{i:02d}']
    rows=[r for r in zones if r['floor']==i]
    s=html.split('id="t'+str(i)+'"')[1].split('</svg>')[0]
    polys=[points(t) for t in re.findall('<polygon points="([^"]+)',s)]
    routes=[points(t) for t in dict.fromkeys(re.findall('<polyline points="([^"]+)',s))]
    land=layer()
    if i==7:
        # Flatten four relative quadratic Bezier segments of each floating island.
        islands=[]
        for curve in re.findall('<path d="M ([^"]+?)z"',s):
            nums=list(map(float,re.findall(r'-?\d+(?:\.\d+)?',curve)))
            assert len(nums)==18 and curve.count('q')==4
            x,z=nums[:2]
            ring=[]
            for k in range(2,18,4):
                a,b,c,d=nums[k:k+4]
                for t in np.linspace(0,1,51):
                    ring.append((round(x+2*(1-t)*t*a+t*t*c),round(z+2*(1-t)*t*b+t*t*d)))
                x,z=x+c,z+d
            islands.append(ring)
        assert len(islands)==15
        for ring in islands+polys[:6]:polygon(land,ring)
        contour=islands+polys[:6]
    else:
        contour=[floor1['proposed_coast_xz'] if i==1 else polys[0]]
        polygon(land,contour[0])
        feature=routes.pop(0)
        if i==1:
            sea=layer()
            line(sea,floor1['proposed_bay_axis_xz'],53)
            land.paste(0,mask=sea)
    town=tuple(f['center'][::2])
    connected={town}
    for _ in routes:
        for path in routes:
            if any(p in connected for p in path):connected.update(path)
    assert all(p in connected for path in routes for p in path)
    for r in rows:
        assert tuple(r['gate']) in connected and list(map(tuple,r['polygon'])) in polys
        routes.append([r['gate'],r['center']])
    masks={}
    for r in rows:
        m=layer()
        polygon(m,r['polygon'])
        masks['Z'+str(r['zone'])]=m
    sites=[(k,v,f['territories'][k]['radius']) for k,v in f['lairs'].items()]+[(f['guardian'],f['arena'],f['radius'])]
    for j,(_,pos,radius) in enumerate(sites,1):
        m=layer()
        disc(m,pos[::2],radius+5)
        masks['B'+str(j) if j<=4 else 'G']=m
    starts=[tuple(r['gate']) for r in rows[2:]]
    links=[]
    for j,(mob,pos,radius) in enumerate(sites[:4],1):
        avoid=layer()
        for r in rows:
            polygon(avoid,r['polygon'])
            line(avoid,r['polygon']+[r['polygon'][0]],17)
        disc(avoid,town,f['reset'])
        for k,(_,other,rad) in enumerate(sites,1):
            if j!=k:disc(avoid,other[::2],rad+8)
        options=starts
        # Stay on the west bank of the Drak’Gor ravine. Use the existing east junction in Noctharis.
        if (i,j)==(4,1):
            options=[starts[0]]
            ImageDraw.Draw(avoid).rectangle((900,0,2000,2000),fill=1)
        if (i,j)==(5,4):
            options=[(175,-240)]
            assert options[0] in connected
        path=path_to(tuple(pos[::2]),options,avoid)
        assert all(clear(a,b,avoid) for a,b in zip(path,path[1:]))
        links.append(dict(id=mob,gate=starts.index(path[0])+3 if path[0] in starts else None,path=path,stand=[path[-1][0],pos[1],path[-1][1]],boss=pos,radius=radius))
    surface=np.asarray(land)==1
    missing={}
    deck=np.zeros_like(surface)
    for label,mask in masks.items():
        count=int(((np.asarray(mask)==1)&~surface).sum())
        if count:missing[label]=count
    for label,paths in [('main',routes),('mini',[l['path'] for l in links])]:
        m=layer()
        for path in paths:line(m,path,9)
        deck|=np.asarray(m)==1
        count=int(((np.asarray(m)==1)&~surface).sum())
        if count:missing[label]=count
    for j,path in enumerate(routes[:len(routes)-6]):
        hits=[key for key,mask in masks.items() if any(mask.getpixel(xy(p)) for a,b in zip(path,path[1:]) for p in sample(a,b))]
        assert not hits or hits==['G'],(i,path,hits)
    print(i,missing,[l['gate'] for l in links])
    proposal=[]
    if i==3:
        original=contour[0]
        k=original.index((176,971))
        proposal=original[:k+1]+[(-90,953)]+original[k+1:]
        polygon(land,proposal)
        surface=np.asarray(land)==1
    # Export exact non-overlapping horizontal runs of the necessary deck, inclusive coordinates.
    runs=[]
    required=deck&~surface
    assert i==7 or not required.any()
    for z in np.flatnonzero(required.any(axis=1)):
        edges=np.flatnonzero(np.diff(np.r_[0,required[z],0])).reshape(-1,2)
        runs.extend((int(z)-1000,int(x)-1000,int(y)-1001) for x,y in edges)
    for z,x,y in runs:
        surface[z+1000,x+1000:y+1001]=True
    assert not (deck&~surface).any() and all(not ((np.asarray(m)==1)&~surface).any() for m in masks.values())
    return dict(floor=i,links=links,baseline_gaps=missing,roads=routes,extension=proposal,deck_z_x1_x2=runs),contour
records=[evaluate(i) for i in range(1,8)]
# Only route hints are packaged. The deck and construction geometry stay outside the plugin.
hints=[dict(floor=r['floor'],**link) for r,_ in records for link in r['links']]
asset=root/'src/main/resources/config/arena_roads_v4.json'
raw=('['+',\n'.join(json.dumps(h,separators=(',',':')) for h in hints)+']\n').encode()
if sys.argv[1:]==['--write']:asset.write_bytes(raw)
else:assert asset.read_bytes()==raw
guardian_routes=[]
for r,_ in records:
    f=atlas[f"world_{r['floor']:02d}"]
    path=r['roads'][-7]
    assert list(path[0])==f['center'][::2] and path[-1][0]==f['arena'][0]
    guardian_routes.append(dict(floor=r['floor'],id=f['guardian'],city=f['center'],arena=f['arena'],path=path))
guard_file=root/'src/main/resources/config/guardian_roads_v4.json'
encoded=('['+',\n'.join(json.dumps(g,separators=(',',':')) for g in guardian_routes)+']\n').encode()
if sys.argv[1:]==['--write']:guard_file.write_bytes(encoded)
else:assert guard_file.read_bytes()==encoded
def diagram(record,contour):
    i=record['floor']
    f=atlas[f'world_{i:02d}']
    tags=[f'<svg viewBox="-1060 -1060 2120 2120" role="img" aria-label="Sơ đồ {names[i-1]}">']
    def poly(points,fill,stroke,width=3):
        tags.append(f'<polygon points="{shape(points)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')
    def road(points,stroke,width):
        tags.append(f'<polyline points="{shape(points)}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
    def pin(p,r,s,c):
        x,z=p
        tags.append(f'<circle cx="{x}" cy="{z}" r="{r}" fill="#0d1b25" stroke="{c}" stroke-width="6"/><text x="{x}" y="{z+16}" fill="{c}" text-anchor="middle" font-size="49" font-weight="bold">{s}</text>')
    if record['extension']:poly(record['extension'],'#b07140','#ffc68d')
    for border in contour:poly(border,['#224438','#224943','#453b3c','#50392d','#422f46','#443342','#41395d'][i-1],'#738b83')
    if i==1:road(floor1['proposed_bay_axis_xz'],'#102232',53)
    for n in range(-1000,1001,200):
        tags.append(f'<path d="M{n} -1000v2000 M-1000 {n}h2000" opacity=".12" stroke="white" stroke-width="3"/>')
    for r in record['roads']:road(r,'#cedad0',9)
    for l in record['links']:road(l['path'],'#fbb55c',12)
    if i==7:
        d=''.join(f'M{x} {z}H{y+1}' for z,x,y in record['deck_z_x1_x2'])
        tags.append(f'<path d="{d}" stroke="#69e7ff" stroke-width="1.2"/>')
    for r in zones:
        if r['floor']==i:
            c=['#8de5c8','#ffe4aa','#d7baff'][(r['zone']-1)//2]
            poly(r['polygon'],'#1d2830',c,6)
            x,z=r['center']
            tags.append(f'<text x="{x}" y="{z+15}" text-anchor="middle" font-size="46" fill="{c}">{r["zone"]}</text>')
    for j,l in enumerate(record['links'],1):
        bx,bz=l['boss'][::2]
        radius=l['radius']
        tags.append(f'<circle cx="{bx}" cy="{bz}" r="{radius}" fill="#0d1b25" stroke="#ffba75" stroke-width="6"/>')
        tags.append(f'<text x="{bx}" y="{bz-radius-17}" fill="#ffca93" font-size="52" font-weight="bold" text-anchor="middle">B{j}</text>')
        x,z=l['stand'][::2]
        tags.append(f'<circle cx="{x}" cy="{z}" r="10" fill="white"/>')
    pin(f['center'][::2],52,'C','#c0eaa1')
    pin(f['arena'][::2],f['radius'],'G','#ff9cad')
    return ''.join(tags)+'</svg>'
def page(r,c):
    i=r['floor']
    notes=[
        'Dùng bờ nam đề xuất. Nối cầu từ (−27, 393) tới (−67, 452) để tới lối bãi 4. B3 đi từ bãi 3.',
        'Giữ đường rễ cho nhóm đi bộ. Chừa khoảng nhìn xuyên tán tại các ngã rẽ.',
        'Nới nền mỏ phía nam qua (−90, 953). Phần tô cam bổ sung mặt bằng cho Guardian và dải đệm.',
        'Đường B1 vòng theo bờ tây từ bãi 3. Giữ hai cầu chính qua khe núi, kiểm độ cao khi dựng.',
        'B4 rẽ từ nút phố đông (175, −240). Giữ hai đầu hẻm mở để tránh ngõ cụt.',
        'Dựng đường đèo có chiếu nghỉ. Không đặt vách đá giữa biển rẽ và điểm chờ.',
        'Nét xanh lam là mặt cầu cần bổ sung ngoài đảo. Chừa lan can và khoảng né bên trong bề rộng 9 khối.'
    ]
    cards=[]
    for j,l in enumerate(r['links'],1):
        gate=f'Lối bãi {l["gate"]}' if l['gate'] else 'Nút phố đông'
        length=round(sum(dist(p,q) for p,q in zip(l['path'],l['path'][1:])))
        label=l['id'].split('_',1)[1].replace('_',' ').title()
        via=' → '.join(f'({x}, {z})' for x,z in l['path'])
        cards.append(f'<article><strong>B{j} · {label}</strong><small>{gate} · {length} khối</small><div>{via}</div><div>Chờ <b>{fmt(l["stand"])}</b> &nbsp; Tâm <b>{fmt(l["boss"])}</b></div></article>')
    return f'<section id="f{i}"><div><h2>0{i} &nbsp; {names[i-1]}</h2>{diagram(r,c)}<p>{notes[i-1]}</p></div><div>{"".join(cards)}</div></section>'
def fmt(pos):return ' '.join(map(str,pos))

document="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đường tới 28 sân · Ashen Realms</title>
<style>
*{box-sizing:border-box}body{background:#0e1821;color:#dce7e3;font:16px/1.45 'Segoe UI',sans-serif;max-width:1240px;margin:auto;padding:3vw}
h1,h2{font-family:Cambria,serif;color:#fae4b3;margin:0}h1{font-size:clamp(30px,4vw,58px)}h2{font-size:32px}p{color:#b8cbc8}a,strong{color:#ffc17a}nav{display:flex;gap:16px;flex-wrap:wrap;padding:12px 0;position:sticky;top:0;background:#0e1821}
section{display:grid;grid-template-columns:1fr 1.1fr;gap:3vw;align-items:center;border-top:1px solid #45564f;padding:24px 0;scroll-margin-top:4em}svg{width:100%;display:block;background:#102232;margin-top:12px}article{padding:15px 0;border-bottom:1px solid #2c4045;line-height:1.7}small{display:block;color:#a6c6be}b{font:15px Consolas,monospace;color:#ffedcd}
@media(max-width:820px){section{display:block}nav{position:static}article{font-size:15px}}
</style><header><small>ASHEN REALMS &nbsp; / &nbsp; M4 &nbsp; / &nbsp; V4</small><h1>Đường tới 28 sân mini boss</h1>
<p>Trắng là lối chính, cam là nhánh tới sân. Chấm trắng là điểm chờ. C là thành, G là Guardian. Bắc ở trên. Mỗi ô lưới rộng 200 khối. Các số 1–6 chỉ bãi săn.</p>
<p>Đường đi ghi X, Z. Điểm chờ và tâm ghi X, Y chân, Z. Độ dài tính từ chỗ rẽ trên mặt phẳng. Giữ điểm chờ cách tâm khoảng 31 khối và chừa lối vào sân. Bản đồ quy hoạch chưa có cao độ dọc đường.</p></header>"""
document+='<nav>'+''.join(f'<a href="#f{i}">{name}</a>' for i,name in enumerate(names,1))+'<a href="arena-roads.json">Dữ liệu</a></nav>'
document+=''.join(page(r,c) for r,c in records)+'</html>'
for file,text in [('ARENA_ROADS.html',document),('arena-roads.json',json.dumps([r for r,_ in records],ensure_ascii=False,separators=(',',':')))]:
    encoded=(text+'\n').encode()
    if sys.argv[1:]==['--write']:(out/file).write_bytes(encoded)
    else:assert (out/file).read_bytes()==encoded
    print(file,hashlib.sha256(encoded).hexdigest())
