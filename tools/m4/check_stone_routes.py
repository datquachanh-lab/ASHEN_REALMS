"""Run from the QA71 worktree. No Paper, live DB or client access."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sqlite3,subprocess,tempfile

if not __debug__:raise RuntimeError('Assertions required')
def digest(p):return sha256(p.read_bytes()).hexdigest()

sources=[Path('tools/m4/StoneRoutes.java')]
layout=Path('review/m4/terrain-v4/valthera-layout.yml')
assert sha256(layout.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='5a418b27d019d3bd5256e00cd51164160c83c8f4fe7b0739afb33132972dfd90'
with tempfile.TemporaryDirectory() as folder:
    work=Path(folder)
    build=Path('.runtime_sandbox/m4_townwalk71')
    candidate=build/'target/AshenRPG.jar'
    assert digest(candidate)=='74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136'
    xml,=(build/'target/surefire-reports').glob('TEST-*.EconomyCreditTest.xml')
    paths=[Path(p).resolve(strict=True) for p in ET.parse(xml).find(".//property[@name='java.class.path']").get('value').split(';') if p]
    assert paths[0]==(build/'target/test-classes').resolve()
    assert all(p.suffix=='.jar' and p.is_relative_to((Path.home()/'.m2/repository').resolve()) for p in paths[2:])
    cp=work/'classpath.args'
    cp.write_text('-cp\n"'+';'.join(p.as_posix() for p in [work.resolve(),candidate.resolve(),paths[0],*paths[2:]])+'"\n')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',work,*sources],check=True)

    run=subprocess.run(['java','-Dfile.encoding=UTF-8','-Xmx320m','-XX:ActiveProcessorCount=2','@'+str(cp),
        'com.ashenrealms.rpg.world.valthera.StoneRoutes',layout],check=True,encoding='utf-8',stdout=subprocess.PIPE)

    result=json.loads(run.stdout)
    rows=result['results']
    assert len(rows)==36 and len(result['areas'])==6
    for start in (2,4,6,8):
        group=[r for r in rows if r['level']==start]
        assert {r['field'] for r in group if r['policy']=='fixed'}==set(range(1,7))
        assert {r['policy'] for r in group}=={'guide','guideNormalOnly','guideEliteOnly','fixed'}
        for row in group:
            assert 1<=row['median']<=row['p90']<=row['p99']
            assert row['seenMedian']>=row['median'] and row['seenP90']>=row['p90']
            if row['policy']=='guideNormalOnly':assert row['maxElite']==0
            elif row['policy']=='guideEliteOnly':assert row['minElite']>0
            else:assert row['seenMedian']==row['median'] and row['seenP90']==row['p90']
    print(json.dumps(dict(scope='Solo synthetic zone rolls to two T1 stones from zero. No event, group, server, client or timing.',
        jar=digest(candidate),sources={p.as_posix():digest(p) for p in [layout,*sources,Path('tools/m4/check_stone_routes.py')]},
        **result),indent=2))
