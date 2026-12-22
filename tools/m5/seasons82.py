"""Four independent no-client Paper ballots. New copies only, stop on the first mismatch."""
from contextlib import closing
from pathlib import Path
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from uuid import UUID
from zipfile import ZipFile
from summit82 import CORE, KIT, JAR, QA, ROOT, smoke, check, digest

HERE = QA/'m4_seasons82'
SEED = QA/'m4_council/gate-input/fixture.db'
PIN = json.loads((ROOT/'review/m4/council-paper.json').read_bytes())['hashes'][SEED.relative_to(ROOT).as_posix()]
KIT_PIN = json.loads((ROOT/'review/m5/summit82-paper.json').read_bytes())['kit_sha256']
ENDING = ['ETERNAL_SEAL','SHATTERED_REBIRTH','DIVINE_ASCENSION','MORTAL_FREEDOM']
OWNERS = SEED.with_name('owners.txt').read_text().splitlines()
LEDGER = 'item_tx_ledger'
DB = 'plugins/AshenRPG/ashen_realms.db'


def snapshot(path):
    check(not list(path.parent.glob(path.name+'-*')), 'unclean SQLite')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        check(c.execute('pragma integrity_check').fetchall()==[('ok',)], 'integrity')
        check(len(set(OWNERS))==len(OWNERS)==4,'owners')
        for owner in OWNERS:
            floors,seals=c.execute('select unlocked_floors,obtained_seals from player_floors where uuid=?',(owner,)).fetchone()
            check(json.loads(floors)==list(range(1,8)) and sorted(json.loads(seals))==
                  [f'floor_0{i}_seal' for i in range(1,8)], 'seal')
        return {k:sorted(c.execute('select * from "' + k.replace('"','""') + '"'),key=str)
                for k, in c.execute("select name from sqlite_master where type='table'")}


def audit(seed,path,ending):
    current=snapshot(path)
    check(seed.keys()==current.keys(), 'schema')
    for k in seed:
        if k!=LEDGER:
            check(seed[k]==current[k], 'changed table '+k)
    old=set(seed[LEDGER])
    new=set(current[LEDGER])
    check(len(old)==1316 and old<new and len(new-old)==3,'receipt preservation')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.row_factory=sqlite3.Row
        rows=c.execute("select * from item_tx_ledger where action like 'ETERNAL_%'").fetchall()
        check(len(rows)==3 and {r['owner_uuid'] for r in rows}==set(OWNERS[:3]), 'voters')
        for row in rows:
            i=OWNERS.index(row['owner_uuid'])
            key='ETERNAL_VOTE_V1/sandbox-82/'+OWNERS[i]
            check(row['owner_generation_id']==1 and row['state']=='DELIVERED' and row['delivery_attempt'] is None,
                  'generation or delivery')
            check(row['action']=='ETERNAL_VOTE_V1/sandbox-82' and row['request_key']==key and
                  row['tx_id']==str(UUID(bytes=hashlib.md5(key.encode()).digest(),version=3)), 'request')
            check(digest(row['payload_json'].encode())==row['payload_hash'],'payload hash')
            choice=ENDING[(ENDING.index(ending)+i%2)%4]
            check(json.loads(row['payload_json'])==dict(cycle=dict(id='sandbox-82',quorum=2),
                  owner=OWNERS[i],generation=1,position=i+1,choice=choice), 'payload')
    return current


def install(server):
    out=HERE/'classes'
    if not out.exists():
        out.mkdir()
        cp=os.pathsep.join(p.as_posix() for p in [JAR,*sorted((server/'libraries').rglob('*.jar'))])
        args=HERE/'probe.args'
        source=Path(__file__).with_name('Season82Probe.java')
        args.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{out.as_posix()}" "{source.as_posix()}"')
        subprocess.run(['javac','@'+str(args)],check=True)
        with ZipFile(HERE/'Season82Probe.jar','x') as z:
            z.writestr('plugin.yml',"name: Season82Probe\nversion: '1'\napi-version: '1.21.4'\nmain: qa.Season82Probe\ndepend: [AshenRPG]\n")
            z.write(out/'qa/Season82Probe.class','qa/Season82Probe.class')
    shutil.copyfile(HERE/'Season82Probe.jar',server/'plugins/Season82Probe.jar')


def verify(seed,ending,start):
    folder=HERE/ending
    server=folder/'server'
    if start:
        smoke.prepare(folder,archives=[(KIT,KIT_PIN)])
        install(server)
        check(not (server/DB).exists() and digest(SEED.read_bytes())==PIN,'seed')
        shutil.copyfile(SEED,server/DB)
        check(digest((server/DB).read_bytes())==PIN,'copy')
        (server/'owners.txt').write_text('\n'.join(OWNERS)+'\n')
    phases={}
    for phase in ['fresh','restart']:
        marker='season82 verified '+ending+' restart='+str(phase=='restart').lower()
        if start:
            check(digest((server/'plugins/AshenRPG/config.yml').read_bytes())==CONFIG,'config')
            smoke.run(server,phase,core_hash=CORE,wait_for=marker,expected_characters=8)
            if phase=='fresh':
                shutil.copyfile(server/DB,folder/'after-vote.db')
        log=(folder/(phase+'.log')).read_bytes()
        text=log.decode(errors='replace')
        meta=json.loads((folder/(phase+'.json')).read_bytes())
        check(meta['log_sha256']==digest(log) and meta['exit']==0 and text.count(marker)==1,phase)
        check('Council effect unavailable' not in text and 'joined the game' not in text,phase)
        smoke.check_log(text)
        if phase=='fresh':
            for i in range(4):
                line=f"season82 vote={i} recorded={str(i<3).lower()} winner="+('null' if i<2 else ending)
                check(text.count(line)==1,line)
        else:
            check('season82 vote=' not in text and 'Council effect active' in text,'automatic restoration')
        phases[phase]=dict(log_sha256=digest(log),exit=meta['exit'],offline_key_failure=meta['offline_key_failure'])
        state=audit(seed,folder/'after-vote.db' if phase=='fresh' else server/DB,ending)
        if phase=='fresh':
            after=state
        else:
            check(after==state,'restart changed rows')
    return phases


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'--run or --report-only')
    start=sys.argv[1]=='--run'
    check(digest(SEED.read_bytes())==PIN and digest(JAR.read_bytes())==CORE and digest(KIT.read_bytes())==KIT_PIN,'pins')
    with ZipFile(KIT) as z:
        CONFIG=digest(z.read('plugins/AshenRPG/config.yml'))
    seed=snapshot(SEED)
    if start:
        HERE.mkdir()
    result={}
    for ending in ENDING:
        result[ending]=verify(seed,ending,start)
        if start: print('checked',ending,flush=True)
    check(digest(SEED.read_bytes())==PIN,'original')
    print(json.dumps(dict(core=CORE,kit=KIT_PIN,fixture=PIN,results=result,tables=len(seed),
                          original_receipts=len(seed[LEDGER]),new_votes_per_copy=3,
                          scope='Synthetic profiles via ValtheraJournal. Seasonal flags, title and first Endless stage.',
                          client='NOT_RUN',actual_combat='NOT_RUN'),indent=2))
