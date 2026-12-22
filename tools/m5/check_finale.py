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

sources=['review/m4/probe/ClimbFixture.java','tools/m5/FinaleProbe.java','tools/m5/EndlessPairProbe.java']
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
    xml,=(root/'target/surefire-reports').glob('TEST-*.EconomyCreditTest.xml')
    paths=[Path(p).resolve(strict=True) for p in ET.parse(xml).find(".//property[@name='java.class.path']").get('value').split(';') if p]
    assert paths[0]==(root/'target/test-classes').resolve()
    assert all(p.suffix=='.jar' and p.is_relative_to((Path.home()/'.m2/repository').resolve()) for p in paths[2:])
    cp=work/'classpath.args'
    cp.write_text('-cp\n"'+';'.join(p.as_posix() for p in [work.resolve(),jar.resolve(),paths[0],*paths[2:]])+'"\n')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',work,*sources],check=True)
    subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.database.FinaleProbe',work],check=True)
    snapshots=dict(zip(('before','after'),originals,strict=True))
    for label,path in snapshots.items():
        target=work/label/'fixture.db'
        with closing(sqlite3.connect(target.resolve().as_uri()+'?mode=ro',uri=True)) as db:
            db.execute('ATTACH DATABASE ? AS baseline',(path.resolve().as_uri()+'?mode=ro&immutable=1',))
            assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            tables=[r[0] for r in db.execute("SELECT name FROM baseline.sqlite_master WHERE type='table'")]
            assert len(tables)==16
            for table in tables:
                assert table.isidentifier()
                old=f'SELECT * FROM baseline.{table}'
                new=f'SELECT * FROM main.{table}'
                assert db.execute(old+' EXCEPT '+new).fetchone() is None,table
                extra=db.execute(new+' EXCEPT '+old).fetchall()
                if label=='after' and table=='item_tx_ledger':
                    assert len(extra)==2 and {r[1] for r in extra}=={r[0] for r in db.execute('SELECT uuid FROM players')}
                    assert all(r[2]=='ETERNAL_VOTE_V1/qa64_finale' and r[8]==1 for r in extra)
                else:
                    assert not extra,table
            print(label,'16 tables reconciled')
    pair=['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
          'com.ashenrealms.rpg.database.EndlessPairProbe',work]
    source=work/'after/fixture.db'
    split=work/'split/fixture.db'
    split.parent.mkdir()
    with closing(sqlite3.connect(source)) as src,closing(sqlite3.connect(split)) as dst:
        src.backup(dst)
    attempt=subprocess.run([*pair,'split'],check=True,text=True,stdout=subprocess.PIPE)
    line,=[s for s in attempt.stdout.splitlines() if s.startswith('split ')]
    _,encounter,paid,unpaid=line.split()
    assert paid!=unpaid
    with closing(sqlite3.connect(split.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS baseline',(source.resolve().as_uri()+'?mode=ro',))
        assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        for table,key in [('players','uuid'),('material_balances','owner_uuid'),('item_tx_ledger','owner_uuid')]:
            a=f'SELECT * FROM baseline.{table} WHERE {key}=?'
            b=f'SELECT * FROM main.{table} WHERE {key}=?'
            for old,new in [(a,b),(b,a)]:
                assert db.execute(old+' EXCEPT '+new,(unpaid,unpaid)).fetchone() is None,table
        extra=db.execute('SELECT * FROM main.item_tx_ledger EXCEPT SELECT * FROM baseline.item_tx_ledger').fetchall()
        assert len(extra)==2 and {r[2] for r in extra}=={'VALTHERA_MATERIALS_V1','ENDLESS_V1/qa64_finale'}
        assert all(r[1]==paid and r[8]==1 and json.loads(r[3])['kill']['encounter']==encounter for r in extra)
        print('confirmed rollback for second member only',flush=True)
    print(line,flush=True)
    recovery=subprocess.run([*pair,'catch-up',encounter,paid,unpaid],check=True,text=True,stdout=subprocess.PIPE)
    notice,=[s for s in recovery.stdout.splitlines() if s.startswith('catch-up ')]
    fresh=notice.split()[1]
    assert fresh!=encounter
    with closing(sqlite3.connect(split.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS baseline',(source.resolve().as_uri()+'?mode=ro',))
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        final=db.execute('SELECT * FROM main.item_tx_ledger EXCEPT SELECT * FROM baseline.item_tx_ledger').fetchall()
        assert len(final)==4 and set(extra).issubset(final)
        new=set(final)-set(extra)
        assert {r[2] for r in new}=={'VALTHERA_MATERIALS_V1','ENDLESS_V1/qa64_finale'}
        assert all(r[1]==unpaid and r[8]==1 and json.loads(r[3])['kill']['encounter']==fresh for r in new)
    print(notice,flush=True)
    subprocess.run(pair,check=True)
    with closing(sqlite3.connect((work/'after/fixture.db').resolve().as_uri()+'?mode=ro',uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        db.execute('ATTACH DATABASE ? AS baseline',(snapshots['after'].resolve().as_uri()+'?mode=ro&immutable=1',))
        for table in ['item_instances','player_equipment','player_floors','item_tx_ledger']:
            assert db.execute(f'SELECT * FROM baseline.{table} EXCEPT SELECT * FROM main.{table}').fetchone() is None
            if table!='item_tx_ledger':
                assert db.execute(f'SELECT * FROM main.{table} EXCEPT SELECT * FROM baseline.{table}').fetchone() is None
        rows=db.execute('SELECT * FROM main.item_tx_ledger EXCEPT SELECT * FROM baseline.item_tx_ledger').fetchall()
        assert len(rows)==34,len(rows)
        clears,rewards={},{}
        gold=dict(db.execute('SELECT uuid,gold FROM baseline.players'))
        def balances(schema):
            return {(u,g,m):q for u,g,m,q in db.execute(
                f'SELECT owner_uuid,owner_generation_id,material_id,quantity FROM {schema}.material_balances')}
        bag=balances('baseline')
        initial_gold=gold.copy()
        initial_bag=bag.copy()
        for row in rows:
            owner,action,payload=row[1],row[2],json.loads(row[3])
            if action=='ETERNAL_VOTE_V1/qa64_finale':continue
            kill=payload['kill']
            assert kill['owner']==owner and kill['generation']==row[8]==1
            if action=='ENDLESS_V1/qa64_finale':
                clears[owner,payload['number']]=kill
            else:
                assert action=='VALTHERA_MATERIALS_V1'
                rewards[owner,kill['encounter']]=kill
                gold[owner]+=payload['gold']
                for material,count in payload['materials'].items():
                    key=owner,1,material
                    bag[key]=bag.get(key,0)+count
        assert gold==dict(db.execute('SELECT uuid,gold FROM main.players'))
        assert bag==balances('main')
        assert len(clears)==len(rewards)==16
        owners=[r[0] for r in db.execute('SELECT uuid FROM players')]
        for n in range(1,9):
            pair=[clears[owner,n] for owner in owners]
            assert len({(k['encounter'],k['mob']) for k in pair})==1
            for k in pair:
                assert rewards.pop((k['owner'],k['encounter']))==k
        assert not rewards
        for owner in owners:
            gained={m:q-initial_bag.get((u,g,m),0) for (u,g,m),q in bag.items()
                    if u==owner and q!=initial_bag.get((u,g,m),0)}
            print(owner,'gold delta',gold[owner]-initial_gold[owner],'materials delta',gained)
        print('16 clears paired with 16 distinct rewards, gold and materials reconciled, items and seals unchanged')
assert all(digest(p)==h for p,h in originals.items())
print("preserved",digest(jar),*originals.values())
