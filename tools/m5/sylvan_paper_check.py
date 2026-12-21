"""Reconcile the M4 probe log with saved Sylvaris blocks in a stopped sandbox."""
import json,re,sys,hashlib
from pathlib import Path
from sylvan_verify import audit,source
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(root,run,number=2):
    d=source(number)
    log=(run/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'frame-end meadow' in log
    assert all(item not in log for item in ('frame-error','joined the game','logged in with entity','mismatch Row'))
    cols=(run/'server/frame.tsv').read_text().splitlines()
    grade=sum(b-a+1 for j,a,b,h,n,m in d['cross_sections'])
    cnt=grade+sum(max(a['spawn_width'],a['elite_width'])**2 for a in d['zones'])+9*86
    if root.name in ('khazworld04','khazworld06'):cnt+=2*109+9*45
    if root.name in ('dracoworld04','skyworld04'):cnt+=3
    if root.name=='noctworld04':cnt+=2*86+43
    if root.name=='drakworld04':cnt+=5*18*3
    if root.name=='sylworld08':cnt+=7*91
    assert len(cols)==cnt and f'checks={cnt} mismatches=0' in log
    results=[]
    for i,q in enumerate(d['zones']):
        pattern=r'\[FrameSurvey\] meadow-zone '+str(i)+r' (\d+) (\d+) (\d+) (\d+)'
        [row]=re.findall(pattern,log)
        success,elite,pct,density=map(int,row)
        assert 0<success<=50 and pct==q['elite_pct'] and density==100
        events=re.findall(r'\[FrameSurvey\] meadow-host '+str(i)+r' (.*)',log)
        assert len(events)==5+success
        seen=set()
        obs=0
        for s in events:
            k,m,l,x,y,z=s.split()
            k=int(k)
            assert 0<=k<55 and k not in seen
            seen.add(k)
            assert q['low']<=int(l)<=q['high'] and m in q['normal']+[q['elite']]
            if k<5:assert m==(q['normal']+[q['elite']])[k]
            else:
                obs+=m==q['elite']
                a,b=q['center']
                assert 18**2<=(int(x)-a)**2+(int(z)-b)**2<=44**2
        assert obs==elite and set(range(5))<=seen
        results.append(dict(zone=q['name'],forced=5,attempts=50,hosts=success,elite=elite,elite_pct=pct))
    post=audit(root,run/'server',number)
    pre=json.loads((root/(d['name'].lower()+'-qa.json')).read_bytes())
    print('post-save differences',[k for k in post if post[k]!=pre[k]],results)
    files=['paper.log','FrameSurvey.java','server/frame.tsv','server/meadow.tsv','server/paper-1.21.4.jar']+['server/plugins/'+j.name for j in sorted((run/'server/plugins').glob('*.jar'))]
    proof=dict(sha256={s:digest(run/s) for s in files},grades=grade,columns=cnt,summary=[s for s in log.splitlines() if any(k in s for k in ['meadow-zone','grades-end','frame-end','All dimensions are saved','ERROR'])],zones=results,post=post)
    with (root/'paper.json').open('x',encoding='utf8') as f:json.dump(proof,f,ensure_ascii=False,indent=2)
    with (root/'spawns.tsv').open('x') as f:
        f.write('zone_index\ttrial\tmodel\tlevel\tx\ty\tz\n')
        for line in re.findall(r'\[FrameSurvey\] meadow-host (.*)',log):f.write(line.replace(' ','\t')+'\n')
if __name__=='__main__':check(*(Path(p).resolve(strict=True) for p in sys.argv[1:3]),number=int(sys.argv[3]) if len(sys.argv)>3 else 2)
