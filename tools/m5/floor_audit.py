"""Full-frame offline verification. No runtime or claims about live spawning."""
import json,sys,struct,hashlib,zipfile
from collections import deque
from pathlib import Path
from clearance import load,check
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from arena_check import evaluate
from walk_roads import BASE

folder=Path(sys.argv[1])
(x,y,z),v,pal=load(folder)
assert (x,y,z)==(-1250,42,-1250) and v.shape==(118,2500,2500)
book=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]
out=folder/('survey' if len(sys.argv)<3 else sys.argv[2])
tiles=folder/('tiles' if len(sys.argv)<4 else sys.argv[3])
out.mkdir(exist_ok=False)
def at(i,k,j):return 'minecraft:'+pal[v[k-y,j-z,i-x]].split('[')[0]
def window(key,cx,cz,w=288):
    dst=out/key
    dst.mkdir()
    a,b=cx-w//2,cz-w//2
    (dst/'palette.json').write_bytes((folder/'palette.json').read_bytes())
    with (dst/'south.bin').open('wb') as f:
        f.write(struct.pack('>6i',a,y,b,w,v.shape[0],w))
        v[:,b-z:b-z+w,a-x:a-x+w].tofile(f)
window('city',95,175)
window('bay',-90,495,416)
window('boss',480,480)
window('bear',-280,-320)
window('hook',340,-280)
window('ring',260,320)
for item in book['zones']:window('zone'+str(item['zone']),*item['center'])
def inspect():
    result={'grades':check(folder)}
    g=book['guardian']
    result['guardian']=evaluate(1,book['world'],g['id'],g['center'],at,True)
    print(result['guardian'])
    assert result['guardian']['status']=='OK' and all(result['guardian']['flanks'])
    supported=BASE|{'minecraft:'+s for s in ('stripped_spruce_log','stripped_dark_oak_log','waxed_cut_copper',
        'waxed_oxidized_cut_copper','ochre_froglight','polished_diorite','snow_block','red_terracotta','red_wool')}
    walk={}
    for j,a,b,k,h,m in book['cross_sections']:
        for i in range(a,b+1):
            if at(i,k-1,j) in supported:walk[i,j]=k
    masks={}
    for area in book['zones']:
        mask=Image.new('1',(2500,2500))
        ImageDraw.Draw(mask).polygon([(a-x,b-z) for a,b in area['polygon']],fill=1)
        inside=masks[area['name']]=np.asarray(mask)
        for j,i in np.argwhere(inside):
            if at(i+x,65,j+z) in supported and all(at(i+x,k,j+z)=='minecraft:air' for k in (66,67,68)):
                walk[i+x,j+z]=66
    for path in book['roads_xz']:
        for (a,b),(c,d) in zip(path,path[1:]):
            n=max(abs(c-a),abs(d-b))
            for t in range(n+1):
                i,j=round(a+(c-a)*t/n),round(b+(d-b)*t/n)
                if (i,j) not in walk:raise ValueError(('route',i,j,at(i,65,j)))
    q=deque([(95,175)])
    steps={q[0]:0}
    while q:
        a,b=q.popleft()
        for pos in ((a+1,b),(a-1,b),(a,b-1),(a,b+1)):
            if pos in steps or pos not in walk or abs(walk[pos]-walk[a,b])>1:continue
            steps[pos]=steps[a,b]+1
            q.append(pos)
    targets={npc['role']:npc['pos'] for npc in book['npc']}
    targets.update({m['id']:m['boss'] for m in book['minis']})
    targets.update({'back':book['back'],'rally':g['rally'],'guardian':g['center']})
    result['spawn_candidates']={}
    for a in book['zones']:
        inside=masks[a['name']]
        cx,cz=a['center']
        targets[a['name']]=(cx,66,cz)
        count=sum(all(inside[cz+j+dz-z,cx+i+dx-x] and walk.get((cx+i+dx,cz+j+dz))==66 for dx in (-1,0,1) for dz in (-1,0,1))
                  for i in range(-44,45) for j in range(-44,45) if 18**2<=i*i+j*j<=44**2)
        assert count>0
        result['spawn_candidates'][a['name']]=count
    result['steps']={}
    for name,(a,k,b) in targets.items():
        assert walk[a,b]==k
        result['steps'][name]=steps[a,b]
    print(result['steps'])
    result['road_count']=len(book['roads_xz'])
    manifest=json.loads((tiles/'tiles.json').read_bytes())
    mask=np.zeros((2500,2500),dtype=np.uint8)
    with zipfile.ZipFile(out/'Valthera-Frame.zip','x',compression=zipfile.ZIP_STORED) as archive:
        archive.write(tiles/'tiles.json','tiles.json')
        for item in manifest['tiles']:
            a,k,b=item['min_xyz']
            w,h,d=item['size_xyz']
            assert k==y and h==118
            region=mask[b-z:b-z+d,a-x:a-x+w]
            assert region.shape==(d,w) and not region.any()
            region[:]=1
            path=tiles/item['file']
            assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
            archive.write(path,path.name)
    assert mask.all()
    result['zip_sha256']=hashlib.sha256((out/'Valthera-Frame.zip').read_bytes()).hexdigest()
    result['cells']=manifest['voxel_count']
    result['non_air']=manifest['non_air']
    (out/'audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
inspect()
