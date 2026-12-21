"""Match every material destination observed on Paper to an actual two-way walk on the V5 save."""
from walk_roads import reader,walk,book,BASE,CLEAR
from pathlib import Path
from hashlib import sha256
import json
assert __debug__
def digest(p):return sha256(p.read_bytes()).hexdigest()
report=Path('review/m4')
summit=Path('review/m5/summit05')
data=json.loads((report/'forge-route-paper.json').read_bytes())
paper=json.loads((summit/'paper.json').read_bytes())
root=(Path('.runtime_sandbox')/paper['server']).resolve(strict=True)
assert root.parent==Path('.runtime_sandbox').resolve(strict=True) and root.name=='m4_summit05'
for file,h in paper['files'].items():
    if file.endswith(('.tsv','.log')):assert digest(root/file)==h
for logfile in ['first.log','restart.log']:
    txt=(root/logfile).read_text(errors='replace')
    assert 'All dimensions are saved' in txt and txt.count('summit-ok ')==2
rows={}
for d in book():
    world=d['world']
    raw=reader(root/'server'/world)
    lane={}
    if d['floor']>=6:
        for line in (root/'server'/(world+'.tsv')).read_text().splitlines():
            x,y,z,mat,h=line.split()
            if int(h)<2:continue
            p=int(x),int(y),int(z)
            assert raw(*p)=='minecraft:'+mat.lower()
            if raw(*p) not in BASE:lane[p]=mat
    bx,by,bz=d['back']
    def get(x,y,z):
        if abs(x-bx)<=1 and abs(z-bz)<=1 and y==by:return 'portal'
        if (x,y,z) in lane:return 'minecraft:stone'
        return raw(x,y,z)
    for i in range(1,7):
        key=world+'/'+str(i)
        if key not in data['roadSamples']:continue
        z=d['zones'][i-1]
        points=d['paths']['0-'+str(i)]
        assert points[-1]==z['gate']
        result=walk(get,d['city'],points+[z['center']],d['city'][1])
        if result['status']!='WITNESS':
            print(key,result,flush=True)
            continue
        path=result['path']
        for (x,y,k),(u,v,l) in zip(path,path[1:]):
            assert abs(x-u)+abs(k-l)==1 and abs(y-v)<=1
            if y!=v:assert get(*((x,y+2,k) if y<v else (u,v+2,l))) in CLEAR
        assert list(path[-1][::2])==z['center']
        gate=next(n for n,p in enumerate(path) if list(p[::2])==z['gate'])
        rows[key]=dict(gateSteps=gate,centerSteps=result['steps'],rises=result['rises'],
            hash=sha256(json.dumps(path,separators=(',',':')).encode()).hexdigest())
    print(world,len(rows),flush=True)
assert set(rows)==set(data['roadSamples'])
output=dict(scope='Offline on saved V5 blocks. City to gate to centre and back. No client or mob movement.',
    paper=digest(summit/'paper.json'),hints=digest(report/'forge-route-paper.json'),paths=rows)
dest=report/'forge-walk-v5.json'
if dest.exists():assert output==json.loads(dest.read_bytes())
else:
    with dest.open('x') as f:json.dump(output,f,indent=2)
print(len(rows),sum(r['centerSteps'] for r in rows.values()))
