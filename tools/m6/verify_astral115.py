"""Check the actual display service in a separate empty copy. Never ship the QA plugin."""
import json, os, subprocess, re
from pathlib import Path
from zipfile import ZipFile
from summit115 import s, smoke, check, kit, prev, offline, regalia, expected, bridge

dest=s.QA/'m4_astral115'
proof=json.loads((s.ROOT/'review/m4/aetherion115-paper.json').read_bytes())
check(s.digest(kit.read_bytes())==proof['kit'] and not dest.exists(),'candidate or destination')
snapshot=prev.directory.preflight()
server=smoke.prepare(dest,archives=[(kit,proof['kit'])])
(dest/'preflight.json').write_text(json.dumps(snapshot))
smoke.PROOF['pins'].update({s.a.REGALIA:regalia,smoke.TOWER:expected,'ValtheraVisuals.jar':proof['bridge']})
out=dest/'probe'
out.mkdir()
cp=[server/s.JAR,server/'plugins/BetterModel-2.2.0-paper.jar',*sorted((server/'libraries').rglob('*.jar')),
    *sorted((server/'plugins/BetterModel/.libs').rglob('*.jar'))]
args=out/'probe.args'
args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,Path(__file__).with_name('Astral115Probe.java')],check=True)
probe=server/'plugins/Astral115Probe.jar'
with ZipFile(probe,'x') as z:
    z.writestr('plugin.yml',"name: Astral115Probe\nmain: qa.Astral115Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG, BetterModel, ValtheraVisuals]\n")
    z.write(out/'qa/Astral115Probe.class','qa/Astral115Probe.class')
marker='Astral115 verified single tracker, zero extra hitboxes, clean retirement'
result=smoke.run(server,'probe',core_hash=offline['jar'],wait_for=marker,papi_checks=True,expected_models=162,trace_visuals=True)
text=(dest/'probe.log').read_text(errors='replace')
probe.rename(out/probe.name)
events=re.findall(r'attack-signal ([a-f0-9-]+) accepted=(\w+) clip=(\w+)',text)
check(text.count(marker)==1 and 'AuthMe admission active:' in text and 'Aetherion suspended' not in text,'probe')
check(len({e[0] for e in events})==1 and [(a,b) for _,a,b in events]==[('true',n) for n in ['mark','cross','pulse','eclipse']],events)
result.pop('map_ids')
result.update(kit=proof['kit'],core=proof['core'],paper=smoke.PIN,probe=s.digest((out/probe.name).read_bytes()),
              observed=marker,accepted=[e[2] for e in events],fixture='temporary tagged Husk',combat='NOT_RUN',client='NOT_RUN',release='HOLD')
with (s.ROOT/'review/m4/aetherion115-probe.json').open('x') as f:json.dump(result,f,indent=2)
print(json.dumps(result))
