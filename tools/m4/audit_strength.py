"""Read-only verification of the V4 guide and server menus."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_strength")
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
        c.row_factory=sqlite3.Row
        return {k:sorted(map(dict,c.execute('select * from "' + k.replace('"','""') + '"')),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
before=snapshot(seed)
after=snapshot(db)
first=play/'after-first.db'
assert before==after==snapshot(first)
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1803
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/StrengthProbe.java'),play/'server/plugins/StrengthProbe.jar',
       seed,first,db]
for file,n in zip(files[1:3],[476,1803]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
import zipfile
manifest=Path('src/main/resources/config/mob_models.sha256')
files.extend([manifest,server/'motion.txt',Path('tools/m4/motion_assets.py'),Path('tools/m4/model_ownership.py')])
with zipfile.ZipFile(jar) as z:
    assert z.read('config/mob_models.sha256')==manifest.read_bytes()
import math,sys
sys.stdout.reconfigure(encoding='utf8')
guide=Path('review/m4/FIELD_GUIDE.html')
route=Path('review/m4/FARM_ROUTE_V4.html')
files.extend([guide,route,Path('tools/m4/FieldGuide.java'),Path('tools/m4/farm_route.py')])
page=guide.read_text(encoding='utf8')
assert hashlib.sha256(jar.read_bytes()).hexdigest() in page
book=json.loads(page.split('id="data">')[1].split('</script>')[0])
bands=[]
for f in range(1,8):
    entries=[(m,p) for m in book.values() if m['floor']==f for p in m['patches']]
    assert len(entries)==30
    low=min(p['low'] for _,p in entries)
    high=max(p['high'] for _,p in entries)
    for i in (1,3,5):
        hp=atk=total=0
        for row,p in entries:
            if p['index'] not in (i,i+1):continue
            for lv in range(p['min'],p['max']+1):
                step=2*lv-low-high
                stats=row['strength'][str(lv)]
                for col,(key,rate) in enumerate([('hp',10),('damage',8)]):
                    v=row['mob'][key]
                    assert stats[col]==math.floor(.5+v*(100*(high-low)+rate*step)/(100*(high-low)))
                w=p['weight']/(p['max']-p['min']+1)
                hp+=stats[0]*w
                atk+=stats[1]*w
                total+=w
        assert abs(total-80000)<1e-6
        bands.append([f,i,round(hp/total,2),round(atk/total,2)])
assert all(x[2]<y[2] and x[3]<y[3] for x,y in zip(bands,bands[1:]))
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('strength-verified samples=84 warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'strength-failed' not in text
    rows=re.findall(r'strength-row (\d+) (\d+) (\w+) (\d+) (\d+) (\d+)',text)
    seen=set()
    for f,i,key,lv,hp,atk in rows:
        m=book[key]
        assert m['floor']==int(f) and m['strength'][lv]==[int(hp),int(atk)]
        assert any(p['index']==int(i) and p['min']<=int(lv)<=p['max'] for p in m['patches'])
        seen.add((f,i,m['mob']['tier']))
    assert len(rows)==len(seen)==84
    runs.append(dict(log=log,matched=len(seen),errors=[line for line in text.splitlines() if 'ERROR]:' in line],samples=rows))
print(json.dumps(dict(scope='PaperValthera.spawnHost, flat sandbox, no live combat',focused=476,regression=1803,
    suites=len(reports),tables={k:len(v) for k,v in before.items()},bands=bands,runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
