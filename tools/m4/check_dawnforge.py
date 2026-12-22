"""Run from the QA71 worktree. No Paper, live DB or client access."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sqlite3,subprocess,tempfile

if not __debug__:raise RuntimeError('Assertions required')
def digest(p):return sha256(p.read_bytes()).hexdigest()

sources=[Path('tools/m4/OnboardingProbe.java'),Path('tools/m4/DawnForgeProbe.java')]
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
        'com.ashenrealms.rpg.database.OnboardingProbe',work],check=True,text=True,stdout=subprocess.PIPE)

    file=work/'fixture.db'
    def connect():
        assert not list(work.glob('fixture.db-*'))
        return closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro&immutable=1',uri=True))
    with connect() as db:
        ids=[r[0] for r in db.execute('select uuid from players order by race,gender,player_class')]
        assert len(ids)==56
    (work/'ids').write_text('\n'.join(ids))
    run=subprocess.run(['java','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.database.DawnForgeProbe',work],check=True,text=True,stdout=subprocess.PIPE)
    with connect() as db:
        from collections import Counter
        assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
        costs={'wpn_vanguard_greatsword':150,'wpn_ranger_longbow':155,
               'wpn_arcanist_staff':160,'wpn_warden_tower_mace':165}
        reports=[line.split()[1:] for line in run.stdout.splitlines() if line.startswith('forge ')]
        assert [r[0] for r in reports]==ids
        assert db.execute('select count(*) from item_instances').fetchone()==(56,)
        stats=[]
        for uid,weapon,m,k,a in reports:
            meadow,kills,tries=map(int,(m,k,a))
            race,gender,role,gold=db.execute('select race,gender,player_class,gold from players where uuid=?',(uid,)).fetchone()
            assert weapon.startswith('wpn_'+role+'_') and 8<=meadow<=kills
            (iid,template,tier,rev,dur,maximum,gen),=db.execute(
                'select instance_id,template_id,tier,revision,durability,max_durability,owner_generation_id from item_instances where owner_uuid=?',(uid,))
            assert (template,tier,rev,gen)==(weapon,2,tries,1) and dur==maximum>0
            coins=0
            stock=Counter()
            hunted=set()
            quests=set()
            proofs=set()
            revisions=[]
            crafts=0
            for action,state,generation,payload,h in db.execute(
                    'select action,state,owner_generation_id,payload_json,payload_hash from item_tx_ledger where owner_uuid=?',(uid,)):
                assert state=='DELIVERED' and generation==1 and sha256(payload.encode()).hexdigest()==h
                r=json.loads(payload)
                if action=='VALTHERA_MATERIALS_V1':
                    kill=r['kill']
                    assert kill['owner']==uid and kill['generation']==1 and kill['encounter'] not in hunted
                    hunted.add(kill['encounter'])
                    stock.update(r['materials'])
                    coins+=r['gold']
                elif action=='VALTHERA_QUEST_V1':
                    if 'quest' in r:
                        assert r['quest'] not in quests
                        quests.add(r['quest'])
                        stock.update(r['stones'])
                        coins+=r['gold']
                    else:
                        assert r['owner']==uid and r['encounter'] not in proofs
                        proofs.add(r['encounter'])
                elif action=='CRAFT_T1':
                    assert r['instanceId']==iid and r['templateId']==weapon and r['tier']=='T1'
                    crafts+=1
                    coins-=costs[weapon]
                    stock.subtract(dict(mat_floor_01=4 if role=='vanguard' else 3,mat_floor_02=2))
                elif action=='TIER_UPGRADE':
                    assert r['instanceId']==iid and r['tierBefore']=='T1'
                    assert r['succeeded']==(r['revision']==tries) and r['tierAfter']==('T2' if r['succeeded'] else 'T1')
                    revisions.append(r['revision'])
                    coins-=200
                    stock['stone_t1']-=2
                else:raise AssertionError(action)
            assert len(hunted)==kills and len(proofs)==8 and proofs<=hunted
            assert quests=={'q_world_01_01','q_world_01_02','q_world_01_03'}
            assert crafts==1 and sorted(revisions)==list(range(1,tries+1)) and coins==gold
            actual=dict(db.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(uid,)))
            assert Counter(actual)==stock
            stats.append(dict(race=race,gender=gender,weapon=weapon,meadow=meadow,kills=kills,tries=tries,gold=gold))
        assert len({(r['race'],r['gender'],r['weapon']) for r in stats})==56
    print(json.dumps(dict(scope='QA71 synthetic level 3 kills, real loot rolls, in-memory delivery, seeded upgrade RNG 71. No Paper.',
        jar=digest(candidate),sources={p.as_posix():digest(p) for p in [*sources,Path('tools/m4/check_dawnforge.py')]},
        profiles=stats,completed=len(stats),kills=sum(r['kills'] for r in stats),
        misses=sum(r['tries']-1 for r in stats),extraHunts=sum(r['kills']>r['meadow'] for r in stats)),indent=2))
