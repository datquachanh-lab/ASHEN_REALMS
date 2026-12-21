"""Compare same-tick Paper paths before, during and after a sandbox-only FOLLOW_RANGE change."""
from trail_paper import c,archive,out as root,read
import json,csv,math,io,sys
from collections import Counter
assert __debug__ and sys.argv[1].isalnum()
d=c.dst=c.pf.sandbox/'m4_townwalk25'/('summit-'+sys.argv[1])
sha=c.pf.sha
ref=read(root/'paper.json')
assert c.verify('fit','false')==ref['worlds'] and sha(archive)==ref['archive']
log=(d/'fit.log').read_text(encoding='utf8')
assert 'survey-error' not in log and 'All dimensions are saved' in log and log.count('survey-ended summit 42')==1
assert sha(d/'ran-AshenRPG.jar')=='1c140f07e922200a8c13db711a5d1d12244a151d315b622613a296a9270ef039'
assert sha(d/'ran.jar')==sha(d/'SummitHuntProbe.jar')
def records(label,index=0):
    result={}
    token='[SummitHuntProbe] '+label+' '
    for line in log.splitlines():
        if token not in line:continue
        values=line.split(token)[1].split()
        key=values.pop(index)
        assert key not in result
        result[key]=values
    return result
base=records('navigation',1)
control=records('range')
motion=records('motion')
assert base.keys()==control.keys()==motion.keys() and len(base)==252
assert Counter(int(v[0]) for v in base.values())==Counter({i:6 for i in range(42)})
stream=io.StringIO()
writer=csv.writer(stream,lineterminator='\n')
writer.writerow('floor zone uuid species x y z cx cz octile before35 at56 after35 nodes35 requested closer_by age_delta'.split())
stats=Counter()
for key,v in base.items():
    i,species,level,tier,x,y,z,r,n,b,near,first,follow,ground,age,localMove=v
    cx,cz,extended,after,nodes,restored,requested=control[key]
    moved,approach,endAge=motion[key]
    assert follow==restored=='35.0' and ground=='true' and localMove=='false'
    a,h=sorted([abs(int(x)-int(cx)),abs(int(z)-int(cz))])
    assert math.isclose(math.hypot(a,h),float(r))
    cost=h+a*(math.sqrt(2)-1)
    writer.writerow([int(i)//6+1,int(i)%6+1,key,species,x,y,z,cx,cz,cost,first,extended,after,nodes,requested,approach,int(endAge)-int(age)])
    stats['before35']+=first=='true'
    stats['at56']+=extended=='true'
    stats['restored_matches']+=first==after
    stats['grid_matches']+=(cost<35)==(first=='true')
    stats['closer']+=float(approach)>.1
    if first=='false':
        stats['partial']+=int(nodes)>0
        stats['partial_requested']+=requested=='true'
        stats['partial_closer']+=float(approach)>.1
        stats['partial_inside']+=float(r)<=35
        stats['resolved_at56']+=extended=='true'
summary=dict(hosts=len(base),counts=stats,hashes={name:sha(d/name) for name in ['fit.log','ran.jar','ran-AshenRPG.jar','SummitHuntProbe.java']})
print(stats)
for name,txt in [('range-control.csv',stream.getvalue()),('range-control.json',json.dumps(summary,indent=2))]:
    f=root/name
    if f.exists():assert f.read_bytes()==txt.encode()
    else:f.write_bytes(txt.encode())
