"""Build the seven-world region edition against the checked terrain archives."""
from heritage_zip import assemble, read, digest, refs, scheme, ROOT, ZipFile, ZIP_DEFLATED
from sylvan_verify import source, reader, book, walk, BASE
from summit_walk import check
import json,sys,hashlib
from pathlib import Path

def routes(n,root):
    d=source(n)
    # Full solid paving in the Dawnwatch courtyard and its adjoining streets.
    BASE.update({'minecraft:polished_diorite','minecraft:waxed_cut_copper'})
    layout=book()[n-1]
    raw=reader(root/d['world'])
    bx,by,bz=d['back']
    def at(x,y,z):return 'portal' if abs(x-bx)<=1 and abs(z-bz)<=1 and y==by else raw(x,y,z)
    feet=d['city'][1]
    ends=[d['city']]+[[a['gate'][0],feet,a['gate'][1]] for a in d['zones']]+[a['stand'] for a in d['minis']]+[d['guardian']['rally']]
    result={}
    def trace(k,start,pts,ey,f=at):
        row=walk(f,start,pts,ey)
        assert row['status']=='WITNESS',(n,k,row)
        result[k]=dict(steps=row['steps'],sha=digest(json.dumps(row['path']).encode()))
    for name,pts in layout['paths'].items():
        i,j=map(int,name.split('-'))
        x,z=d['zones'][i-1]['center'] if i else d['city'][::2]
        trace(name,[x,feet,z],pts,ends[j][1])
    assert len(result)==65
    trace('back',d['city'],layout['roads_xz'][26] if n==1 else d['roads_xz'][-1],by,raw)
    for a in d['npc']:trace(a['id'],d['city'],a['via'],feet)
    for a in d['zones']:trace(a['name'],[a['gate'][0],feet,a['gate'][1]],[a['gate'],a['center']],feet)
    return result

def inspect(n,root):
    d=source(n)
    raw=reader(root/d['world'])
    for x,y,z,m in refs(n):assert raw(x,y,z)=='minecraft:'+m
    h=check(n,root)
    r=routes(n,root)
    print(n,len(r),[t['steps'] for t in h],flush=True)
    return dict(quest=h,walks=r)

def build(base):
    base.mkdir(exist_ok=False)
    rows=[]
    for n,row in enumerate(read(ROOT/'seven.json'),1):
        d=source(n)
        archive=(ROOT/row['evidence']).parent/(d['name']+'-Regions.zip')
        assert digest(archive.read_bytes())==row['regions_sha256']
        exceptions=[]
        if n<=4:
            assemble(n,base)
            _,_,delta,exceptions,*_=scheme(n)
            assert [(x,y,z,m.split('[')[0]) for x,y,z,m in exceptions]==(refs(n)[:1] if n in (1,3,4) else [])
            secured={(x,z):h for z,a,b,h,_,_ in d['cross_sections'] for x in range(a,b+1)}
            for (x,y,z),m in delta.items():
                if secured.get((x,z))==y+1:assert m!='air'
        files={}
        with ZipFile(archive) as src:
            assert len(src.namelist())==36
            for key in src.namelist():
                assert key.startswith(d['world']+'/region/') and len(Path(key).parts)==3 and key.endswith('.mca')
                if not (base/key).exists():src.extract(key,base)
                files[key]=digest((base/key).read_bytes())
        rows.append(dict(floor=n,world=d['world'],original=row['regions_sha256'],files=files,exceptions=exceptions,sites=refs(n),**inspect(n,base)))
    assert len(rows)==7 and sum(len(q['sites']) for q in rows)==19
    with (base/'manifest.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=2)
if __name__=='__main__':
    assert __debug__
    build(Path(sys.argv[1]).resolve())
