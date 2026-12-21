"""Only rebuild chunks whose pristine input exactly matches the verified archive."""
from heritage_build import *
from heapq import heappop,heappush
def encode(n,v,pal):
    av.index=n
    av.x=av.z=-1250
    av.w=2500
    av.pal=pal
    av.v=v
    av.keys=[av.state(p) for p in pal+['bedrock']]
    av.rock=pal.index('stone');av.water=pal.index('water')
    av.banners=[i for i,m in enumerate(pal) if m.startswith(('cyan_wall_banner','red_banner'))]
    av.functional={i:m.split('[')[0] for i,m in enumerate(pal) if m.split('[')[0] in ('bell','lectern','beacon','chiseled_bookshelf')}
    av.single.cache_clear()
    bottom=np.full((16,16,16),av.rock,dtype='u1')
    bottom[0]=len(pal)
    av.base=av.compress(bottom)

def rewrite(raw,updates):
    offsets=struct.unpack_from('>1024I',raw)
    buf=bytearray(raw[:8192])
    for k,p in enumerate(offsets):
        if not p:continue
        start=(p>>8)*4096
        piece=raw[start:start+(p%256)*4096]
        if k in updates:
            before,after=updates[k]
            length,mode=struct.unpack_from('>IB',piece)
            assert mode==2 and zlib.decompress(before)==zlib.decompress(piece[5:4+length]),('original chunk',k)
            piece=struct.pack('>IB',len(after)+1,2)+after
            piece+=bytes(-len(piece)%4096)
        assert len(piece)%4096==0 and len(piece)//4096<256
        struct.pack_into('>I',buf,k*4,len(buf)//4096*256+len(piece)//4096)
        buf.extend(piece)
    assert all(offsets[k] for k in updates)
    return buf

def assemble(n,out):
    d,sites,delta,conflict,v,pal=scheme(n)
    row=read(ROOT/'seven.json')[n-1]
    src=ROOT/row['evidence']
    original=src.parent/(d['name']+'-Regions.zip')
    assert digest(original.read_bytes())==row['regions_sha256'] and row['world']==d['world']
    world=out/d['world']
    (world/'region').mkdir(parents=True,exist_ok=False)
    chunks=sorted({(x//16,z//16) for x,y,z in delta})
    encode(n,v,pal)
    before={(i,j):av.chunk(i,j) for i,j in chunks}
    copy=np.memmap(v.filename,dtype='>u2',offset=24,mode='c',shape=v.shape)
    palette=pal+sorted(set(delta.values())-set(pal))
    for (x,y,z),m in delta.items():copy[y-42,z+1250,x+1250]=palette.index(m)
    encode(n,copy,palette)
    updates=defaultdict(dict)
    for i,j in chunks:
        key=d['world']+f'/region/r.{i//32}.{j//32}.mca'
        updates[key][i%32+32*(j%32)]=(before[i,j],av.chunk(i,j))
    with ZipFile(original) as source:
        assert updates.keys()<=set(source.namelist())
        for key in updates:
            buf=rewrite(source.read(key),updates[key])
            (out/key).write_bytes(buf)
    at=reader(world)
    for (x,y,z),mat in delta.items():
        assert at(x,y,z)=='minecraft:'+mat.split('[')[0],(x,y,z,mat,at(x,y,z))
    print(n,len(chunks),len(delta),len(conflict),flush=True)
if __name__=='__main__':
    for n in range(1,8):assemble(n,Path(sys.argv[1]).resolve())
