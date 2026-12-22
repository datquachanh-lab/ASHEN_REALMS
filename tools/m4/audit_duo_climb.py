"""Replay two-player V4 hunt, forge and gate receipts from sealed QA64 or QA71 snapshots."""
import json, math, re, sqlite3, sys, yaml
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from economy_reconcile import key

atomic=sys.argv[2:]==['--duo71']
if not __debug__ or (len(sys.argv)!=2 and not atomic) or not sys.argv[1].isalnum():
    raise SystemExit("Use python -B tools/m4/audit_duo_climb.py <run> [--duo71]")
build="71" if atomic else "64"
base=Path(".runtime_sandbox/m4_townwalk"+build)
out=base/("seals-"+sys.argv[1])
jar=base/"target/AshenRPG.jar"
hashes={}
def pin(p):
    hashes[p.as_posix()]=sha256(p.read_bytes()).hexdigest()
    return hashes[p.as_posix()]
assert pin(jar)==("74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136" if atomic else "c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8")
if atomic:pin(out/'DuoClimb.java')
with ZipFile(jar) as z:
    mobs=json.loads(z.read("config/tower_mobs.json"))
    config=yaml.safe_load(z.read("config/valthera.yml"))
    recipes=yaml.safe_load(z.read("config/recipes.yml"))["recipes"]
    recipe,=[r for r in recipes if r["template-id"]=="wpn_vanguard_greatsword"]
    rules={r["from"]:r for r in yaml.safe_load(z.read("config/enhancement.yml"))["tier-upgrades"]}
for p in [Path(__file__).relative_to(Path.cwd()),Path("tools/m4/seal_journey.py"),
          Path("review/m4/probe/ClimbFixture.java"),Path("review/m4/probe/DuoClimb.java"),out/"duo.log",
          *sorted(Path("review/m4/terrain-v4").glob("*.yml"))]:
    pin(p)
log=(out/"duo.log").read_text(encoding="utf8")
assert log.count("duo-boss ")==7 and log.count("duo-player ")==14
def factor(delta):
    for rule in config["rules"]["anti_farm_level_diff_multipliers"]:
        player="player_above_mob_min" in rule
        prefix="player_above_mob_" if player else "mob_above_player_"
        if rule[prefix+"min"] <= (delta if player else -delta) <= rule.get(prefix+"max",999):
            return rule["loot_multiplier"]
    return 1
def rounded(x):return math.floor(x+0.5)
def threshold(lv):return rounded(100*lv**1.65)
class Player:
    def __init__(self,sword):
        self.sword=sword
        self.lvl=1
        self.gold=self.xp=self.revision=self.tier=self.pity=self.steps=self.shared=self.shared_xp=0
        self.bag=Counter()
        self.kills={}
    def capacity(self):
        return sum(threshold(n) for n in range(self.lvl,50))-self.xp
    def gain(self,n):
        assert 0<=n<=self.capacity()
        self.xp+=n
        while self.lvl<50 and self.xp>=threshold(self.lvl):
            self.xp-=threshold(self.lvl)
            self.lvl+=1

