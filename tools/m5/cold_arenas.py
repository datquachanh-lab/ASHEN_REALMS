"""Read the saved cold import and verify explicit M4 spawn footprints."""
from cold_maps import server,release,read,verify,manifest,json
from walk_roads import reader
import spawn_sites as sp
import arena_check as guardian
from collections import Counter
assert verify('first','true')==verify('restart','false')
assert read(release/'cold.json')['zip']==manifest['sha256']
book=read(release.parent.parent/'m4/grade-book.json')['floors']
records=[]
for d in book:
    at=reader(server/d['world'])
    zones=[sp.evaluate(z,at,d['city'][1]) for z in d['zones']]
    minis=[]
    for b in d['minis']:
        x,y,z=b['boss']
        answer=sp.fits(at,x,y,z,b['pad_width']//2,b['air'])
        minis.append(dict(id=b['id'],xyz=[x,y,z],width=b['pad_width'],air=b['air'],fits=answer))
    unknown=Counter()
    for q in d['zones']:
        for i,j in sp.ring(q):
            if sp.height(at,i,j,d['city'][1])=='?':unknown[at(i,d['city'][1]-1,j)]+=1
    print(d['name'],[z['status'] for z in zones],min(m['valid'] for z in zones for m in z['mobs']),[b['fits'] for b in minis],unknown,flush=True)
    records.append(dict(world=d['world'],spawn=zones,minis=minis,unknown=unknown))
bosses=guardian.audit(server,7,True)
assert all(b['status']=='OK' and all(b['flanks']) for b in bosses) and len(bosses)==7
with (server.parent/'areas.json').open('x') as f:json.dump(dict(floors=records,guardians=bosses),f,indent=2)
