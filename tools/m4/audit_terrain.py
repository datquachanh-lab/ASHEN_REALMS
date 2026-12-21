from pathlib import Path
import json,hashlib,re,zipfile,yaml,xml.etree.ElementTree as ET

if not __debug__:raise RuntimeError('Enable checks')
report={}
for name,label,focused,reg in [('m4_worldcap','worldcap',460,1790),('m4_terrain_v4','terrain',462,1792)]:
    base=Path('.runtime_sandbox')/name
    play=base/'play'
    jar=base/'target/AshenRPG.jar'
    assert jar.read_bytes()==(play/'server/plugins/AshenRPG.jar').read_bytes()
    xml=[ET.parse(p).getroot() for p in (base/'target/surefire-reports').glob('TEST-*.xml')]
    assert sum(len(s.findall('testcase')) for s in xml)==reg
    assert all(not x.findall('.//'+k) for x in xml for k in ['failure','error','skipped'])
    files=[jar,base/'focused.log',base/'regression.log',Path('review/m4/probe')/(label.capitalize()+'Probe.java')]
    for p,n in zip(files[1:3],[focused,reg]):
        s=p.read_text(errors='replace')
        assert 'BUILD SUCCESS' in s and f'Tests run: {n}, Failures: 0, Errors: 0, Skipped: 0' in s
    if label=='terrain':
        for p in [*Path('src').rglob('*'),Path('pom.xml')]:
            if p.is_file():assert (base/p).read_bytes()==p.read_bytes(),p
        layouts=list(Path('review/m4/terrain-v4').glob('*.yml'))
        assert len(layouts)==7
        for p in layouts:assert p.read_bytes()==(play/'server/plugins/AshenRPG'/p.name).read_bytes()
        files.extend(layouts)
        with zipfile.ZipFile(jar) as z:
            atlas=yaml.safe_load(z.read('config/hunting_atlas.yml'))
            geo=json.loads(z.read('config/terrain_v4.json'))
            manifest=z.read('config/mob_models.sha256').decode().splitlines()
        survey=json.loads(Path('review/m4/v4-survey.json').read_text(encoding='utf8'))
        assert len(manifest)==161 and len(geo)==len(survey)==42
        for r,s in zip(geo,survey):
            assert all(r[k]==s[k] for k in ['center','gate','polygon','floor','zone','elite'])
            assert [r['low'],r['high']]==[int(s['level'].split('–')[i]) for i in (0,-1)]
        for line in manifest:
            f,m,h=line.split()
            assert hashlib.sha256((play/'server/plugins/BetterModel/models'/(m+'.bbmodel')).read_bytes()).hexdigest()==h
    lines=[]
    for file,warm in [('paper.log','false'),('restart.log','true')]:
        path=play/file
        files.append(path)
        log=path.read_text(encoding='utf8',errors='replace')
        assert 'All dimensions are saved' in log and label+'-verified warm='+warm in log and label+'-failed' not in log
        lines.extend(s for s in log.splitlines() if label+'-' in s or 'ERROR]:' in s)
        if label=='worldcap':
            assert 'worldcap-roof=117 feet=100 local=6 distant=0' in log and 'worldcap-full=120 second=6' in log
        else:
            matches=re.findall(r'terrain-site=(\d+) model=(\w+) level=(\d+) feet=100 pair=2',log)
            assert len(matches)==42
            for k,(i,model,level) in enumerate(matches):
                r=geo[k]
                zone=atlas['world_0'+str(k//6+1)]['zones'][k%6]
                assert int(i)==k and model in zone['normal']+[zone['elite']] and r['low']<=int(level)<=r['high']
    report[label]=dict(focused=focused,regression=reg,suites=len(xml),lines=lines,
                       hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
print(json.dumps(report,indent=2))
