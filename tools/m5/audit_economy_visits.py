import hashlib, json, sqlite3, re, xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
assert __debug__
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=Path('.runtime_sandbox/m4_townwalk44')
report={}
for mode,path,count in [('focused','focused-reports',75),('regression','target/surefire-reports',1993)]:
    log=base/(mode+'.log')
    assert '[INFO] BUILD SUCCESS' in log.read_text(errors='replace')
    files=list((base/path).glob('TEST-*.xml'))
    cases=[test for f in files for test in ET.parse(f).iter('testcase')]
    assert len(cases)==count and not any(t.find(tag) is not None for t in cases for tag in ('failure','error','skipped'))
    assert sum(t.get('classname','').endswith('.AuctionVisitTest') for t in cases)==5
    assert sum(t.get('name')=='lateRemovalCannotReplaceVaultPreviewOnReturn(Path)' for t in cases)==1
    report[mode]=dict(tests=count,xml=len(files),failures=0,errors=0,skipped=0,log=sha(log))
print(report)
for p in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())]:assert sha(p)==sha(base/p)

from collections import Counter
from itertools import product
run=base/'summit-economyvisit01'
seed=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
sample=run/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)==json.loads(Path('review/m4/trade-paper.json').read_text())['hashes'][seed.as_posix()]
assert not sample.samefile(seed)
jar=base/'target/AshenRPG.jar'
assert sha(jar)==sha(run/'ran-AshenRPG.jar')=='02565b9c80174708e689fed70ab1e3683ae78e88266962b4d0c1a0c15799e968'
probe=Path('tools/m5/EconomyVisitProbe.java')
assert sha(probe)==sha(run/probe.name)
log=run/'fit.log'
text=log.read_text(encoding='utf-8',errors='replace')
assert all(x not in text for x in ('survey-error','joined the game','Failed to release skill state'))
assert 'All dimensions are saved' in text and text.count('survey-ended summit 12 economy visits')==1
cases=re.findall(r'visit-ok (true|false) (BUY|POST|RETURN) (true|false)',text)
assert len(cases)==12 and set(cases)==set(product(['true','false'],['BUY','POST','RETURN'],['true','false']))
def rows(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {name:Counter(db.execute('select * from "'+name.replace('"','""')+'"'))
                for name, in db.execute("select name from sqlite_master where type='table'")}
before=rows(seed)
assert len(before)==16 and before==rows(sample)
files=[seed,sample,jar,probe,log,run/'ran.jar',Path('tools/m5/summit_hunt.py')]
report.update(scope='Actual PaperSkills retirement with synthetic visits. No client, event dispatch, chat or settlement.',
              cases=[dict(worldChange=w=='true',intent=i,recipient=r=='true') for w,i,r in cases],
              unchangedTables=len(before),files={p.as_posix():sha(p) for p in files})
with Path('review/m4/economy-visits.json').open('x',newline='\n') as f:json.dump(report,f,indent=2)
print('Verified 12 preview transitions, 16 unchanged tables')
