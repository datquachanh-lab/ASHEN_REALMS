"""Standalone synthetic SQLite journeys against the Nexus Walk regression build."""
import subprocess,sys,hashlib,json
from pathlib import Path
from xml.etree import ElementTree as ET
arsenal='--arsenal' in sys.argv
advice=arsenal or '--advice' in sys.argv
base=Path('.runtime_sandbox/m4_townwalk09' if arsenal else '.runtime_sandbox/m4_townwalk08' if advice else '.runtime_sandbox/m4_townwalk07')
target=base/'target'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not __debug__:raise RuntimeError('assertions required')
if __name__=='__main__':
    label=sys.argv[1]
    assert label.isalnum()
    evidence=Path('review/m5/arrival01/stone-offline.json' if arsenal else 'review/m4/forge-advice-offline.json' if advice else 'review/m5/arrival01/nexus-offline.json')
    assert sha(target/'AshenRPG.jar')==json.loads(evidence.read_bytes())['jar']
    assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
    out=base/('first-forge-'+label)
    out.mkdir()
    cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
    assert str(target.resolve()) in cp
    args=out/'fixture.args'
    args.write_text('-cp\n"'+out.resolve().as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
    source=Path('review/m4/probe') if advice else base/'first-forge-02'
    probe='ArsenalJourney' if arsenal else 'FirstForgeJourney'
    files=[source/(name+'.java') for name in ('ClimbFixture',probe)]
    for p in files:(out/p.name).write_bytes(p.read_bytes())
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(args),'-d',str(out),*map(str,files)],check=True)
    log=out/'journey.log'
    with log.open('x') as f:
        result=subprocess.run(['java','-Xmx384m','@'+str(args),'com.ashenrealms.rpg.database.'+probe,str(out)],stdout=f,stderr=subprocess.STDOUT)
    lines=log.read_text(errors='replace').splitlines()
    print('verified',sum(l.startswith('arsenal-floor ' if arsenal else 'first-forge ') for l in lines))
    if result.returncode:print(*lines[-13:],sep='\n')
    sys.exit(result.returncode)
