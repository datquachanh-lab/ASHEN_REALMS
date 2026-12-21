"""Compare path results to two distance measures using centers from the exact tested JAR."""
import csv,json,zipfile,hashlib,math
from collections import Counter
from pathlib import Path
assert __debug__
folder=Path('review/m5/summit05')
stats=json.loads((folder/'hunt.json').read_bytes())
jar=Path('.runtime_sandbox/m4_townwalk23/target/AshenRPG.jar')
assert hashlib.sha256(jar.read_bytes()).hexdigest()==stats['jar']
with zipfile.ZipFile(jar) as z:
    zones={(r['floor'],r['zone']):r['center'] for r in json.loads(z.read('config/terrain_v4.json'))}
assert len(zones)==42
counts=Counter()
rows=list(csv.DictReader((folder/'hunt.csv').open()))
assert len(rows)==252
for r in rows:
    x,z=zones[int(r['floor']),int(r['zone'])]
    a,b=sorted((abs(x-int(r['x'])),abs(z-int(r['z']))))
    radius=math.hypot(a,b)
    assert math.isclose(radius,float(r['radius']))
    follow=float(r['follow_range'])
    assert follow==35
    cost=a*math.sqrt(2)+(b-a)
    counts[(radius<=follow,cost<follow,r['center_path']=='true')]+=1
print(counts)
assert counts=={(True,True,True):144,(True,False,False):22,(False,False,False):86}
