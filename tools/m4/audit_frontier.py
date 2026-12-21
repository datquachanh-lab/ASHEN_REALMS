"""Read-only consistency checks on isolated Maven outputs before writing the QA summary."""
from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[2]
sandbox = root/'.runtime_sandbox/m4_frontier_clips_02'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def totals(log):
    s=log.read_text('utf8', errors='replace')
    rows=re.findall(r'Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)\s*$',s,re.M)
    assert 'BUILD SUCCESS' in s and rows and rows[-1][1:]==('0','0','0')
    return int(rows[-1][0])

focused=totals(sandbox/'focused.log')
regression=totals(sandbox/'regression.log')
assert focused==252 and regression==1680
cases=[]
proof=[]
for xml in (sandbox/'target/surefire-reports').glob('TEST-*.xml'):
    suite=ET.parse(xml).getroot()
    assert all(int(suite.get(key))==0 for key in ('errors','failures','skipped'))
    for case in suite.findall('testcase'):
        cases.append(case.get('name'))
        if case.get('classname').endswith(('ValtheraFrontierTest','ValtheraModelOwnershipTest')):
            proof.append(case.get('name'))
assert len(cases)==regression
assert {'nativeClipsNeverResolveAcrossFloors','districtsAndLairsKeepNativeLevels','allSevenWorldsAndAllModelPairs'} <= set(proof)
paths=['pom.xml']+[p.relative_to(root).as_posix() for p in sorted((root/'src').rglob('*')) if p.is_file()]
for path in paths:
    assert digest(root/path)==digest(sandbox/path),path
hashes={path:digest(root/path) for path in paths if path.endswith(('Frontier.java','UpperHunts.java','ValtheraAgent.java','PaperValthera.java','ValtheraFrontierTest.java','ValtheraModelOwnershipTest.java','mob_models.sha256','frontier_moves.json'))}
for file in ('focused.log','regression.log'):
    hashes[file]=digest(sandbox/file)
moves=json.loads((root/'src/main/resources/config/frontier_moves.json').read_text('utf8'))
stats={}
for row in (root/'src/main/resources/config/mob_models.sha256').read_text('ascii').splitlines():
    f,id_,sha=row.split()
    if int(f)<4:continue
    group=stats.setdefault(f,dict(models=0,clips=0))
    group['models']+=1
    group['clips']+=len(moves[id_])
assert len(stats)==4 and all(s==dict(models=23,clips=71) for s in stats.values())
doc=dict(scope='Offline only. No client, live combat or floor activation.',sandbox=sandbox.name,
         focused=focused,regression=regression,inputs=len(paths),proof=sorted(proof),floors=stats,sha256=hashes)
(root/'review/m4/frontier-offline.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
print(focused,regression,len(paths),stats)
