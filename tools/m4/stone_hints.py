"""Re-run the mini boss hint survey on isolated townwalk23 test output."""
from pathlib import Path
from hashlib import sha256
import xml.etree.ElementTree as ET
import json,subprocess,sys
assert __debug__ and sys.argv[1].isalnum()
base=Path('.runtime_sandbox/m4_townwalk23')
def digest(f):return sha256(f.read_bytes()).hexdigest()
inputs=[Path('pom.xml')]+[p for p in Path('src').rglob('*') if p.is_file()]
assert all(digest(p)==digest(base/p) for p in inputs)
for folder,n in [('focused-reports',82),('target/surefire-reports',1933)]:
    suites=[ET.parse(p).getroot() for p in (base/folder).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[n,0,0,0]
out=base/('stone-hints-'+sys.argv[1])
out.mkdir()
cp=suites[0].find('.//property[@name="java.class.path"]').get('value').replace(chr(92),'/')
assert (base/'target/classes').resolve().as_posix() in cp
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp+'"\n')
probe=Path('review/m4/probe/MiniStoneSurvey.java')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',str(out),str(probe)],check=True)
f=out/'result.tsv'
with f.open('xb') as stream:
    subprocess.run(['java','-Xmx192m','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','@'+str(args),'com.ashenrealms.rpg.gui.MiniStoneSurvey',str(out)],stdout=stream,check=True)


rows=f.read_text(encoding='utf8').splitlines()
assert len(rows)==len({s.split('\t')[1] for s in rows})==28
print(len(inputs),len(rows),digest(f))
