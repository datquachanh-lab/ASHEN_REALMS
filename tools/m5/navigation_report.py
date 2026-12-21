"""Join observed host UUIDs across three measurements, without treating path requests as combat."""
from navigation import *
from collections import Counter
def report():
    assert c.verify('navigation','false')==read(root/'towns.json')['worlds']
    src=c.dst/'navigation.log'
    def lines(key,file=src):
        return [s.split('[NavigationProbe] '+key+' ')[1].split() for s in file.read_text(encoding='utf8').splitlines() if '[NavigationProbe] '+key+' ' in s]
    assert lines('navigation-ended')==[['42']]
    assert {k:(v,g) for k,v,g in lines('before-settings')}=={w:('NORMAL','false') for w in c.spawns}
    for w in c.spawns:
        t=c.Nbt(c.gzip.decompress((c.server/w/'level.dat').read_bytes())).root()['Data']
        assert t['Difficulty']==2 and t['GameRules']['doMobSpawning']=='false'
    fields=lines('field')
    assert [int(i) for i,a,n in fields]==list(range(42))
    seen={};birth={k:r for k,*r in lines('newborn')};motion={k:r for k,*r in lines('motion')}
    for i,k,*r in lines('navigation'):
        assert k not in seen
        seen[k]=[int(i)//6+1,int(i)%6+1,k,*r,*birth[k],*motion[k]]
    assert len(seen)==len(birth)==len(motion)==sum(int(n) for i,a,n in fields)
    assert Counter((v[0],v[1]) for v in seen.values())==Counter({(int(i)//6+1,int(i)%6+1):int(n) for i,a,n in fields})
    columns='floor zone uuid mob level tier x y z radius path_nodes clearance_flags local_path center_path follow_range grounded age move_requested initial_ground initial_path displacement approach final_age'.split()
    rows=[dict(zip(columns,v,strict=True)) for v in seen.values()]
    with (root/'navigation.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=columns)
        out.writeheader();out.writerows(rows)
    def stats(group):
        return dict(hosts=len(group),species=len(set(v['mob'] for v in group)),elites=sum(v['tier']=='ELITE' for v in group),
            **{k:sum(v[k]=='true' for v in group) for k in ['initial_ground','initial_path','grounded','local_path','move_requested','center_path']},
            closer=sum(float(v['approach'])>.1 for v in group),clearance_flags=sum(int(v['clearance_flags'])>0 for v in group),
            inner=sum(float(v['radius'])<=float(v['follow_range']) for v in group),
            inner_reach=sum(float(v['radius'])<=float(v['follow_range']) and v['center_path']=='true' for v in group))
    allrows=stats(rows)
    print(allrows)
    hashes={p.name:c.pf.sha(p) for p in [src,c.dst/'NavigationProbe.jar',c.server/'plugins/AshenRPG.jar',root/'navigation.csv',c.archive]}
    for prefix in ['easy-','initial-']:
        for name in ['navigation.log','NavigationProbe.jar']:
            path=c.dst/(prefix+name)
            if path.exists():hashes[path.name]=c.pf.sha(path)
    data=dict(sha=hashes,viewer='synthetic',client='NOT_RUN',summary=allrows,by_floor=[stats([v for v in rows if v['floor']==i]) for i in range(1,8)],fields=fields)
    (root/'navigation.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':report()
