from economy_reconcile import *
import sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk22')
work=base/('paper-'+sys.argv[1])
previous=Path('.runtime_sandbox/m4_townwalk17/economy')
prior=json.loads((report/'economy-paper.json').read_bytes())
seed=previous/'warm/after.db'
assert digest(seed)==digest(previous/'server/plugins/AshenRPG/ashen_realms.db')==prior['runs'][-1]['db']
assert digest(previous/'server/plugins/AshenRPG.jar')==prior['jar']
assert digest(work/'ran-AshenRPG.jar')==digest(base/'target/AshenRPG.jar')=='d58d80dc6070d36dafba1951aab64c17b2e24928f7399e02127a53e032778f80'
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
assert (work/'case/owners.txt').read_text().splitlines()==prior['ownerIds']
source=work/'MiniHintProbe.java'
assert digest(source)==digest(report/'probe/MiniHintProbe.java')
assert txt.count('survey-ended mini hints=2800')==1
table=report/'mini-stones-50.tsv'
assert digest(table)==digest(base/'mini-hints-01/result.tsv')
want={(w,m,state,tip) for w,m,tip in (row.split('\t') for row in table.read_text(encoding='utf8').splitlines()) for state in ('true','false')}
got=[tuple(line.split('boss-hint ')[1].split(' ',3)) for line in txt.splitlines() if 'boss-hint ' in line]
assert len(want)==len(got)==56 and set(got)==want,got[:1]
data=dict(jar=digest(work/'ran-AshenRPG.jar'),paper=prior['paper'],log=digest(log),db=digest(after),seed=digest(seed),
          source=digest(source),probe=digest(work/'ran.jar'),table=digest(table),entries=2800,level50=len(got),
          scope='Paper V4, actual inventory item lore and route construction. Synthetic locations, camp states and levels. No client or mob kills.')
path=report/'mini-hints-paper.json'
if path.exists():assert json.loads(path.read_bytes())==data
else:
    with path.open('x') as f:json.dump(data,f,indent=2)
print(data['entries'],len(got))
