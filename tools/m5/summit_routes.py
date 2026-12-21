"""Prove actual two-way paths on the saved V5 worlds. No Paper process or world writes."""
from sylvan_verify import source, reader, walk, BASE, book, Path, json, hashlib
from collections import Counter

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def inspect(n,root,tracks):
    d=source(n)
    world=d['world']
    raw=reader(root/'server'/world)
    lanes={}
    extra=Counter()
    for line in (root/'server'/(world+'.tsv')).read_text().splitlines():
        x,y,z,mat,h=line.split()
        if int(h)<2:continue
        p=int(x),int(y),int(z)
        assert raw(*p)=='minecraft:'+mat.lower()
        assert all(raw(p[0],p[1]+j,p[2])=='minecraft:air' for j in range(1,int(h)+1))
        if raw(*p) not in BASE:
            extra[mat]+=1
            lanes[p]=mat
    assert extra
    def surface(x,y,z):
        # Only positions verified full-height and non-passable in BOTH saved Paper runs.
        if (x,y,z) in lanes:return 'minecraft:stone'
        return raw(x,y,z)
    bx,by,bz=d['back']
    def at(x,y,z):
        if y==by and abs(x-bx)<=1 and abs(z-bz)<=1:return 'portal'
        return surface(x,y,z)
    rows={}
    touched=set()
    paths={}
    def trace(key,start,points,end_y,get=at):
        a=walk(get,start,points,end_y)
        assert a['status']=='WITNESS',(n,key,a)
        path=a['path']
        paths[key]=path
        # Validate this exact path backwards, including headroom on upward steps.
        for (x,y,z),(i,j,k) in zip(path,path[1:]):
            assert abs(x-i)+abs(z-k)==1 and abs(y-j)<=1
            if y!=j:assert get(*( (x,y+2,z) if y<j else (i,j+2,k) ))=='minecraft:air'
        marks=[(x,y-1,z) for x,y,z in path if (x,y-1,z) in lanes]
        touched.update(marks)
        rows[key]=dict(start=list(start),end=list(path[-1]),steps=a['steps'],rises=a['rises'],drops=sum(a[1]>b[1] for a,b in zip(path,path[1:])),extra=len(marks),sha256=hashlib.sha256(json.dumps(path,separators=(',',':')).encode()).hexdigest())
    feet=d['city'][1]
    book_paths=book()[n-1]['paths']
    for key,points in book_paths.items():
        i,j=map(int,key.split('-'))
        x,z=d['zones'][i-1]['center'] if i else d['city'][::2]
        trace(key,[x,feet,z],points,d['guardian']['rally'][1] if j==11 else feet)
    assert len(rows)==65
    for q in d['zones']:trace(q['name'],[q['gate'][0],feet,q['gate'][1]],[q['gate'],q['center']],feet)
    for q in d['npc']:trace(q['id'],d['city'],q['via'],feet)
    trace('return',d['city'],d['roads_xz'][-1],feet,surface)
    assert touched and len(rows)==72+len(d['npc'])
    def encode(path):
        return [path[0],''.join('NESWnesw0123'[[(0,-1),(1,0),(0,1),(-1,0)].index((i-x,k-z))+4*((j-y)%3)] for (x,y,z),(i,j,k) in zip(path,path[1:]))]
    for key in book_paths:tracks[key]=encode(paths[key])
    for i in range(1,11):
        home=paths[f'0-{i}'][::-1]
        if i<=6:
            branch=paths[d['zones'][i-1]['name']][::-1]
            assert tuple(branch[-1])==tuple(home[0])
            home=branch[:-1]+home
        assert tuple(home[-1])==tuple(paths['0-11'][0])
        tracks[f'{i}-0']=encode(home)
        tracks[f'{i}-11']=encode(home+paths['0-11'][1:])
    print(world,len(rows),len(touched),sum(v['steps'] for v in rows.values()),flush=True)
    return dict(world=world,checked=extra,used=Counter(lanes[p] for p in touched),routes=rows)

if __name__=='__main__':
    assert __debug__
    dst=Path('review/m5/summit05')
    paper=json.loads((dst/'paper.json').read_bytes())
    root=(Path('.runtime_sandbox')/paper['server']).resolve(strict=True)
    for p,h in paper['files'].items():
        if p.endswith(('.tsv','.log')):assert sha(root/p)==h
    for name in ['first.log','restart.log']:
        log=(root/name).read_text(errors='replace')
        assert 'All dimensions are saved' in log
        for v in paper['firstAndRestart'].values():
            assert log.count('summit-ok {world} {chunks} {changed} {clear}'.format(**v))==1
    tracks=[{},{}]
    result=dict(paper=sha(dst/'paper.json'),floors=[inspect(n,root,tracks[n-6]) for n in (6,7)])
    output=dst/'routes.json'
    if output.exists():assert json.loads(output.read_bytes())==result
    else:
        with output.open('x',encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    atlas=[]
    for n,t in enumerate(tracks,6):
        d=source(n)
        assert len(t)==85
        labels=['Thành']+[f"{q['name']} · Lv {q['low']}"+(f"–{q['high']}" if q['low']!=q['high'] else '') for q in d['zones']]+[q['name'] for q in d['minis']]+[d['guardian']['name']]
        pins=[d['city'][::2]]+[q['gate'] for q in d['zones']]+[q['stand'][::2] for q in d['minis']]+[d['guardian']['rally'][::2]]
        atlas.append(dict(tracks=t,labels=labels,pins=pins,border=d['border_xz'],roads=d['roads_xz'],zones=[q['polygon'] for q in d['zones']]))
    html=Path('tools/m5/summit_routes.html').read_text('utf8')
    (dst/'walk.html').write_text(html.replace('/*ROUTES*/',json.dumps(atlas,separators=(',',':'),ensure_ascii=False)),encoding='utf8')
