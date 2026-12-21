"""Replay the nine sealed M6 samples on private copies using current Maven classes."""
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET
from contextlib import closing
import json, sqlite3, subprocess, shutil, tempfile

root = Path('review/m4')
sandbox = Path('.runtime_sandbox')
build = sandbox/'m4_townwalk39'

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def logical(path):
    assert not list(path.parent.glob(path.name+'-*'))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        return sha256('\n'.join(c.iterdump()).encode()).hexdigest()

def statements(log):
    return [s for s in log.read_text(errors='replace').splitlines() if s.startswith('statement ')]

def main():
    assert __debug__
    xml = next((build/'focused-reports').glob('TEST-*.xml'))
    cp = ET.parse(xml).find('.//property[@name="java.class.path"]').get('value')
    assert {str((build/'target'/d).resolve()) for d in ['classes','test-classes']} <= set(cp.split(';'))
    work = Path(tempfile.mkdtemp(prefix='history-', dir=build))
    args = work/'args.txt'
    args.write_text('-cp\n"'+work.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
    results = {}
    for n, key in enumerate(('trade','auction','vault'),15):
        ref = json.loads((root/(key+'-readback.json')).read_bytes())
        manifest = json.loads((root/(key+'-paper.json')).read_bytes())
        name = key.capitalize()+'Readback'
        probe = root/'probe'/(name+'.java')
        assert digest(probe)==ref['probe'] and len(ref['checks'])==3
        subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',str(work),str(probe)],check=True)
        extra = [manifest['guild'],*ref['receipts']] if key=='vault' else [ref['request']]
        results[key] = []
        for j,check in enumerate(ref['checks']):
            original = sandbox/('m4_townwalk'+str(n))/'readback-01'/str(j)
            saved = original/'read.log'
            src = Path(check['source'])
            assert src.resolve().is_relative_to(sandbox.resolve())
            assert digest(src)==check['sha']==manifest['hashes'][src.as_posix()]
            assert digest(saved)==check['log'] and logical(src)==check['logicalHash']
            d = work/(key+str(j))
            d.mkdir()
            db = d/'fixture.db'
            shutil.copyfile(src,db)
            shutil.copyfile(original/'owners.txt',d/'owners.txt')
            assert digest(db)==check['sha']
            log = d/'read.log'
            with log.open('x') as f:
                subprocess.run(['java','-Xmx256m','@'+str(args),'com.ashenrealms.rpg.database.'+name,
                                str(d),*extra],stdout=f,stderr=subprocess.STDOUT,check=True)
            rows = statements(log)
            assert rows and rows==statements(saved)
            assert logical(db)==check['logicalHash'] and digest(src)==check['sha']
            results[key].append(dict(snapshot=check['sha'],statements=len(rows),logical=check['logicalHash'],
                                     output=sha256('\n'.join(rows).encode()).hexdigest()))
            print(key,j,len(rows),'OK',flush=True)
    with (work/'verified.json').open('x') as f:
        json.dump(results,f,indent=2)
    print(work)

if __name__=='__main__':
    main()
