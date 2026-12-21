"""Summit field and home movement evidence. No synthetic player targets."""
from trail_paper import c,archive,out as root,read
from collections import Counter
from pathlib import Path
import sys, json, csv, io
assert __debug__ and sys.argv[1].isalnum()
def report():
    old=c.dst
    c.dst=c.pf.sandbox/'m4_townwalk23'/('summit-'+sys.argv[1])
    expected=read(root/'paper.json')
    sha=c.pf.sha
    assert expected['archive']==sha(archive)
    assert c.verify('fit','false')==expected['worlds']
    assert sha(c.server/'plugins/AshenRPG.jar')==expected['files']['server/plugins/AshenRPG.jar']
    assert sha(c.dst/'ran-AshenRPG.jar')=='fc33d71c5a5bbc4369df71693b9d635d6051822c1a2500ac7933d6c5ad95cd05'
    assert sha(c.dst/'SummitHuntProbe.java')==sha(Path('tools/m5/SummitHuntProbe.java'))
    src=c.dst/'fit.log'
    txt=src.read_text(encoding='utf8')
    assert 'survey-error' not in txt and 'Verified tower models: 161' in txt
    for data in expected['firstAndRestart'].values():
        assert txt.count('summit-ok {world} {chunks} {changed} {clear}'.format(**data))==1
    def lines(key,file=src):
        return [s.split('[SummitHuntProbe] '+key+' ')[1].split() for s in file.read_text(encoding='utf8').splitlines() if '[SummitHuntProbe] '+key+' ' in s]
    assert lines('survey-ended summit')==[['42']]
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
    assert len(rows)==len(lines('motion'))==len(lines('newborn'))==252
    homes={k:r for k,*r in lines('home')}
    assert len(lines('home'))==len(homes)==72
    assert set(homes)=={r['uuid'] for r in rows if r['floor']>=6}
    for r in rows:
        r.update(zip(('peak','end','age160'),homes.get(r['uuid'],[])))
    stream=io.StringIO()
    writer=csv.DictWriter(stream,fieldnames=columns+['peak','end','age160'],lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    def stats(group):
        return dict(hosts=len(group),species=len(set(v['mob'] for v in group)),elites=sum(v['tier']=='ELITE' for v in group),
            **{k:sum(v[k]=='true' for v in group) for k in ['initial_ground','initial_path','grounded','local_path','move_requested','center_path']},
            closer=sum(float(v['approach'])>.1 for v in group),clearance_flags=sum(int(v['clearance_flags'])>0 for v in group),
            inner=sum(float(v['radius'])<=float(v['follow_range']) for v in group),
            inner_reach=sum(float(v['radius'])<=float(v['follow_range']) and v['center_path']=='true' for v in group))
    allrows=stats(rows)
    print(allrows)
    for n in range(1,8):
        group=[r for r in rows if r['floor']==n]
        a=stats(group)
        if n>=6:
            a.update(away=sum(float(r['peak'])>3 for r in group),back=sum(float(r['end'])<=1.5 for r in group),
                     both=sum(float(r['peak'])>3 and float(r['end'])<=1.5 for r in group),
                     farthest=max(float(r['end']) for r in group))
            print(n,a)
        allrows[str(n)]=a
    allrows.update(log=sha(src),jar=sha(c.dst/'ran-AshenRPG.jar'),probe=sha(c.dst/'ran.jar'),source=sha(c.dst/'SummitHuntProbe.java'),
                   archive=sha(archive),sample=sys.argv[1],wait=Counter(v for i,v in lines('settled')),
                   dbBefore=sha(c.server/'plugins/AshenRPG/ashen_realms.db'),dbAfter=sha(c.dst/'ran-AshenRPG/ashen_realms.db'))
    for name,content in [('hunt.csv',stream.getvalue()),('hunt.json',json.dumps(allrows,indent=2))]:
        f=root/name
        if f.exists():assert f.read_bytes()==content.encode()
        else:f.write_bytes(content.encode())
report()
