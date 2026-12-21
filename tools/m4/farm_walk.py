"""Route geometry audit, using the offline regression classes and a copy of V4 layouts."""
from pathlib import Path
import tempfile,subprocess,shutil,hashlib,json,csv,itertools,sys
if not __debug__:raise RuntimeError('checks required')
root=Path(__file__).resolve().parents[2]
base=root/'.runtime_sandbox/m4_farm_walk'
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
with tempfile.TemporaryDirectory(dir=base) as d:
    tmp=Path(d)
    cp=tmp/'cp.args'
    cp.write_text('-cp\n"'+tmp.name+';target/classes;'+';'.join(deps)+'"\n')
    shutil.copytree(review/'terrain-v4',tmp/'layouts')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',tmp,root/'tools/m4/FarmWalk.java'],cwd=base,check=True)
    out=subprocess.check_output(['java','-Xmx256m','@'+str(cp),'com.ashenrealms.rpg.gui.FarmWalk',tmp/'layouts'],cwd=base,text=True)
rows=list(csv.DictReader(out.splitlines(),delimiter='\t'))
assert len(rows)==756
assert {(int(r['floor']),int(r['from']),int(r['to']),float(r['step'])) for r in rows}=={
    (f,s,t,v) for f,s,t,v in itertools.product(range(1,8),range(7),range(1,7),[1.,2.1,2.8]) if s!=t}
file=review/'farm-walk.tsv'
if sys.argv[1:]==['--write']:file.write_text(out,newline='\n')
assert out==file.read_text()
print(len(rows),max(float(r['maxGap']) for r in rows),max(float(r['endGap']) for r in rows),hashlib.sha256(file.read_bytes()).hexdigest())
