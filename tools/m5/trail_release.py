"""Validate V5 against Arrival's archived chunks before adding any new blocks."""
from trail_edition import *
from pathlib import Path
import shutil
out=ROOT/'summit05'
archive=out/'Ashen-9-worlds-Summit.zip'
parent=ROOT/'arrival01'
def export():
    original=parent/'Ashen-9-worlds-Arrival.zip'
    old=read(parent/'manifest.json')
    assert digest(original.read_bytes())==old['sha256']
    result=dict(parent=old['sha256'],floors={},files={})
    out.mkdir(exist_ok=True)
    patches=defaultdict(dict)
    with tempfile.TemporaryDirectory(dir='.runtime_sandbox') as tmp,ZipFile(original) as src:
        for n in [6,7]:
            d,v,copy,p,delta,sites=layer(n)
            world=d['world']
            chunks=sorted({(i//16,j//16) for i,h,j in delta})
            encode(n,v,p)
            before={(i,j):av.chunk(i,j) for i,j in chunks}
            encode(n,copy,p)
            for i,j in chunks:
                name=world+f'/region/r.{i//32}.{j//32}.mca'
                patches[name][i%32+32*(j%32)]=before[i,j],av.chunk(i,j)
            for name in patches:
                if name.startswith(world+'/'):
                    file=Path(tmp)/name
                    file.parent.mkdir(parents=True,exist_ok=True)
                    file.write_bytes(rewrite(src.read(name),patches[name]))
            raw=reader(Path(tmp)/world)
            for pos,m in delta.items():assert raw(*pos)=='minecraft:'+m,(pos,m,raw(*pos))
            count=0
            active=set(chunks)
            for j,l,r,h,k,m in d['cross_sections']:
                for i in range(l,r+1):
                    if (i//16,j//16) not in active:continue
                    assert raw(i,h-1,j)=='minecraft:'+p[copy[h-43,j+1250,i+1250]] and raw(i,h-1,j) not in ('minecraft:air','minecraft:water')
                    assert all(raw(i,t,j)=='minecraft:air' for t in range(h,h+k))
                    count+=1
            feet=d['city'][1]
            assert all(raw(i,h-1,j)!='minecraft:air' for i,h,j in delta if h==feet)
            result['floors'][n]=dict(world=world,sites=sites,changed=len(delta),chunks=len(chunks),clear=count)
            print(result['floors'][n],flush=True)
        assert patches.keys()<=set(src.namelist()) and len(src.namelist())==260
        candidate=Path(tmp)/archive.name
        with ZipFile(candidate,'x',ZIP_DEFLATED,compresslevel=2) as dst:
            for name in src.namelist():
                body=src.read(name)
                assert digest(body)==old['files'][name]
                if name in patches:body=(Path(tmp)/name).read_bytes()
                dst.writestr(name,body)
                result['files'][name]=digest(body)
        with ZipFile(candidate) as check:
            assert {name:digest(check.read(name)) for name in check.namelist()}==result['files']
        result['sha256']=digest(candidate.read_bytes())
        assert not archive.exists()
        candidate.rename(archive)
        (out/'manifest.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':export()
