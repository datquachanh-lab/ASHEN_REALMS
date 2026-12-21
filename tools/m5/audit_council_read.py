"""Verify the closed-season readback on the stopped Summit sandbox."""
from trail_paper import c,out,read
from pathlib import Path
from collections import Counter
from contextlib import closing
import json,sys,sqlite3,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk31'
c.dst=d=build/('summit-'+sys.argv[1])
sha=c.pf.sha
seed=c.pf.sandbox/'m4_endless/chamber3/server/plugins/AshenRPG/ashen_realms.db'
saved=d/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
assert sha(d/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='bf9aa816cc3074fd8164e34b1d1226d1022f892b5fd7a5bdbebed1893704025e'
assert sha(d/'CouncilReadProbe.java')==sha(Path('tools/m5/CouncilReadProbe.java'))
assert sha(d/'CouncilReadProbe.jar')==sha(d/'ran.jar')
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
assert log.count('survey-ended summit 7 council')==1 and 'survey-error' not in log
pages=[s.split('guide-ok ')[1] for s in log.splitlines() if '[CouncilReadProbe] guide-ok ' in s]
altars=[s.split('lectern-ok ')[1] for s in log.splitlines() if '[CouncilReadProbe] lectern-ok ' in s]
assert len(pages)==7 and len(altars)==4
for i,page in enumerate(pages):
    assert page.startswith(str(i)+' ') and ('Phiếu của bạn' in page)==(i<2)
    assert 'Tự Do Phàm Trần' in page and 'Shift' not in page
tests={}
for path,count in [('focused-reports',211),('target/surefire-reports',1957)]:
    reports=[ET.parse(p).getroot() for p in (build/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    tests[path]=dict(xml=len(reports),tests=count)
result=dict(tests=tests,hashes={str(f.relative_to(c.pf.sandbox)):sha(f) for f in [build/'focused.log',build/'regression.log',build/'package.log',d/'fit.log',d/'ran.jar',d/'ran-AshenRPG.jar',d/'CouncilReadProbe.java',seed,saved]},unchanged={k:v.total() for k,v in before.items()},altars=altars,pages=pages)
print(tests,result['unchanged'])
data=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
report=out/'council-read.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
