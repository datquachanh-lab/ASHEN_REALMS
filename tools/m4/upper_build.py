"""Offline builder coordinates, read only the locked JAR and design files, never a world."""
import json,re,zipfile,yaml,hashlib,sys
from pathlib import Path
from math import ceil,dist
from PIL import Image,ImageDraw
import numpy as np

if not __debug__:raise RuntimeError('assertions required')
root=Path(__file__).resolve().parents[2]
out=root/'review/m4'
jar=root/'.runtime_sandbox/m4_trail_walk/target/AshenRPG.jar'
sha=hashlib.sha256(jar.read_bytes()).hexdigest()
assert sha=='e0e779629071afaecb4304335be5913280a6617de4dd05cdd1baf283410a6188'
def load(name):
    with zipfile.ZipFile(jar) as z: data=z.read('config/'+name)
    assert data==(root/'src/main/resources/config'/name).read_bytes()
    return yaml.safe_load(data)
atlas=load('hunting_atlas.yml')
zones=load('terrain_v4.json')
hints=load('arena_roads_v4.json')
guards=load('guardian_roads_v4.json')
read=lambda name:(out/name).read_text(encoding='utf8')
plans=json.loads(read('arena-roads.json'))
chart=read('FARM_ROUTE_V4.html')
pads=read('MINI_PADS.md')
portals=read('PORTAL_HANDOFF.md').replace('−','-')
clearance=read('MAP_HANDOFF.md')
names=['','Valthera','Sylvaris','Khazrund','Drak’Gor','Noctharis','Draconis','Aetherion']
val=json.loads(read('valthera-build.json'))
themes=['','Vịnh chữ C · Thành Dawnwatch','Tán rừng và đường rễ','Mỏ chữ Y và đường goòng','Hẻm núi hai bờ','Phố vòng và ngõ tắt','Sống núi và đường dốc','Quần đảo và cầu ngang']
def shifted(path):return [(x+1000,z+1000) for x,z in path]
def blank():return Image.new('L',(2001,2001))
def mask(im):return np.asarray(im)!=0
def disk(im,pt,r):
    x,z=shifted([pt])[0]
    ImageDraw.Draw(im).ellipse((x-r,z-r,x+r,z+r),fill=1)
def poly(im,points):ImageDraw.Draw(im).polygon(shifted(points),fill=1)
def line(im,path,width):ImageDraw.Draw(im).line(shifted(path),fill=1,width=width,joint='curve')
def spans(bits):
    runs=[]
    for z in np.flatnonzero(bits.any(axis=1)):
        for x,e in np.flatnonzero(np.diff(np.r_[0,bits[z],0])).reshape(-1,2):
            runs.append([int(z)-1000,int(x)-1000,int(e)-1001])
    assert sum(b-a+1 for _,a,b in runs)==bits.sum()
    return runs
def points(raw):return [list(map(int,p.split(','))) for p in raw.split()]
def terrain(i,plan):
    if i==1:return [val['proposed_coast_xz']],val['proposed_bay_axis_xz']
    s=chart.split('id="t'+str(i)+'"')[1].split('</svg>')[0]
    rings=[points(p) for p in re.findall('<polygon points="([^"]+)',s)]
    if i!=7:
        feature=points(re.search('<polyline points="([^"]+)',s)[1])
        return [plan['extension'] or rings[0]],feature
    islands=[]
    for curve in re.findall('<path d="M ([^"]+?)z"',s):
        nums=list(map(float,re.findall(r'-?\d+(?:\.\d+)?',curve)))
        assert len(nums)==18 and curve.count('q')==4
        x,z=nums[:2]
        ring=[]
        for k in range(2,18,4):
            a,b,c,d=nums[k:k+4]
            for t in np.linspace(0,1,51):
                ring.append([round(x+2*(1-t)*t*a+t*t*c),round(z+2*(1-t)*t*b+t*t*d)])
            x,z=x+c,z+d
        islands.append(ring)
    assert len(islands)==15
    return islands+rings[:6],[]
