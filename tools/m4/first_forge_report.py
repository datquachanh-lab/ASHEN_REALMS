"""Reconcile every cash flow in the 28 isolated starter journeys."""
from first_forge import *
import sqlite3,itertools
from collections import Counter
assert __debug__
out=base/('first-forge-03' if advice else 'first-forge-02')
log=out/'journey.log'
result=[]
fields='race job template quest1 before2 after2 kills2 killsCraft killsUpgrade attempts goldCraft price a b final owner item tx'.split()
for line in log.read_text(errors='replace').splitlines():
    if not line.startswith('first-forge '):continue
    row=dict(zip(fields,line.split()[1:],strict=True))
    for k in fields[3:-3]:row[k]=int(row[k])
    db=out/'runs'/(row['race']+'-'+row['job'])/'fixture.db'
    assert db.is_file() and not list(db.parent.glob('*.db-*'))
    conn=sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    assert conn.execute('pragma integrity_check').fetchone()==('ok',)
    assert conn.execute('select uuid,race,player_class,gold,current_floor from players').fetchall()==[(row['owner'],row['race'].lower(),row['job'].lower(),row['final'],1)]
    assert conn.execute('select instance_id,owner_uuid,template_id,tier,revision,owner_generation_id from item_instances').fetchall()==[(row['item'],row['owner'],row['template'],2,row['attempts'],1)]
    count=Counter()
    encounters={}
    goals={}
    cash=0
    for tx,owner,gen,action,payload,state in conn.execute('select tx_id,owner_uuid,owner_generation_id,action,payload_json,state from item_tx_ledger order by rowid'):
        assert owner==row['owner'] and gen==1 and state=='DELIVERED'
        data=json.loads(payload)
        if action=='VALTHERA_QUEST_V1' and 'encounter' in data:
            assert data['encounter'] not in goals
            goals[data['encounter']]=data
            count['goal']+=1
            continue
        count[action]+=1
        if action=='VALTHERA_QUEST_V1':
            step=count[action]
            assert data['quest']==f'q_world_01_0{step}' and step<=3
            if step==2:assert cash==row['before2'] and data['stones']=={'stone_t1':2}
            cash+=data['gold']
            if step<=2:assert cash==row['quest1' if step==1 else 'after2']
        elif action=='VALTHERA_MATERIALS_V1':
            assert data['kill']['mob'].startswith('valthera_')
            key=data['kill']['encounter']
            assert key not in encounters
            encounters[key]=data['kill']
            cash+=data['gold']
        elif action=='CRAFT_T1':
            assert data['tier']=='T1' and data['instanceId']==row['item'] and tx==row['tx'] and cash==row['goldCraft']
            cash-=row['price']
        elif action=='TIER_UPGRADE':
            won=count[action]==row['attempts']
            assert data['instanceId']==row['item'] and data['succeeded']==won and data['tierBefore']=='T1'
            assert data['tierAfter']==('T2' if won else 'T1') and data['revision']==count[action]
            cash-=200
        else:raise AssertionError(action)
        assert cash>=0
    assert len(goals)==8 and all(encounters[k]==v for k,v in goals.items())
    assert count['VALTHERA_QUEST_V1']==3 and count['CRAFT_T1']==1 and count['TIER_UPGRADE']==row['attempts']
    assert count['VALTHERA_MATERIALS_V1']==row['killsUpgrade'] and row['final']==cash
    row.update(rows=sum(count.values()),dbSHA256=sha(db))
    conn.close()
    result.append(row)
assert len(result)==len({r['item'] for r in result})==len({r['owner'] for r in result})==28
jobs={r['job'] for r in result}
races={r['race'] for r in result}
assert len(jobs)==4 and len(races)==7 and set(itertools.product(races,jobs))=={(r['race'],r['job']) for r in result}
for job in sorted(jobs):
    print(job,[(min(a),max(a)) for k in ['kills2','killsCraft','killsUpgrade','goldCraft','final'] for a in [[r[k] for r in result if r['job']==job]]])
print(sum(r['rows'] for r in result),sum(r['killsUpgrade'] for r in result))
data=dict(jar=sha(target/'AshenRPG.jar'),log=sha(log),probe=sha(out/'FirstForgeJourney.java'),scope='synthetic SQLite, simulated kills and inventory acknowledgement',samples=result)
if advice:
    quotes={l.split()[1]:int(l.split()[2]) for l in log.read_text(errors='replace').splitlines() if l.startswith('forge-advice ')}
    for row in result:
        row['ownedAdviceChecks']=quotes[row['owner']]
        assert row['ownedAdviceChecks']==row['killsUpgrade']-row['killsCraft']+1
save=Path('review/m4/first-forge-advice.json' if advice else 'review/m4/first-forge.json')
if save.exists():assert json.loads(save.read_bytes())==data
else:
    with save.open('x') as f:json.dump(data,f,indent=2)
