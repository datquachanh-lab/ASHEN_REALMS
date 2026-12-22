"""Offline QA61. One ordinary kill by two fresh Vanguard characters, without other transactions."""
import argparse
import json
import re
from hashlib import sha256
from pathlib import Path
from uuid import UUID
from zipfile import ZipFile

import yaml
from economy_reconcile import digest, identities, key, money, require, snapshot

ROOT = Path(".runtime_sandbox")
DB = "server/plugins/AshenRPG/ashen_realms.db"
SEED = "137e74b8bfd54d7f380467a306377443c84cc9de50eb8d00eade87ab0331fefc"
BUILD = "6b52799186f000c3163d47707fd927d75a78b89d2c02f78338642140462598da"
WIN, SHARE = "VALTHERA_MATERIALS_V1", "PARTY_HUNT_XP_V1"
MOBS = {"valthera_"+m for m in ("ash_boar","ashen_wolf","hollow_archer","moss_crawler")}


SESSIONS={"QA61":"m4_townwalk61","QA61R":"m4_townwalk61r","QA61K":"m4_townwalk61k",
          "QA63":"m4_townwalk63","QA64":"m4_townwalk64","QA71":"m4_townwalk71"}
K_SEED="2284833e01409126fe8ced3341a7b89f7c283025589b45ed37fb6fa4b729825f"
WALLET_BUILD="180018f968601399803b7e5094e37afe1bb1ff137807365fdc3c171b889db0e5"
CREDIT_BUILD="c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8"
TEAM_BUILD="74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136"


def baseline(session):
    require(session in SESSIONS,"unknown session")
    builds={"QA63":WALLET_BUILD,"QA64":CREDIT_BUILD,"QA71":TEAM_BUILD}
    if session in builds:
        return ROOT/SESSIONS["QA61K"]/DB,K_SEED,builds[session]
    return ROOT/"m4_townwalk57"/DB,SEED,BUILD


def inputs(session="QA61",*,source_only=False):
    folder=ROOT/SESSIONS[session]
    jar=folder/("target/AshenRPG.jar" if source_only else "server/plugins/AshenRPG.jar")
    db,seed,build=baseline(session)
    require(digest(jar)==build==digest(folder/"target/AshenRPG.jar"),"wrong hunt build")
    with ZipFile(jar) as z:
        cfg=yaml.safe_load(z.read("config/valthera.yml"))
        terrain=json.loads(z.read("config/terrain_v4.json"))
    patch,=[a for a in terrain if a["floor"]==1 and a["zone"]==1]
    require((patch["low"],patch["high"])==(1,3),"unexpected level band")
    for id in MOBS:
        mob=cfg["mobs"][id]
        require(mob["tier"]=="NORMAL" and mob["loot_table_id"]=="world_01_normal","tier")
        stats=mob["stats"]
        require((stats["xp_reward"],stats["gold_min"],stats["gold_max"])==(25,10,15),"reward table")
    limits={r["item"]:(r["min_qty"],r["max_qty"]) for r in cfg["loot"]["world_01_normal"]["rolls"]}
    before=snapshot(db,seed)
    require(all(r["level"]==1 and r["xp"]==0 and r["player_class"]=="vanguard"
                and r["tutorial_completed"]==1 for r in before["players"]),"initial party")
    return folder,before,limits


def unique(pairs):
    result=dict(pairs)
    require(len(result)==len(pairs),"duplicate JSON field")
    return result


