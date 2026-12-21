"""Check live journal reads against saved ledger balances before/after the extra hunts."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil,sqlite3,yaml
from contextlib import closing
from xml.etree import ElementTree as ET
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
root=Path('review/m4')
base=Path('.runtime_sandbox/m4_townwalk11')
src=base.parent/'m4_townwalk09'
target=base/'target'
assert __debug__ and sys.argv[1].isalnum()
assert sha(target/'AshenRPG.jar')==json.loads((root/'departure-offline.json').read_bytes())['jar']
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
out=base/('departure-'+sys.argv[1])
out.mkdir()
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
assert str(target.resolve()) in cp
args=out/'fixture.args'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
files=[root/'probe'/(n+'.java') for n in ('ArsenalCosts','ClimbFixture','ArsenalJourney','DepartureJourney')]
subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(args),'-d',str(out),*map(str,files)],check=True)
def snapshot(p):
    assert not list(p.parent.glob('*.db-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        owner,gen=c.execute('select * from character_generations').fetchone()
        assert gen==1
        tiers=[r[0] for r in c.execute('select tier from player_equipment join item_instances using(instance_id) where owner_generation_id=1 and durability>0')]
        assert len(tiers)==7
        return owner,tiers,dict(c.execute('select material_id,quantity from material_balances')),hashlib.sha256('\n'.join(c.iterdump()).encode()).hexdigest()
cases={}
with (out/'owners.txt').open('x') as f:
    for phase,source in [('costs',src/'costs-02'),('finish',src/'finish-02')]:
        evidence=json.loads((root/f'arsenal-{phase}.json').read_bytes())
        for j in evidence['jobs']:
            name=j['job']
            p=source/name/('batch/fixture.db' if phase=='costs' else 'fixture.db')
            assert sha(p)==evidence['hashes'][p.as_posix()]
            k=phase+'-'+name
            folder=out/k
            folder.mkdir()
            shutil.copyfile(p,folder/'fixture.db')
            cases[k]=(p,sha(p),snapshot(p))
            print(k,cases[k][2][0],file=f)
log=out/'notices.log'
with log.open('x',encoding='utf8') as f:
    subprocess.run(['java','-Xmx384m','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','@'+str(args),'com.ashenrealms.rpg.database.DepartureJourney',str(out)],check=True,stdout=f,stderr=subprocess.STDOUT)
lines=[s.split(' ',3) for s in log.read_text(encoding='utf8').splitlines() if s.startswith('notice ')]
assert len(lines)==56
prices={r['stone-tier']:r['stone-cost'] for r in yaml.safe_load(Path('src/main/resources/config/enhancement.yml').read_bytes())['tier-upgrades']}
result=[]
for k,(p,h,before) in cases.items():
    assert sha(p)==h and snapshot(out/k/'fixture.db')==before
    owner,tiers,wallet,_=before
    for floor in range(1,8):
        [msg]=[m for _,who,n,m in lines if k==who and int(n)==floor]
        count=sum(t<=floor for t in tiers)
        if not count or floor==7:
            assert not msg
            continue
        need=count*prices['T'+str(floor)]
        have=wallet.get('stone_t'+str(floor),0)
        assert f'Ví {have}/{need} ' in msg and ('Thiếu' in msg)==(have<need)
        if have<need:assert f'Thiếu {need-have} đá T{floor}.' in msg
        assert ('cần nâng các bậc trước' in msg)==any(t<floor for t in tiers)
        result.append(dict(profile=k,floor=floor,held=have,need=need,lines=msg))
        print(k,floor,have,need)
assert result and all(i['profile'].startswith('costs-') for i in result)
with (root/'departure-samples.json').open('x',encoding='utf8') as f:
    json.dump(dict(scope='offline persisted slots, no physical player',checks=len(lines),notices=result,silent=len(lines)-len(result),
        sources={p.as_posix():h for p,h,_ in cases.values()},hashes={p.as_posix():sha(p) for p in files+[target/'AshenRPG.jar',log]}),f,ensure_ascii=False,indent=2)
