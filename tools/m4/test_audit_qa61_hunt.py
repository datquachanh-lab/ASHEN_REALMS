"""Exercise the read-only QA61 auditor on detached dictionaries, never SQLite writes."""
import json
from copy import deepcopy
from hashlib import sha256
from unittest import TestCase, main
from uuid import UUID

from audit_qa61_hunt import inputs, verify, WIN, SHARE, SEED, BUILD, reconcile, closed_session


def pack(row,payload):
    raw=json.dumps(payload,separators=(",",":"))
    row.update(payload_json=raw,payload_hash=sha256(raw.encode()).hexdigest())


def make(before,reverse=False,drops=False):
    after=deepcopy(before)
    a,b=after["players"][::-1] if reverse else after["players"]
    a.update(xp=13,gold=a["gold"]+11)
    b.update(xp=12)
    items={"mat_floor_02":1,"mat_floor_01":2,"stone_t1":1} if drops else {}
    for item,n in items.items():
        after["material_balances"].append(dict(owner_uuid=a["uuid"],owner_generation_id=1,material_id=item,quantity=n))
    encounter="f6f3b6b3-b638-4823-a888-5388ce92812b"
    kill=dict(encounter=encounter,owner=a["uuid"],generation=1,mob="valthera_ashen_wolf",level=2,playerLevel=1)
    for action,member in ((WIN,a),(SHARE,b)):
        owner=member["uuid"]
        stem=f"{action}/{encounter}/{owner}"
        request=stem+"/1"
        # Independent of the auditor's key helper, follow Java nameUUIDFromBytes.
        from hashlib import md5
        tx=str(UUID(bytes=md5((request if action==SHARE else stem).encode(),usedforsecurity=False).digest(),version=3))
        row=dict(action=action,owner_uuid=owner,owner_generation_id=1,tx_id=tx,request_key=request,
                 state="DELIVERED",delivery_attempt=None)
        if action==WIN:
            source=tx
            pack(row,dict(kill=kill,xp=13,gold=11,materials=items))
        else:
            pack(row,dict(kill=kill,recipient=dict(id=owner,generation=1,level=1),source=source,xp=12))
        after["item_tx_ledger"].append(row)
    return after