def verify(before,after,limits):
    gen=identities(before,2)
    require(gen==identities(after,2),"generation changed")
    require(before["auction_listings"]==after["auction_listings"],"market changed")
    old=before["item_tx_ledger"]
    rows=after["item_tx_ledger"]
    require(len(rows)==len(old)+2 and all(r in rows for r in old),"expected two new receipts")
    require(len({r["tx_id"] for r in rows})==len(rows),"duplicate transaction")
    got={}
    for r in rows:
        if r in old:
            continue
        action=r["action"]
        require(action in (WIN,SHARE) and action not in got,"unexpected action")
        require(r["state"]=="DELIVERED" and r["delivery_attempt"] is None,"unresolved")
        require(sha256(r["payload_json"].encode()).hexdigest()==r["payload_hash"],"payload hash")
        p=json.loads(r["payload_json"],object_pairs_hook=unique,parse_float=lambda _:None)
        owner=r["owner_uuid"]
        require(owner in gen and r["owner_generation_id"]==gen[owner],"receipt owner")
        encounter=p["kill"]["encounter"]
        require(str(UUID(encounter))==encounter,"encounter")
        stem=f"{action}/{encounter}/{owner}"
        request=f"{stem}/{gen[owner]}"
        require(r["request_key"]==request and r["tx_id"]==key(stem if action==WIN else request),"receipt identity")
        got[action]=(r,p,owner)
    source,loot,killer=got[WIN]
    share,peer,ally=got[SHARE]
    kill=loot["kill"]
    require(killer!=ally and peer["source"]==source["tx_id"] and peer["kill"]==kill,"wrong link")
    require(kill["owner"]==killer and type(kill["generation"]) is int and kill["generation"]==gen[killer]
            and type(kill["playerLevel"]) is int and kill["playerLevel"]==1,"finisher")
    require(kill["mob"] in MOBS and type(kill["level"]) is int and 1<=kill["level"]<=3,"wrong encounter")
    require(peer["recipient"]==dict(id=ally,generation=gen[ally],level=1)
            and all(type(peer["recipient"][k]) is int for k in ("generation","level")),"recipient")
    require(set(peer)=={"kill","recipient","source","xp"} and set(loot)=={"kill","xp","gold","materials"},"reward fields")
    require((loot["xp"],peer["xp"])==(13,12),"split")
    require(type(loot["gold"]) is int and 10<=loot["gold"]<=15,"gold")
    balances=money(before,gen)
    balances[killer,gen[killer],"gold"]+=loot["gold"]
    for item,n in loot["materials"].items():
        require(item in limits and type(n) is int and limits[item][0]<=n<=limits[item][1],"material range")
        balances[killer,gen[killer],item]+=n
    require(dict(balances)==dict(money(after,gen)),"balance mismatch")
    for player in before["players"]:
        current,=[r for r in after["players"] if r["uuid"]==player["uuid"]]
        expected=dict(player,updated_at=current["updated_at"],xp=13 if player["uuid"]==killer else 12,
                      gold=balances[player["uuid"],gen[player["uuid"]],"gold"])
        require(current==expected,"character delta")
    return dict(encounter=kill["encounter"],mob=kill["mob"],level=kill["level"],
                source=source["tx_id"],share=share["tx_id"],killer=killer,ally=ally,
                generation=gen,xp=[loot["xp"],peer["xp"]],gold=loot["gold"],materials=loot["materials"])


def closed_session(session,lines,log):
    require(lines and lines[-1]=="0","not stopped cleanly")
    _,seed,build=baseline(session)
    require(lines[0]=="ashen_realms.db "+seed and lines[-2]==session+" "+build,"session or seed mismatch")
    save=log.rfind("All dimensions are saved")
    require(0<=log.rfind("Stopping server")<save<log.rfind("All I/O tasks to complete")
            and "Reconcile kill" not in log,"unresolved save or kill")


def reconcile(before,after,limits,log):
    matching=[line for line in log.splitlines() if "[Valthera] Kill[" in line]
    if not matching and before["item_tx_ledger"]==after["item_tx_ledger"]:
        gen=identities(before,2)
        require(gen==identities(after,2) and dict(money(before,gen))==dict(money(after,gen))
                and before["auction_listings"]==after["auction_listings"],"unexplained wallet delta")
        def profiles(data):
            return {p["uuid"]:{k:v for k,v in p.items() if k!="updated_at"} for p in data["players"]}
        require(profiles(before)==profiles(after),"unexplained character delta")
        return dict(status="NOT_RUN",reason="No recorded hunt settlement",receipts_added=0)
    result=verify(before,after,limits)
    require(len(matching)==1,"missing unique Paper credit")
    killer=result["killer"]
    expected=(f'[Valthera] Kill[encounter={result["encounter"]}, owner={killer}, '
              f'generation={result["generation"][killer]}, mob={result["mob"]}, '
              f'level={result["level"]}, playerLevel=1] Result[receipt={result["source"]}, '
              'creditedNow=true, materials=')
    require(expected in matching[0],"wrong Paper kill or source")
    details=matching[0].split(expected,1)[1].strip()
    parsed=re.fullmatch(r"\{([^{}]*)\}, xp=13, gold=(\d+)\]",details)
    require(parsed and int(parsed[2])==result["gold"],"Paper totals")
    pairs=[e.split("=") for e in parsed[1].split(", ")] if parsed[1] else []
    require(unique([(k,int(v)) for k,v in pairs])==result["materials"],"Paper materials")
    return dict(result,status="MATCHED_LOG_AND_DB")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--session",choices=SESSIONS,required=True)
    parser.add_argument("--preflight",action="store_true")
    args=parser.parse_args()
    folder,before,limits=inputs(args.session)
    if args.preflight:
        _,seed,_=baseline(args.session)
        require(not (folder/"paper.log").exists() and not (folder/"launch.log").exists(),"session already used")
        require(snapshot(folder/DB,seed)==before,"not a fresh copy")
        if args.session=="QA71":
            from qa71_preflight import check_layout
            check_layout(folder/"server","71")
        print("PREPARED only. No runtime result.",limits)
        return
    lines=(folder/"launch.log").read_text().splitlines()
    log=(folder/"paper.log").read_text(errors="replace")
    closed_session(args.session,lines,log)
    fingerprint=digest(folder/DB)
    result=reconcile(before,snapshot(folder/DB,fingerprint),limits,log)
    print(json.dumps(dict(result,session=args.session,db=fingerprint,scope="Paper log and DB only"),indent=2))


if __name__=="__main__":
    main()
