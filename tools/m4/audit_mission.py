from pathlib import Path
import hashlib,json,re,xml.etree.ElementTree as ET
if not __debug__:raise RuntimeError('Checks required')
base=Path('.runtime_sandbox/m4_mission')
jar=base/'target/AshenRPG.jar'
play=base/'play'
assert jar.read_bytes()==(play/'server/plugins/AshenRPG.jar').read_bytes()
for p in [Path('pom.xml'),*Path('src').rglob('*')]:
    if p.is_file():assert p.read_bytes()==(base/p).read_bytes(),p
reports=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
assert sum(len(r.findall('testcase')) for r in reports)==1796
assert all(not r.findall('.//'+k) for r in reports for k in ('failure','error','skipped'))
files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe/MissionProbe.java'),play/'server/plugins/MissionProbe.jar',
       Path('review/m4/armor-journey.tsv'),Path('tools/m4/ArmorJourney.java'),Path('tools/m4/armor_journey.py'),Path('tools/m4/TowerJourney.java')]
for file,n in zip(files[1:3],[466,1796]):
    text=file.read_text(errors='replace')
    assert 'BUILD SUCCESS' in text and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in text
logs=[]
for name,warm in [('paper.log','false'),('restart.log','true')]:
    p=play/name
    files.append(p)
    text=p.read_text(encoding='utf8',errors='replace')
    assert text.count('All dimensions are saved')==1
    assert text.count('mission-verified samples=56 warm='+warm)==1 and 'mission-failed' not in text
    assert re.findall(r'mission-transition=(\d+) level=(\d+)',text)==[(str(i),str(l)) for i,l in enumerate([8,16,23,30,37,45],2)]
    assert re.findall(r'mission-labels=(\d+) counts=[1-9]\d*,[1-9]\d*,[1-9]\d*',text)==list('1234567')
    logs.extend(line for line in text.splitlines() if 'mission-' in line or 'ERROR]:' in line)
print(json.dumps(dict(scope='Sandbox Bukkit inventories with synthetic location, XP and level. No client, clicks or portal traversal.',
        focused=466,regression=1796,suites=len(reports),lines=logs,
        hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
