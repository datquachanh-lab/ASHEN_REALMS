"""Verify the quest reward history on the stopped Summit sandbox."""
from trail_paper import c,out,read
from pathlib import Path
from collections import Counter
from contextlib import closing
import json,sys,sqlite3,xml.etree.ElementTree as ET
assert __debug__ and sys.argv[1].isalnum()
build=c.pf.sandbox/'m4_townwalk33'
c.dst=d=build/('summit-'+sys.argv[1])
sha=c.pf.sha
seed=c.pf.sandbox/'m4_endless/chamber3/server/plugins/AshenRPG/ashen_realms.db'
saved=d/'ran-AshenRPG/ashen_realms.db'
assert sha(seed)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
assert sha(d/'ran-AshenRPG.jar')==sha(build/'target/AshenRPG.jar')=='a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'
assert sha(d/'QuestRewardsProbe.java')==sha(Path('tools/m5/QuestRewardsProbe.java'))
assert sha(d/'QuestRewardsProbe.jar')==sha(d/'ran.jar')
prior=read(out/'paper.json')
assert c.verify('fit','false')==prior['worlds']
assert sha(c.server/'plugins/AshenRPG.jar')==prior['files']['server/plugins/AshenRPG.jar']
assert sha(c.server/'plugins/AshenRPG/ashen_realms.db')=='b503d247df23adaf024cc7c88217945c914a29960ab9fb186ad8640d7c154fee'
def tables(file):
    assert not list(file.parent.glob(file.name+'-*'))
    with closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {name:Counter(db.execute('select * from "'+name.replace('"','""')+'"')) for name, in
            db.execute("select name from sqlite_master where type='table'")}
before,after=tables(seed),tables(saved)
assert len(before)==16 and before==after,[k for k in before if before[k]!=after.get(k)]
log=(d/'fit.log').read_text(encoding='utf8')
assert log.count('survey-ended summit 56 rewards')==1 and 'survey-error' not in log
import re
owners=(c.pf.sandbox/'m4_endless/chamber3/server/owners.txt').read_text().splitlines()
assert len(set(owners))==len(owners)==7
lines={}
for raw in log.splitlines():
    if '[QuestRewardsProbe] reward-line ' not in raw:continue
    i,f,n,body=raw.split('reward-line ')[1].split(' ',3)
    key=int(i),int(f),int(n)
    assert key not in lines
    lines[key]=re.sub('§.', '', body)
assert len(lines)==7*(9+7*7)
checked=0
totals=[]
names=['Valthera','Sylvaris','Khazrund','Drak’Gor','Noctharis','Draconis','Aetherion']
with closing(sqlite3.connect(seed.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
    for i,owner in enumerate(owners):
        rows=db.execute("""SELECT payload_json FROM item_tx_ledger WHERE owner_uuid=? AND owner_generation_id=1
            AND action='VALTHERA_QUEST_V1' AND state='DELIVERED' AND request_key LIKE '%/step/%'""",(owner,))
        records=[json.loads(row[0]) for row in rows]
        byid={r['quest']:r for r in records}
        assert len(records)==len(byid)==35
        for f,name in enumerate(names,1):
            gold=0
            for n in range(1,6):
                r=byid[f'q_world_{f:02}_{n:02}']
                gold+=r['gold']
                msg=lines[i,f,n+1]
                assert msg.startswith(f"Bước {n} · +{r['gold']} vàng"),msg
                assert msg.count('+')==1+len(r['stones'])+len(r['proofs'])
                for stone,count in r['stones'].items():assert f"+{count} đá T{stone[-1]}" in msg
                for proof in r['proofs']:
                    label=('Chìa khóa thử thách' if proof==f'challenge_key_world_{f:02}' else
                        'Ấn '+name if proof==f'floor_{f:02}_seal' else proof.replace('_',' ').title())
                    assert '+ '+label in msg,(msg,proof)
                checked+=1
            assert lines[i,0,f]==f'{f} · {name} · 5/5 · {gold} vàng'
            if i==0:totals.append(lines[i,0,f])
assert checked==245
tests={}
for path,count in [('focused-reports',256),('target/surefire-reports',1964)]:
    reports=[ET.parse(p).getroot() for p in (build/path).glob('TEST-*.xml')]
    assert sum(len(r.findall('testcase')) for r in reports)==count
    assert all(int(r.get(k))==0 for r in reports for k in ('failures','errors','skipped'))
    tests[path]=dict(xml=len(reports),tests=count)
result=dict(tests=tests,hashes={str(f.relative_to(c.pf.sandbox)):sha(f) for f in [build/'focused.log',build/'regression.log',build/'package.log',d/'fit.log',d/'ran.jar',d/'ran-AshenRPG.jar',d/'QuestRewardsProbe.java',seed,saved]},unchanged={k:v.total() for k,v in before.items()},checked_steps=checked,profiles=len(owners),summaries=totals)
print(tests,result['unchanged'])
data=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
report=out/'quest-rewards.json'
if report.exists():assert report.read_bytes()==data.encode()
else:report.write_bytes(data.encode())
