"""Sponge v3 tiles. Zero relative offset, explicit southwest-independent minimum XYZ."""
import sys,struct,gzip,json,hashlib
from pathlib import Path
import numpy as np
from clearance import load,check
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from portal_check import Nbt

def tag(code,name,data):
    return struct.pack('>BH',code,len(name))+name.encode('ascii')+data
def compound(name,*items):return tag(10,name,b''.join(items)+b'\0')
def number(name,v):return tag(3,name,struct.pack('>i',v))
def ints(name,vec):return tag(11,name,struct.pack('>4i',3,*vec))
def make(tile,palette,xyz):
    h,d,w=tile.shape
    ids=np.flatnonzero(np.bincount(tile.ravel()))
    lut=np.zeros(len(palette),dtype='u1')
    lut[ids]=np.arange(len(ids))
    inverse=lut[tile]
    assert len(ids)<=128, "use multi-byte varints for larger palettes"
    states=[number('minecraft:'+palette[v],k) for k,v in enumerate(ids)]
    data=inverse.astype('u1').tobytes()
    entities=[]
    for idx in ids:
        m=palette[idx].split('[')[0]
        if m not in ('bell','lectern','chiseled_bookshelf','beacon'):continue
        name=('minecraft:'+m).encode()
        for dy,dz,dx in np.argwhere(tile==idx):
            entities.append(ints('Pos',(dx,dy,dz))+tag(8,'Id',struct.pack('>H',len(name))+name)+compound('Data')+b'\0')
    extra=tag(9,'BlockEntities',struct.pack('>Bi',10,len(entities))+b''.join(entities)) if entities else b''
    entry=compound('Schematic',number('Version',3),number('DataVersion',4189),
        *(tag(2,n,struct.pack('>h',v)) for n,v in zip(('Width','Height','Length'),(w,h,d))),
        ints('Offset',(0,0,0)),compound('Metadata',compound('WorldEdit',ints('Origin',xyz))),
        compound('Blocks',compound('Palette',*states),tag(7,'Data',struct.pack('>i',len(data))+data),extra))
    return gzip.compress(compound('',entry),compresslevel=6,mtime=0)
def verify(path,tile,palette,xyz):
    body=Nbt(gzip.decompress(path.read_bytes())).root()['Schematic']
    assert (body['Version'],body['DataVersion'])==(3,4189)
    assert (body['Height'],body['Length'],body['Width'])==tile.shape
    assert struct.unpack('>iii',body['Metadata']['WorldEdit']['Origin'])==xyz
    assert struct.unpack('>iii',body['Offset'])==(0,0,0)
    states=body['Blocks']['Palette']
    mapping=np.zeros(len(states),dtype=np.uint16)
    for state,i in states.items():mapping[i]=palette.index(state.removeprefix('minecraft:'))
    values=np.frombuffer(body['Blocks']['Data'],dtype='u1')
    assert np.array_equal(mapping[values].reshape(tile.shape),tile)
def export(folder,out,floor=1):
    world=json.loads(Path("review/m4/grade-book.json").read_bytes())["floors"][floor-1]["world"]
    prefix=world.split("_",2)[-1]
    cells=check(folder,floor)
    (x,y,z),blocks,palette=load(folder)
    h,d,w=blocks.shape
    out.mkdir(parents=True,exist_ok=False)
    tiles=[]
    step=112
    for j in range(0,d,step):
        for i in range(0,w,step):
            tile=blocks[:,j:j+step,i:i+step]
            path=out/f'{prefix}_{i//step:02d}_{j//step:02d}.schem'
            xyz=(x+i,y,z+j)
            data=make(tile,palette,xyz)
            path.write_bytes(data)
            verify(path,tile,palette,xyz)
            tiles.append(dict(file=path.name,min_xyz=xyz,size_xyz=[tile.shape[2],tile.shape[0],tile.shape[1]],sha256=hashlib.sha256(data).hexdigest()))
    assert sum(np.prod(t['size_xyz']) for t in tiles)==blocks.size
    manifest=dict(world=world,region='design frame' if w==2500 else 'district prototype',grade_cells=cells,
        voxel_count=blocks.size,non_air=int(np.count_nonzero(blocks)),tiles=tiles)
    (out/'tiles.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print(len(tiles),'tiles checked',blocks.size,'voxels')
if __name__=='__main__':export(Path(sys.argv[1]),Path(sys.argv[2]))
