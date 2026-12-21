"""Cross-check the delivered builder archive with Core output and the previous grade grid."""
from pathlib import Path
import json, csv, io, zipfile, hashlib, subprocess, os, collections
from portal_check import require
root=Path(__file__).resolve().parents[2]
sandbox=root/'.runtime_sandbox'
base=sandbox/'m4_spawnfit'
docs=root/'review/m4'
job=sandbox/'m4_kitprofile2'
jar=job/'target/AshenRPG.jar'
libs=job/'kitprofile/server/libraries'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
require(digest(jar)=='63766496f22fa0909ad41a74b3fb9e9f2350b530b2cfb779df59e3ed02aabb7e','candidate')
cp=os.pathsep.join(map(str,[jar,libs/'com/google/code/gson/gson/2.11.0/gson-2.11.0.jar',libs/'org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar']))
def core(name):return subprocess.check_output(['java','-cp',cp,root/'tools/m4'/name,docs/'terrain-v4'],text=True)
dimensions=core('SpawnDimensions.java').splitlines()
rings=json.JSONDecoder().raw_decode((docs/'FARM_ROUTE_V4.html').read_text(encoding='utf8').split('const spans=',1)[1])[0]
require(rings==json.loads(core('HuntCells.java')),'zone spans')
archive=docs/'M4-Seven-Floors-Grades.zip'
old=base/archive.name
intermediate=base/'before_edges'/archive.name
require(digest(intermediate)=='1328a36fe66721b39eed860662258f80ad87cad93c8ba51631afbdb60ca6e194','previous margins')
require(digest(old)=='564ba1a39bde107ccbb050bdd81b276a12d51829ea36b783dbf6742dab9bffa2','previous')
results=json.loads((docs/'grade-check.json').read_bytes())
require(results['zip_sha256']==digest(archive),'manifest')
def cells(z,w):
    table={}
    for r in csv.DictReader(io.StringIO(z.read(w+'-grades.csv').decode())):
        for x in range(int(r['x_start']),int(r['x_end'])+1):
            table[x,int(r['z'])]=(int(r['air_to']),r['feet_y'],r['top_block_y'],r['air_from'],r['support'],r['gold_block'],r['crying_obsidian'])
    return table
with zipfile.ZipFile(archive) as z,zipfile.ZipFile(old) as prior,zipfile.ZipFile(intermediate) as mid:
    require(not z.testzip(),'zip')
    for n in ['portal-columns.csv','npc-routes.csv','DAWNWATCH_ROUTES.html']:require(z.read(n)==prior.read(n),n)
    rows=list(csv.DictReader(io.StringIO(z.read('spawn-sites.csv').decode())))
    require(len(rows)==210 and [' '.join(r[k] for k in ('world','zone','mob','width','air')) for r in rows]==dimensions,'roster')
    require(len(set(r['mob'] for r in rows))==126,'species')
    changed,extensions={},{}
    oldRows=list(csv.DictReader(io.StringIO(mid.read('spawn-sites.csv').decode())))
    require(len(oldRows)==len(rows),'previous row count')
    for before,after in zip(oldRows,rows):
        require(all(before[k]==after[k] for k in before if k!='fits' and not k.startswith('example_')),'roster changed')
        require(int(before['fits'])<=int(after['fits']) and after['fits']==after['ring_columns'],'fit coverage')
    for index,f in enumerate(results['design']):
        w=f['world']
        a,b=cells(prior,w),cells(z,w)
        m=cells(mid,w)
        require(a.keys()==m.keys() and a.keys()<=b.keys() and len(b)==f['columns'],'footprint')
        extensions[w]=len(b)-len(a)
        require(all(m[k][1:]==b[k][1:] and m[k][0]<=b[k][0] for k in m),'old clearance')
        edges=b.keys()-a.keys()
        require(all(b[k][1]==b[k][3] and int(b[k][2])+1==int(b[k][1]) and b[k][4:]==('0','0','0') for k in edges),'unexpected marker or terrain support')
        for number in range(1,7):
            group=[r for r in rows if r['world']==w and int(r['zone'])==number]
            require(len(group)==5,'five species')
            radius=max(int(r['width']) for r in group)//2
            height=max(int(r['air']) for r in group)
            x0,z0=int(group[0]['center_x']),int(group[0]['center_z'])
            sites=0
            for v,left,right in rings[index*6+number-1]:
                for x in range(left,right+1):
                    if not 324<=(x-x0)**2+(v-z0)**2<=1936:continue
                    sites+=1
                    y=b[x,v][1]
                    for i in range(x-radius,x+radius+1):
                        for j in range(v-radius,v+radius+1):
                            top,foot,*_=b[i,j]
                            require(foot==y and top>=int(y)+height-1,'flat and clear')
                            edges.discard((i,j))
            require(sites==int(group[0]['ring_columns']),'independent ring count')
        require(not edges,'extra cells outside host margins')
        require(all(t[1:]==b[k][1:] and b[k][0]-t[0] in (0,1) for k,t in a.items()),'changes')
        changed[w]=sum(b[k]!=v for k,v in a.items())
        for r in rows:
            if r['world']!=w:continue
            x,y,v=(int(r['example_'+k]) for k in 'xyz')
            d=int(r['width'])//2
            require(324<=(x-int(r['center_x']))**2+(v-int(r['center_z']))**2<=1936,'ring')
            for i in range(x-d,x+d+1):
                for j in range(v-d,v+d+1):
                    air,h,*_=b[i,j]
                    require(int(h)==y and air>=y+int(r['air'])-1,'example')
stopped=json.loads((base/'stopped.json').read_text(encoding='utf-8-sig'))
print(json.dumps(dict(jar=digest(jar),archive=digest(archive),previous=digest(old),raised=changed,
      beforeEdges=digest(intermediate),extensions=extensions,priorMisses=sum(int(r['ring_columns'])-int(r['fits']) for r in oldRows),
      cases=len(rows),species=len(set(r['mob'] for r in rows)),ringColumns=sum(z['columns'] for f in results['design'] for z in f['spawn']),
      minimum=min(int(r['fits']) for r in rows),stoppedCopy='m4_dawnroads2/dawnroads/server',
      stoppedStatuses={w:[r['status'] for r in rlist] for w,rlist in stopped.items()}),indent=2))
