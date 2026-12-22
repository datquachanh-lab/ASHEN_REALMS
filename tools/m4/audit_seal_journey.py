"""Independently replay balances in ledger insertion order, snapshot by snapshot."""
import json,hashlib,sqlite3,sys,re,yaml,math
from collections import Counter
from pathlib import Path
from contextlib import closing
if not __debug__:raise RuntimeError('assertions required')
current=sys.argv[2:]==['--qa64']
assert (current or len(sys.argv)==2) and sys.argv[1].isalnum()
base=Path('.runtime_sandbox')/('m4_townwalk64' if current else 'm4_sealroute')
out=base/('seals-'+sys.argv[1])
cfg=base/'src/main/resources/config'
files=[base/'target/AshenRPG.jar',cfg/'recipes.yml',cfg/'enhancement.yml',out/'journey.log',out/'ClimbFixture.java',Path('tools/m4/seal_journey.py'),Path(__file__).relative_to(Path.cwd())]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
expected='c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8' if current else '182d6790449af71ef17be6e978232e1b670ed0d3cd913500b4ae0bbe0822d00b'
assert sha(files[0])==expected
files.extend([Path('review/m4/probe/ClimbFixture.java'),Path('review/m4/grade-book.json')])
design=json.loads(files[-1].read_bytes())['floors']
if current:
    from zipfile import ZipFile
    layouts=sorted(Path('review/m4/terrain-v4').glob('*.yml'))
    assert len(layouts)==7
    files.extend(layouts)
    with ZipFile(files[0]) as jar:
        for name in ('recipes.yml','enhancement.yml','items.yml','runes.yml','terrain_v4.json'):
            assert jar.read('config/'+name)==(cfg/name).read_bytes()
            if cfg/name not in files:files.append(cfg/name)
    fixture=files[4].read_text(encoding='utf8')
    assert 'trial.damage(eid,member,hp-1)' in fixture and 'member.life(),List.of(member),1).getFirst()' in fixture
from xml.etree import ElementTree as ET
focused,regression=(432,2053) if current else (202,1860)
for stage,count in [('focused',focused),('regression',regression)]:
    folder=('focused-reports' if stage=='focused' else 'target/surefire-reports') if current else stage+'-xml'
    xml=list((base/folder).glob('TEST-*.xml'))
    suites=[ET.parse(p).getroot() for p in xml]
    assert sum(len(s.findall('testcase')) for s in suites)==count
    assert not any(s.findall('.//'+tag) for s in suites for tag in ('error','failure','skipped'))
    required='.EconomyCreditTest' if current and stage=='focused' else '.SealRouteTest'
    assert sum(s.get('name','').endswith(required) for s in suites)==1
    logpath=base/(stage+'.log')
    files.append(logpath)
    assert 'BUILD SUCCESS' in logpath.read_text(errors='replace')
assert len(xml)==(295 if current else 249)
route_checks=[]
recipe=next(r for r in yaml.safe_load(files[1].read_bytes())['recipes'] if r['template-id']=='wpn_vanguard_greatsword')
rules={r['from']:r for r in yaml.safe_load(files[2].read_bytes())['tier-upgrades']}
log=files[3].read_text(encoding='utf8',errors='replace')
checks={}
if current:
    assert '\ufffd' not in log
    for f,hp,minimum in re.findall(r'^wallet-verified (\d+) (\d+) (\d+)$',log,re.M):
        assert int(f) not in checks and int(hp)>0 and int(minimum)==(int(hp)+99)//100
        checks[int(f)]=dict(guardianHP=int(hp),minimum=int(minimum),walletAfterReopen=True)
    assert set(checks)==set(range(1,8))
