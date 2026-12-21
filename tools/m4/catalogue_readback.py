"""Validate the current compiled catalogue over immutable archived Paper inputs."""
from economy_reconcile import *
import subprocess,shutil,sys,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=Path('.runtime_sandbox/m4_townwalk18')
target=build/'target'
out=build/('catalogue-'+sys.argv[1])
out.mkdir()
manifest=json.loads((report/'auction-readback.json').read_bytes())
probe=report/'probe/CatalogueReadback.java'
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
assert target.resolve().as_posix()+'/classes' in cp.replace(chr(92),'/')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
subprocess.run(['javac','-proc:none','@'+str(args),'-d',str(out),str(probe)],check=True)
checks=[]
for j,ref in enumerate(manifest['checks']):
    p=Path(ref['source'])
    before=snapshot(p,ref['sha'])
    assert len(before['auction_listings'])==int(j==1)
    owners=list(identities(before))
    listing=before['auction_listings'][0] if j==1 else {}
    folder=out/str(j)
    folder.mkdir()
    db=folder/'fixture.db'
    shutil.copyfile(p,db)
    cmd=['java','-Xmx192m','@'+str(args),'com.ashenrealms.rpg.database.CatalogueReadback',str(folder),
         manifest['request'] if j==1 else '-',listing.get('seller_uuid','-'),*owners]
    log=folder/'read.log'
    with log.open('x') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    assert 'catalogue verified 210' in log.read_text(errors='replace').splitlines()
    assert digest(p)==ref['sha'] and not list(folder.glob('fixture.db-*'))
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert sha256('\n'.join(c.iterdump()).encode()).hexdigest()==ref['logicalHash']
    checks.append(dict(snapshot=ref['sha'],reads=210,log=digest(log)))
files=[p for p in Path('src').rglob('*') if p.is_file()]+[Path('pom.xml')]
assert all(digest(p)==digest(build/p) for p in files)
tests={}
for folder,expected in [('focused-reports',69),('target/surefire-reports',1926)]:
    suites=[ET.parse(p).getroot() for p in (build/folder).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[expected,0,0,0]
    tests[folder]=expected
classes={p.name:digest(p) for p in (target/'classes').rglob('*.class') if p.stem in ('AuctionManager','PaperAuction')}
assert len(classes)==2
with (report/'catalogue-offline.json').open('x') as f:
    json.dump(dict(scope='Offline classpath on copies. No client, no live command dispatch.',probe=digest(probe),
        tests=tests,classes=classes,checks=checks),f,indent=2)
print(checks)
