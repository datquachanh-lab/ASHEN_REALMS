"""Read-only verification of the two stopped triallock sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
import sys
seal=sys.argv[1:2]==['--trialseal']
if seal:sys.argv.pop(1)
base=Path(".runtime_sandbox/m4_trialseal" if seal else ".runtime_sandbox/m4_triallock")
focused_count,total=(290,1890) if seal else (282,1889)
play=base/"play"
server=play/"server"
seed=base.parent/"m4_heritage/gate-input/fixture.db"
db=server/"plugins/AshenRPG/ashen_realms.db"
jar=base/"target/AshenRPG.jar"
assert jar.read_bytes()==(server/"plugins/AshenRPG.jar").read_bytes()
inputs=[p for p in Path("src").rglob("*") if p.is_file()]+[Path("pom.xml")]
assert all(p.read_bytes()==(base/p).read_bytes() for p in inputs)
def snapshot(p):
    assert not list(p.parent.glob(p.name+"-*"))
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==("ok",)
        return {k:sorted(c.execute('select * from "' + k.replace('"','""') + '"'),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
first=play/'after-first.db'
after=snapshot(first)
assert after==snapshot(db) and before.keys()==after.keys()
for k in before:
    if k not in ('players','item_tx_ledger','material_balances'):assert before[k]==after[k],k
def data(p):
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.row_factory=sqlite3.Row
        return {t:[dict(r) for r in c.execute('select * from '+t)] for t in ['players','item_tx_ledger','material_balances']}
a,b=data(seed),data(first)
old={r['tx_id']:r for r in a['item_tx_ledger']}
new={r['tx_id']:r for r in b['item_tx_ledger']}
assert old.items()<=new.items() and len(new)==len(old)+14
from collections import Counter
def wallet(d):return Counter({(r['owner_uuid'],r['owner_generation_id'],r['material_id']):r['quantity'] for r in d['material_balances']})
stock=wallet(a)
gold=Counter()
adds={tx:new[tx] for tx in new.keys()-old.keys()}
import zipfile,sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==focused_count
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[focused_count,total]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==total
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==256
for report in [focused,suites]:
    if seal:assert any(c.get("name")=="rawKillCannotPayEvenWithAKeyAndCanOnlyReadTheMatchingReceipt" for s in report for c in s.findall("testcase"))
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'guardianLogoutBeforeCommitThenColdReturn','guardianRejoinQueuedBeforeCommit','orphanGuardianNeverBecomesSoloOrSharedHunt',
        'recentGuardianWindowAndExactLookupNeverSettleAgain','repeatVictoryIsLabelledAsHistoryWithEncounterNotTransactionId'}
previous=base.parent/'m4_clearance'
history=[ET.parse(p).getroot() for p in (previous/'regression-xml').glob('TEST-*.xml')]
def cases(report):return Counter((t.get('classname'),t.get('name')) for suite in report for t in suite.findall('testcase'))
assert cases(history).total()==1886 and not (cases(history)-cases(suites))
files=[jar,db,seed,first,*logs,server/"plugins/TriallockProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/TriallockProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)
owners=(server/'owners.txt').read_text().splitlines()
boss={f['floor']:f['guardian']['id'] for f in json.loads(book.read_bytes())['floors']}
seen={}
for tx,r in adds.items():
    assert r['action']=='VALTHERA_MATERIALS_V1' and r['state']=='DELIVERED' and r['delivery_attempt'] is None
    assert r['owner_generation_id']==1 and hashlib.sha256(r['payload_json'].encode()).hexdigest()==r['payload_hash']
    payload=json.loads(r['payload_json'])
    k=payload['kill']
    owner=r['owner_uuid']
    assert k['generation']==1 and k['owner']==owner and k['playerLevel']==50 and payload['xp']==0
    assert r['request_key']=='VALTHERA_MATERIALS_V1/'+k['encounter']+'/'+owner+'/1'
    assert (owner,k['encounter']) not in seen
    seen[owner,k['encounter']]=(k['mob'],tx,payload['gold'],payload['xp'])
    gold[owner]+=payload['gold']
    for key,qty in payload['materials'].items():
        assert qty>0
        stock[owner,1,key]+=qty
assert stock==wallet(b)
players={p['uuid']:p for p in a['players']}
for p in b['players']:
    owner=p['uuid']
    expected=players[owner].copy()
    if owner in owners:
        expected['gold']+=gold[owner]
        expected['updated_at']=p['updated_at']
    assert p==expected,owner
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('triallock-verified warm='+warm)==1
    cold_denial=seal and warm=='false'
    assert 'triallock-failed' not in text
    assert text.count('java.sql.SQLException:')==text.count('java.sql.SQLException: Missing kill')==int(cold_denial)
    assert text.count('trialseal-unproven-denied')==int(cold_denial)
    assert text.count('Async SQLite operation failed')==int(cold_denial)
    assert sorted(re.findall(r'triallock-denied (\d+) solo\+duo',text))==list('1234567')
    rows=[]
    hosts={}
    matched=set()
    for row in re.findall(r'triallock-row ([^\r\n]+)',text):
        f,i,owner,host,*p=row.split()
        f,i=int(f),int(i)
        assert owner==owners[(f-1+i)%7] and hosts.setdefault(f,host)==host
        if i<2:
            tx,coins,xp=p
            assert seen[owner,host]==(boss[f],tx,int(coins),int(xp))
            matched.add(tx)
        else:assert p==['none'] and (owner,host) not in seen
        rows.append([f,i,owner,host,*p])
    assert len(rows)==35 and {(r[0],r[1]) for r in rows}=={(f,i) for f in range(1,8) for i in range(5)}
    assert len(set(hosts.values()))==7 and matched==set(adds)
    if seal and not cold_denial:
        _,tx,g,x=seen[owners[0],hosts[1]]
        assert text.count(f'trialseal-history {tx} {g} {x}')==1
    assert text.count('triallock-finished')==1
    assert text.count('schema v4')>=1
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l and not(cold_denial and 'Async SQLite operation failed' in l))
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(legacy=('denied before victory' if cold_denial else 'read only after restart') if seal else 'not probed',rejectedHunts=14,log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper services, synthetic parties, real SQLite reward and replay. No live client or disconnection.',
    columns=['floor','seat','owner','encounter','receiptOrNone','gold','xp'],focused=focused_count,addedReceipts=len(adds),regression=total,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
