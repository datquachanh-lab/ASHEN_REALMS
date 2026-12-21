"""Compare V4's static SVG polygons and labels with the compiled sandbox's fallback atlas."""
from pathlib import Path
import hashlib,html,re,json,yaml,zipfile,subprocess,sys,math
root=Path(__file__).resolve().parents[2]
base=root/'.runtime_sandbox/m4_worldcap'
jar=base/'target/AshenRPG.jar'
tmp=base/'survey'
tmp.mkdir(exist_ok=True)
libs=root/'.runtime_sandbox/m4_boss_hud/play/server/libraries'
src=Path(sys.argv[1])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=src.read_text(encoding='utf8')
rows=re.findall(r'<tr><td><b style=.*?</tr>',s)
polys=re.findall(r'<polygon points="([^"]+)" [^>]*fill-opacity="\.39"',s)
assert len(rows)==len(polys)==42
with zipfile.ZipFile(jar) as z:
    atlas=yaml.safe_load(z.read('config/hunting_atlas.yml'))
    book=json.loads(z.read('config/tower_mobs.json'))
def distance(p,a,b):
    x,z=a;dx,dz=b[0]-x,b[1]-z
    t=max(0,min(1,((p[0]-x)*dx+(p[1]-z)*dz)/(dx*dx+dz*dz)))
    return math.hypot(p[0]-x-dx*t,p[1]-z-dz*t)
records=[]
inputs=[]
for k,(row,poly) in enumerate(zip(rows,polys)):
    f,i=k//6+1,k%6
    area=atlas['world_0'+str(f)]
    zone=area['zones'][i]
    title,level,coord,gate,elite=[html.unescape(re.sub('<.*?>','',v.split('<br>')[0])).replace('−','-') for v in re.findall('<td>(.*?)</td>',row)]
    assert title==str(i+1)+'. '+zone['name'],(title,zone)
    assert elite==book[zone['elite']]['name']+' · '+str(zone['elite_pct'])+'%',elite
    points=[list(map(int,p.split(','))) for p in poly.split()]
    x,z=map(int,coord.split(','))
    assert min(p[0] for p in points)<=x<=max(p[0] for p in points) and min(p[1] for p in points)<=z<=max(p[1] for p in points)
    dist=min(distance(area['center'][::2],p,points[j-1]) for j,p in enumerate(points))
    dims=[max(axis)-min(axis) for axis in zip(*points)]
    records.append(dict(floor=f,zone=i+1,name=zone['name'],center=[x,z],gate=list(map(int,gate.split(','))),level=level,
                        elite=zone['elite'],percent=zone['elite_pct'],polygon=points,extent=dims,edge=round(dist,3)))
    inputs.append(f'{f} {i} {x} {z} '+poly.replace(',',' '))
(tmp/'input').write_text('\n'.join(inputs))
cp=';'.join(map(str,[jar,libs/'com/google/code/gson/gson/2.11.0/gson-2.11.0.jar',libs/'org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar']))
subprocess.run(['javac','-proc:none','-encoding','UTF-8','-cp',cp,'-d',tmp,root/'tools/m4/V4Survey.java'],check=True)
subprocess.run(['java','-cp',str(tmp)+';'+cp,'com.ashenrealms.rpg.world.valthera.V4Survey',tmp/'input',tmp/'result'],check=True)
def band(a,b):return str(a) if a==b else f'{a}–{b}'
for d,line in zip(records,(tmp/'result').read_text().splitlines(),strict=True):
    center,n,match,blocked,*lv=map(int,line.split())
    assert len(lv)==10 and lv[:8]==lv[:2]*4 and n>0
    d.update(currentZone=center,blocks=n,matching=match,bossOverlap=blocked,normal=band(*lv[:2]),rare=band(*lv[-2:]))
ok=sum(d['currentZone']==d['zone'] for d in records)
same=sum(d['level']==d['normal'] for d in records)
narrow=sum(min(d['extent'])<96 for d in records)
overlap=sum(d['bossOverlap'] for d in records)
near=[d for d in records if d['edge']<165]
print('centers',ok,'same levels',same,'narrow',narrow,'boss cells',overlap,'near',len(near),min(d['edge'] for d in records))
out=['# M4 · Đối chiếu bảy địa hình V4','',f'Đúng {ok}/42 tâm bãi theo cấu hình mặc định. Dải cấp quái thường trùng đề xuất ở {same}/42 bãi. Có {narrow} bãi có ít nhất một chiều hình bao dưới 96 khối. Không nhập hình bao thay đa giác.','',
     f'Đo theo mặt bằng X/Z. Số tâm khối trong đa giác trùng vùng mini boss hoặc Guardian là {overlap}. Có {len(near)} bãi có cạnh cách tâm thành dưới 165 khối. Khoảng cách cạnh nhỏ nhất {min(d["edge"] for d in records):.3f} khối. Chưa đo cao độ, nền, khoảng trống model và đường đi trong Minecraft.','',
     'Cột tâm hiện tại dùng tâm khối X+0,5 và Z+0,5. Dấu gạch ngang chỉ ngoài bãi. Tỷ lệ khớp tính trên các tâm khối bên trong đa giác V4. Cấp hiện tại đo tại mốc gốc của đúng số bãi, kể cả khi tâm mới nằm ngoài bãi cũ. Đã kiểm đủ bốn loài thường và một tinh anh mỗi bãi.','']
for d in records:
    if d['zone']==1:
        out+=['## Tầng '+str(d['floor']),'','| Bãi V4 | Tâm X,Z | Cách thành tới mép | Tâm hiện tại | Diện tích khớp | Cấp V4 | Thường hiện tại | Tinh anh hiện tại |','|---|---|---:|---:|---:|---|---|---|']
    out.append(f"| {d['zone']}. {d['name']} | {d['center'][0]}, {d['center'][1]} | {d['edge']:.2f} | {d['currentZone'] or '—'} | {d['matching']*100/d['blocks']:.1f}% | {d['level']} | {d['normal']} | {d['rare']} |")
    if d['zone']==6:out.append('')
out+=['## Nguồn đo','',f"- {src.name} · SHA-256 `{sha(src)}`",f"- JAR sandbox · SHA-256 `{sha(jar)}`",'- [Dữ liệu hình học và số đếm](v4-survey.json) · [Trích xuất](../../tools/m4/v4_survey.py) · [Đo trên lớp Java](../../tools/m4/V4Survey.java)','',
      'Đây là phép đối chiếu offline với cấu hình mặc định. Bản đề xuất chưa bật trong game. Không dùng nội dung HTML làm cấu hình máy chủ.']
for file,value in [('V4_SURVEY.md','\n'.join(out)),('v4-survey.json',json.dumps(records,ensure_ascii=False,indent=2))]:
    (root/'review/m4'/file).write_text(value+'\n',encoding='utf8')
