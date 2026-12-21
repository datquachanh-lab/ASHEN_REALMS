"""Measure a synthetic idle sleeve against exported faces. No Minecraft invocation."""
from itertools import product,combinations
import math,json,zipfile
from pathlib import Path
stage=Path(__file__).resolve().parents[2]/'.runtime_sandbox/m35_sunward_stage'
def measure(pack):
    missing=total=0
    with zipfile.ZipFile(pack) as z:
        for arm in ['leftarm','rightarm']:
            cubes=json.loads(z.read('assets/ashen_study/models/item/sunward/'+arm+'.json'))['elements']
            for a,b in combinations(cubes,2):
                for i in range(3):
                    if all(min(a['to'][j],b['to'][j])>max(a['from'][j],b['from'][j]) for j in range(3) if j!=i):
                        assert all(a[t][i]!=b[t][i] for t in ['from','to'])
            for x,y,z0,roll,pitch in product([-2.25,1.25],[-10.25+i*.125 for i in range(49)],[-2.25,2.25],[0,.025,.05,.075,.1],[-.05,0,.05]):
                dx=x*math.cos(roll)-y*math.sin(roll)
                dy=x*math.sin(roll)+y*math.cos(roll)
                pt=[8+dx*(1 if arm=='rightarm' else -1),8+dy*math.cos(pitch)-z0*math.sin(pitch),8+dy*math.sin(pitch)+z0*math.cos(pitch)]
                total+=1
                if not any(all(c['from'][j]<=pt[j]<=c['to'][j] for j in range(3)) for c in cubes):
                    missing+=1
    return dict(samples=total,uncovered=missing)
result=dict(before=measure(stage/'sunward.zip'),after=measure(stage/'camera/sunward-camera.zip'))
print(result)
assert result['after']['uncovered']==0
(stage/'camera/sleeve.json').write_text(json.dumps(result))