def plan_for(i):
    plan=plans[i-1]
    f=atlas[f'world_{i:02d}']
    g=guards[i-1]
    assert g['floor']==plan['floor']==i and g['city']==f['center'] and g['arena']==f['arena'] and g['id']==f['guardian']
    assert g['path']==plan['roads'][-7] and g['path'][0]==g['city'][::2]
    assert [dict(floor=i,**a) for a in plan['links']]==[v for v in hints if v['floor']==i]
    world,entry,home,back=re.search(r'^\| (floor_0'+str(i)+r'_\w+) \| (.*?) \| (.*?) \| (.*?) \|$',portals,re.M).groups()
    xyz=lambda s:list(map(int,s.split(', ')))
    assert xyz(home)==g['city'] and xyz(back)==(val['return_xyz'] if i==1 else [0,g['city'][1],84])
    approach=[xyz(home)[::2],xyz(back)[::2]]
    roads=plan['roads']+[b['path'] for b in plan['links']]+[approach]
    reachable={tuple(approach[0])}
    for _ in roads:
        for path in roads:
            if any(tuple(p) in reachable for p in path):reachable.update(map(tuple,path))
    assert all(tuple(p) in reachable for path in roads for p in path)
    rings,feature=terrain(i,plan)
    land=blank()
    for ring in rings:poly(land,ring)
    if i==1:
        assert world==val['world'] and xyz(home)==val['arrival_xyz']
        assert plan['roads']==[r['path'] for r in val['roads_xz']]
        assert val['bay_drawing_width']==53
    if i in (1,4):
        width=53 if i==1 else 99
        cut=blank()
        line(cut,feature,width)
        for p in feature:disk(cut,p,width//2)
        land.paste(0,mask=cut.point(lambda v:255 if v else 0))
    solid=mask(land)
    reserve=blank()
    sections={}
    def add(key,im):
        cells=mask(im)
        assert cells.any() and not cells[[0,-1],:].any() and not cells[:,[0,-1]].any()
        missing=int((cells&~solid).sum())
        if missing:sections[key]=missing
        reserve.paste(1,mask=im.point(lambda v:255 if v else 0))
    city=blank()
    disk(city,approach[0],24)
    disk(city,approach[1],9)
    if i==1:
        for p in val['npc']:line(city,[approach[0],p['pos'][::2]],7)
    add('city',city)
    for index,path in enumerate(roads,1):
        m=blank()
        line(m,path,9)
        # Require four clear blocks to each side, including road bends.
        d=ImageDraw.Draw(m)
        for (x,z),(a,b) in zip(path,path[1:]):
            n=max(1,ceil(2*dist((x,z),(a,b))))
            for k in range(n+1):
                u,v=1000+round(x+(a-x)*k/n),1000+round(z+(b-z)*k/n)
                d.rectangle((u-4,v-4,u+4,v+4),fill=1)
        add('R'+str(index),m)
    farm=[]
    for j,r in enumerate([z for z in zones if z['floor']==i],1):
        row=f['zones'][j-1]
        assert r['zone']==j and row['elite']==r['elite'] and len(row['normal'])==4
        assert [r['gate'],r['center']]==plan['roads'][-7+j]
        if j>1:assert farm[-1]['low']<=r['low']<=farm[-1]['high']+1 and farm[-1]['high']<=r['high']
        m=blank()
        poly(m,r['polygon'])
        add('Z'+str(j),m)
        farm.append(dict(**r,name=row['name'],normal=row['normal'],elite_pct=row['elite_pct']))
    assert len(farm)==6
    minis=[]
    for j,b in enumerate(plan['links'],1):
        key=b['id']
        assert f['lairs'][key]==b['boss'] and b['stand'][::2]==b['path'][-1]
        pos,y,w,h,air=re.search(r'^\| '+str(i)+r' \| '+key+r' \| ([-\d ]+) \| ([-\d]+) \| (\d+)x(\d+) \| (\d+) \|',pads,re.M).groups()
        assert list(map(int,pos.split()))==b['boss'] and int(y)+1==b['boss'][1] and w==h
        m=blank()
        disk(m,b['boss'][::2],b['radius']+5)
        add('B'+str(j),m)
        minis.append(dict(**b,shape=f['territories'][key]['shape'],pad_width=int(w),air=int(air),base_y=int(y)))
    assert len(minis)==4
    xyzs,w,h,air=re.search(r'^\| '+names[i]+r' \| ([-\d ]+) \| (\d+) × (\d+) \| (\d+) \|',clearance,re.M).groups()
    gate=list(map(int,xyzs.split()))
    gate[1]+=1
    assert gate[::2]==g['path'][-1] and gate[1]==g['arena'][1] and w==h
    m=blank()
    disk(m,g['arena'][::2],f['radius']+5)
    add('G',m)
    needed=mask(reserve)&~solid
    runs=spans(needed)
    rebuilt=solid.copy()
    for z,a,b in runs:
        assert not rebuilt[z+1000,a+1000:b+1001].any()
        rebuilt[z+1000,a+1000:b+1001]=True
    assert not (mask(reserve)&~rebuilt).any()
    # Flood only planned paths and pads. Adjacent unbuilt countryside must not bridge a gap.
    network=Image.fromarray((mask(reserve)&rebuilt).astype('uint8')).copy()
    ImageDraw.floodfill(network,shifted(approach)[0],2)
    assert not (np.asarray(network)==1).any(),('disconnected',i)
    for x,z in reachable:
        assert network.getpixel((1000+x,1000+z))==2
    if i==4:assert all(needed[z+1000,1000] for z in (0,84))
    if i==7:assert len(runs)>0
    for z,a,b in plan['deck_z_x1_x2']:assert needed[z+1000,a+1000:b+1001].all()
    assert not runs or i in (1,4,7)
    print(i,world,int(needed.sum()),sections)
    if i==1:
        assert sections.get('R13',0)>0
        assert all(network.getpixel(shifted([p['pos'][::2]])[0])==2 for p in val['npc'])
    return dict(world=world,npc=val['npc'] if i==1 else [],bridge_sections=val['bridge_sections'] if i==1 else [],floor=i,name=names[i],theme=themes[i],nexus=xyz(entry),city=g['city'],back=xyz(back),
        reset=f['reset'],border_xz=rings,feature_xz=feature,ravine_width=99 if i==4 else 0,zones=farm,minis=minis,
        guardian=dict(id=g['id'],center=g['arena'],radius=f['radius'],rally=gate,pad_width=int(w),air=int(air)),
        roads_xz=roads,guardian_road=len(plan['roads'])-6,support_by_area=sections,support_z_x1_x2=runs)
floors=[plan_for(i) for i in range(1,8)]
data=json.dumps(dict(jar_sha256=sha,floors=floors),ensure_ascii=False,separators=(',',':'))
page=(root/'tools/m4/upper_build.html').read_text(encoding='utf8').replace('__PLANS__',data)
assert sys.argv[1:] in ([],['--write'])
for filename,text in [('upper-build.json',data),('UPPER_BUILD.html',page)]:
    if '--write' in sys.argv:(out/filename).write_bytes(text.encode())
    else:assert (out/filename).read_bytes()==text.encode()
print('7 connected road networks checked in XZ')