people={}
history=[]
floors=[]
seen=set()
seen_hunts=set()
for floor in range(1,8):
    db=out/"run"/f"floor-{floor}.db"
    assert not list(db.parent.glob(db.name+"-*"))
    fingerprint=pin(db)
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as conn:
        conn.row_factory=sqlite3.Row
        assert conn.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert conn.execute("select count(*) from schema_migrations").fetchone()[0]==4
        def table(name):return [dict(r) for r in conn.execute("select * from "+name+" order by rowid")]
        generations=table("character_generations")
        profiles=table("players")
        wallets=table("material_balances")
        swords=table("item_instances")
        flags=table("player_floors")
        rows=table("item_tx_ledger")
    assert fingerprint==pin(db)
    assert len(profiles)==len(generations)==len(swords)==len(flags)==2
    players=re.findall(rf"^duo-player {floor} (\S+) (\S+) (\d+) (\d+)$",log,re.M)
    assert len(players)==2
    if floor==1:people={uid:Player(item) for uid,item,_,_ in players}
    assert len(people)==len(set(p.sword for p in people.values()))==2
    assert {r["uuid"]:r["generation_id"] for r in generations}==dict.fromkeys(people,1)
    assert all(r["owner_uuid"] in people and r["owner_generation_id"]==1 for r in wallets)
    boss,=re.findall(rf"^duo-boss {floor} (\S+) (\d+) (\d+) (\d+)$",log,re.M)
    eid=boss[0]
    hp,hunts,eligible=map(int,boss[1:])
    assert rows[:len(history)]==history
    new=rows[len(history):]
    history=rows
    receipts={}
    shares={}
    victories=set()
    payouts={}
    pages=set()
    for index,r in enumerate(new):
        owner=r["owner_uuid"]
        p=people[owner]
        assert r["owner_generation_id"]==1 and r["state"]=="DELIVERED" and r["delivery_attempt"] is None
        tx=r["tx_id"]
        assert tx not in seen
        seen.add(tx)
        assert sha256(r["payload_json"].encode()).hexdigest()==r["payload_hash"]
        data=json.loads(r["payload_json"])
        action=r["action"]
        req=r["request_key"]
        if action in ("PARTY_HUNT_XP_V1","VALTHERA_MATERIALS_V1"):
            k=data["kill"]
            encounter=k["encounter"]
            source=k["owner"]
            killer=people[source]
            assert k["generation"]==1 and k["playerLevel"]==killer.lvl
            assert req==f"{action}/{encounter}/{owner}/1"
            m=mobs[k["mob"]]
            assert m["floor"]==floor
            is_boss=m["tier"]=="WORLD_GUARDIAN"
            assert is_boss==(encounter==eid)
            mult=factor(killer.lvl-k["level"])
            budget=rounded(m["xp"]*mult)
            if action=="PARTY_HUNT_XP_V1":
                assert not is_boss and owner!=source and p.lvl<50 and abs(p.lvl-killer.lvl)<=5
                assert data["recipient"]==dict(id=owner,generation=1,level=p.lvl)
                assert set(data)=={"recipient","source","kill","xp"} and tx==key(req)
                assert encounter not in shares and encounter not in receipts
                assert index+1<len(new) and new[index+1]["tx_id"]==data["source"]
                assert new[index+1]["action"]=="VALTHERA_MATERIALS_V1"
                assert data["xp"]==min(budget//2,rounded(m["xp"]*factor(p.lvl-k["level"]))//2,p.capacity())
                shares[encounter]=data
                p.shared+=1
                p.shared_xp+=data["xp"]
            else:
                assert owner==source and tx==key(req[:-2])
                if is_boss:
                    assert hp==rounded(m["hp"]*1.65) and owner not in victories
                    assert k['level']==m['maxLevel']
                    payouts[owner]=dict(receipt=tx,mob=k['mob'],xp=data['xp'],gold=data['gold'],materials=data['materials'])
                    victories.add(owner)
                else:
                    assert encounter not in receipts and encounter not in seen_hunts
                    seen_hunts.add(encounter)
                    receipts[encounter]=tx
                    if encounter in shares:
                        other=shares[encounter]
                        assert other["source"]==tx and other["kill"]==k
                        budget-=other["xp"]
                    else:
                        mate,=[m for m in people.values() if m is not killer]
                        assert mate.lvl==50 or abs(mate.lvl-killer.lvl)>5 or min(
                            budget//2,rounded(m["xp"]*factor(mate.lvl-k["level"]))//2)==0
                assert data["xp"]==min(budget,p.capacity())
                assert rounded(m["goldMin"]*mult)<=data["gold"]<=rounded(m["goldMax"]*mult)
                assert all(n>0 for n in data["materials"].values())
                p.gold+=data["gold"]
                p.bag.update(data["materials"])
                assert encounter not in p.kills
                p.kills[encounter]=k
            p.gain(data["xp"])
        elif action=="VALTHERA_QUEST_V1":
            assert req.startswith(f"{action}/{owner}/1/") and tx==key(req)
            if "quest" in data:
                assert data["quest"]==f"q_world_{floor:02}_{p.steps%5+1:02}"
                p.steps+=1
                if p.steps%5==3:assert p.tier>=min(7,floor+1)
                if p.steps%5==0:assert owner in pages
                p.gold+=data["gold"]
                p.bag.update(data["stones"])
            else:
                kill=data.get("kill",data)
                assert p.kills[kill["encounter"]]==kill
                if req.endswith("/guardian"):
                    assert kill["encounter"]==eid and data["partySize"]==2 and owner not in pages
                    pages.add(owner)
        elif action=="CRAFT_T1":
            assert p.tier==0 and data["instanceId"]==p.sword and req==recipe["id"]==data["recipeId"]
            p.gold-=recipe["gold-cost"]
            for mat in ("material-a","material-b"):p.bag[recipe[mat]["id"]]-=recipe[mat]["amount"]
            p.tier=1
        else:
            assert action=="TIER_UPGRADE" and data["instanceId"]==p.sword and req==p.sword+"/"+str(p.revision)
            assert data["tierBefore"]=="T"+str(p.tier)
            rule=rules[data["tierBefore"]]
            p.gold-=rule["gold-cost"]
            p.bag["stone_"+rule["stone-tier"].lower()]-=rule["stone-cost"]
            assert data["pityTriggered"]==(p.pity>=rule["pity-threshold"])
            p.pity=0 if data["succeeded"] else p.pity+1
            p.tier+=int(data["succeeded"])
            p.revision+=1
            assert data["revision"]==p.revision and data["tierAfter"]=="T"+str(p.tier) and data["pityCount"]==p.pity
        assert p.gold>=0 and all(n>=0 for n in p.bag.values())
    assert pages==victories==set(people) and len(receipts)==hunts and set(shares)<=set(receipts)
    assert len(shares)==eligible
    result=[]
    for uid,p in people.items():
        profile,=[r for r in profiles if r["uuid"]==uid]
        flag,=[r for r in flags if r["uuid"]==uid]
        sword,=[r for r in swords if r["owner_uuid"]==uid]
        assert (uid,p.sword,str(p.lvl),str(p.gold)) in players
        assert (profile["level"],profile["xp"],profile["gold"])==(p.lvl,p.xp,p.gold)
        assert Counter({r["material_id"]:r["quantity"] for r in wallets if r["owner_uuid"]==uid})==p.bag
        assert sword["instance_id"]==p.sword and sword["owner_generation_id"]==1
        assert sword["template_id"]==recipe["template-id"] and sword["durability"]==sword["max_durability"]==140
        assert sword["revision"]==p.revision and sword["tier"]==p.tier==min(7,floor+1)
        assert json.loads(flag["obtained_seals"])==[f"floor_{n:02}_seal" for n in range(1,floor+1)]
        assert json.loads(flag["unlocked_floors"])==list(range(1,min(7,floor+1)+1))
        assert p.steps==floor*5
        result.append(dict(level=p.lvl,xp=p.xp,gold=p.gold,tier=p.tier,revision=p.revision,
                           totalSharedXp=p.shared_xp,totalSharedReceipts=p.shared))
    assert len({v["mob"] for v in payouts.values()})==1
    record=dict(floor=floor,guardian=eid,guardianHp=hp,hunts=hunts,shares=len(shares),players=result)
    if atomic:
        record["guardianRewards"]=[payouts[u] for u in people]
    floors.append(record)
assert all(p.lvl==50 and p.shared>0 for p in people.values())
print(json.dumps(dict(scope=f"QA{build} SQLite only. Synthetic encounters, assumed proximity and simulated delivery.",
                      transactions=len(history),floors=floors,hashes=hashes),indent=2))
