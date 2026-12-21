"""Read-only verification of the V4 first Guardian receipts."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_receipts")
play=base/"receipts"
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
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
after=snapshot(db)
first=play/'after-first.db'
assert before==after==snapshot(first)==snapshot(base/"play/server/plugins/AshenRPG/ashen_realms.db")
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1810
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/ReceiptsProbe.java'),play/'server/plugins/ReceiptsProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[483,1810]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
import yaml
atlas=yaml.safe_load(Path('src/main/resources/config/hunting_atlas.yml').read_text(encoding='utf8'))
ids=(server/'owners.txt').read_text().splitlines()
assert len(set(ids))==len(ids)==7
rows=before['item_tx_ledger']
clears=[r for r in rows if r['action']=='VALTHERA_QUEST_V1' and r['request_key'].endswith('/guardian')]
assert len(clears)==49
def payload(row):
    assert row['state']=='DELIVERED' and row['delivery_attempt'] is None and row['owner_generation_id']==1
    assert hashlib.sha256(row['payload_json'].encode()).hexdigest()==row['payload_hash']
    return json.loads(row['payload_json'])
expected=[]
for i,owner in enumerate(ids):
    for floor in range(1,8):
        mob=atlas[f'world_0{floor}']['guardian']
        clear,=[r for r in clears if r['owner_uuid']==owner and payload(r)['kill']['mob']==mob]
        k=payload(clear)['kill']
        assert k['owner']==owner and k['generation']==1
        key='/'.join(['VALTHERA_MATERIALS_V1',k['encounter'],owner,'1'])
        entry,=[r for r in rows if r['request_key']==key]
        p=payload(entry)
        assert entry['owner_uuid']==owner and entry['action']=='VALTHERA_MATERIALS_V1' and p['kill']==k
        items='{'+', '.join(f'{key}={count}' for key,count in sorted(p['materials'].items()))+'}'
        expected.append(f"{i*7+floor-1} {entry['tx_id']} {p['xp']} {p['gold']} {items}")
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('receipts-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'receipts-failed' not in text
    seen=re.findall(r'receipts-row (\d+ [\da-f-]+ \d+ \d+ \{[^}]*\})',text)
    assert seen==expected
    runs.append(dict(log=path.as_posix(),matched=len(seen),errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
files.extend(Path('src/main/java/com/ashenrealms/rpg/'+p+'.java') for p in [
    'world/valthera/ValtheraJournal','world/valthera/ValtheraLoot','listeners/GuardianArena','listeners/ValtheraGivers'])
print(json.dumps(dict(scope='Paper V4 pre-existing synthetic receipts, journal.inspect and questLines, zero logins',
    focused=483,regression=1810,suites=len(reports),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
