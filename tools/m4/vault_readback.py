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
doc=json.loads((root/'vault-paper.json').read_bytes())
base=Path('.runtime_sandbox/m4_vault')
sources=[base/'gate-input/fixture.db',base/'play/after-first.db',base/'play/server/plugins/AshenRPG/ashen_realms.db']
assert __debug__ and sys.argv[1].isalnum()
for f in sources:assert digest(f)==doc['hashes'][f.as_posix()]
ids=(base/'gate-input/owners.txt').read_text().splitlines()
assert len(set(ids))==5 and len(ids)==5 and doc['guild'].split(':')[1]==ids[0]
pay,take=[doc['receipts'][key] for key in ('1','2')]
with closing(sqlite3.connect(sources[-1].resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
    assert dict(c.execute("select tx_id,owner_uuid from item_tx_ledger where action='GUILD_RESERVE_V1'"))=={pay:ids[1],take:ids[2]}
    assert {r[0] for r in c.execute("select uuid from players where guild_id=?",(doc['guild'],))}==set(ids[:3])
build=Path('.runtime_sandbox/m4_townwalk17')
target=build/'target'
jar=target/'AshenRPG.jar'
assert digest(jar)=='1116cb243205c69b098441ae044febed578096a8c8b9368fee8fb8add7ac5df2'
from zipfile import ZipFile
classes=target/'classes'
with ZipFile(jar) as z:
    compiled=list((classes/'com/ashenrealms/rpg').rglob('*.class'))
    assert compiled and all(z.read(f.relative_to(classes).as_posix())==f.read_bytes() for f in compiled)
inputs={p.as_posix():digest(p) for p in [Path('pom.xml'),*(f for f in Path('src').rglob('*') if f.is_file())]}
assert all(digest(build/p)==v for p,v in inputs.items())
tests={}
for folder,n in [('focused-reports',66),('target/surefire-reports',1923)]:
    suites=[ET.parse(p).getroot() for p in (build/folder).glob('TEST-*.xml')]
    assert [sum(int(t.get(k)) for t in suites) for k in ('tests','failures','errors','skipped')]==[n,0,0,0]
    tests[folder]=n
out=build/('readback-'+sys.argv[1])
out.mkdir()
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
args=out/'args.txt'
args.write_text('-cp\n"'+out.resolve().as_posix()+';'+jar.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
probe=root/'probe/VaultReadback.java'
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
    with log.open('x') as f:subprocess.run(['java','-Xmx256m','@'+str(args),'com.ashenrealms.rpg.database.VaultReadback',str(d),doc['guild'],pay,take],stdout=f,stderr=subprocess.STDOUT,check=True)
    lines=[s for s in log.read_text(errors='replace').splitlines() if s.startswith('statement ')]
    expected=[]
    for cycle in range(2):
        for i in range(5):
            for live in ('true','false'):
                for mode in ('recent',pay,take):
                    value='empty'
                    if not j or live=='false' or i>=3:value='denied'
                    elif (i==1 and mode in ('recent',pay)) or (i==0 and mode==pay):value=pay+' true stone_t3 9'
                    elif (i==2 and mode in ('recent',take)) or (i==0 and mode==take):value=take+' false stone_t3 7'
                    expected.append(f'statement {cycle} {i} {live} {mode} {value}')
    assert lines==expected,(set(expected)-set(lines),set(lines)-set(expected))
    assert inspect(db)==before and digest(p)==doc['hashes'][p.as_posix()]
    checks.append(dict(source=p.as_posix(),sha=digest(p),logicalHash=before,lookups=len(lines),log=digest(log)))
    print(p,'OK')
with (root/'vault-readback.json').open('x') as f:json.dump(dict(jar=digest(jar),probe=digest(probe),tests=tests,classes=len(compiled),inputHash=sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest(),receipts=[pay,take],checks=checks),f,indent=2)
