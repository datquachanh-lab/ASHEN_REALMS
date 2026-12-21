"""Verify the intermediate tower permissions on the stopped Summit sandbox."""
from trail_paper import c,out,read
from pathlib import Path
from collections import Counter
from contextlib import closing
import json,sys,sqlite3
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk33'
c.dst=d=build/('summit-'+sys.argv[1])
sha=c.pf.sha
import re
base=c.pf.sandbox/'m4_guardlevel/classkit-a2'
reference=read(Path('review/m4/classkit-sqlite.json'))
seed=base/'RANGER/floor-4.db'
saved=d/'ran-AshenRPG/ashen_realms.db'
assert sha(d/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'
assert sha(d/'GateProgressProbe.java')==sha(Path('tools/m5/GateProgressProbe.java'))
assert sha(d/'GateProgressProbe.jar')==sha(d/'ran.jar')
prior=read(out/'paper.json')
assert c.verify('fit','false')==prior['worlds']
assert sha(c.server/'plugins/AshenRPG.jar')==prior['files']['server/plugins/AshenRPG.jar']
assert sha(c.server/'plugins/AshenRPG/ashen_realms.db')=='b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee'
def tables(file):
    assert not list(file.parent.glob(file.name+'-*'))
    with closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {name:Counter(db.execute('select * from "'+name.replace('"','""')+'"')) for name, in
            db.execute("select name from sqlite_master where type='table'")}
log=(d/'fit.log').read_text(encoding='utf8')
assert log.count('survey-ended summit 28 progress')==1 and 'survey-error' not in log
assert 'All dimensions are saved' in log
rows=re.findall(r'\[GateProgressProbe\] progress-row (\w+) (\d) ([a-f0-9-]+) (\d+) ([01]{8}) ([01]{8})',log)
checks=[]
for role,data in reference['roles'].items():
    for n in range(1,8):
        f=base/role/f'floor-{n}.db'
        scratch=d/'snapshots'/f'{role}-{n}.db'
        digest=reference['hashes'][f.relative_to(c.pf.sandbox.parent).as_posix()]
        assert sha(f)==digest
        before=tables(f)
        assert len(before)==16 and before==tables(scratch)
        mask='1'*(n+1)+'0'*(7-n)
        level=data['floors'][n-1]['level']
        assert rows.count((role,str(n),data['owner'],str(level),mask,mask))==1
        checks.append(dict(role=role,owner=data['owner'],exits=n,level=level,gates=mask,original=digest,after=sha(scratch)))
assert len(rows)==len(checks)==28
session=re.findall(r'\[GateProgressProbe\] progress-session ([a-f0-9-]+) (\d+) 11111000 00000000',log)
assert len(session)==1 and session[0][0]==reference['roles']['RANGER']['owner']
before,after=tables(seed),tables(saved)
assert before.keys()==after.keys()
assert [k for k in before if before[k]!=after[k]]==['players']
with closing(sqlite3.connect(saved.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
    columns=[r[1] for r in db.execute('pragma table_info(players)')]
old,=before['players'].elements()
new,=after['players'].elements()
assert len(columns)==len(old)==len(new) and old[0]==session[0][0]
delta={key:[x,y] for key,x,y in zip(columns,old,new) if x!=y}
assert list(delta)==['updated_at'] and delta['updated_at'][0]<delta['updated_at'][1]
result=dict(scope='Paper Summit V5. No client, portal crossing or login event. First gate assumed for directory comparison. Actual savedAccess invoked on loaded Ranger only.',
             snapshots=checks,menuSlots=224,journalChecks=196,session=dict(owner=session[0][0],epoch=int(session[0][1]),current='11111000',wrongEpoch='00000000'),
             hashes={f.relative_to(c.pf.sandbox).as_posix():sha(f) for f in [d/'fit.log',d/'ran.jar',d/'ran-AshenRPG.jar',d/'GateProgressProbe.java',saved]})
result.update(snapshotTablesUnchanged=16,loadedProfileChanges={'players':delta})
data=json.dumps(result,indent=2)+'\n'
report=out/'gate-progress.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
print(len(checks),result['session'])
