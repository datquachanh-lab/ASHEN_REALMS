"""Verify the normal Guardian key preflight on the stopped Summit sandbox."""
from trail_paper import c,out,read
from pathlib import Path
from collections import Counter
from contextlib import closing
import json,sys,sqlite3,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk36'
c.dst=d=build/('summit-'+sys.argv[1])
sha=c.pf.sha
seed=Path('.runtime_sandbox/m4_guardlevel/classkit-a2/RANGER/floor-4.db')
saved=d/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)==read(Path('review/m4/classkit-sqlite.json'))['hashes'][seed.as_posix()]
seed=seed.resolve()
assert sha(d/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='b5add328dfd2260efea58564609ff80d2ae538af5b1219879c2e2adfd93bf252'
assert sha(d/'PartyKeyReadProbe.java')==sha(Path('tools/m5/PartyKeyReadProbe.java'))
assert sha(d/'PartyKeyReadProbe.jar')==sha(d/'ran.jar')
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
before,after=tables(seed),tables(saved)
assert len(before)==16 and before==after,[k for k in before if before[k]!=after.get(k)]
log=(d/'fit.log').read_text(encoding='utf8')
assert log.count('survey-ended summit 7 keys')==1 and 'survey-error' not in log
assert 'All dimensions are saved' in log
import re
rows=[l.split('key-read ')[1] for l in log.splitlines() if '[PartyKeyReadProbe] key-read ' in l]
assert len(rows)==7
keepers=[]
for n,(line,floor) in enumerate(zip(rows,read(Path('review/m4/grade-book.json'))['floors']),1):
    status,advice=line.split(' | ')
    assert status==f"{n} {str(n<=4).lower()}",status
    npc=next(p for p in floor['npc'] if p['role']=='BOSS_GATEKEEPER')
    x,y,z=npc['pos']
    assert npc['name'] in advice and f'X {x} Y {y} Z {z}' in advice
    keepers.append(dict(floor=n,confirmed=n<=4,keeper=npc['name'],position=npc['pos']))
assert len(keepers)==7
fault=build/'summit-party01'
assert sha(fault/'ran-AshenRPG.jar')==sha(d/'ran-AshenRPG.jar')
assert sha(fault/'PartyKeyProbe.java')==sha(Path('tools/m5/PartyKeyProbe.java'))
assert sha(fault/'PartyKeyProbe.jar')==sha(fault/'ran.jar')
assert tables(fault/'ran-AshenRPG/ashen_realms.db')==before
negative=(fault/'fit.log').read_text(encoding='utf8')
assert 'All dimensions are saved' in negative and 'survey-error' not in negative
assert negative.count('survey-ended summit 7 keys')==1
errors=[s for s in negative.splitlines() if ' ERROR]' in s and 'Failed to request yggdrasil public key' not in s]
assert len(errors)==7 and all(s.endswith('[AshenRPG] Async SQLite operation failed') for s in errors)
reason='SQLException Stale or exhausted character generation'
assert negative.count('Async SQLite operation failed\njava.sql.SQLException: Stale or exhausted character generation\n\tat AshenRPG.jar/com.ashenrealms.rpg.database.DatabaseManager.lambda$forGeneration$')==7
for line in rows:
    assert negative.count('[PartyKeyProbe] key-read '+line.replace(' | ',' '+reason+' | '))==1
assert 'logged in with entity' not in negative and 'joined the game' not in negative
tests={}
for path,count in [('focused-reports',306),('target/surefire-reports',1970)]:
    reports=[ET.parse(p).getroot() for p in (build/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    tests[path]=dict(xml=len(reports),tests=count)
result=dict(tests=tests,hashes={str(f.relative_to(c.pf.sandbox)):sha(f) for f in [build/'focused.log',build/'regression.log',build/'package.log',d/'fit.log',d/'ran.jar',d/'ran-AshenRPG.jar',d/'PartyKeyReadProbe.java',seed,saved]},unchanged={k:v.total() for k,v in before.items()},scope='Paper GuardianArena.checkKey, archived Ranger after floor 4, 7 stale generation rejections. No client, party commands or live registration.',decisions=keepers)
result['faultRun']=dict(genericLogCheck='FAILED',verifiedGenerationErrors=7,hashes={f:sha(fault/f) for f in ['fit.log','PartyKeyProbe.java','ran.jar','ran-AshenRPG.jar','ran-AshenRPG/ashen_realms.db']})
print(tests,result['unchanged'])
data=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
report=out/'party-keys.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
