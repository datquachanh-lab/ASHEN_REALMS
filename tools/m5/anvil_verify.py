"""Read every section in the design volume using M4's independent region reader."""
import sys,json,hashlib,zipfile
from pathlib import Path
import numpy as np
from clearance import load
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from portal_check import read_chunk

def parse(s):
    name,_,details=s.partition('[')
    props={} if not details else dict(item.split('=') for item in details[:-1].split(','))
    return 'minecraft:'+name,tuple(sorted(props.items()))

def verify(folder):
    world,=[f for f in (folder/'anvil').glob('floor_*') if f.is_dir()]
    title=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][int(world.name.split('_')[1])-1]['name']
    (x,y,z),v,palette=load(folder)
    table={parse(s):i for i,s in enumerate(palette)}
    positions=chunks=0
    for cz in range(-79,79):
        for cx in range(-79,79):
            columns=read_chunk(world,cx,cz)
            assert set(columns)==set(range(-4,20))
            chunks+=1
            for sy in range(2,10):
                entry=columns[sy]
                ids=np.array([table[s['Name'],tuple(sorted(s.get('Properties',{}).items()))] for s in entry['palette']],dtype='u1')
                if len(ids)==1:part=np.broadcast_to(ids[0],(16,16,16))
                else:
                    bits=max(4,(len(ids)-1).bit_length())
                    per=64//bits
                    words=np.frombuffer(entry['data'],dtype='>u8')
                    indexes=(words[:,None]>>(np.arange(per,dtype='u8')*bits))&((1<<bits)-1)
                    part=ids[indexes.ravel()[:4096]].reshape(16,16,16)
                i,j,k=cx*16,cz*16,sy*16
                a,b,c=max(i,x),max(j,z),max(k,y)
                m,n=min(i+16,1250),min(j+16,1250)
                crop=part[c-k:,b-j:n-j,a-i:m-i]
                original=v[c-y:k+16-y,b-z:n-z,a-x:m-x]
                assert np.array_equal(crop,original),(cx,cz,sy)
                positions+=crop.size
    assert positions==v.size and chunks==24964
    output=folder/'anvil'/f'{title}-Regions.zip'
    metadata={'chunks':chunks,'positions':positions,'regions':{}}
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as arc:
        for file in sorted((world/'region').glob('*.mca')):
            key=file.relative_to(world.parent).as_posix()
            metadata['regions'][key]=hashlib.sha256(file.read_bytes()).hexdigest()
            arc.write(file,key)
    assert len(metadata['regions'])==36
    with zipfile.ZipFile(output) as arc:
        assert all(hashlib.sha256(arc.read(k)).hexdigest()==v for k,v in metadata['regions'].items())
    metadata['zip_sha256']=hashlib.sha256(output.read_bytes()).hexdigest()
    (folder/'anvil/verified.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
    print(chunks,positions,metadata['zip_sha256'])
if __name__=='__main__':verify(Path(sys.argv[1]).resolve(strict=True))
