from economy_reconcile import *
import sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk21')
work=base/('paper-'+sys.argv[1])
previous=Path('.runtime_sandbox/m4_townwalk17/economy')
prior=json.loads((report/'economy-paper.json').read_bytes())
seed=previous/'warm/after.db'
assert digest(seed)==digest(previous/'server/plugins/AshenRPG/ashen_realms.db')==prior['runs'][-1]['db']
assert digest(previous/'server/plugins/AshenRPG.jar')==prior['jar']
assert digest(work/'ran-AshenRPG.jar')==digest(base/'target/AshenRPG.jar')=='815f688a5b451b942d55eed92a96c8809cb32d98f1a04a2d1fbe0905b921a4d0'
log=work/'fresh/fit.log'
txt=log.read_text(errors='replace')
assert 'cold-ok false' in txt and 'All dimensions are saved' in txt
assert not any(k in txt for k in ('survey-error','cold-error','joined the game'))
roads={}
for w,i,count,gaps,first in re.findall(r'supply-road (\w+) (\d+) (\d+) (\d+) (\S+)',txt):
    k=w+'/'+i
    assert k not in roads and int(count)>0 and gaps=='0' and first=='-'
    roads[k]=int(count)
materials={}
for m,w,zones in re.findall(r'supply-id (\w+) (\w+) (\[.*?\])',txt):
    assert m not in materials and w.startswith('floor_%02d_'%((int(m[-2:])+1)//2))
    materials[m]=[w+'/'+str(i) for i in json.loads(zones)]
    assert materials[m]
assert set(materials)=={f'mat_floor_{i:02d}' for i in range(1,15)}
assert set(roads)=={z for options in materials.values() for z in options}
assert txt.count(f'survey-ended supply hints=700 routes={len(roads)} wallets=5')==1
def readtables(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
        assert conn.execute('pragma integrity_check').fetchall()==[('ok',)]
        conn.row_factory=sqlite3.Row
        return {t:sorted([dict(r) for r in conn.execute('select * from "' + t.replace('"','""') + '"')],key=repr)
                for t, in conn.execute("select name from sqlite_master where type='table'")}
after=work/'fresh/after.db'
a,b=readtables(seed),readtables(after)
assert len(a)==16
def players(t):return {r['uuid']:r for r in t.pop('players')}
p,q=players(a),players(b)
assert a==b and set(p)==set(q)==set(prior['ownerIds'])
for key in p:
    assert p[key].pop('updated_at')<=q[key].pop('updated_at') and p[key]==q[key]
assert (work/'case/owners.txt').read_text().splitlines()==prior['ownerIds']
source=work/('SupplyProbe.java' if sys.argv[1]=='02' else 'ForgeRouteProbe.java')
assert source.read_text().replace('SupplyProbe','ForgeRouteProbe')==(report/'probe/ForgeRouteProbe.java').read_text()
data=dict(originalProbeSource=digest(source),renamedSource=digest(report/'probe/ForgeRouteProbe.java'),scope='Paper 1.21.4 V4 maps. Simulated positions, service sessions. No client input or chance rolls.',
 jar=digest(work/'ran-AshenRPG.jar'),probe=digest(work/'ran.jar'),log=digest(log),db=digest(after),seed=digest(seed),
 materials=materials,roadSamples=roads,totalSamples=sum(roads.values()),wallets=5,hints=700)
path=report/'forge-route-paper.json' if sys.argv[1]=='02' else work/'forge-route-paper.json'
if path.exists():assert json.loads(path.read_bytes())==data
else:
    with path.open('x') as f:json.dump(data,f,indent=2)
print(len(roads),data['totalSamples'],len(materials))
