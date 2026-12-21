from economy_reconcile import *
import sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk21')
work=base/('wakeup-'+sys.argv[1])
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

assert txt.count('survey-ended wake 1')==1
assert digest(work/'MobWakeupProbe.java')==digest(report/'probe/MobWakeupProbe.java')
rows=[r.split('[MobWakeupProbe] ')[1] for r in txt.splitlines() if '[MobWakeupProbe] ' in r and r.split('[MobWakeupProbe] ')[1].startswith(('newborn ','wake-tick ','navigation ','motion '))]
nav=[r.split() for r in rows if r.startswith('navigation ')]
assert len(nav)==2 and {tuple([r[3],*r[6:9]]) for r in nav}=={('valthera_ash_boar','14','66','-83'),('valthera_hollow_archer','-13','66','-70')}
for r in nav:
    assert int(r[10])>0 and r[11:13]==['0','true'] and r[-1]=='true'
    motion,=[v.split() for v in rows if v.startswith('motion '+r[2]+' ')]
    assert float(motion[3])>0 and int(motion[4])>int(r[-2])
result=dict(log=str(log),sha256=digest(log),candidate=digest(base/'target/AshenRPG.jar'),tables=16,rows=rows)
with (report/('wake-'+sys.argv[1]+'.json')).open('x') as f:json.dump(result,f,indent=2)
print(rows[:6])
