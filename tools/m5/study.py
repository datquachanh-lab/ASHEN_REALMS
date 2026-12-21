"""Preview monument revisions on disposable copies of complete floor windows."""
from pathlib import Path
import sys,json,struct
import numpy as np
from clearance import load
import monuments
src,dst=map(Path,sys.argv[1:3])
dst.mkdir(exist_ok=False)
(x,y,z),v,palette=load(src)
grade=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]
protected={(i,j) for j,a,b,*_ in grade['cross_sections'] for i in range(a,b+1)}
ground_ids=[palette.index(n) for n in ('grass_block','gravel','stone','water','sand','moss_block','andesite','dirt')]
for name,cx,cz in [('boss',480,480),('bear',-280,-320),('hook',340,-280),('ring',260,320)]:
    w=288
    a,b=cx-w//2,cz-w//2
    tile=np.array(v[:,b-z:b-z+w,a-x:a-x+w])
    surface=len(tile)-1-np.argmax(np.isin(tile,ground_ids)[::-1],axis=0)+y
    def ground(i,j):return int(surface[j-b,i-a]) if a<=i<a+w and b<=j<b+w else 65
    def put(i,k,j,m):
        if a<=i<a+w and b<=j<b+w:
            if m not in palette:palette.append(m)
            tile[k-y,j-b,i-a]=palette.index(m)
    monuments.build(put,ground,protected)
    d=dst/name
    d.mkdir()
    (d/'palette.json').write_text(json.dumps(palette,indent=2))
    with (d/'south.bin').open('wb') as f:
        f.write(struct.pack('>6i',a,y,b,w,len(tile),w))
        tile.astype('>u2').tofile(f)
