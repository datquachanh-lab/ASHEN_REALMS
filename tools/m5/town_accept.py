"""Controlled isolated Paper smoke of the seven V4 menus on imported M5 maps."""
import residents as r
from arrival import *
import xml.etree.ElementTree as ET
build=c.pf.sandbox/'m4_townwalk01'
c.dst=c.pf.dst=c.pf.sandbox/'m4_towncity01'
c.server=c.dst/'server'
jar=build/'target/AshenRPG.jar'
def verify_source():
    for p in ['pom.xml']+[str(f) for f in Path('src').rglob('*') if f.is_file()]:
        assert c.pf.sha(Path(p))==c.pf.sha(build/p),p
    for label,folder,n in [('focused','focused-reports',20),('regression','target/surefire-reports',1895)]:
        rows=[ET.parse(p).getroot() for p in (build/folder).glob('TEST-*.xml')]
        assert sum(len(s.findall('testcase')) for s in rows)==n
        assert all(int(s.get(key))==0 for s in rows for key in ['errors','failures','skipped'])
        assert 'BUILD SUCCESS' in (build/(label+'.log')).read_text(errors='replace')
    assert 'BUILD SUCCESS' in (build/'package.log').read_text(errors='replace')
    with ZipFile(jar) as z:
        for k in ['config/town_walk_v4.json']+['com/ashenrealms/rpg/gui/'+n+'.class' for n in ('TownWalk','HuntDirectory','GuardianRoad$Follow','HuntDirectory$Trail')]:
            assert z.read(k)==(build/'target/classes'/k).read_bytes()
def install():
    activate()
    plugin=c.server/'plugins'
    shutil.copyfile(jar,plugin/'AshenRPG.jar')
    assert c.pf.sha(jar)==c.pf.sha(plugin/'AshenRPG.jar')
    for i,world in enumerate(c.spawns):
        if not world.startswith('floor_'):continue
        path=plugin/'AshenRPG'/('valthera-layout.yml' if world=='floor_01_valthera' else world+'-hunts.yml')
        with path.open('x') as f:print('world: '+world+'\nterrain: v4',file=f)
    assert len(list((plugin/'AshenRPG').glob('*-hunts.yml')))==6
    r.install_probe()
def capture():
    a=c.verify('first','true')
    b=c.verify('residents','false')
    assert a==b
    txt=(c.dst/'residents.log').read_text(encoding='utf8')
    assert 'survey-ended residents=30 waystone=1 duplicate=0 retired=30' in txt and 'training-arrival verified' in txt
    buttons=[s.split('town-menu ')[1] for s in txt.splitlines() if 'town-menu ' in s]
    assert len(buttons)==23 and len(set(buttons))==23 and len({s.split()[0] for s in buttons})==7
    evidence=dict(core=c.pf.sha(jar),archive=c.pf.sha(c.archive),worlds=b,menus=buttons,focused=20,regression=1895,client='NOT_RUN',
        sha={p.name:c.pf.sha(p) for p in [build/'focused.log',build/'regression.log',build/'package.log',c.dst/'first.log',c.dst/'residents.log',c.server/'plugins/ResidentProbe.jar']})
    (root/'towns.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__' and sys.argv[1:]==['--localhost']:
    verify_source()
    c.prepare()
    c.boot(True)
    install()
    c.boot(False,True,residents=True)
    capture()
