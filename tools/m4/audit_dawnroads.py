"""Verify a stopped development copy. No writes to Minecraft data."""
from walk_roads import *
from contextlib import closing
import sqlite3,sys,re
from xml.etree import ElementTree as ET

base=Path('.runtime_sandbox/m4_dawnroads2')
server=base/'dawnroads/server'
docs=Path('review/m4')
jar=base/'target/AshenRPG.jar'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
require(len(sys.argv)==2 and sha(jar)==sys.argv[1].lower()==sha(server/'plugins/AshenRPG.jar'),'jar')
files=[jar,docs/'DAWNWATCH_ROUTES.html',docs/'dawnwatch-walk.json',docs/'dawnwatch-exposure.tsv',
       server/'roads.txt',server/'plugins/DawnroadsProbe.jar',docs/'probe/DawnroadsProbe.java',
       Path('tools/m4/walk_roads.py'),Path('tools/m4/dawnroads.py'),Path('tools/m4/run_surge.py')]
require(sha(jar) in files[1].read_text(encoding='utf8'),'book')
for name,total in [('focused',46),('regression',1845)]:
    files.append(base/(name+'.log'))
    suites=[ET.parse(p).getroot() for p in (base/(name+'-xml')).glob('TEST-*.xml')]
    require(sum(len(s.findall('testcase')) for s in suites)==total and
            not any(s.findall('.//'+tag) for s in suites for tag in ('failure','error','skipped')),name)
    require('BUILD SUCCESS' in files[-1].read_text(errors='replace'),'build')
cells=set((server/'roads.txt').read_text().splitlines())
for log,warm in [('paper','false'),('restart','true')]:
    files.append(server.parent/(log+'.log'))
    text=files[-1].read_text(encoding='utf8',errors='replace')
    for marker in ['All dimensions are saved','Paper 1.21.4-232','schema v4','Verified tower models: 161',
                   f'dawnroads-verified warm={warm} chunks={len(cells)}']:
        require(marker in text,marker)
    require('joined the game' not in text and 'dawnroads-failed' not in text and 'java.sql.SQLException' not in text,log)
    require(all('Failed to request yggdrasil public key' in line for line in text.splitlines() if 'ERROR]:' in line),'error')
def db(p):
    files.append(p)
    require(not list(p.parent.glob(p.name+'-*')),'sidecar')
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        require(c.execute('pragma integrity_check').fetchone()==('ok',),'integrity')
        return {k:sorted(c.execute('select * from "'+k.replace('"','""')+'"'),key=repr)
                for k, in c.execute("select name from sqlite_master where type='table'")}
seed=db(base.parent/'m4_heritage/gate-input/fixture.db')
require(seed==db(server.parent/'after-first.db')==db(server/'plugins/AshenRPG/ashen_realms.db'),'db changed')
floor=book()[0]
results=survey(server.resolve(strict=True),floor,True)
for x,z in (map(int,s.split()) for s in cells):
    read_chunk((server/floor['world']).resolve(strict=True),x,z)
files.extend(sorted((server/floor['world']/'region').glob('*.mca')))
print(json.dumps(dict(chunks=len(cells),tables=len(seed),afterRestart=results,
    sha256={p.as_posix():sha(p) for p in files}),ensure_ascii=False,indent=1))
