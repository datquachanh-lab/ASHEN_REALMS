"""Cross-check the Paper transit probe with the stopped sandbox. No changes to worlds."""
from pathlib import Path
import json,re
from collections import Counter
from portal_check import audit
if not __debug__:raise RuntimeError("checks required")
root=Path("review/m4")
obs=json.loads((root/"transit-paper.json").read_text())
sites=audit(Path(".runtime_sandbox/m4_transit/play/server").resolve(strict=True),7,True)
def coord(row):return ','.join(map(str,[row['world'],*row['feet']]))
index={coord(row):row for row in sites}
assert len(index)==len(sites)==25
seen=Counter()
for line in obs['lines']:
    if 'transit-route=' not in line:continue
    frm,to,origin,dest=re.search(r'from=(\w+) to=(\w+) origin=([\w,-]+) dest=([\w,-]+)',line).groups()
    assert index[origin]['site']==index[dest]['world'] and index[dest]['site']=='landing'
    for key,code in [(origin,frm),(dest,to)]:
        seen[key]+=1
        row=index[key]
        x,y,z=row['feet']
        actual=['GOLD_BLOCK','AIR','AIR']
        for issue in row['issues']:
            bx,by,bz=issue['xyz']
            if (bx,bz)!=(x,z):continue
            if 'error' in issue:
                actual=None
                break
            actual[by-y+1]=issue['actual'].removeprefix('minecraft:').upper()
        expected='MISSING' if actual is None else 'READY' if actual==['GOLD_BLOCK','AIR','AIR'] else '_'.join(actual)
        assert code==expected,(key,code,expected)
assert seen.keys()==index.keys() and all(n==(16 if k=='world_nexus,0,100,44' else 2) for k,n in seen.items())
print(Counter(row['status'] for row in sites))
print(Counter(issue.get('expected','unknown') for row in sites for issue in row['issues']))
print(Counter(issue.get('error','') for row in sites for issue in row['issues'] if 'error' in issue))
assert json.loads((root/'transit-sites.json').read_text())==sites
