"""Enable the raid only on an isolated, empty Summit110b copy. No client or artificial combat."""
import json, os, subprocess
from pathlib import Path
from zipfile import ZipFile
import yaml
from landmarks110 import s, smoke, check, kit, prev

dest=s.QA/'m4_raid113'
base=json.loads((s.ROOT/'review/m5/landmarks110-paper.json').read_bytes())
proof=json.loads((s.ROOT/'review/m4/aetherion113-offline.json').read_bytes())
core=s.QA/'m4_townwalk113/target/AshenRPG.jar'
check(s.digest(core.read_bytes())==proof['jar'] and not dest.exists(),'candidate or destination')
check(s.digest(kit.read_bytes())==base['kit'],'base')
with ZipFile(kit) as z:
    check(len(set(z.namelist()))==len(z.namelist())==755,'inventory')
    check(s.digest(z.read(s.JAR))==base['core'],'base core')
    original=yaml.safe_load(z.read(s.CONFIG))
    check(original['authme-required'] and original['eternal-council']['enabled'],'auth or cycle')
    check('aetherion-raid' not in original['eternal-council'],'existing raid')
snapshot=prev.directory.preflight()
server=smoke.prepare(dest,archives=[(kit,base['kit'])])
(dest/'preflight.json').write_text(json.dumps(snapshot))
smoke.PROOF['pins'][s.a.REGALIA]=base['regalia']
(server/s.JAR).write_bytes(core.read_bytes())
cfg=server/s.CONFIG
data=cfg.read_bytes()
check(data.count(b'eternal-council:')==1,'config')
cfg.write_bytes(data.replace(b'eternal-council:',b'eternal-council:\n  aetherion-raid: true'))
original['eternal-council']['aetherion-raid']=True
check(yaml.safe_load(cfg.read_bytes())==original,'configuration drift')
out=dest/'probe'
out.mkdir()
cp=[server/s.JAR,*sorted((server/'libraries').rglob('*.jar'))]
args=out/'probe.args'
args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,Path(__file__).with_name('Raid113Probe.java')],check=True)
probe=server/'plugins/Raid113Probe.jar'
with ZipFile(probe,'x') as z:
    z.writestr('plugin.yml',"name: Raid113Probe\nmain: qa.Raid113Probe\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG]\n")
    z.write(out/'qa/Raid113Probe.class','qa/Raid113Probe.class')
marker='raid113 verified 2 handlers, 709 columns, no idle boss'
result=smoke.run(server,'probe',core_hash=proof['jar'],wait_for=marker,papi_checks=True)
text=(dest/'probe.log').read_text(errors='replace')
check(text.count(marker)==1 and 'AuthMe admission active:' in text and 'Aetherion suspended' not in text,'probe')
probe.rename(out/probe.name)
result.pop('map_ids')
result.update(base=base['kit'],core=proof['jar'],paper=smoke.PIN,config=s.digest(cfg.read_bytes()),
              probe=s.digest((out/probe.name).read_bytes()),observed=marker,
              combat='NOT_RUN',client='NOT_RUN',release='HOLD')
with (s.ROOT/'review/m4/aetherion113-paper.json').open('x') as f:
    json.dump(result,f,indent=2)
print(json.dumps(result))
