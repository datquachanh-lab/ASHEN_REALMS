"""Check all reachable V4 town hints against the unmodified Summit archive."""
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from collections import deque
import json,sys,hashlib
sys.path.insert(0,str(Path('tools/m4').resolve()))
from walk_roads import reader,BASE,CLEAR
assert __debug__
root=Path('review/m5/summit05')
archive=root/'Ashen-9-worlds-Summit.zip'
grid=Path('src/main/resources/config/town_walk_v4.json')
def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
result={'archive':sha(archive),'grid':sha(grid),'towns':[]}
assert result['archive']=='46b7644fbce70e83c6a90c55cda274717399c8cc81850652f11a3daf85cd0cb8'
ground=BASE|{'minecraft:'+m for m in 'waxed_cut_copper lapis_block polished_diorite sea_lantern ochre_froglight blue_terracotta emerald_block waxed_oxidized_cut_copper smooth_quartz red_wool amethyst_block'.split()}
worlds=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors']
with ZipFile(archive) as src:
    for n,(data,t) in enumerate(zip(worlds,json.loads(grid.read_bytes()),strict=True),1):
        x,y,z=t['city']
        assert data['city']==t['city']
        portal=z+(37 if n==1 else 84)
        world=data['world']
        open_tiles={(t['x']+i,t['z']+j) for j,row in enumerate(t['tiles']) for i,v in enumerate(row) if v=='.'}
        queue=deque([(x,portal-3)])
        dist={queue[0]:0}
        while queue:
            p=queue.popleft()
            assert p in open_tiles
            for dx,dz in [(-1,0),(1,0),(0,-1),(0,1)]:
                q=(p[0]+dx,p[1]+dz)
                if q in open_tiles and q not in dist:
                    dist[q]=dist[p]+1
                    queue.append(q)
        assert (x,z) in dist
        with TemporaryDirectory() as tmp:
            folder=Path(tmp).resolve()
            (folder/'region').mkdir()
            for a,b in {(i//512,j//512) for i,j in dist}:
                file=f'r.{a}.{b}.mca'
                (folder/'region'/file).write_bytes(src.read(f'{world}/region/{file}'))
            get=reader(folder)
            def clear(i,j):
                return get(i,y-1,j) in ground and get(i,y,j) in CLEAR and get(i,y+1,j) in CLEAR
            bad=[(i,j,get(i,y-1,j),get(i,y,j),get(i,y+1,j)) for i,j in dist if not clear(i,j) or max(abs(i-x),abs(j-portal))<3]
            assert not bad,(world,len(bad),bad[:3])
            assert all(clear(x,j) for j in range(portal-3,portal+1))
            assert all(get(i,y-1,j)=='minecraft:gold_block' for i in range(x-1,x+2) for j in range(portal-1,portal+2))
            result['towns'].append(dict(world=world,connected=len(dist),from_center=dist[x,z],gate=[x,y,portal]))
            print(result['towns'][-1])
assert len(result['towns'])==7
path=root/'nexus-return.json'
if path.exists():assert json.loads(path.read_bytes())==result
else:path.write_bytes((json.dumps(result,indent=2)+'\n').encode())
