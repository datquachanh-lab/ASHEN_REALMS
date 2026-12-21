"""Read-only verification of the two stopped bossbook sessions."""
from pathlib import Path
import hashlib, re, sqlite3, json
from contextlib import closing
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
base=Path(".runtime_sandbox/m4_bossbook")
play=base/"course"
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
assert sum(len(s.findall('testcase')) for s in focused)==246
assert not any(s.findall('.//'+t) for s in focused for t in ('failure','error','skipped'))
logs=[base/"focused.log",base/"regression.log"]
for p,n in zip(logs,[246,1874]):
    text=p.read_text(errors="replace")
    assert "BUILD SUCCESS" in text and f"Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0" in text
xml=list((base/"target/surefire-reports").glob("TEST-*.xml"))
suites=[ET.parse(p).getroot() for p in xml]
assert sum(len(s.findall("testcase")) for s in suites)==1874
assert not any(s.findall(".//"+t) for s in suites for t in ("failure","error","skipped"))
assert len(suites)==253
for report in [focused,suites]:
    assert {c.get('name') for s in report for c in s.findall('testcase')} >= {
        'recentGuardianWindowAndExactLookupNeverSettleAgain','repeatVictoryIsLabelledAsHistoryWithEncounterNotTransactionId'}
files=[jar,db,seed,first,*logs,server/"plugins/CourseProbe.jar",server/"plugins/AshenRPG/config.yml",
       Path("review/m4/probe/CourseProbe.java"),Path("review/m4/probe/BossHealthProbe.java"),Path(__file__).relative_to(Path.cwd())]
assert {p.name:p.read_bytes() for p in xml}=={p.name:p.read_bytes() for p in (base/'regression-xml').glob('TEST-*.xml')}
files.extend([server/'owners.txt',Path('tools/m4/run_surge.py')])
assert len(set((server/'owners.txt').read_text().splitlines()))==7
book=Path('review/m4/grade-book.json')
files.append(book)

import arena_check, portal_check, npc_walk, walk_roads, spawn_sites
floors=json.loads(book.read_bytes())['floors']
expected=sorted((f['world'],n['id'],*n['pos']) for f in floors for n in f['npc'] if n['role']!='WAYSTONE_PORTAL')
assert len(expected)==23
runner=base/'course-runner.log'
assert runner.read_text(errors='replace').count('Paper exit 0')==2
files.extend([runner,server/'course.tsv',book.parent/'DAWNWATCH_ROUTES.html'])
files.extend(Path('tools/m4/'+n+'.py') for n in 'course arena_check portal_check npc_walk walk_roads spawn_sites'.split())
sessions=[]
for name,warm in [('paper','false'),('restart','true')]:
    path=play/(name+'.log')
    files.append(path)
    log=path.read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'joined the game' not in log
    assert log.count('course-verified warm='+warm+' chunks=8016 columns=1184639 gold=153 rally=7 training=1')==1
    pins=sorted((w,i,int(x),int(y),int(z)) for w,i,x,y,z in re.findall(r'course-npc (\S+) (\S+) (-?\d+) (\d+) (-?\d+)',log))
    assert pins==expected,pins
    sessions.append(dict(name=name,pins=pins,watchdog_seconds=re.findall(r'has not responded for (\d+) seconds',log)))
root=server.resolve()
portals=portal_check.audit(root,7,True)
arenas=arena_check.audit(root,7,True)
print('portals, arenas',len(portals),len(arenas),flush=True)
worlds={}
for f,b in zip(floors,walk_roads.book(),strict=True):
    w=f['world']
    assert w==b['world']
    terrain=walk_roads.reader(root/w)
    pins=npc_walk.survey(f,terrain)
    zones=[spawn_sites.evaluate(z,terrain,f['city'][1]) for z in f['zones']]
    bx,by,bz=b['back']
    def avoid(x,y,z):
        return 'portal' if max(abs(x-bx),abs(z-bz))<=1 else terrain(x,y,z)
    cells={(x,z):y for z,l,r,y,a,m in f['cross_sections'] for x in range(l,r+1)}
    def witness(at,start,path,end):
        row=walk_roads.walk(at,start,path,end)
        if 'path' in row:
            row['path_sha256']=hashlib.sha256(json.dumps(row.pop('path')).encode()).hexdigest()
        return row
    routes={}
    for k,path in b['paths'].items():
        dst=int(k.split('-')[1])
        x,z=path[0]
        goal=b['guardian']['rally'] if dst==11 else b['minis'][dst-7]['stand'] if dst>=7 else None
        routes[k]=witness(avoid,[x,cells[x,z],z],path,goal[1] if goal else None)
    back=witness(terrain,b['city'],[b['city'][::2],b['back'][::2]],by)
    worlds[w]=dict(pins=pins,zones=zones,routes=routes,back=back)
    print(w,len(routes),[r['status'] for r in [*routes.values(),*pins,*zones,back] if r['status']!='WITNESS'],flush=True)
files.extend(sorted(server.glob('*/region/*.mca')))
out=dict(scope='Paper synthetic terrain, two sessions. Saved-region walking witnesses only, no client or production map.',
         sessions=sessions,worlds=worlds,portals=portals,arenas=arenas,
         sha256={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(play/'audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
assert len(portals)==25 and len(arenas)==7 and all(r['status']=='OK' for r in portals+arenas)
assert len(worlds)==7 and sum(len(d['pins']) for d in worlds.values())==24
for d in worlds.values():
    assert len(d['routes'])==65 and len(d['zones'])==6
    assert all(r['status']=='WITNESS' and r.get('site','EXACT')=='EXACT' for r in [*d['routes'].values(),*d['pins'],*d['zones'],d['back']])
print('verified')
