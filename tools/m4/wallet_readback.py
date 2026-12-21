"""Offline wallet versus independent SQLite balances for five test players per snapshot."""
from economy_reconcile import *
import sys,subprocess,shutil,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=Path('.runtime_sandbox/m4_townwalk19')
target=build/'target'
out=build/('wallet-'+sys.argv[1])
out.mkdir()
probe=report/'probe/WalletReadback.java'
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
assert target.resolve().as_posix()+'/classes' in cp.replace(chr(92),'/')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
subprocess.run(['javac','-proc:none','@'+str(args),'-d',str(out),str(probe)],check=True)
refs={}
for name in ['auction','vault','trade']:
    refs.update({Path(k):v for k,v in json.loads((report/(name+'-paper.json')).read_bytes())['hashes'].items() if k.endswith('.db')})
for name,location in [('economy','m4_townwalk17/economy'),('catalogue','m4_townwalk18/paper-01')]:
    for rec in json.loads((report/(name+'-paper.json')).read_bytes())['runs']:
        refs[Path('.runtime_sandbox')/location/rec['label']/'after.db']=rec['db']
assert len(refs)==13
checks=[]
valid={f'stone_t{i}' for i in range(1,8)}|{f'mat_floor_{i:02d}' for i in range(1,15)}
def logical(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        return sha256('\n'.join(c.iterdump()).encode()).hexdigest()
for j,(p,h) in enumerate(refs.items()):
    data=snapshot(p,h)
    gen=identities(data)
    funds=money(data,gen)
    assert set(gen.values())=={1}
    expected=['balance '+k+' '+str(funds[k,1,'gold'])+''.join(f' {a}={funds[k,1,a]}' for a in sorted(valid) if funds[k,1,a]>0) for k in gen]
    folder=out/str(j)
    folder.mkdir()
    db=folder/'fixture.db'
    shutil.copyfile(p,db)
    cmd=['java','-Xmx192m','@'+str(args),'com.ashenrealms.rpg.database.WalletReadback',str(folder),*gen]
    log=folder/'read.log'
    with log.open('x') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    assert [line for line in log.read_text(errors='replace').splitlines() if line.startswith('balance ')]==expected
    assert digest(p)==h and logical(p)==logical(db)
    checks.append(dict(source=p.as_posix(),sha=h,log=digest(log),owners=len(expected)))
files=[p for p in Path('src').rglob('*') if p.is_file()]+[Path('pom.xml')]
assert all(digest(p)==digest(build/p) for p in files)
tests={}
for folder,expected in [('focused-reports',72),('target/surefire-reports',1929)]:
    suites=[ET.parse(p).getroot() for p in (build/folder).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[expected,0,0,0]
    tests[folder]=expected
classes={p.name:digest(p) for p in (target/'classes').rglob('*.class') if p.stem in ('AuctionManager','PaperAuction')}
assert len(classes)==2
with (report/'wallet-offline.json').open('x') as f:
    json.dump(dict(scope='Read only on copies. No live client.',probe=digest(probe),tests=tests,classes=classes,checks=checks),f,indent=2)
print('verified',len(checks),'snapshots',sum(r['owners'] for r in checks),'balances')
