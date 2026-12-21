"""Reconcile actual host traces with the published floor plan, after a clean stop."""
import re, json, math, sqlite3
from collections import Counter
from contextlib import closing
from run_meadow import doc,base,server,dst,src,digest,Path,report
from spawn_sites import ring

def snapshot(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        return {n:sorted(c.execute('SELECT * FROM "' + n.replace('"','""') + '"'),key=repr)
                for n, in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}

def audit():
    log=dst/'paper.log'
    s=log.read_text(errors='replace')
    assert 'All dimensions are saved' in s and s.count('meadow-verified')==1
    assert not any(bad in s for bad in ['meadow-failed','joined the game','has not responded'])
    db=server/'plugins/AshenRPG/ashen_realms.db'
    before=src/'server/plugins/AshenRPG/ashen_realms.db'
    assert snapshot(db)==snapshot(before)
    for name,h in report['sha256'].items():
        if '/server/' in name:assert digest(Path(name))==h
    assert digest(server/'plugins/AshenRPG.jar')==digest(src/'server/plugins/AshenRPG.jar')
    plan=doc/'grade-book.json'
    floors=json.loads(plan.read_bytes())['floors']
    seen=set()
    rows=[]
    traces={}
    for g,t,model,l,x,y,z in re.findall(r'meadow-host (\d+) (\d+) (\S+) (\d+) (-?\d+) (\d+) (-?\d+)',s):
        key=int(g),int(t)
        assert key not in traces and 0<=key[0]<42 and 0<=key[1]<55
        traces[key]=(model,int(l),int(x),int(y),int(z))
    zones=re.findall(r'meadow-zone (\d+) (\d+) (\d+) (\d+) (\d+)',s)
    assert len(floors)==7 and len(zones)==42
    for f in floors:
        world=f['world']
        roster=set()
        assert len(f['zones'])==6
        for z in f['zones']:
            k=len(rows)
            index,total,elite,pct,density=map(int,zones[k])
            assert index==k and pct==z['elite_pct'] and density==100 and 0<total<=50
            ids=z['normal']+[z['elite']]
            roster.update(ids)
            valid=set(ring(z))
            counts=Counter()
            heights=[]
            for n in range(55):
                if n>=5 and (k,n) not in traces:continue
                model,level,x,y,b=traces[k,n]
                assert model in ids and z['low']<=level<=z['high'] and (x,b) in valid,(world,k,n,model,level,x,b)
                if n<5:assert ids[n]==model
                else:
                    counts[model]+=1
                    heights.append(y)
            assert sum(counts.values())==total and counts[z['elite']]==elite
            rows.append(dict(world=world,zone=z['zone'],name=z['name'],direct=ids,attempts=50,spawned=total,
                          elite=elite,plannedElitePct=pct,randomCounts=counts,feet=[min(heights),max(heights)]))
        assert len(roster)==18 and seen.isdisjoint(roster)
        seen.update(roster)
    files=[plan,doc/'course-paper.json',doc/'probe/MeadowProbe.java',doc/'probe/BossHealthProbe.java',
        Path('tools/m4/run_meadow.py'),Path('tools/m4/audit_meadow.py'),Path('tools/m4/spawn_sites.py'),
        server/'meadow.tsv',log,server/'paper-1.21.4.jar',db,before,*sorted((server/'plugins').glob('*.jar'))]
    total=sum(z['spawned'] for z in rows)
    assert len(traces)==210+total
    return dict(scope='Paper 1.21.4. Synthetic Viewer at each zone center. Cleared after each attempt. Direct calls excluded from random totals. No client.',
                uniqueModels=len(seen),direct=210,pendingDenied=len(rows),attempts=2100,spawned=total,
                elite=sum(z['elite'] for z in rows),expectedElite=sum(z['spawned']*z['plannedElitePct'] for z in rows)/100,
                zones=rows,sha256={p.as_posix():digest(p) for p in files})
if __name__=='__main__':
    result=audit()
    print({k:v for k,v in result.items() if k not in ('sha256','zones')})
    (dst/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
