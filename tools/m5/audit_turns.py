"""Validate movement and return independently of target acquisition."""
from trail_paper import c,archive,out as root,read
import csv,io,sys,json,math
from collections import Counter,defaultdict
from pathlib import Path
assert __debug__ and sys.argv[1].isalnum()
d=c.dst=c.pf.sandbox/'m4_townwalk25'/('summit-'+sys.argv[1])
sha=c.pf.sha
ref=read(root/'paper.json')
assert c.verify('fit','false')==ref['worlds'] and sha(archive)==ref['archive']
log=(d/'fit.log').read_text(encoding='utf8')
assert 'survey-error' not in log and 'All dimensions are saved' in log and log.count('survey-ended summit 7 turns')==1
assert sha(d/'ran-AshenRPG.jar')=='1c140f07e922200a8c13db711a5d1d12244a151d315b622613a296a9270ef039'
assert sha(d/'ran.jar')==sha(d/'SummitHuntProbe.jar')
def lines(label):
    prefix='[SummitHuntProbe] '+label+' '
    for line in log.splitlines():
        if prefix in line:yield line.split(prefix,1)[1].split()
actors={}
for i,key,species,*v in lines('navigation'):
    assert key not in actors and int(i)%6==2 and v[-3]=='true' and v[-1]=='false'
    actors[key]=(int(i)//6+1,species)
assert Counter(f for f,s in actors.values())==Counter({i:6 for i in range(1,8)})
samples=defaultdict(dict)
for key,t,tick,steer,x,z,r,age in lines('turn'):
    t=int(t)
    assert key in actors and t not in samples[key] and steer in ('true','false')
    assert all(math.isfinite(float(a)) for a in (x,z,r))
    samples[key][t]=(float(x),float(z),float(r),steer=='true',int(tick),int(age))
assert samples.keys()==actors.keys()
stream=io.StringIO()
writer=csv.writer(stream,lineterminator='\n')
writer.writerow('floor species uuid forward40 side40 forward80 side80 turn_delta peak80 radius240 max_last20'.split())
stats=Counter()
for key,(floor,species) in actors.items():
    row=samples[key]
    inputs=[t for t,s in row.items() if s[3]]
    assert 1<=inputs[0]<=5 and inputs==list(range(inputs[0],81,5))
    assert set(row)==set(inputs)|set(range(5,241,5))
    assert len({s[4]-t for t,s in row.items()})==len({s[5]-t for t,s in row.items()})==1
    x,z=row[40][:2]
    a,b=row[80][:2]
    peak=max(s[2] for t,s in row.items() if t<=80)
    last=max(s[2] for t,s in row.items() if t>=220)
    writer.writerow([floor,species,key,x,z,a,b,b-z,peak,row[240][2],last])
    stats['forward_over_3']+=x>3
    stats['side_change_over_1']+=b-z>1
    stats['away_over_3']+=peak>3
    stats['back_within_3']+=last<=3
    stats['away_and_back']+=peak>3 and last<=3
    if b-z<=1 or last>3 or x<=3:print(species,*(round(y,2) for y in (x,b-z,peak,last)))
summary=dict(actors=len(actors),species=len(set(s for f,s in actors.values())),counts=stats,hashes={name:sha(d/name) for name in ['fit.log','ran.jar','ran-AshenRPG.jar','SummitHuntProbe.java']})
print(summary)
paths=[dict(floor=f,id=k,name=s,points=[[round(r[t][0],3),round(r[t][1],3),round(r[t][2],3)] for t in range(5,241,5)])
       for k,(f,s) in actors.items() for r in [samples[k]]]
page=Path(__file__).with_name('turns.html.in').read_text(encoding='utf8').replace('__PATHS__',json.dumps(paths,separators=(',',':')))
pagefile=root/'turns.html'
if pagefile.exists():assert pagefile.read_bytes()==page.encode()
else:pagefile.write_bytes(page.encode())
for name,txt in [('turns.csv',stream.getvalue()),('turns.json',json.dumps(summary,indent=2))]:
    f=root/name
    if f.exists():assert f.read_bytes()==txt.encode()
    else:f.write_bytes(txt.encode())
