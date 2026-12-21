"""Check the Paper occupancy traces without touching the source course."""
import json,re,statistics
from pathlib import Path
from audit_meadow import snapshot
from run_meadow import src,digest,doc,base,report
if not __debug__:raise RuntimeError('assertions required')
dst=base/'density'
server=dst/'server'
log=dst/'paper.log'
s=log.read_text(errors='replace')
assert 'All dimensions are saved' in s and s.count('density-verified')==1
assert not any(tag in s for tag in ('joined the game','density-failed','has not responded'))
db=server/'plugins/AshenRPG/ashen_realms.db'
before=src/'server/plugins/AshenRPG/ashen_realms.db'
assert snapshot(db)==snapshot(before)
assert digest(server/'plugins/AshenRPG.jar')==digest(src/'server/plugins/AshenRPG.jar')
for name,h in report['sha256'].items():
    if '/server/' in name:assert digest(Path(name))==h
rows=[]
plans=json.loads((doc/'grade-book.json').read_bytes())['floors']
for a,b,n,l,r,sat,trace,loc in re.findall(r'density-zone (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) ([012]{80}) (\[Viewer[^\r\n]+)',s):
    k,t,count,left,right,full=map(int,(a,b,n,l,r,sat))
    assert (k,t)==divmod(len(rows),3)
    pos=[[float(x),float(y),float(z)] for x,z,y in re.findall(r'Point\[x=([-\d.]+), z=([-\d.]+)\], y=([-\d.]+), admitted=true',loc)]
    assert len(pos)==(1 if t==0 else 2)
    floor=plans[k//6]
    zone=floor['zones'][k%6]
    if t!=2:
        x,z=zone['center']
        assert pos[0][::2]==[x+.5,z+.5] and '2' not in trace
        if t==1:assert pos[1][::2]==[x+1.5,z+.5]
    else:
        assert sum((p-q)**2 for p,q in zip(pos[0][::2],pos[1][::2]))>=36**2
    assert 0<count==sum(map(int,trace)) and max(left,right)<=6
    if t==0:assert count==left==right
    else:assert max(left,right)<=count<=left+right
    assert (full>0)==(left==right==6)
    if full:assert trace[80-full]!='0' and trace[81-full:]=='0'*(full-1)
    rows.append(dict(world=floor['world'],zone=zone['zone'],mode=['solo','adjacent','opposite'][t],
                     viewers=pos,total=count,local=[left] if t==0 else [left,right],
                     saturatedAt=81-full if full else None,trace=trace))
assert len(rows)==126
result={}
for i in range(3):
    group=rows[i::3]
    times=[r['saturatedAt'] for r in group if r['saturatedAt']]
    counts=[r['total'] for r in group]
    result[group[0]['mode']]=dict(cases=len(group),min=min(counts),max=max(counts),saturated=len(times),
        medianToFull=statistics.median(times) if times else None,afterFull=sum(80-t for t in times))
files=[db,before,log,doc/'probe/DensityProbe.java',doc/'probe/BossHealthProbe.java',doc/'grade-book.json',
       Path(__file__).resolve().relative_to(Path.cwd()),Path('tools/m4/run_meadow.py'),server/'meadow.tsv',
       server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar'))]
out=dict(scope='Synthetic Viewer records, 80 immediate spawnHunts calls in one tick per cohort without AI movement. Not real-time spawn frequency or client load.',
         summary=result,zones=rows,sha256={p.as_posix():digest(p) for p in files})
print(result)
(dst/'audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
