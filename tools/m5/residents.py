"""Verify real NPC spawning with synthetic presence in the isolated arrival QA world only."""
from arrival import *
import subprocess
select()
def plan():
    from nexus_paper import npc
    for suffix,x,z in re.findall(r'\("([a-z_]+)","[^"]+",(-?\d+),(-?\d+)\)',npc):
        yield c.HUB,'npc_nexus_'+suffix,int(x),100,int(z)
    for floor in read(ROOT.parent/'m4/grade-book.json')['floors']:
        for n in floor['npc']:yield floor['world'],n['id'],*n['pos']
def run():
    c.verify('restart','false')
    assert not (c.dst/'residents.log').exists()
    if (c.dst/'fit.log').exists():
        assert 'All dimensions are saved' in (c.dst/'fit.log').read_text(errors='replace')
        old=c.dst/'initial-resident.jar'
        assert not old.exists()
        shutil.copyfile(c.server/'plugins/ResidentProbe.jar',old)
    assert c.pf.sha(c.server/'plugins/AshenRPG.jar')==read(root/'arrival.json')['AshenRPG.jar']
    install_probe()
    c.boot(False,True,residents=True)
def install_probe():
    rows=list(plan())
    assert len(rows)==31 and len({r[1] for r in rows})==31
    out=c.dst/'resident'
    out.mkdir(exist_ok=True)
    args=(c.dst/'probe.args').read_text().splitlines()[:7]
    args[4]='"'+(c.server/'plugins/AshenRPG.jar').as_posix()+';'+args[4][1:]
    args[6]='"'+out.as_posix()+'"'
    (c.dst/'resident.args').write_text('\n'.join(args+['tools/m5/ResidentProbe.java']))
    subprocess.run(['javac','@'+str(c.dst/'resident.args')],check=True)
    (out/'plugin.yml').write_text('name: ResidentProbe\nversion: "1"\napi-version: "1.21.4"\nmain: qa.ResidentProbe\ndepend: [AshenRPG]\n')
    table=c.server/'residents.tsv'
    expected=''.join('\t'.join(map(str,r))+'\n' for r in rows)
    if table.exists():assert table.read_text()==expected
    else:table.write_text(expected)
    subprocess.run(['jar','cf',str(c.server/'plugins/ResidentProbe.jar'),'-C',str(out),'.'],check=True)
def report():
    c.verify('residents','false')
    log=c.dst/'residents.log'
    txt=log.read_text(encoding='utf8')
    assert txt.count('survey-ended residents=30 waystone=1 duplicate=0 retired=30')==1
    rows={k:(w,x,y,z) for w,k,x,y,z in plan()}
    marker=rows.pop('npc_world_01_waystone')
    data={}
    for line in txt.splitlines():
        if '[ResidentProbe] resident ' not in line:continue
        k,w,x,y,z,u,name=line.split('[ResidentProbe] resident ')[1].split(' ',6)
        assert rows.pop(k)==(w,float(x)-.5,float(y),float(z)-.5)
        data[k]=dict(world=w,x=float(x),y=float(y),z=float(z),uuid=u,label=name)
    assert not rows and len({d['uuid'] for d in data.values()})==30
    evidence=dict(log_sha256=c.pf.sha(log),core=c.pf.sha(c.server/'plugins/AshenRPG.jar'),probe=c.pf.sha(c.server/'plugins/ResidentProbe.jar'),viewers='synthetic',client='NOT_RUN',retired=30,npc=data,waystone=marker)
    if (c.dst/'fit.log').exists():evidence['initial_count_error_log']=c.pf.sha(c.dst/'fit.log')
    (root/'residents.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False,sort_keys=True),encoding='utf8')
if __name__=='__main__' and sys.argv[1:]==['--localhost']:
    run()
    report()
