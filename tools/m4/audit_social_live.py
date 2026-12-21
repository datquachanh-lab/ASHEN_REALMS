from economy_reconcile import *
import sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk27')
work=base/('paper-'+sys.argv[1])
previous=Path('.runtime_sandbox/m4_townwalk17/economy')
prior=json.loads((report/'economy-paper.json').read_bytes())
seed=previous/'warm/after.db'
assert digest(seed)==digest(previous/'server/plugins/AshenRPG/ashen_realms.db')==prior['runs'][-1]['db']
assert digest(previous/'server/plugins/AshenRPG.jar')==prior['jar']
assert digest(work/'ran-AshenRPG.jar')==digest(base/'target/AshenRPG.jar')=='5a5a4bbdaaf736411547c5142821c37a08c35c1d9e1be19ae9b67fa2967bd0ea'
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
source=work/'SocialProbe.java'
assert digest(source)==digest(report/'probe/SocialProbe.java')
assert digest(work/'ran.jar')==digest(work/'SocialProbe.jar')
assert txt.count('[SocialProbe] survey-ended social')==1
assert txt.count('[SocialProbe] guild roster 3 4 3 stale-blocked replay-blocked')==1
assert txt.count('[SocialProbe] party seats=5 visibility=16 stale=4 cleared')==1
labels={'world_nexus':'Nexus','world_eternal_nexus':'Eternal Nexus'}
for i,(w,title) in enumerate(zip('valthera sylvaris khaz_drumm drakgor noctharis draconis aetherion'.split(),
                               'Valthera Sylvaris Khazrund Drak’Gor Noctharis Draconis Aetherion'.split()),1):
    labels[f'floor_{i:02}_{w}']=f'Tầng {i} · {title}'
want={(w,v):'Tập hợp · '+name+' · '+('X 3 Y 72 Z -4 · Đông Bắc ~5 khối · Lên 2 khối' if w==v else 'Khác thế giới')
    for w,name in labels.items() for v in labels}
rows=[l.split('[SocialProbe] rally ')[1].split(' ',2) for l in txt.splitlines() if '[SocialProbe] rally ' in l]
assert len(rows)==81 and {(w,v):body for w,v,body in rows}==want
data=dict(scope="Paper services, synthetic sessions and visibility, no client",sample=sys.argv[1],
          same_world=9,cross_world=72,recipient_masks=16,guild_size=[3,4,3],players=len(p),tables=16,
          ignored_columns=['players.updated_at'],paper=prior['paper'],jar=digest(work/'ran-AshenRPG.jar'),
          probe=digest(work/'ran.jar'),source=digest(source),seed=digest(seed),after=digest(after),log=digest(log))
out=report/'social-paper.json'
if out.exists():assert json.loads(out.read_bytes())==data
else:out.write_bytes((json.dumps(data,indent=2)+'\n').encode())
print(data)
