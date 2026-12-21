"""Verify the tower compass and locked clicks on the stopped Summit sandbox."""
from trail_paper import c,out,read
from pathlib import Path
from collections import Counter
from contextlib import closing
import json,sys,sqlite3,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk34'
c.dst=d=build/('summit-'+sys.argv[1])
sha=c.pf.sha
seed=c.server/'plugins/AshenRPG/ashen_realms.db'
saved=d/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)=='b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee'
assert sha(d/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='8c85264714bcb6837d2f0adb2cdc607bd13ef8f8d4e8cd61ceb3aace583aaba8'
assert sha(d/'CompassProbe.java')==sha(Path('tools/m5/CompassProbe.java'))
assert sha(d/'CompassProbe.jar')==sha(d/'ran.jar')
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
assert log.count('survey-ended summit 16 compass')==1 and 'survey-error' not in log
assert 'All dimensions are saved' in log
import re
rows=re.findall(r'\[CompassProbe\] compass-row (\d) (true|false) ([01]{9})',log)
assert len(rows)==16
for i in range(8):
    for active in (True,False):
        mask='1'*i+str(int(active))+'0'*(7-i)+str(int(active))
        assert rows.count((str(i),str(active).lower(),mask))==1
denied=sum(mask.count('0') for _,_,mask in rows)
assert denied==72 and log.count('compass-dispatch 74')==1
tests={}
for path,count in [('focused-reports',258),('target/surefire-reports',1966)]:
    reports=[ET.parse(p).getroot() for p in (build/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    tests[path]=dict(xml=len(reports),tests=count)
result=dict(tests=tests,hashes={str(f.relative_to(c.pf.sandbox)):sha(f) for f in [build/'focused.log',build/'regression.log',build/'package.log',d/'fit.log',d/'ran.jar',d/'ran-AshenRPG.jar',d/'CompassProbe.java',seed,saved]},unchanged={k:v.total() for k,v in before.items()},scope='Paper menu with simulated progression and route availability. Synthetic clicks via GuiListener on proxy views. No player connection, live traversal or client.',denied=denied,staleView=1,shift=1,columns=['exits','currentGateActive','gates1to8ThenCompass'],rows=rows)
print(tests,result['unchanged'])
data=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
report=out/'compass.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
