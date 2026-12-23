"""Synthetic character creation through first T2. Uses the recorded offline QA93 classpath."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,re,sqlite3
from contextlib import closing
from collections import Counter
import yaml
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parents[2]
base=root/'.runtime_sandbox/m4_townwalk93'
target=base/'target'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,msg):
    if not ok:raise ValueError(msg)
check(len(sys.argv)==3 and sys.argv[1] in ['--run','--report-only'] and re.fullmatch('[a-z0-9]+',sys.argv[2]),'arguments')
out=base/('arrival94-'+sys.argv[2])
evidence=json.loads((root/'review/m4/reputation93-offline.json').read_bytes())
check(sha(target/'AshenRPG.jar')==evidence['jar'] and sha(base/'regression.log')==evidence['regression']['log'],'build')
sources=[root/'review/m4/probe/ClimbFixture.java',root/'tools/m6/Training94.java',root/'tools/m6/Arrival94.java']
log=out/'arrival.log'
if sys.argv[1]=='--run':
    out.mkdir()
    xml=next((target/'surefire-reports').glob('TEST-*.ValtheraReputationTest.xml'))
    cp=ET.parse(xml).find('.//property[@name="java.class.path"]').get('value')
    libs=[Path(p).resolve(strict=True) for p in cp.split(os.pathsep) if p]
    cp=os.pathsep.join(p.as_posix() for p in libs)
    check(libs[:2]==[target/'test-classes',target/'classes'],'build path')
    check(all(p.suffix=='.jar' and p.is_relative_to(Path.home()/'.m2/repository') for p in libs[2:]),'cache')
    archive=out/'inputs.tar'
    subprocess.run(['git','-c','core.autocrlf=false','archive','--format=tar','--output='+str(archive),
        'db21889b189cdad478eb3fb5d402931ba7f0f9fd','src/main/resources/config','review/m4/terrain-v4'],cwd=root,check=True)
    subprocess.run(['tar','-xf',archive,'-C',out],check=True)
    for f in (base/'src/main/resources/config').glob('*.yml'):
        check(sha(f)==sha(out/f.relative_to(base)),'configuration')
    args=out/'args'
    args.write_text('-cp\n"'+out.as_posix()+os.pathsep+cp.replace('\\','/')+'"\n',encoding='utf8')
    subprocess.run(['javac','-proc:none','--release','21','-encoding','UTF-8','@'+str(args),'-d',out,*sources],check=True)
    with log.open('xb') as f:
        result=subprocess.run(['java','-Xmx512m','-XX:ActiveProcessorCount=3','-Dfile.encoding=UTF-8','@'+str(args),
            'com.ashenrealms.rpg.database.Arrival94',out],cwd=out,stdout=f,stderr=subprocess.STDOUT)
    if result.returncode:
        print('\n'.join(log.read_text(errors='replace').splitlines()[-14:]))
        sys.exit(result.returncode)
rows={}
cfg=out/'src/main/resources/config'
recipes={r['template-id']:r for r in yaml.safe_load((cfg/'recipes.yml').read_bytes())['recipes']}
upgrade=next(r for r in yaml.safe_load((cfg/'enhancement.yml').read_bytes())['tier-upgrades'] if r['from']=='T1')
for line in log.read_text(errors='replace').splitlines():
    if not line.startswith('ARRIVAL '):continue
    _,label,kills,attempts,revision,gold=line.split()
    check(label not in rows,'duplicate sample')
    db=out/label/'fixture.db'
    check(not list(db.parent.glob('fixture.db-*')),'sidecars')
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        check(c.execute('pragma integrity_check').fetchall()==[('ok',)],'integrity')
        check(c.execute('select max(version) from schema_migrations').fetchone()==(4,),'version')
        check(c.execute('select count(*) from players').fetchone()==(1,),'player')
        check(c.execute('select count(*) from item_instances').fetchone()==(1,),'item')
        counts=dict(c.execute('select action,count(*) from item_tx_ledger group by action'))
        check(counts=={'CRAFT_T1':1,'TIER_UPGRADE':int(attempts),'VALTHERA_QUEST_V1':11,
                       'VALTHERA_MATERIALS_V1':int(kills)},counts)
        owner,race,job,gender,done,balance=c.execute('select uuid,race,player_class,gender,tutorial_completed,gold from players').fetchone()
        check(label=='-'.join((race.upper(),gender,job.upper())) and done==1 and balance==int(gold),'profile '+label)
        weapon={'arcanist':'staff','warden':'tower_mace','vanguard':'greatsword','ranger':'longbow'}[job]
        check(c.execute('select owner_uuid,owner_generation_id,template_id,tier,revision from item_instances').fetchone()
              ==(owner,1,'wpn_'+job+'_'+weapon,2,int(revision)) and int(attempts)==int(revision),'ownership')
        rewards,objectives,loot=[],{},{}
        instance,template=c.execute('select instance_id,template_id from item_instances').fetchone()
        recipe=recipes[template]
        wallet,coins,rolls,stone_drops=Counter(),0,[],[]
        for act,who,gen,state,data,pin in c.execute('select action,owner_uuid,owner_generation_id,state,payload_json,payload_hash from item_tx_ledger order by rowid'):
            check((who,gen,state)==(owner,1,'DELIVERED') and hashlib.sha256(data.encode()).hexdigest()==pin,'receipt')
            payload=json.loads(data)
            if act=='VALTHERA_QUEST_V1':
                if 'quest' in payload:
                    rewards.append(payload['quest'])
                    coins+=payload['gold']
                    wallet.update(payload['stones'])
                else:objectives[payload['encounter']]=payload
            if act=='VALTHERA_MATERIALS_V1':
                hit=payload['kill']
                loot[hit['encounter']]=hit
                coins+=payload['gold']
                wallet.update(payload['materials'])
                if payload['materials'].get('stone_t1',0)>0:stone_drops.append(len(loot))
            if act=='CRAFT_T1':
                check(payload['instanceId']==instance and payload['templateId']==template,'craft')
                coins-=recipe['gold-cost']
                for part in ('material-a','material-b'):
                    wallet[recipe[part]['id']]-=recipe[part]['amount']
            if act=='TIER_UPGRADE':
                rolls.append(len(loot))
                last=len(rolls)==int(attempts)
                check(payload['instanceId']==instance and payload['revision']==len(rolls) and payload['succeeded']==last
                      and payload['tierBefore']=='T1' and payload['tierAfter']==('T2' if last else 'T1'),'upgrade')
                coins-=upgrade['gold-cost']
                wallet['stone_t1']-=upgrade['stone-cost']
            check(coins>=0 and all(q>=0 for q in wallet.values()),'overdraw')
        saved=Counter(dict(c.execute('select material_id,quantity from material_balances where owner_uuid=? and owner_generation_id=1',(owner,))))
        check(saved==wallet and coins==balance,'wallet '+label)
        check(sorted(rewards)==['q_world_01_01','q_world_01_02','q_world_01_03'],'quest awards')
        check(len(loot)==int(kills) and len(objectives)==8 and all(loot.get(k)==v for k,v in objectives.items()),'hunt proof')
    rows[label]=dict(hunts=int(kills),attempts=int(attempts),revision=int(revision),gold=int(gold),rolls=rolls,stone_drops=stone_drops)
check(len(rows)==56 and len({key.split('-')[0] for key in rows})==7,'coverage')
print(json.dumps(dict(build=evidence['jar'],log_sha256=sha(log),sources={s.name:sha(s) for s in sources},
    synthetic=['blade hit','dodge','encounters','inventory ACK'],client='NOT_RUN',samples=rows),indent=2))
