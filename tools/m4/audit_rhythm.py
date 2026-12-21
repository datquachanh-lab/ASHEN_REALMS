"""Validate the real tick sequence on the stopped synthetic V4 course."""
import json,re,statistics,math
from audit_meadow import snapshot
from run_meadow import doc,base,src,digest,report,Path

if not __debug__:raise RuntimeError('assertions required')
dst=base/'rhythm'
server=dst/'server'
log=dst/'paper.log'
text=log.read_text(encoding='utf8',errors='replace')
for key in ('All dimensions are saved','rhythm-verified','rhythm-finished','Paper 1.21.4-232','schema v4'):
    assert key in text,key
assert not any(k in text for k in ('joined the game','rhythm-failed','has not responded','Valthera retiring','Exception ticking'))
errors=[s for s in text.splitlines() if 'ERROR]:' in s]
assert all('Failed to request yggdrasil public key' in s for s in errors),errors
db=server/'plugins/AshenRPG/ashen_realms.db'
before=src/'server/plugins/AshenRPG/ashen_realms.db'
assert snapshot(db)==snapshot(before)
for name,h in report['sha256'].items():
    if '/server/' in name:assert digest(Path(name))==h,name
candidate=base.parent/'m4_forgewallet/target/AshenRPG.jar'
assert digest(server/'plugins/AshenRPG.jar')==digest(candidate)=='d99afb12229528ab65fbf464221ed08f0783f2f69763ac1e0b0219f8def81002'
plans=json.loads((doc/'grade-book.json').read_bytes())['floors']
inputs=(server/'meadow.tsv').read_text().splitlines()
assert len(inputs)==42
traces=[[] for _ in inputs]
ms=[]
waves=re.findall(r'rhythm-wave (\d+) (\d+) (\d+) (\d+) ([0-9]{14})\b',text)
assert len(waves)==51
for idx,(batch,step,tick,elapsed,counts) in enumerate(waves):
    b,t,now,e=map(int,(batch,step,tick,elapsed))
    assert (b,t)==divmod(idx,17)
    if t:
        assert now==last+100 and e>prev
        ms.append(e-prev)
    last,prev=now,e
    for zone,n in zip(range(b,42,3),map(int,counts),strict=True):
        trace=traces[zone]
        old=0 if t in (0,12) else trace[-1]
        assert n-old in (0,1) and n<=6,(zone,t,old,n)
        trace.append(n)
watch=re.findall(r'rhythm-watch (\d+)',text)
assert len(watch)==1 and int(watch[0])==sum(s[-1] for s in traces[2::3])
idle=re.findall(r'rhythm-idle (\d+) ([0-9a-f-]{36}) (\d+) (\d+) (\d+)',text)
assert len(idle)==int(watch[0])==len(set(r[1] for r in idle))>0
for lane,entity,first,end,age in idle:
    assert int(lane)%3==2 and 0<int(first)<=last+100
    assert int(end)-int(first)==int(age) and int(age) in (1800,1801)
for i in range(2,42,3):
    assert sum(int(row[0])==i for row in idle)==traces[i][-1]
def wait(trace):
    return next((i*100 for i,v in enumerate(trace) if v),None)
zones=[]
for i,trace in enumerate(traces):
    f=plans[i//6]
    z=f['zones'][i%6]
    w,x,y,b,*_=inputs[i].split('\t')
    assert w==f['world'] and z['zone']==i%6+1 and [int(x),int(b)]==z['center']
    zones.append(dict(world=w,zone=z['zone'],arrival=trace[:12],refill=trace[12:],
            firstFromInitialCheck=wait(trace[:12]),firstFromClear=(wait(trace[12:])+100 if any(trace[12:]) else None)))
def dist(values):
    v=sorted(values)
    return dict(n=len(v),min=v[0],median=statistics.median(v),p90=v[math.ceil(.9*len(v))-1],max=v[-1])
summary=dict(firstCheckOK=sum(r[0]>0 for r in traces),afterClearOnePulse=sum(r[12]>0 for r in traces),
             fullByLastCheck=sum(r[11]==6 for r in traces),atLastCheck=dist([r[11] for r in traces]),
             missingArrival=sum(not any(r[:12]) for r in traces),missingRefill=sum(not any(r[12:]) for r in traces),
             firstTicks=dist([z['firstFromInitialCheck'] for z in zones if z['firstFromInitialCheck'] is not None]),
             refillTicks=dist([z['firstFromClear'] for z in zones if z['firstFromClear'] is not None]),
             msPer100Ticks=dist(ms),absenceTicks=dist([int(row[4]) for row in idle]))
files=[db,before,log,doc/'probe/RhythmProbe.java',doc/'probe/BossHealthProbe.java',doc/'grade-book.json',
       Path(__file__).resolve().relative_to(Path.cwd()),Path('tools/m4/run_meadow.py'),server/'meadow.tsv',
       server/'paper-1.21.4.jar',*sorted((server/'plugins').glob('*.jar'))]
out=dict(scope='Real ticks with synthetic admitted positions, direct spawnHunts every 100 ticks, controlled retire after pulse 12, natural vacancy observed for last batch in empty worlds. No real admission, player, kill or drop.',
         summary=summary,zones=zones,errors=errors,sha256={p.as_posix():digest(p) for p in files})
print(summary)
with (dst/'audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
