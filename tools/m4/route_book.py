"""Route geometry audit, using the offline regression classes and a copy of V4 layouts."""
from pathlib import Path
import tempfile,subprocess,shutil,hashlib,json,csv,itertools,sys
if not __debug__:raise RuntimeError('checks required')
root=Path(__file__).resolve().parents[2]
ground=sys.argv[1:]==['--ground']
field=ground or sys.argv[1:]==['--field']
base=root/'.runtime_sandbox'/('m4_party_ground' if ground else 'm4_field_final' if field else 'm4_arena_final')
review=root/'review/m4'
asset=Path('config/farm_roads_v4.json')
design=json.loads((review/'arena-roads.json').read_bytes())
roads=(root/'src/main/resources'/asset).read_bytes()
assert roads==(base/'target/classes'/asset).read_bytes()
assert json.loads(roads)==[r['roads'][:-7]+r['roads'][-6:] for r in design]
assert len(design)==7
assert all((root/p).read_bytes()==(base/p).read_bytes() for p in [Path('pom.xml')]+[s.relative_to(root) for s in (root/'src').rglob('*') if s.is_file()])
deps=[s for s in (base.parent/'m4_supply/fixture.args').read_text().split('"')[1].split(';')[3:] if s]
assert all('.m2/' in s.replace('\\','/') for s in deps)
jar=base/'target/AshenRPG.jar'
sha=hashlib.sha256(jar.read_bytes()).hexdigest()
published='db511885412068ad843de8f863256da4f4fefad8d0c2e16f5127802b2d5e09fd'
assert sha==('8e9a5c6d603ec2548880097d08ebaf184d1f1a0e90689e04606da356f8b1ddb5' if ground else '238374c483e196d7d7fc89fa3b8242253dc1176e211ca69e9b1608bc22b915a8' if field else published)
with tempfile.TemporaryDirectory(dir=base) as d:
    tmp=Path(d)
    cp=tmp/'cp.args'
    cp.write_text('-cp\n"'+tmp.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    shutil.copytree(review/'terrain-v4',tmp/'layouts')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',tmp,root/'tools/m4/RouteBook.java'],cwd=base,check=True)
    out=subprocess.check_output(['java','-Xmx256m','@'+str(cp),'com.ashenrealms.rpg.gui.RouteBook',tmp/'layouts'],cwd=base,encoding='utf8')
legs=json.loads(out)
assert len(legs)==455 and len({(p['floor'],p['src'],p['dst']) for p in legs})==455
plans=json.loads((review/'upper-build.json').read_bytes())['floors']
for f in plans:
    f['paths']={}
    for p in legs:
        if p['floor']!=f['floor']:continue
        src,dst=p['src'],p['dst']
        f['paths'][f'{src}-{dst}']=p['route']
        assert p['route'][0]==(f['city'][::2] if not src else f['zones'][src-1]['center'])
        b=f['zones'][dst-1] if dst<=6 else f['minis'][dst-7] if dst<=10 else f['guardian']
        assert p['route'][-1]==(b.get('gate') if dst<=6 else (b.get('stand') or b['rally'])[::2])
        b['name']=p['name']
    assert len(f['paths'])==65
for file,offset in [('farm-paper.json',0),('approach-paper.json',6)]:
    evidence=json.loads((review/file).read_bytes())
    expected={(f,s,d+offset):(n,lights) for f,s,d,n,*_,lights in evidence['runs'][0]['summary']}
    diff=[p for p in legs if (k:=(p['floor'],p['src'],p['dst'])) in expected and expected[k]!=(p['samples'],p['lights'])]
    print(file,len(expected),len(diff))
    assert not diff and len(expected)==(196 if offset else 252)
stars=json.loads((review/'trail-paper.json').read_bytes())['runs'][0]['summary']
assert [(p['floor'],p['samples'],p['lights']) for p in legs if p['dst']==11]==[(r[0],r[1],r[-1]) for r in stars]
assert field or sys.argv[1:] in ([],['--write'])
doc=(root/'tools/m4/route_book.html').read_text(encoding='utf8')
raw=json.dumps(plans,ensure_ascii=False,separators=(',',':'))
assert '</' not in raw
content=doc.replace('__MAPS__',raw).replace('__HASH__',published).encode()
path=review/'ROUTE_BOOK.html'
if '--write' in sys.argv:path.write_bytes(content)
assert path.read_bytes()==content
print('455 routes checked',hashlib.sha256(content).hexdigest())
