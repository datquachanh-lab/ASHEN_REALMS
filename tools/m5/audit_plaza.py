"""Reconcile the stopped two-plaza Paper survey with its candidate and grid."""
from eternal_grid import grid
from trail_paper import c,out,read
from pathlib import Path
import json,sys,zipfile,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk30'
work=build/('summit-'+sys.argv[1])
sha=c.pf.sha
resource=Path('src/main/resources/config/eternal_walk_v5.txt')
assert grid()==resource.read_text()
with zipfile.ZipFile(work/'ran-AshenRPG.jar') as jar:
    assert jar.read('config/'+resource.name)==resource.read_bytes()
assert sha(work/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='ac00a84420b147c78b6072f05c9a66263ca9040ecc0f4ff0fe69f6cd1ef56b4c'
assert sha(work/'PlazaProbe.java')==sha(Path('tools/m5/PlazaProbe.java'))
assert sha(work/'PlazaProbe.jar')==sha(work/'ran.jar')
c.dst=work
prior=read(out/'paper.json')
assert c.verify('fit','false')==prior['worlds']
assert sha(c.server/'plugins/AshenRPG.jar')==prior['files']['server/plugins/AshenRPG.jar']
text=(work/'fit.log').read_text(encoding='utf8')
assert text.count('survey-ended summit 25 plaza')==1 and 'survey-error' not in text
rows=[]
gates='DAWNWATCH SYLVARIS KHAZRUND DRAKGOR NOCTHARIS DRACONIS AETHERION ETERNAL'.split()
for line in text.splitlines():
    if '[PlazaProbe] plaza-ok ' not in line:continue
    i,gate,x,z,n,t=line.split('plaza-ok ')[1].split()
    j=len(rows)
    assert int(i)==j and gate==(gates[j//2] if j<16 else 'ETERNAL_HOME')
    assert (int(x),int(z))==((0,44*(j%2)) if j<16 else (((j-16)%3-1)*8,((j-16)//3-1)*8))
    assert 0<int(n)<=12*(int(t)//10) and int(t)%10==0
    rows.append(dict(route=gate,x=int(x),z=int(z),particles=int(n),pulses=int(t)//10))
assert len(rows)==25
totals={}
for path,count in [('focused-reports',164),('target/surefire-reports',1953)]:
    reports=[ET.parse(p).getroot() for p in (build/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    totals[path]=dict(xml=len(reports),tests=count)
result=dict(tests=totals,hashes={str(f.relative_to(build)):sha(f) for f in [build/'focused.log',build/'regression.log',build/'package.log',work/'fit.log',work/'ran.jar',work/'ran-AshenRPG.jar',work/'PlazaProbe.java']},grid=sha(resource),routes=rows)
print(totals,len(rows),sum(row['particles'] for row in rows))
data=json.dumps(result,indent=2)+'\n'
report=out/'plaza-paper.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
