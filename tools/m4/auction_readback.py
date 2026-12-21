from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET
from contextlib import closing
import sqlite3,json,subprocess,shutil,sys
def digest(f):return sha256(f.read_bytes()).hexdigest()
def inspect(p):
    assert not list(p.parent.glob(p.name+'-*'))
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute("pragma integrity_check").fetchone()==('ok',)
        assert c.execute("select count(*) from sqlite_master where type='table'").fetchone()[0]>=16
        return sha256('\n'.join(c.iterdump()).encode()).hexdigest()
root=Path('review/m4')
doc=json.loads((root/'auction-paper.json').read_bytes())
base=Path('.runtime_sandbox/m4_auction2')
sources=[base/'gate-input/fixture.db',base/'play/after-first.db',base/'play/server/plugins/AshenRPG/ashen_realms.db']
assert __debug__ and sys.argv[1].isalnum()
for f in sources:assert digest(f)==doc['hashes'][f.as_posix()]
with closing(sqlite3.connect(sources[-1].resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
    rows=dict(c.execute("select tx_id,owner_uuid from item_tx_ledger where action IN ('AH_OPEN_V1','AH_SELL_V1','AH_BUY_V1')"))
    assert len(rows)==3 and set(rows)==set(doc['receipts'].values())
    seller,buyer=[rows[doc['receipts'][k]] for k in ('AH_SELL_V1','AH_BUY_V1')]
    assert rows[doc['receipts']['AH_OPEN_V1']]==seller
    ids=[row[0] for row in c.execute('select * from character_generations')]
    assert len(set(ids))==5 and {seller,buyer}<=set(ids)
    [(code,)]=c.execute("select distinct request_key from item_tx_ledger where action IN ('AH_OPEN_V1','AH_SELL_V1','AH_BUY_V1')")
    assert code.startswith('lot1/')
    code=code[5:]
build=Path('.runtime_sandbox/m4_townwalk16')
target=build/'target'
jar=target/'AshenRPG.jar'
assert digest(jar)==json.loads((root/'auction-history-offline.json').read_bytes())['jar']
out=build/('readback-'+sys.argv[1])
out.mkdir()
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+jar.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
probe=root/'probe/AuctionReadback.java'
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',str(out),str(probe)],check=True)
checks=[]
for j,p in enumerate(sources):
    d=out/str(j)
    d.mkdir()
    db=d/'fixture.db'
    before=inspect(p)
    shutil.copyfile(p,db)
    (d/'owners.txt').write_text('\n'.join(ids))
    log=d/'read.log'
    with log.open('x') as f:subprocess.run(['java','-Xmx256m','@'+str(args),'com.ashenrealms.rpg.database.AuctionReadback',str(d),code],stdout=f,stderr=subprocess.STDOUT,check=True)
    lines=[s for s in log.read_text(errors='replace').splitlines() if s.startswith('statement ')]
    assert len(lines)==10
    for i in range(2):
        for id in ids:
            expected=['empty',{seller:'OPEN stone_t3 3 120'}.get(id,'empty'),{seller:'SOLD stone_t3 3 120',buyer:'BOUGHT stone_t3 3 120'}.get(id,'empty')][j]
            assert f'statement {i} {id} {expected}' in lines
    assert inspect(db)==before and digest(p)==doc['hashes'][p.as_posix()]
    checks.append(dict(source=p.as_posix(),sha=digest(p),logicalHash=before,lookups=20,log=digest(log)))
    print(p,'OK')
with (root/'auction-readback.json').open('x') as f:json.dump(dict(jar=digest(jar),probe=digest(probe),request=code,checks=checks),f,indent=2)
