"""Build a standalone field manual with only the native cuboids and atlas for each mob."""
from pathlib import Path
import hashlib,json,yaml,zipfile,subprocess,sys,base64,struct

root=Path(__file__).resolve().parents[2]
base=root/'.runtime_sandbox/m4_flanks'
out=root/'.runtime_sandbox/m4_fieldguide'
out.mkdir(exist_ok=True)
jar=base/'target/AshenRPG.jar'
server=base/'awakening/server'
def require(condition,label):
    if not condition:raise ValueError(label)
digest=hashlib.sha256(jar.read_bytes()).hexdigest()
require(digest=='11e16d8fad244cad467780e868d5fa7f01e618dc4596b837e5b3db2a9531f8a4','Wrong JAR')
observed=json.loads((root/'review/m4/awakening-paper.json').read_text(encoding='utf-8-sig'))
require(observed['hashes']['.runtime_sandbox/m4_flanks/target/AshenRPG.jar']==digest,'Wrong trial')
first,second=observed['runs']
require(first['sites']==second['sites'] and len(first['sites'])==35,'Incomplete roster measurements')
classes=out/'classes'
classes.mkdir(exist_ok=True)
libs=server/'libraries'
cp=';'.join(map(str,[jar,libs/'com/google/code/gson/gson/2.11.0/gson-2.11.0.jar',libs/'org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar']))
subprocess.run(['javac','-proc:none','-encoding','UTF-8','-cp',cp,'-d',classes,root/'tools/m4/FieldGuide.java'],check=True)
subprocess.run(['java','-cp',str(classes)+';'+cp,'com.ashenrealms.rpg.world.valthera.FieldGuide',out/'rolls.json',root/'review/m4/terrain-v4'],check=True)
data=json.loads((out/'rolls.json').read_text(encoding='utf8'))
with zipfile.ZipFile(jar) as z:
    atlas=yaml.safe_load(z.read('config/hunting_atlas.yml'))
    manifest=z.read('config/mob_models.sha256').decode().splitlines()
require(len(manifest)==len(data)==161,'roster')
models=server/'plugins/BetterModel/models'
seen=set()
count=0
for row in manifest:
    floor,key,sha=row.split()
    d=data[key]
    require(key not in seen and int(floor)==d['floor'] and d['mob']['id']==key,key)
    seen.add(key)
    area=atlas['world_0'+floor]
    if key==area['guardian']:
        group=[r for r in first['sites'] if r[0]==floor]
        require([r[1] for r in group]==list('12345') and int(group[0][3])==d['mob']['hp']
                and float(group[0][4])==d['mob']['damage'],key)
        d['party']=[[int(r[3]),round(float(r[4]),2),int(r[5])] for r in group]
        require(all(r[2] in d['timing'] for r in group),key)
    d['sites']=[p['name'] for p in d['patches']]
    if key==area['guardian'] or key in area['lairs']:
        d['sites']=['Sân XYZ · '+', '.join(map(str,area['lairs'].get(key,area['arena'])))]
    require(d['sites'],key)
    raw=(models/(key+'.bbmodel')).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==sha,key)
    m=json.loads(raw)
    require('rotation' not in str(m['outliner']) and len(m['textures'])==1,key)
    d['png']=m['textures'][0]['source']
    require(d['png'].startswith('data:image/png;base64,') and struct.unpack('>II',base64.b64decode(d['png'].split(',')[1])[16:24])==(128,128),key)
    pivots,ids,paths=[],{},{}
    def visit(nodes,path):
        for node in nodes:
            if isinstance(node,str):
                require(node not in paths,key)
                paths[node]=path
            else:
                i=len(pivots)
                ids[node['uuid']]=i
                pivots.append(node['origin'])
                visit(node['children'],[i]+path)
    visit(m['outliner'],[])
    d['pivots']=pivots
    d['paths']=[paths[e['uuid']] for e in m['elements']]
    d['clips']=[]
    for a in m['animations']:
        tracks=[]
        require(a['snapping']==24 and a['length']>0,key)
        for uid,bone in a['animators'].items():
            for channel in ('rotation','position'):
                frames=[]
                for k in bone['keyframes']:
                    require(k['channel'] in ('rotation','position') and k['interpolation'] in ('linear','catmullrom'),key)
                    if channel==k['channel']:
                        frames.append([k['time'],*[float(k['data_points'][0][axis]) for axis in 'xyz'],int(k['interpolation']=='catmullrom')])
                if frames:
                    frames.sort()
                    require(all(l[0]<r[0] for l,r in zip(frames,frames[1:])),key)
                    tracks.append([ids[uid],int(channel=='position'),frames])
        if not tracks:print('EMPTY',key,a['name'])
        d['clips'].append([a['name'],a['length'],a['loop'],tracks])
    lengths={c[0]:c[1]*20 for c in d['clips']}
    for clip,move in d['timing'].items():
        hits=move['area']['hits']
        releases=[move['windup']+i*move['active']//hits for i in range(hits)]
        require(releases[-1]<lengths[clip],(key,clip,releases,lengths[clip]))
        move['release']=releases
    d['blocks']=[]
    for el in m['elements']:
        faces=el['faces']
        require(el['type']=='cube' and all(f['texture']==0 and not f.get('rotation') for f in faces.values()),key)
        d['blocks'].append([el['from'],el['to'],el['origin'],el.get('rotation',[0,0,0]),*[faces[k]['uv'] for k in ('north','east','south','west','up','down')]])
    for factors in d['factors'].values():
        require(len(factors)==50,key)
        for factor in factors:
            items=d['rewards'][str(factor)]['items']
            require(len(items)==3 and all(0<=p<=100 and 1<=l<=h for p,l,h in items.values()),key)
            count+=1
page=(root/'tools/m4/field_guide.html').read_text(encoding='utf8').replace('@@HASH@@',digest).replace('@@DATA@@',json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
page=page.replace('@@MOTION@@',(root/'tools/m4/motion.js').read_text(encoding='utf8'))
target=root/'review/m4/FIELD_GUIDE.html'
if sys.argv[1:]==['--write']:target.write_bytes(page.encode())
else:require(not sys.argv[1:] and target.read_text(encoding='utf8')==page,'stale guide')
print(len(seen),'species,',count,'level combinations,',len(page),'characters')
