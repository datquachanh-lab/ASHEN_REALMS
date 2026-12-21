"""Post-shutdown M4 graph verification on the Valthera Anvil copy, no server mutations."""
import sys,json,hashlib,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from walk_roads import reader,walk,book
from collections import deque
from arena_check import evaluate

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def audit(root):
    d=book()[0]
    folder=root/'server'/d['world']
    log=(root/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'frame-error' not in log
    assert 'login with entity' not in log and 'joined the game' not in log
    raw=reader(folder)
    bx,by,bz=d['back']
    def get(x,y,z):
        if abs(x-bx)<=1 and abs(z-bz)<=1 and y==by:return 'portal'
        return raw(x,y,z)
    result={}
    def check(name,points,start,end,terrain=get):
        row=walk(terrain,start,points,end[1])
        if 'path' in row:
            row['sha256']=hashlib.sha256(json.dumps(row.pop('path'),separators=(',',':')).encode()).hexdigest()
        else:print(name,row)
        result[name]=row
    endpoints=[d['city']]+[[a['gate'][0],66,a['gate'][1]] for a in d['zones']]+[a['stand'] for a in d['minis']]+[d['guardian']['rally']]
    for name,points in d['paths'].items():
        i,j=map(int,name.split('-'))
        assert points[-1]==endpoints[j][::2]
        a,b=d['zones'][i-1]['center'] if i else d['city'][::2]
        check(name,points,[a,66,b],endpoints[j])
    for npc in json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]['npc']:check(npc['id'],npc['via'],d['city'],npc['pos'])
    check('back',d['roads_xz'][26],d['city'],d['back'],raw)
    plaza=root.parent/'m4_valthera_plaza02'
    collision_log=(plaza/'paper.log').read_text(errors='replace')
    assert 'frame-end plaza=4779' in collision_log and 'All dimensions are saved' in collision_log
    rows=(plaza/'server/plaza.tsv').read_text().splitlines()
    eligible={}
    for line in rows:
        i,j,m,full,clear=line.split()
        a,b=int(i),int(j)
        if full==clear=='true' and get(a,65,b)==m and get(a,66,b)!='portal':eligible[a,b]=m
    def trace(start,goal):
        q=deque([start])
        parent={start:None}
        assert start in eligible and goal in eligible
        while q:
            a,b=q.popleft()
            if (a,b)==goal:break
            for nb in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if nb in eligible and nb not in parent:
                    q.append(nb)
                    parent[nb]=(a,b)
        trail=[]
        while goal:
            trail.append(goal)
            goal=parent[goal]
        return trail[::-1]
    physical={}
    for npc in json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]['npc']:
        path=[]
        for a,b in zip(npc['via'],npc['via'][1:]):
            path.extend(trace(tuple(a),tuple(b))[bool(path):])
        assert path[0]==tuple(d['city'][::2]) and path[-1]==tuple(npc['pos'][::2])
        physical[npc['id']]=dict(steps=len(path)-1,materials=sorted({eligible[p] for p in path}),path=path)
    guardian=evaluate(1,d['world'],d['guardian']['id'],d['guardian']['center'],raw,True)
    report=dict(log_sha256=sha(root/'paper.log'),inputs_sha256=sha(root/'server/frame.tsv'),
        check_log=[s for s in log.splitlines() if any(t in s for t in ('[FrameSurvey] frame-end','Server  :','Java    :','All dimensions are saved','Failed to request yggdrasil public key'))],
        binaries={n:sha(root/'server'/n) for n in ['paper-1.21.4.jar','plugins/AshenRPG.jar','plugins/FrameSurvey.jar']},
        guardian=guardian,walk=result,plaza=dict(log=sha(plaza/'paper.log'),data=sha(plaza/'server/plaza.tsv'),
        probe=sha(plaza/'server/plugins/PlazaSurvey.jar'),columns=len(rows),full_clear=len(eligible),npc=physical))
    print(len(result),'routes',sum(r['status']=='WITNESS' for r in result.values()),'witnesses',guardian['status'])
    assert len(result)==72 and all(r['status']=='WITNESS' for name,r in result.items() if name not in physical)
    assert guardian['status']=='OK' and all(guardian['flanks'])
    with (root/'post-save.json').open('x',encoding='utf8') as out:json.dump(report,out,indent=2)
if __name__=='__main__':audit(Path(sys.argv[1]).resolve(strict=True))
