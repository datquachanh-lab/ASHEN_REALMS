"""Publish only the seven layout selectors and verifiable hashes. Never export UUID pins or live files."""
from town_accept import *
def tests(path):
    return {(t.get('classname'),t.get('name')) for xml in path.glob('TEST-*.xml') for t in ET.parse(xml).getroot().findall('testcase')}
def publish():
    verify_source()
    capture()
    earlier=tests(c.pf.sandbox/'m4_rallyjoin/regression-xml')
    current=tests(build/'target/surefire-reports')
    assert len(current)==1895 and len(earlier)==1892 and earlier<current
    result=read(root/'towns.json')
    result['additional_tests']=sorted(current-earlier)
    assert result['core']=='ff02a0f8825516189f5c25db04117360c7d4034730439923cdde392d78f8c731'
    folder=c.server/'plugins/AshenRPG'
    selected={}
    for name in c.spawns:
        if not name.startswith('floor_'):continue
        p=folder/('valthera-layout.yml' if name=='floor_01_valthera' else name+'-hunts.yml')
        assert p.read_text()=='world: '+name+'\nterrain: v4\n'
        selected[p.name]=p
    assert len(selected)==7
    target=root/'Town-V4-layouts.zip'
    with ZipFile(target,'x',ZIP_DEFLATED) as z:
        for name,p in sorted(selected.items()):z.write(p,name)
    with ZipFile(target) as z:
        assert len(z.namelist())==7 and all(z.read(name)==p.read_bytes() for name,p in selected.items())
    result['sha'][target.name]=c.pf.sha(target)
    result['inputs']={p.as_posix():c.pf.sha(p) for p in (Path('pom.xml'),*sorted(Path('src').rglob('*'))) if p.is_file()}
    (root/'towns.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':publish()
