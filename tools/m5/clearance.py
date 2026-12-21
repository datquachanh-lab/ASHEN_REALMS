"""Compare voxel output against each prescribed floor and headroom cell."""
from pathlib import Path
import sys,struct,json
import numpy as np
from collections import Counter

def load(folder):
    with (folder/'south.bin').open('rb') as f:
        x,y,z,w,h,d=struct.unpack('>6i',f.read(24))
        blocks=np.memmap(folder/'south.bin',mode='r',dtype='>u2',offset=24,shape=(h,d,w))
    palette=json.loads((folder/'palette.json').read_bytes())
    assert palette[0]=='air' and blocks.max()<len(palette)
    return (x,y,z),blocks,palette

def check(folder,floor=1):
    (x,y,z),blocks,palette=load(folder)
    h,d,w=blocks.shape
    book=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][floor-1]
    assert book['floor']==floor
    failures=Counter()
    sample={}
    cells=Counter()
    for j,a,b,fy,n,m in book['cross_sections']:
        if not z<=j<z+d:continue
        for i in range(max(x,a),min(x+w,b+1)):
            cells[m]+=1
            col=blocks[fy-y-1:fy-y+n,j-z,i-x]
            floor=palette[col[0]]
            reason=None
            if floor in ('air','water') or any(t in floor for t in ('slab','stairs','fence','carpet','leaves','banner')):reason='floor '+floor
            elif m==2 and floor!='gold_block' or m==4 and floor!='crying_obsidian':reason='marker '+floor
            elif np.any(col[1:]):reason='air '+palette[col[1:][col[1:]!=0][0]]
            if reason:
                failures[reason]+=1
                sample.setdefault(reason,(i,fy,j))
    print('cells',cells,'obstructions',failures,sample)
    if failures:raise ValueError('clearance')
    return dict(cells)
if __name__=='__main__':check(Path(sys.argv[1]))
