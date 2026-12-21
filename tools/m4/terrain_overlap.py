"""Compare block names at fixed X/Z on trusted stopped copies. Never read playerdata."""
from pathlib import Path
from itertools import combinations
from collections import Counter
from map_pins import FLOORS,inspect
from portal_check import read_chunk,block
import argparse,hashlib,json,struct,zlib

SITES=[(-1,-1),(0,-1),(-1,0),(0,0),(0,5),(3,4),(5,10),(6,10),(5,13)]
def fingerprint(folder,cx,cz):
    try:
        sections=read_chunk(folder,cx,cz)
        digest=hashlib.sha256()
        counts=Counter()
        for y in range(48,128):
            for z in range(16):
                for x in range(16):
                    name=block(sections,x,y,z)
                    counts[name]+=1
                    digest.update(name.encode()+b'\0')
        return dict(hash=digest.hexdigest(),materials=len(counts))
    except (ValueError,KeyError,IndexError,TypeError,OSError,struct.error,zlib.error) as e:
        return dict(error=str(e))

def compare(a,b):
    common=[k for k in a if 'hash' in a[k] and 'hash' in b.get(k,{})]
    matches=[k for k in common if a[k]['hash']==b[k]['hash']]
    detailed=[k for k in matches if min(a[k]['materials'],b[k]['materials'])>=8]
    state='REVIEW' if len(detailed)>=2 else 'UNKNOWN' if len(common)<3 else 'LIMITED_SAMPLE'
    return dict(common=len(common),matches=matches,detailed=detailed,status=state)

def run(root,n):
    inspect(root,n)
    data={world:{f'{cx},{cz}':fingerprint(root/world,cx,cz) for cx,cz in SITES} for world in FLOORS[:n]}
    return dict(sample='Block names only, whole 16x16 chunks at y=48..127. No entities, properties or surrounding terrain.',
                chunks=data,pairs=[dict(left=a,right=b,**compare(data[a],data[b])) for a,b in combinations(data,2)])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('copy',type=Path)
    p.add_argument('--floors',type=int,choices=range(2,8),default=7)
    args=p.parse_args()
    print(json.dumps(run(args.copy.resolve(strict=True),args.floors),indent=2))
