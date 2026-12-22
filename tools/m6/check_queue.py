"""Run from the QA71 worktree. No Paper, live DB or client access."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sqlite3,subprocess,tempfile

if not __debug__:raise RuntimeError('Assertions required')
def digest(p):return sha256(p.read_bytes()).hexdigest()

sources=[Path('tools/m6/EconomyQueueProbe.java')]
with tempfile.TemporaryDirectory() as folder:
    work=Path(folder)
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

    run=subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.database.EconomyQueueProbe',work],check=True,text=True,stdout=subprocess.PIPE)
    cases={}
    for line in run.stdout.splitlines():
        if not line.startswith('queue '):continue
        _,order,a,b,leader,result=line.split()
        assert order not in cases
        file=work/order/'fixture.db'
        assert not list(file.parent.glob('fixture.db-*'))
        with closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            def rows(sql):return db.execute(sql).fetchall()
            users={u:(g,clan) for u,g,clan in rows('SELECT uuid,gold,guild_id FROM players')}
            assert len(users)==5 and sum(m[0] for m in users.values())==150
            assert users[leader][1] and users[a][1]==(None if 'L' in order else users[leader][1])
            assert users[b][1] is None
            contest='B' in order
            bought=order.startswith('B')
            assert users[a][0]==(150 if order.startswith('T') or order.startswith('C') else 0)
            assert users[leader][0]==(150 if bought else 0)
            assert users[b][0]==150-users[a][0]-users[leader][0]
            listings=rows('SELECT seller_uuid,item_instance_id,price FROM auction_listings')
            assert listings==([(a,'material/1/stone_t3/10',150)] if order.startswith('A') else [])
            items=rows('SELECT owner_uuid,owner_generation_id,material_id,quantity FROM material_balances WHERE quantity!=0')
            if contest:
                assert sorted(items)==sorted([(a if bought else b,1,'stone_t3',10),
                                             (b if bought else leader,1,'stone_t3',3)])
            elif listings:assert not items
            elif order.startswith('G'):
                nonce=users[leader][1].split(':')[3]
                assert items==[(leader,1,'guild/'+nonce+'/stone_t3',10)]
            else:assert items==[(b if order.startswith('T') else a,1,'stone_t3',10)]
            ledger=rows('SELECT owner_uuid,owner_generation_id,action,payload_json,payload_hash,state,delivery_attempt FROM item_tx_ledger')
            expected={'T':[(a,'DIRECT_TRADE_V1'),(b,'DIRECT_TRADE_V1')],
                      'A':[(a,'AH_OPEN_V1')],'G':[(a,'GUILD_RESERVE_V1')]}
            if contest:
                expected[order[0]]=[(leader,'AH_OPEN_V1')]+(
                    [(leader,'AH_SELL_V1'),(b,'AH_BUY_V1')] if bought else
                    [(leader,'AH_CANCEL_V1'),(a,'DIRECT_TRADE_V1'),(b,'DIRECT_TRADE_V1')])
            assert sorted((r[0],r[2]) for r in ledger)==sorted(expected.get(order[0],[]))
            for _,gen,_,payload,h,state,attempt in ledger:
                assert gen==1 and state=='DELIVERED' and attempt is None and sha256(payload.encode()).hexdigest()==h
            cases[order]=dict(results=result.split(','),receipts=len(ledger),listed=len(listings),goldA=users[a][0],goldB=users[b][0])
            if contest:cases[order].update(goldSeller=users[leader][0],stonesB=3 if bought else 10)
    assert set(cases)==set('TGA TAG ATG AGT GAT GTA LG GL XTGA BTC BCT TBC TCB CBT CTB'.split())
    print(json.dumps(dict(scope='Offline QA71 synthetic SQLite queue. No client or Paper.',jar=digest(candidate),
        sources={p.as_posix():digest(p) for p in [*sources,Path('tools/m6/check_queue.py')]},cases=cases),indent=2))
