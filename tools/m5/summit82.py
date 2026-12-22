"""Assemble a private, disposable QA kit from the verified worlds, local visuals and Core 82."""
from io import BytesIO
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import yaml
import smoke_summit80 as smoke
from stage_visuals80 import QA, ROOT, DATA, OUT, check, digest

DIR = QA / 'm4_summit82'
KIT = QA / 'Summit82-private.zip'
JAR = QA / 'm4_townwalk82/target/AshenRPG.jar'
CORE = json.loads((ROOT/'review/m4/guild-closure82.json').read_bytes())['jar']
SOURCE = Path(__file__).with_name('Council82Probe.java')
MARKER = 'summit82 verified endings=4 active=0 factions=6 reputation=7'
CONFIG = 'plugins/AshenRPG/config.yml'


def config(data):
    settings = yaml.safe_load(data)
    council = settings['eternal-council']
    check(council['quorum'] == 2 and council['cycle'] == 'sandbox-80' and
          all(council[k] for k in ('enabled', 'reputation', 'ashen-surge')), 'baseline')
    council['cycle'] = 'sandbox-82'
    for k in ('eternal-seal', 'divine-ascension', 'endless-tower'):
        check(council[k] is False, k)
        council[k] = True
    settings['progression']['passive-recovery'] = True
    return yaml.safe_dump(settings, sort_keys=False).encode()


def assemble(write):
    check(digest(JAR.read_bytes()) == CORE, 'Core 82')
    manifest = {}
    with tempfile.TemporaryDirectory(dir=QA) as tmp:
        path = Path(tmp)/KIT.name
        with ZipFile(path,'x') as out:
            for archive, key in [(DATA,'data'), (OUT,'visual_zip')]:
                check(digest(archive.read_bytes()) == smoke.PROOF[key], key)
                with ZipFile(archive) as z:
                    for name in sorted(z.namelist()):
                        check(name not in manifest, name)
                        data = z.read(name)
                        if name == CONFIG:
                            data = config(data)
                        elif name == 'plugins/AshenRPG.jar':
                            data = JAR.read_bytes()
                        manifest[name] = digest(data)
                        out.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED,compresslevel=1)
        check(len(manifest)==476 and manifest['plugins/AshenRPG.jar']==CORE,'inventory')
        with ZipFile(path) as z:
            check({n:digest(z.read(n)) for n in z.namelist()}==manifest,'ZIP round trip')
            with ZipFile(BytesIO(z.read('plugins/AshenRPG.jar'))) as new, ZipFile(DATA) as original, \
                    ZipFile(BytesIO(original.read('plugins/AshenRPG.jar'))) as old:
                def assets(jar):
                    return {k for k in jar.namelist() if k.startswith('config/') or
                            k.endswith(('.png','.yml','/R4Appearance.class'))}
                check(assets(old)==assets(new),'asset inventory')
                for item in assets(old):
                    a,b=old.read(item),new.read(item)
                    if a!=b and item.endswith(('.json','.yml','.sha256','.txt')):
                        a,b=(v.decode('utf8').replace('\r\n','\n') for v in (a,b))
                    check(a==b,item)
        pin=digest(path.read_bytes())
        if KIT.exists():
            check(digest(KIT.read_bytes())==pin,'existing kit differs')
        elif write:
            path.rename(KIT)
    return pin


def install_probe(server):
    probe=DIR/'probe'
    probe.mkdir()
    cp=os.pathsep.join(p.as_posix() for p in [JAR,*sorted((server/'libraries').rglob('*.jar'))])
    args=DIR/'probe.args'
    args.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{probe.as_posix()}" "{SOURCE.as_posix()}"')
    subprocess.run(['javac','@'+str(args)],check=True)
    with ZipFile(server/'plugins/Council82Probe.jar','x') as z:
        z.writestr('plugin.yml',"name: Council82Probe\nversion: '1'\napi-version: '1.21.4'\nmain: qa.Council82Probe\ndepend: [AshenRPG]\n")
        z.write(probe/'qa/Council82Probe.class','qa/Council82Probe.class')


def report():
    pin=digest(KIT.read_bytes())
    check(pin==(DIR/'kit.sha256').read_text(),'kit')
    data=smoke.report(DIR,core_hash=CORE)
    db=DIR/'server/plugins/AshenRPG/ashen_realms.db'
    with sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True) as con:
        check(not con.execute('SELECT 1 FROM item_tx_ledger LIMIT 1').fetchone(),'unexpected receipt')
    for phase in ('fresh','restart'):
        text=(DIR/(phase+'.log')).read_text(errors='replace')
        check(text.count(MARKER)==1 and 'Council effect unavailable' not in text,phase)
        data[phase].update(ending_services=4,active_endings=0,empty_lecterns=17)
    data.update(kit_sha256=pin, files=476, ledger_rows_after_restart=0, actual_votes='NOT_RUN')
    print(json.dumps(data,indent=2,sort_keys=True))


if __name__=='__main__':
    if sys.argv[1:]==['--stage']:
        print(assemble(True))
    elif sys.argv[1:]==['--run']:
        pin=assemble(False)
        server=smoke.prepare(DIR,archives=[(KIT,pin)])
        (DIR/'kit.sha256').write_text(pin)
        install_probe(server)
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=CORE,wait_for=MARKER)
        report()
    elif sys.argv[1:]==['--report-only']:
        report()
    else:
        raise SystemExit('Specify --stage, --run or --report-only')
