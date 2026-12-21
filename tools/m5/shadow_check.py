"""Audit both copies of the Umbrakin quest. Run after clean Paper shutdown."""
from pathlib import Path
import sys,json
from sylvan_verify import reader
from walk_roads import BASE
from collections import deque

root=Path(sys.argv[1]).resolve(strict=True)
stairs=json.loads((root/'features.json').read_bytes())['stairs']
assert len(stairs)==43 and __debug__
def audit(folder):
    at=reader(folder/'floor_05_noctharis')
    for x,y,z,m in [(-24,70,12,'lectern'),(132,70,80,'soul_lantern'),(132,94,80,'bell')]:
        assert at(x,y,z)=='minecraft:'+m,(x,y,z,at(x,y,z))
    def walkable(x,y,z):
        return at(x,y-1,z) in BASE|{'minecraft:pearlescent_froglight','minecraft:tuff','minecraft:blackstone'} and all(at(x,h,z)=='minecraft:air' for h in range(y,y+2))
    def path(a,b):
        todo=deque([(a,0)])
        seen={a}
        assert walkable(a[0],70,a[1])
        while todo:
            (i,j),n=todo.popleft()
            if (i,j)==b:return n
            for pt in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
                u,w=pt
                if pt not in seen and -41<=u<=155 and -12<=w<=112 and walkable(u,70,w):
                    todo.append((pt,n+1));seen.add(pt)
        raise ValueError((a,b))
    points=[(0,0),(-23,12),(132,81),(138,86)]
    legs=[path(a,b) for a,b in zip(points,points[1:])]
    steps=stairs+[[132,94,z] for z in range(85,80,-1)]
    for i,(x,y,z) in enumerate(steps):
        assert walkable(x,y,z) and at(x,y+2,z)=='minecraft:air',(x,y,z)
        if i:
            u,h,w=steps[i-1]
            assert abs(u-x)+abs(w-z)==1 and 0<=y-h<=1
    return dict(level_paths=legs,steps=len(steps)-1,rise=steps[-1][1]-steps[0][1],adjacent=3)
proof=audit(root/'anvil')
print(proof,flush=True)
if len(sys.argv)>2:
    assert proof==audit(Path(sys.argv[2]).resolve(strict=True)/'server')
    (root/'shadow.json').write_text(json.dumps(dict(before=proof,after=proof,client='NOT_RUN'),indent=2))
