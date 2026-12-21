"""Reconcile the completed towncity01 survey without booting Paper."""
from arena_live import *
from arena_check import SHAPES,ADDS
from uuid import UUID

def report():
    log=c.dst/'fit.log'
    rows=list(plan())
    assert c.verify('fit','false')==read(root/'towns.json')['worlds']
    assert (c.server/'arenas.tsv').read_text()==''.join('\t'.join(map(str,r))+'\n' for r in rows)
    text=log.read_text(encoding='utf8')
    assert text.count('survey-ended arenas=35')==1 and len(rows)==35
    groups=[[] for r in rows]
    ids=set()
    for line in text.splitlines():
        if '[ArenaMapProbe] arena-host ' not in line:continue
        index,role,model,uid,x,y,z,lvl=line.split('arena-host ')[1].split()
        assert UUID(uid) not in ids and 0<=int(index)<35
        ids.add(UUID(uid))
        groups[int(index)].append(dict(role=role,model=model,uuid=uid,xyz=list(map(int,[x,y,z])),level=int(lvl)))
    assert len(ids)==49
    sites=[]
    for i,(world,model,x,y,z,*pad) in enumerate(rows):
        main,*adds=groups[i]
        boss=i%5==4
        assert (main['model'],main['xyz'],main['role'])==(model,[x,y,z],'guardian' if boss else 'mini')
        site=dict(world=world,stand=pad,host=main,adds=adds)
        if boss:
            dx=max(5,SHAPES[i//5][0]+ADDS[i//5][0]+1)
            assert sorted(a['xyz'] for a in adds)==[[x-dx,y,z],[x+dx,y,z]]
            assert all(a['role']=='add' for a in adds) and len({a['model'] for a in adds})==1
            site['offset']=dx
        else:assert not adds
        sites.append(site)
    core=c.server/'plugins/AshenRPG.jar'
    assert c.pf.sha(core)==c.pf.sha(jar)
    paths=[log,c.dst/'ArenaMapProbe.jar',core,c.archive,Path('tools/m5/ArenaMapProbe.java'),ROOT.parent/'m4/grade-book.json',c.server/'arenas.tsv']
    hashes={p.as_posix():c.pf.sha(p) for p in paths}
    out=root/'arenas.json'
    data=dict(scope='Paper localhost; synthetic presence, no players or combat',sha256=hashes,sites=sites)
    if out.exists():assert read(out)==data
    else:out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print(len(sites),len(ids),hashes[core.as_posix()])
if __name__=='__main__':report()
