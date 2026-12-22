"""Run only on temporary copies of the pinned synthetic solo and duo climbs."""
import hashlib,json,shutil,subprocess,tempfile
import sqlite3
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET

if not __debug__:raise RuntimeError("assertions required")
root=Path('.runtime_sandbox/m4_townwalk64')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
jar=root/'target/AshenRPG.jar'
assert digest(jar)=='c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8'

sources=['review/m4/probe/ClimbFixture.java','tools/m5/FinaleProbe.java','tools/m5/AtomicGuardianProbe.java']
originals={}
with tempfile.TemporaryDirectory() as folder:
    work=Path(folder)
    for label,series,name,snapshot in [('before','wallet','wallet','won'),('after','pair1','duo','floor')]:
        hashes=json.loads(Path('review/m4',name+'-journey64.json').read_bytes())['hashes']
        assert digest(jar)==hashes[jar.as_posix()]
        for file in Path('review/m4/terrain-v4').glob('*.yml'):
            assert digest(file)==hashes[file.as_posix()]
        path=root/('seals-'+series)/'run'/f'{snapshot}-7.db'
        assert not list(path.parent.glob(path.name+'-*'))
        originals[path]=hashes[path.as_posix()]
        assert digest(path)==originals[path]
        (work/label).mkdir()
        copy=work/label/'fixture.db'
        shutil.copyfile(path,copy)
        assert digest(copy)==originals[path]
    build=Path('.runtime_sandbox/m4_townwalk71')
    candidate=build/'target/AshenRPG.jar'
    assert digest(candidate)=='74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136'
    xml,=(build/'target/surefire-reports').glob('TEST-*.EconomyCreditTest.xml')
    paths=[Path(p).resolve(strict=True) for p in ET.parse(xml).find(".//property[@name='java.class.path']").get('value').split(';') if p]
    assert paths[0]==(build/'target/test-classes').resolve()
    assert all(p.suffix=='.jar' and p.is_relative_to((Path.home()/'.m2/repository').resolve()) for p in paths[2:])
    cp=work/'classpath.args'
    cp.write_text('-cp\n"'+';'.join(p.as_posix() for p in [work.resolve(),candidate.resolve(),paths[0],*paths[2:]])+'"\n')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',work,*sources],check=True)
    subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.database.FinaleProbe',work],check=True)

    def run(mode):
        proc=subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
            'com.ashenrealms.rpg.database.AtomicGuardianProbe',work,mode],
            check=True,text=True,stdout=subprocess.PIPE)
        line,=[s for s in proc.stdout.splitlines() if s.startswith(mode+' ')]
        print(line,flush=True)
        return line.split()[1]

    target=work/'after/fixture.db'
    original=work/'voted.db'
    with closing(sqlite3.connect(target)) as src,closing(sqlite3.connect(original)) as dst:
        src.backup(dst)
    failed=run('abort')
    with closing(sqlite3.connect(target.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS baseline',(original.resolve().as_uri()+'?mode=ro',))
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        tables=[r[0] for r in db.execute("SELECT name FROM baseline.sqlite_master WHERE type='table'")]
        assert len(tables)==16
        for name in tables:
            assert name.isidentifier()
            old=f'SELECT * FROM baseline.{name}'
            new=f'SELECT * FROM main.{name}'
            for a,b in [(old,new),(new,old)]:
                assert db.execute(a+' EXCEPT '+b).fetchone() is None,name
        print('abort: all 16 tables unchanged',flush=True)
    fresh=run('new')
    assert fresh!=failed
    with closing(sqlite3.connect(target.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS baseline',(original.resolve().as_uri()+'?mode=ro',))
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        old='SELECT * FROM baseline.item_tx_ledger'
        new='SELECT * FROM main.item_tx_ledger'
        assert db.execute(old+' EXCEPT '+new).fetchone() is None
        rows=db.execute(new+' EXCEPT '+old).fetchall()
        owners=dict(db.execute('SELECT uuid,gold FROM baseline.players'))
        def bag(schema):
            return {(u,g,m):q for u,g,m,q in db.execute(
                f'SELECT owner_uuid,owner_generation_id,material_id,quantity FROM {schema}.material_balances')}
        balances=bag('baseline')
        assert len(owners)==2 and len(rows)==4
        actions={'VALTHERA_MATERIALS_V1','ENDLESS_V1/qa64_finale'}
        assert {(r[1],r[2]) for r in rows}=={(u,a) for u in owners for a in actions}
        for row in rows:
            payload=json.loads(row[3])
            k=payload['kill']
            assert k['owner']==row[1] and k['generation']==row[8]==1 and k['encounter']==fresh
            if row[2]=='VALTHERA_MATERIALS_V1':
                owners[row[1]]+=payload['gold']
                for mat,qty in payload['materials'].items():
                    key=row[1],1,mat
                    balances[key]=balances.get(key,0)+qty
            else:
                assert payload['number']==1
        assert dict(db.execute('SELECT uuid,gold FROM main.players'))==owners
        assert balances==bag('main')
        print('new encounter and reversed replay: 2 rewards, 2 clears, balances match')
assert all(digest(p)==h for p,h in originals.items())
print('preserved QA64 inputs, candidate',digest(candidate))
