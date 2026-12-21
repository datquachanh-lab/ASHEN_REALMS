"""Validate the market queue over immutable archived Paper inputs."""
from economy_reconcile import *
import subprocess,shutil,sys,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=Path('.runtime_sandbox/m4_townwalk24')
target=build/'target'
out=build/('auction-queue-'+sys.argv[1])
out.mkdir()
manifest=json.loads((report/'auction-readback.json').read_bytes())
probe=report/'probe/AuctionQueue.java'
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
assert target.resolve().as_posix()+'/classes' in cp.replace(chr(92),'/')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
subprocess.run(['javac','-proc:none','@'+str(args),'-d',str(out),str(probe)],check=True)
from itertools import permutations
for path in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())]:
    assert digest(path)==digest(build/path)
for name,n in [('focused-reports',95),('target/surefire-reports',1936)]:
    suites=[ET.parse(p).getroot() for p in (build/name).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[n,0,0,0]
initial,posted=manifest['checks'][:2]
before=snapshot(Path(initial['source']),initial['sha'])
source=Path(posted['source'])
opened=snapshot(source,posted['sha'])
assert audit(before,opened)['openLots']==1
seller=opened['auction_listings'][0]['seller_uuid']
buyers=sorted(p['uuid'] for p in opened['players'] if p['gold']==150)
assert len(buyers)==2 and seller not in buyers
result=[]
for plan in ['AB','BA',*map(''.join,permutations('ABR'))]:
    folder=out/plan
    folder.mkdir()
    db=folder/'fixture.db'
    shutil.copyfile(source,db)
    log=folder/'read.log'
    cmd=['java','-Xmx192m','@'+str(args),'com.ashenrealms.rpg.database.AuctionQueue',str(folder),plan,seller,*buyers]
    with log.open('xb') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    assert 'verified '+plan in log.read_text(errors='replace').splitlines()
    final=snapshot(db,digest(db))
    verified=audit(before,final,opened)
    assert verified['openLots']==0 and verified['receipts']==(2 if plan[0]=='R' else 3)
    balances=money(final,identities(final))
    for name,uid in zip('RAB',[seller,*buyers]):
        gold=(0 if plan[0]=='R' else 120) if name=='R' else 30 if name==plan[0] else 150
        stones=(10 if plan[0]=='R' else 7) if name=='R' else 3 if name==plan[0] else 0
        assert balances[uid,1,'gold']==gold and balances[uid,1,'stone_t3']==stones
    assert digest(source)==posted['sha']
    result.append(dict(order=plan,db=digest(db),log=digest(log),**verified))
    print(plan,verified)
summary=dict(seed=initial['sha'],opened=posted['sha'],probe=digest(probe),inputs=digest(build/'pom.xml'),
             focused=digest(build/'focused.log'),regression=digest(build/'regression.log'),cases=result)
with (out/'summary.json').open('x') as f:json.dump(summary,f,indent=2)
