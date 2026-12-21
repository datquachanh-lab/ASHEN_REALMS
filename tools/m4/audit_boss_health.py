"""Check Valthera logical HP probe logs against this source revision. Run from repo root."""
if not __debug__:
    raise RuntimeError("Assertions required")
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,zipfile
base=Path('.runtime_sandbox/m4_valthera_bosshp')
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
src=[Path('pom.xml')]+sorted(p for p in Path('src').rglob('*') if p.is_file())
assert all(sha(p)==sha(base/p) for p in src)
suite=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
stats={k:sum(int(s.get(k)) for s in suite) for k in ['tests','failures','errors','skipped']}
assert stats==dict(tests=1567,failures=0,errors=0,skipped=0)
out=dict(stats=stats,inputs=len(src),xml=len(suite),tests=[c.get('name') for s in suite if s.get('name').endswith(('ValtheraHealthTest',)) for c in s.findall('testcase')])
out['source_manifest']=hashlib.sha256(json.dumps({p.as_posix():sha(p) for p in src},sort_keys=True).encode()).hexdigest()
out['jar']=sha(base/'target/AshenRPG.jar')
with zipfile.ZipFile(base/'target/AshenRPG.jar') as z:
 for k in ['listeners/PaperValthera','listeners/PaperSkillScene','listeners/PaperSkills','world/valthera/ValtheraHost','world/valthera/ValtheraHealth']:
  path='com/ashenrealms/rpg/'+k+'.class'
  assert z.read(path)==(base/'target/classes'/path).read_bytes()
paths=[base/'focused.log',base/'regression.log',Path('review/m4/probe/BossHealthProbe.java')]
for play in sorted(base.glob('play*')):
 log=(play/'paper.log').read_text(errors='replace')
 assert sha(play/'server/plugins/AshenRPG.jar')==out['jar']
 assert all(t in log for t in ['boss-health-finished','disabled cleanly','All dimensions are saved'])
 paths+=[play/'paper.log',play/'server/paper-1.21.4.jar',*sorted((play/'server/plugins').glob('*.jar'))]
 out[play.name]=[l for l in log.splitlines() if '[BossHealthProbe]' in l or ' ERROR]' in l or 'All dimensions are saved' in l]
import yaml, math
cfg=yaml.safe_load(Path("src/main/resources/config/valthera_balance.yml").read_text(encoding="utf8"))["species"]
expected={k:v["hp"] for k,v in cfg.items() if v["hp"]>1024}
rows=re.findall(r"boss-health (\w+) ([a-f0-9-]+) logical=(\d+) body=(\[.*?\]) deaths=(\d+)",log)
assert len(rows)==len(expected)==len(set(row[1] for row in rows))==5
assert {key:int(hp) for key,uid,hp,bars,count in rows}==expected
for key,uid,hp,bars,count in rows:
 samples=json.loads(bars)
 hp=int(hp)
 assert count=="1" and samples[0]==1024 and samples[-1]==0 and len(samples)==4
 assert all(math.isclose(display,logical*1024/hp,rel_tol=1e-6) for display,logical in zip(samples,[hp,hp-1024,.125,0]))
assert "boss-health-verified=5" in log and "boss-health-failed" not in log
for name,total in [("focused",136),("regression",1567)]:
 run=(base/(name+".log")).read_text(errors="replace")
 assert "BUILD SUCCESS" in run and f"Tests run: {total}, Failures: 0, Errors: 0, Skipped: 0" in run
assert not [l for l in log.splitlines() if ' ERROR]' in l and 'yggdrasil' not in l]
out['hashes']={str(p):sha(p) for p in paths}
print(out['stats'],out['jar'],len(out['tests']))
file=Path('review/m4/boss-health-paper.json')
if file.exists(): assert json.loads(file.read_text())==out
else: file.write_text(json.dumps(out,indent=2))
