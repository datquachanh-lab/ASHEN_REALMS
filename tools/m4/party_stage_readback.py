"""Run stage lookup on a private copy of the seven-character season snapshot."""
from pathlib import Path
from xml.etree import ElementTree as ET
from contextlib import closing
import tempfile,subprocess,shutil,json,sqlite3,hashlib
assert __debug__
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def contents(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return hashlib.sha256('\n'.join(db.iterdump()).encode()).hexdigest()

build=Path('.runtime_sandbox/m4_townwalk42')
source=Path('.runtime_sandbox/m4_endless/chamber3/server')
seed=source/'plugins/AshenRPG/ashen_realms.db'
owners=source/'owners.txt'
assert sha(seed)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
assert sha(owners)=='37a017e199bca244c4c2a898a521860be46df05e396fff9d87f14c7038f4e901'
before=contents(seed)
base=sha(seed)
with closing(sqlite3.connect(seed.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
    counts=[db.execute("select count(*) from item_tx_ledger where action='ENDLESS_V1/sandbox-council' and owner_uuid=? and owner_generation_id=1",(id,)).fetchone()[0] for id in owners.read_text().splitlines()]
    assert counts==[0,0,7,7,7,7,7]
out=Path(tempfile.mkdtemp(prefix='stage-',dir=build))
xml=next((build/'focused-reports').glob('TEST-*.xml'))
cp=ET.parse(xml).find('.//property[@name="java.class.path"]').get('value')
assert str((build/'target/classes').resolve()) in cp.split(';')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
probe=Path('review/m4/probe/PartyStageReadback.java')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',str(out),str(probe)],check=True)
shutil.copyfile(owners,out/'owners.txt')
sample=out/'sample.db'
shutil.copyfile(seed,sample)
assert not sample.samefile(seed) and sha(sample)==base
log=out/'read.log'
with log.open('x') as f:
    result=subprocess.run(['java','-Xmx256m','@'+str(args),'com.ashenrealms.rpg.listeners.PartyStageReadback',str(out)],stdout=f,stderr=subprocess.STDOUT)
assert result.returncode==0,log
expected='stage-pairs aligned=11 mismatch=10 stages=[1, 1, 8, 8, 8, 8, 8]'
assert expected in log.read_text(errors='replace').splitlines()
assert sha(seed)==base and contents(sample)==before
report=dict(scope='Offline readback of Paper season copy and synthetic party pairs. No player connections.',clears=counts,result=expected,
            logicalHash=before,files={p.as_posix():sha(p) for p in [seed,owners,probe,log,sample]})
with Path('review/m4/party-stage-readback.json').open('x') as f:json.dump(report,f,indent=2)
print(expected)