class Audit(TestCase):
    @classmethod
    def setUpClass(cls):
        _,cls.before,cls.limits=inputs()

    def test_wallet_session_requires_the_k_snapshot_and_its_own_jar(self):
        from audit_qa61_hunt import baseline, K_SEED, WALLET_BUILD
        db,seed,build=baseline("QA63")
        self.assertIn("m4_townwalk61k",db.parts)
        self.assertNotEqual(SEED,seed)
        self.assertNotEqual(BUILD,build)
        log="Stopping server\nAll dimensions are saved\nAll I/O tasks to complete"
        for d,j in [(SEED,BUILD),(SEED,WALLET_BUILD),(K_SEED,BUILD)]:
            with self.assertRaises(ValueError):
                closed_session("QA63",["ashen_realms.db "+d,"QA63 "+j,"0"],log)
        closed_session("QA63",["ashen_realms.db "+K_SEED,"QA63 "+WALLET_BUILD,"0"],log)

    def test_credit_guard_jar_cannot_be_swapped_with_wallet_build(self):
        from audit_qa61_hunt import baseline
        db,seed,build=baseline("QA64")
        wallet_db,wallet_seed,wallet_build=baseline("QA63")
        self.assertEqual((db,seed),(wallet_db,wallet_seed))
        self.assertNotEqual(build,wallet_build)
        log="Stopping server\nAll dimensions are saved\nAll I/O tasks to complete"
        for session,wrong in [("QA63",build),("QA64",wallet_build),("QA64",BUILD)]:
            with self.assertRaises(ValueError):
                closed_session(session,["ashen_realms.db "+seed,session+" "+wrong,"0"],log)
        closed_session("QA64",["ashen_realms.db "+seed,"QA64 "+build,"0"],log)

    def test_team_build_rejects_other_jars(self):
        from audit_qa61_hunt import baseline, K_SEED, TEAM_BUILD
        old,seed,_=baseline("QA64")
        self.assertEqual(baseline("QA71"),(old,K_SEED,TEAM_BUILD))
        log="Stopping server\nAll dimensions are saved\nAll I/O tasks to complete"
        for session in ("QA61","QA63","QA64"):
            with self.assertRaises(ValueError):
                closed_session("QA71",["ashen_realms.db "+seed,"QA71 "+baseline(session)[2],"0"],log)
        closed_session("QA71",["ashen_realms.db "+seed,"QA71 "+TEAM_BUILD,"0"],log)

    def test_saved_strafe_routes(self):
        from qa71_preflight import check_layout,ROOT,SESSIONS
        routes=check_layout(ROOT/SESSIONS['QA61K']/'server','61K')
        a,b=(routes[k]['points'] for k in 'AB')
        self.assertEqual((len(a),len(b)),(3,2))
        self.assertAlmostEqual(a[-1][0],35.5,places=3)
        self.assertGreater(b[-1][0],b[0][0])
        self.assertAlmostEqual(b[-1][0],39.983,places=3)
        self.assertEqual(a[-1][1],b[-1][1])

    def test_session_gate(self):
        log="Stopping server\nAll dimensions are saved\nAll I/O tasks to complete"
        lines=["ashen_realms.db "+SEED,"QA61K "+BUILD,"0"]
        closed_session("QA61K",lines,log)
        for name,run,body in [("QA61",lines,log),("QA61K",lines[:-1],log),
                              ("QA61K",lines,log+"\nReconcile kill"),("QA61K",lines,"")]:
            with self.assertRaises(ValueError):
                closed_session(name,run,body)

    def test_no_record_is_not_run(self):
        sample=deepcopy(self.before)
        sample["players"][0]["updated_at"]+=1
        self.assertEqual("NOT_RUN",reconcile(self.before,sample,self.limits,"")["status"])
        sample["players"][0]["xp"]+=1
        with self.assertRaises(ValueError):
            reconcile(self.before,sample,self.limits,"")

    def test_cross_check_paper_line(self):
        after=make(self.before,drops=True)
        row=after["item_tx_ledger"][-2]
        text=("[AshenRPG] [Valthera] Kill[encounter=f6f3b6b3-b638-4823-a888-5388ce92812b, "
              f"owner={row['owner_uuid']}, generation=1, mob=valthera_ashen_wolf, level=2, playerLevel=1] "
              f"Result[receipt={row['tx_id']}, creditedNow=true, "
              "materials={stone_t1=1, mat_floor_02=1, mat_floor_01=2}, xp=13, gold=11]")
        self.assertEqual("MATCHED_LOG_AND_DB",reconcile(self.before,after,self.limits,text)["status"])
        for bad in ["",text+"\n"+text,text.replace("gold=11","gold=10"),text.replace("true","false"),
                    text.replace("stone_t1=1","stone_t1=1, stone_t1=1"),text.replace("level=2","level=3")]:
            with self.assertRaises(ValueError):
                reconcile(self.before,after,self.limits,bad)

    def test_each_finisher_with_and_without_drops(self):
        for reverse in (True,False):
            for drops in (True,False):
                after=make(self.before,reverse,drops)
                after["item_tx_ledger"].reverse()
                report=verify(self.before,after,self.limits)
                self.assertEqual(report["killer"],self.before["players"][int(reverse)]["uuid"])
                self.assertEqual(bool(report["materials"]),drops)

    def test_rehashed_payloads(self):
        for index,changes in [(-1,{"source":"stale"}),(-1,{"gold":1}),(-1,{"xp":13}),
                              (-1,{"recipient":{}}),(-2,{"materials":{"stone_t1":2}}),
                              (-2,{"gold":16}),(-2,{"xp":12})]:
            with self.subTest(changes=changes):
                after=make(self.before)
                row=after["item_tx_ledger"][index]
                pack(row,dict(json.loads(row["payload_json"]),**changes))
                with self.assertRaises(ValueError):
                    verify(self.before,after,self.limits)

    def test_unresolved_or_stale(self):
        for field,value in [("state","PENDING"),("delivery_attempt","unknown"),("owner_generation_id",2),
                            ("tx_id","old"),("owner_uuid","other"),("payload_hash","wrong"),("request_key","other")]:
            with self.subTest(field=field):
                after=make(self.before)
                after["item_tx_ledger"][-1][field]=value
                with self.assertRaises(ValueError):
                    verify(self.before,after,self.limits)

    def test_balances_history_and_duplicates(self):
        for op in (lambda t:t["players"][1].update(gold=1),
                   lambda t:t["players"][0].update(xp=26),
                   lambda t:t["material_balances"][-1].update(owner_uuid=t["players"][1]["uuid"]),
                   lambda t:t["item_tx_ledger"][0].update(state="PENDING"),
                   lambda t:t["item_tx_ledger"].pop(),
                   lambda t:t["item_tx_ledger"].append(t["item_tx_ledger"][-1]),
                   lambda t:t["character_generations"][1].update(generation_id=2)):
            after=make(self.before,drops=True)
            op(after)
            with self.assertRaises(ValueError):
                verify(self.before,after,self.limits)


if __name__=="__main__":
    main()
