"""Run from the QA71 worktree. No Paper, live DB or client access."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sqlite3,subprocess,tempfile

if not __debug__:raise RuntimeError('Assertions required')
def digest(p):return sha256(p.read_bytes()).hexdigest()

sources=[Path('tools/m4/OnboardingProbe.java')]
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

    roster=[line.split()[1:] for line in run.stdout.splitlines() if line.startswith('hero ')]
    file=work/'fixture.db'
    assert not list(work.glob('fixture.db-*'))
    with closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
        player={}
        for uid,race,gender,role,level,xp,floor,gold,tutorial in db.execute(
                'select uuid,race,gender,player_class,level,xp,current_floor,gold,tutorial_completed from players'):
            assert (level,xp,floor,gold,tutorial)==(1,0,1,150,1)
            player[uid]=[race.upper(),gender,role.upper()]
        assert len(player)==56 and sorted(player.values())==sorted(roster)
        axes=[sorted(set(col)) for col in zip(*roster)]
        assert list(map(len,axes))==[7,2,4] and len(set(map(tuple,roster)))==56
        receipts=set()
        for uid,gen,action,payload,h,state in db.execute(
                'select owner_uuid,owner_generation_id,action,payload_json,payload_hash,state from item_tx_ledger'):
            assert uid not in receipts and (gen,action,state)==(1,'VALTHERA_QUEST_V1','DELIVERED')
            assert json.loads(payload)==dict(quest='q_world_01_01',gold=150,stones={},proofs=[])
            assert sha256(payload.encode()).hexdigest()==h
            receipts.add(uid)
        assert receipts==set(player)
        assert db.execute('select count(*) from material_balances').fetchone()==(0,)
    print(json.dumps(dict(scope='QA71 services on disposable SQLite V4. Training starts at completion API. No Paper or client.',
        jar=digest(candidate),sources={p.as_posix():digest(p) for p in [*sources,Path('tools/m4/check_onboarding.py')]},
        restarts=2,profiles=len(roster),races=axes[0],genders=axes[1],classes=axes[2],
        firstQuestReceipts=len(receipts),goldPerProfile=150,openFloors=[1]),indent=2))
