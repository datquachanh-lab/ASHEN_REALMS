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
    html=(review/'ROUTE_BOOK.html').read_text(encoding='utf8')
    assert published in html
    plans=json.loads(html.split('const worlds=',1)[1].split(",sha='",1)[0])
    legs={(p['floor'],*map(int,key.split('-'))):path for p in plans for key,path in p['paths'].items()}
    assert len(legs)==455
    inputs=tmp/'legs'
    inputs.write_text('\n'.join(' '.join(map(str,(*k,*[v for pt in path for v in pt]))) for k,path in legs.items()))
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',tmp,root/'tools/m4/RoadExposure.java'],cwd=base,check=True)
    probe='FieldExposure' if field else 'RoadExposure'
    if field:
        subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',tmp,root/'tools/m4/FieldExposure.java'],cwd=base,check=True)
    out=subprocess.check_output(['java','-Xmx256m','@'+str(cp),'com.ashenrealms.rpg.gui.'+probe,tmp/'layouts',inputs],cwd=base,text=True)
rows=list(csv.DictReader(out.splitlines(),delimiter='\t'))
assert len(rows)==455 and {tuple(int(r[k]) for k in ('floor','src','dst')) for r in rows}==set(legs)
for k in ['samples','otherField','higherThanDest','otherArena']:
    print(k,sum(int(r[k]) for r in rows),sum(int(r[k])>0 for r in rows))
print('intersections',[(r['floor'],r['src'],r['dst'],r['intersections']) for r in rows if r['intersections']][:12])
file=review/'road-exposure.tsv'
if sys.argv[1:]==['--write']:file.write_text(out,newline='\n')
assert file.read_text()==out
