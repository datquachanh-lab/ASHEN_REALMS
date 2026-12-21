from cold_maps import *
from arena_check import ADDS
import spawn_sites as sp
from walk_roads import reader

def plan():
    data=read(dst/'areas.json')
    assert len(data['floors'])==len(data['guardians'])==7
    for m in sorted(sp.SAFE|{'minecraft:snow_block','minecraft:red_terracotta','minecraft:waxed_cut_copper'}):
        yield 'support',m
    for f,g,(r,h) in zip(data['floors'],data['guardians'],ADDS):
        world=f['world']
        assert world==g['world']
        for z in f['spawn']:
            for m in z['mobs']:
                yield world,m['id'],*m['example'],m['width']//2,m['air']
        for m in f['minis']:yield world,m['id'],*m['xyz'],m['width']//2,m['air']
        yield world,g['guardian'],*g['spawn'],g['diameter']//2,g['height']
        for k,p in enumerate(g['flanks']):yield world,'flank'+str(k+1),*p,r,h

def run():
    verify('restart','false')
    assert not (dst/'fit.log').exists()
    with (server/'fit.tsv').open('x') as f:
        for row in plan():print(*row,sep='\t',file=f)
    out=dst/'survey'
    out.mkdir()
    args=(dst/'probe.args').read_text().splitlines()[:7]
    args[4]='"'+(server/'plugins/AshenRPG.jar').as_posix()+';'+args[4][1:]
    args[6]='"'+out.as_posix()+'"'
    (dst/'fit.args').write_text('\n'.join(args+['tools/m5/FitProbe.java']))
    subprocess.run(['javac','@'+str(dst/'fit.args')],check=True)
    (out/'plugin.yml').write_text('name: FitProbe\nversion: "1"\napi-version: "1.21.4"\nmain: qa.FitProbe\ndepend: [AshenRPG]\n')
    subprocess.run(['jar','cf',str(server/'plugins/FitProbe.jar'),'-C',str(out),'.'],check=True)
    boot(False,True)
if __name__=='__main__' and sys.argv[1:]==['--localhost']:run()
