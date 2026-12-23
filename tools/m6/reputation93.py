"""Read-only report on a fresh Paper copy after four fixture pledges via ValtheraJournal."""
from pathlib import Path
import json, os, shutil, subprocess, sys
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m5'))
from seasons82 import KIT, KIT_PIN, SEED, PIN, snapshot, smoke, check, OWNERS, QA, ROOT, DB, LEDGER, digest

DIR = QA/'m4_reputation93'
SERVER = DIR/'server'
CORE = QA/'m4_townwalk93/target/AshenRPG.jar'
SHA = json.loads((ROOT/'review/m4/reputation93-offline.json').read_bytes())['jar']
FACTIONS = ['DAWN_COVENANT','VERDANT_CIRCLE','ASHEN_CHOIR','ARCANE_CONCLAVE']


def prepare():
    smoke.prepare(DIR, archives=[(KIT,KIT_PIN)])
    plugins=SERVER/'plugins'
    (plugins/'AshenRPG.jar').rename(DIR/'original.jar')
    shutil.copyfile(CORE,plugins/'AshenRPG.jar')
    check(not (SERVER/DB).exists(),'occupied')
    shutil.copyfile(SEED,SERVER/DB)
    check(digest((SERVER/DB).read_bytes())==PIN,'copy')
    (SERVER/'owners.txt').write_text('\n'.join(OWNERS)+'\n')
    cp=os.pathsep.join(p.as_posix() for p in [CORE,*sorted((SERVER/'libraries').rglob('*.jar'))])
    source=Path(__file__).with_name('Reputation93Probe.java')
    args=DIR/'probe.args'
    args.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{DIR.as_posix()}" "{source.as_posix()}"')
    subprocess.run(['javac','@'+str(args)],check=True)
    with ZipFile(plugins/'Reputation93Probe.jar','x') as z:
        z.writestr('plugin.yml',"name: Reputation93Probe\nversion: '1'\napi-version: '1.21.4'\nmain: qa.Reputation93Probe\ndepend: [AshenRPG]\n")
        z.write(DIR/'qa/Reputation93Probe.class','qa/Reputation93Probe.class')


def verify(before, db):
    import sqlite3
    from contextlib import closing
    after=snapshot(db)
    check(before.keys()==after.keys() and len(after)==16,'schema')
    for name in before:
        if name!=LEDGER:
            check(before[name]==after[name],name)
    old,new=set(before[LEDGER]),set(after[LEDGER])
    check(len(old)==1316 and old<new and len(new)==1320,'ledger')
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as con:
        con.row_factory=sqlite3.Row
        rows=con.execute("select * from item_tx_ledger where action='ETERNAL_FACTION_V1'").fetchall()
        check(len(rows)==4 and {r['owner_uuid'] for r in rows}==set(OWNERS),'owners')
        for r in rows:
            check(r['state']=='DELIVERED' and r['owner_generation_id']==1,'generation')
            check(r['request_key']=='ETERNAL_FACTION_V1/'+r['owner_uuid']+'/1','key')
            check(json.loads(r['payload_json'])==FACTIONS[OWNERS.index(r['owner_uuid'])],'faction')
            check(digest(r['payload_json'].encode())==r['payload_hash'],'payload')
    return after


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'--run or --report-only')
    run=sys.argv[1]=='--run'
    check(digest(SEED.read_bytes())==PIN and digest(CORE.read_bytes())==SHA and digest(KIT.read_bytes())==KIT_PIN,'pins')
    original=snapshot(SEED)
    if run:prepare()
    results={}
    for phase in ['fresh','restart']:
        marker='reputation93 verified owners=4 reports=8 restart='+str(phase=='restart').lower()
        if run:
            smoke.run(SERVER,phase,core_hash=SHA,wait_for=marker,expected_characters=8)
            if phase=='fresh':shutil.copyfile(SERVER/DB,DIR/'pledged.db')
        log=(DIR/(phase+'.log')).read_bytes()
        text=log.decode(errors='replace')
        smoke.check_log(text)
        info=json.loads((DIR/(phase+'.json')).read_bytes())
        check(info['exit']==0 and info['log_sha256']==digest(log) and text.count(marker)==1,phase)
        state=verify(original,DIR/'pledged.db' if phase=='fresh' else SERVER/DB)
        if phase=='fresh':first=state
        else:check(first==state,'changes on restart')
        results[phase]={k:info[k] for k in ['exit','log_sha256','db_integrity','offline_key_failure']}
    check(digest(SEED.read_bytes())==PIN and digest((SERVER/'plugins/AshenRPG.jar').read_bytes())==SHA,'post-run pins')
    print(json.dumps(dict(core=SHA,fixture=PIN,kit=KIT_PIN,phases=results,unchanged_tables_restart=len(first),
                          existing_receipts=1316,new_pledges=4,synthetic_owners=4,reports_per_phase=8,
                          client='NOT_RUN',command_dispatch='NOT_RUN'),indent=2))
