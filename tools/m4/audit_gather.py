"""Read-only verification of the two stopped Guardian gather sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_gather_local")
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
assert snapshot(db)==before==snapshot(first)
import zipfile,sys
assert len(sys.argv)==2 and hashlib.sha256(jar.read_bytes()).hexdigest()==sys.argv[1].lower()
with zipfile.ZipFile(jar) as z:
    for f in (base/'target/classes').rglob('*.class'):
        assert f.read_bytes()==z.read(f.relative_to(base/'target/classes').as_posix())
focused=[ET.parse(p).getroot() for p in (base/'focused-xml').glob('TEST-*.xml')]
assert sum(len(s.findall('testcase')) for s in focused)==324
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[324,1839]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1839
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==245
for report in [focused,suites]:
    assert sum(len(s.findall('testcase')) for s in report if s.get('name','').endswith('ValtheraGatherTest'))==3
files=[jar,db,seed,first,*logs,server/"plugins/GatherProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/GatherProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),server/"paper-1.21.4.jar",
       Path("tools/m4/audit_gather.py"),Path("tools/m4/run_surge.py"),
       *[Path("src/main/java/com/ashenrealms/rpg/listeners/"+f+".java") for f in ("ValtheraGivers","PaperSkills","PaperValthera")]]
files.extend([Path('src/main/java/com/ashenrealms/rpg/gui/HuntDirectory.java'),Path('src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraGatherTest.java')])
files.extend(Path('src/main/java/com/ashenrealms/rpg/world/valthera/'+name+'.java') for name in ('Valthera','FieldSources','Frontier','Sylvaris','Khazrund'))
layout=Path('review/m4/upper-build.json')
files.append(layout)
floors=json.loads(layout.read_bytes())['floors']
assert len(floors)==7 and all(len(f['zones'])==6 for f in floors)
runs=[]
for log,warm in [('paper.log','false'),('restart.log','true')]:
    path=play/log
    files.append(path)
    text=path.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1 and text.count('Verified tower models: 161')==1
    assert text.count('gather-verified warm='+warm)==1
    assert 'java.sql.SQLException:' not in text and 'gather-failed' not in text
    rows=re.findall(r'gather-row (\d+) (\d+) (\d+) (.+)',text)
    assert len(rows)==168
    for i,(f,z,m,line) in enumerate(rows):
        assert (int(f),int(z),int(m))==(i//24+1,i//4%6,i%4)
        assert line.count('% mỗi lần hạ')==int(m).bit_count()
        assert ('NPC' in line)==(m=='0')
        assert 'mat_floor_' not in line
        if m=='3':assert line.count('§bBãi ')==1 and f'§bBãi {int(z)+1} · Tâm bãi' in line
        if m=='3':
            zone=floors[int(f)-1]['zones'][int(z)]
            assert zone['floor']==int(f) and zone['zone']==int(z)+1
            x,cz=zone['center']
            assert f"Tâm bãi · {zone['name']} · X {x}  Z {cz} ·" in line,(f,z,line,zone['center'])
    assert 'joined the game' not in text and 'Paper 1.21.4-232' in text
    assert all('Failed to request yggdrasil public key' in l for l in text.splitlines() if 'ERROR]:' in l)
    if runs:assert runs[0]['rows']==rows
    runs.append(dict(log=log,rows=rows,errors=[line for line in text.splitlines() if 'ERROR]:' in line]))
print(json.dumps(dict(scope='Paper guide with live registry and V4 gates, constructed visits, no client, kills or wallet changes',
    columns=['floor','gate_index','missing_mask','hints'],
    focused=324,regression=1839,suites=len(suites),tables={k:len(v) for k,v in before.items()},runs=runs,
    hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),ensure_ascii=False,indent=2))
