"""Check every V5 edit and all covered M4 lanes in a fresh Paper world, then restart with M4."""
from trail_release import *
import arrival
c=arrival.c
c.manifest=read(out/'manifest.json')
c.archive=archive
c.dst=c.pf.dst=c.pf.sandbox/'m4_summit05'
c.server=c.dst/'server'
build=c.pf.sandbox/'m4_townwalk09'
jar=build/'target/AshenRPG.jar'
def verify():
    assert c.pf.sha(jar)=='bf42b591f5e47da4de2967ae2837df23c08a56a6b4753274ad30199fff0daf3c'
    assert c.pf.sha(archive)==c.manifest['sha256']=='46b7644fbce70e83c6a90c55cda274717399c8cc81850652f11a3daf85cd0cb8'
    assert 'Tests run: 1903, Failures: 0, Errors: 0, Skipped: 0' in (build/'regression.log').read_text(errors='replace')
    for p in [Path('pom.xml')]+[p for p in Path('src').rglob('*') if p.is_file()]:
        assert c.pf.sha(p)==c.pf.sha(build/p),p
def plan(n):
    d,v,copy,p,delta,sites=layer(n)
    active={(i//16,j//16) for i,h,j in delta}
    with (c.server/(d['world']+'.tsv')).open('x') as f:
        for (i,h,j),mat in sorted(delta.items()):print(i,h,j,mat.upper(),0,sep='\t',file=f)
        for j,l,r,h,k,m in d['cross_sections']:
            for i in range(l,r+1):
                if (i//16,j//16) in active:
                    print(i,h-1,j,p[copy[h-43,j+1250,i+1250]].upper(),k,sep='\t',file=f)
def checked(name,first):
    ids=c.verify(name,str(first).lower())
    txt=(c.dst/(name+'.log')).read_text(errors='replace')
    for data in c.manifest['floors'].values():
        assert txt.count('summit-ok {world} {chunks} {changed} {clear}'.format(**data))==1
    if not first:assert 'training-arrival verified' in txt
    return ids
def after():
    ids=checked('first',True)
    arrival.activate()
    folder=c.server/'plugins'
    shutil.copyfile(jar,folder/'AshenRPG.jar')
    assert c.pf.sha(jar)==c.pf.sha(folder/'AshenRPG.jar')
    for world in c.spawns:
        if world.startswith('floor_'):
            cfg=folder/'AshenRPG'/('valthera-layout.yml' if world=='floor_01_valthera' else world+'-hunts.yml')
            with cfg.open('x') as f:print('world: '+world+'\nterrain: v4',file=f)
    assert c.boot(False)==ids
def report():
    ids=checked('first',True)
    assert checked('restart',False)==ids
    hashes={p.relative_to(c.dst).as_posix():c.pf.sha(p) for p in [c.dst/'first.log',c.dst/'restart.log',c.server/'paper-1.21.4.jar',c.server/'plugins/ColdMapProbe.jar',c.server/'plugins/AshenRPG.jar',*c.server.glob('floor*.tsv')]}
    assert hashes['server/plugins/AshenRPG.jar']==c.pf.sha(jar)
    layouts=ROOT/'arrival01/Town-V4-layouts.zip'
    with ZipFile(layouts) as z:
        assert len(z.namelist())==7
        for name in z.namelist():assert (c.server/'plugins/AshenRPG'/name).read_bytes()==z.read(name)
    hashes['Town-V4-layouts.zip']=c.pf.sha(layouts)
    for n in (6,7):
        d,v,copy,p,delta,sites=layer(n)
        at=reader(c.server/d['world'])
        for pos,m in delta.items():assert at(*pos)=='minecraft:'+m,(pos,at(*pos),m)
    with (out/'paper.json').open('x') as f:json.dump(dict(archive=c.manifest['sha256'],server=c.dst.name,files=hashes,worlds=ids,firstAndRestart=c.manifest['floors'],afterSave='all delta material IDs verified',portals=25,client='NOT_RUN'),f,indent=2)
if __name__=='__main__':
    verify()
    if sys.argv[1:]==['--localhost']:
        c.prepare()
        for n in (6,7):plan(n)
        c.boot(True)
        after()
        report()
    elif sys.argv[1:]==['--report']:report()
    else:c.pf.preflight()