[(owner,sword)]=re.findall(r'climb-complete ([a-f0-9-]+) ([a-f0-9-]+)',log)
summary=[list(map(int,s.split())) for s in re.findall('climb-floor ([0-9 ]+)',log)]
steps=[list(map(int,s.split())) for s in re.findall('climb-step ([0-9 ]+)',log)]
assert len(steps)==35 and len(summary)==7
progress=[]
history=[]
for f in range(1,8):
    path=out/'run'/f'floor-{f}.db'
    assert not list(path.parent.glob(path.name+'-*'))
    files.append(path)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from schema_migrations').fetchone()==(4,)
        assert c.execute('select * from character_generations').fetchall()==[(owner,1)]
        assert all(r[0]==owner and r[1]==1 and r[3]==0 for r in c.execute('select * from pity_state'))
        c.row_factory=sqlite3.Row
        [player]=c.execute('select * from players')
        [item]=c.execute('select * from item_instances')
        [travel]=c.execute('select * from player_floors')
        for r in c.execute('select * from material_balances'):
            assert (r['owner_uuid'],r['owner_generation_id'])==(owner,1)
        wallet=Counter(dict(c.execute('select material_id,quantity from material_balances')))
        rows=[dict(r) for r in c.execute('select * from item_tx_ledger order by rowid')]
    won=out/'run'/f'won-{f}.db'
    files.append(won)
    assert not list(won.parent.glob(won.name+'-*'))
    with closing(sqlite3.connect(won.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.row_factory=sqlite3.Row
        assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
        ledger=[dict(r) for r in c.execute('select * from item_tx_ledger order by rowid')]
        assert len(ledger)+1==len(rows) and ledger==rows[:-1]
        assert c.execute('select * from item_instances').fetchall()==[item]
        assert json.loads(c.execute('select obtained_seals from player_floors').fetchone()[0])==[f'floor_{i:02}_seal' for i in range(1,f)]
        [victory]=re.findall(r'^won-route '+str(f)+r' ([a-f0-9-]+) ',log,re.M)
        assert ledger[-2]['tx_id']==victory and ledger[-2]['action']=='VALTHERA_MATERIALS_V1'
        assert ledger[-1]['request_key'].endswith('/guardian')
        [gold]=re.findall(r'^seal-route '+str(f)+r' (\d+) (\d+) '+victory,log,re.M)
        reward=json.loads(rows[-1]['payload_json'])
        assert reward['quest']==f'q_world_{f:02}_05'
        assert int(gold[0])==c.execute('select gold from players').fetchone()[0]
        assert int(gold[0])+reward['gold']==int(gold[1])==player['gold']
        values=Counter(dict(c.execute('select material_id,quantity from material_balances')))
        values.update(reward['stones'])
        assert values==wallet
        [npc]=[n for n in design[f-1]['npc'] if n['role']=='BOSS_GATEKEEPER']
        for prefix in ['key-route','won-route']:
            [line]=re.findall('^'+prefix+' '+str(f)+' (.+)$',log,re.M)
            path=[list(map(int,p)) for p in re.findall(r'\((-?\d+), (-?\d+)\)',line)]
            assert path==npc['via'][1:-1] and 'X %d Y %d Z %d'%tuple(npc['pos']) in line
        route_checks.append(dict(floor=f,guardianReceipt=victory,npc=npc['id'],via=npc['via'],goldBefore=int(gold[0]),goldAfter=int(gold[1]),newTransactions=1))
    assert history==rows[:len(history)]
    history=rows
    assert player['uuid']==travel['uuid']==item['owner_uuid']==owner and item['owner_generation_id']==1
    assert item['instance_id']==sword and item['template_id']==recipe['template-id']
    assert item['durability']==item['max_durability']==140
    assert json.loads(travel['unlocked_floors'])==list(range(1,min(f+1,7)+1))
    assert json.loads(travel['obtained_seals'])==[f'floor_{k:02}_seal' for k in range(1,f+1)]
    earned=spent=tier=revision=pity=xp=0
    level=1
    bag=Counter()
    kills={}
    quests=[]
    tx=set()
    for row in rows:
        assert row['owner_uuid']==owner and row['owner_generation_id']==1 and row['state']=='DELIVERED' and row['delivery_attempt'] is None
        assert row['tx_id'] not in tx
        tx.add(row['tx_id'])
        assert hashlib.sha256(row['payload_json'].encode()).hexdigest()==row['payload_hash']
        p=json.loads(row['payload_json'])
        key=row['request_key']
        if row['action']=='VALTHERA_MATERIALS_V1':
            k=p['kill']
            assert k['encounter'] not in kills and k['owner']==owner and k['generation']==1 and k['playerLevel']==level
            assert key=='VALTHERA_MATERIALS_V1/'+k['encounter']+'/'+owner+'/1'
            kills[k['encounter']]=k
            earned+=p['gold']; bag.update(p['materials']); xp+=p['xp']
            while level<50 and xp>=(cost:=math.floor(100*level**1.65+.5)):
                xp-=cost;level+=1
            if level==50:assert xp==0
        elif row['action']=='VALTHERA_QUEST_V1':
            if 'quest' in p:
                n,s=divmod(len(quests),5);n+=1;s+=1
                assert p['quest']==f'q_world_{n:02}_{s:02}'
                if s==3:assert tier>=min(n+1,7)
                earned+=p['gold'];bag.update(p['stones'])
                assert steps[len(quests)]==[n,s,len(kills)-sum(r[1] for r in summary[:n-1]),level,earned-spent]
                quests.append(p['quest'])
            else:
                k=p.get('kill',p)
                assert kills[k['encounter']]==k
        elif row['action']=='CRAFT_T1':
            assert not tier and p['instanceId']==sword and p['recipeId']==key==recipe['id'] and p['tier']=='T1'
            spent+=recipe['gold-cost'];tier=1
            for m in ('material-a','material-b'):bag[recipe[m]['id']]-=recipe[m]['amount']
        else:
            assert row['action']=='TIER_UPGRADE' and p['instanceId']==sword and key==sword+'/'+str(revision)
            assert p['tierBefore']=='T'+str(tier)
            r=rules[p['tierBefore']]
            spent+=r['gold-cost'];bag['stone_'+r['stone-tier'].lower()]-=r['stone-cost']
            assert p['pityTriggered']==(pity>=r['pity-threshold']) and (not p['pityTriggered'] or p['succeeded'])
            pity=0 if p['succeeded'] else pity+1
            tier+=int(p['succeeded']);revision+=1
            assert p['revision']==revision and p['pityCount']==pity and p['tierAfter']=='T'+str(tier)
        assert earned>=spent and all(v>=0 for v in bag.values())
    assert len(quests)==5*f and len(kills)==sum(r[1] for r in summary[:f])
    assert wallet==bag and player['gold']==earned-spent
    assert (player['level'],player['xp'])==(level,xp)
    assert tier==item['tier']==min(f+1,7) and revision==item['revision']
    attempts=revision-(progress[-1]['revision'] if progress else 0)
    assert summary[f-1]==[f,summary[f-1][1],level,earned-spent,attempts,revision]
    progress.append(dict(floor=f,encounters=summary[f-1][1],level=level,xp=xp,earnedTotal=earned,spentTotal=spent,
        balance=earned-spent,wallet=wallet,attempts=attempts,tier=tier,revision=revision,steps=steps[(f-1)*5:f*5],**checks.get(f,{})))
assert level==50 and len(quests)==35 and tier==7
print(json.dumps(dict(scope='One offline synthetic Human Vanguard. Class and tutorial preselected. Simulated kills and inventory acknowledgement. No live player.',
    owner=owner,generation=1,instance=sword,kills=len(kills),quests=len(quests),transactions=len(rows),upgradeMisses=revision-6,
    routes=route_checks,focused=focused,regression=regression,floors=progress,hashes={str(p.as_posix()):sha(p) for p in files}),indent=2))
