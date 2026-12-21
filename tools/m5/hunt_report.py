"""Read only a stopped frame03 sandbox and validate the original probe output."""
import sys,json,re,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m4'))
from walk_roads import BASE,reader,walk,book
from arena_check import evaluate

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit(root,frame,out):
    assert __debug__
    log=(root/'paper.log').read_text(errors='replace')
    assert all(t in log for t in ['frame-end meadow','All dimensions are saved','grades-end chunks=1096 checks=166613 mismatches=0'])
    assert not any(t in log for t in ['frame-error','joined the game','logged in with entity'])
    d=book()[0]
    meta=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]
    rows=re.findall(r'\[FrameSurvey\] meadow-host (.*)',log)
    assert len(rows)==330
    elite=[0]*6
    for k,line in enumerate(rows):
        i,t,m,l,x,y,z=line.split()
        i,t=map(int,(i,t))
        assert (i,t)==divmod(k,55)
        a=meta['zones'][i]
        pool=a['normal']+[a['elite']]
        assert m in pool and a['low']<=int(l)<=a['high'],line
        if t<5:assert pool[t]==m
        elif m==a['elite']:elite[i]+=1
    for i,n in enumerate(elite):
        assert f"meadow-zone {i} 50 {n} {meta['zones'][i]['elite_pct']} 100" in log
    raw=reader(root/'server'/d['world'])
    bx,by,bz=d['back']
    def get(x,y,z):
        return 'portal' if abs(x-bx)<=1 and abs(z-bz)<=1 and y==by else raw(x,y,z)
    ends=[d['city']]+[[a['gate'][0],66,a['gate'][1]] for a in d['zones']]+[a['stand'] for a in d['minis']]+[d['guardian']['rally']]
    result={}
    for name,pts in d['paths'].items():
        i,j=map(int,name.split('-'))
        x,z=d['zones'][i-1]['center'] if i else d['city'][::2]
        assert pts[-1]==ends[j][::2]
        result[name]=walk(get,[x,66,z],pts,ends[j][1])
    result['back']=walk(raw,d['city'],d['roads_xz'][26],by)
    assert len(result)==66 and all(r['status']=='WITNESS' for r in result.values())
    for row in result.values():
        row['digest']=hashlib.sha256(json.dumps(row.pop('path')).encode()).hexdigest()
    old=Path('review/m5/frame02')
    prev=json.loads((old/'post-save.json').read_bytes())['plaza']
    assert sha(old/'plaza.tsv')==prev['data']
    cells={(int(x),int(z)):m for x,z,m,f,c in (s.split() for s in (old/'plaza.tsv').read_text().splitlines()) if f==c=='true'}
    paths=json.loads((frame/'approaches.json').read_bytes())
    assert len(paths)==10 and len(prev['npc'])==6
    extra={'minecraft:'+s for s in 'snow_block white_wool yellow_wool blue_wool red_wool cyan_wool orange_wool polished_diorite waxed_cut_copper'.split()}
    for name,r in prev['npc'].items():
        name='npc/'+name
        paths[name]=[[x,66,z] for x,z in r['path']]
    for name,p in paths.items():
        for x,y,z in p:
            m=get(x,y-1,z)
            assert m in BASE|extra and all(get(x,y+j,z)=='minecraft:air' for j in range(3)),(name,x,y,z,m,[get(x,y+j,z) for j in range(3)])
            if name.startswith('npc/'):assert cells[x,z]==m
        for (x,y,z),(a,b,c) in zip(p,p[1:]):assert abs(x-a)+abs(z-c)==1 and abs(y-b)<=1
    g=evaluate(1,d['world'],d['guardian']['id'],d['guardian']['center'],raw,True)
    assert g['status']=='OK' and all(g['flanks'])
    files=['paper.log','FrameSurvey.java','server/frame.tsv','server/meadow.tsv','server/paper-1.21.4.jar']+['server/plugins/'+j.name for j in sorted((root/'server/plugins').glob('*.jar'))]
    report=dict(sha256={s:sha(root/s) for s in files},summary=[s for s in log.splitlines() if any(k in s for k in ['meadow-zone','grades-end','frame-end','All dimensions are saved','ERROR'])],direct=30,random=300,elite=elite,routes=result,guardian=g,steps={n:len(p)-1 for n,p in paths.items()},plaza_source=prev['data'])
    print(report['steps'],elite)
    out.mkdir(exist_ok=True)
    with (out/'paper.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2,ensure_ascii=False)
    with (out/'spawns.tsv').open('x',encoding='utf8') as f:
        f.write('zone_index\ttrial\tmodel\tlevel\tx\ty\tz\n')
        for row in rows:f.write(row.replace(' ','\t')+'\n')
if __name__=='__main__':audit(Path('.runtime_sandbox/m4_valthera_frame03').resolve(strict=True),Path('.runtime_sandbox/m5_floor07'),Path('review/m5/frame03'))
