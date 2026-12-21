"""Compare the real base clocks to the physical duration of each suspect animation."""
import hashlib,json,subprocess,zipfile
from pathlib import Path
if not __debug__:raise RuntimeError("enable assertions")
base=Path('.runtime_sandbox/m4_cadence')
out=base/'combo'
out.mkdir(exist_ok=True)
server=base/'play/server'
jar=base/'target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='e55d14b52d4bd48325fbc6c75927d1faf8ed51f176710d6e0fb409834cb09287'
lib=server/'libraries'
cp=';'.join(map(str,[jar,lib/'com/google/code/gson/gson/2.11.0/gson-2.11.0.jar',lib/'org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar']))
subprocess.run(['javac','-proc:none','-encoding','UTF-8','-cp',cp,'-d',out,'tools/m4/FieldGuide.java','tools/m4/ComboClock.java'],check=True)
def run(name,*args):
    subprocess.run(['java','-cp',str(out)+';'+cp,'com.ashenrealms.rpg.world.valthera.'+name,*args],check=True)
run('FieldGuide',out/'profiles.json')
data=json.loads((out/'profiles.json').read_bytes())
targets={}
with zipfile.ZipFile(jar) as z:
    manifest=z.read('config/mob_models.sha256').decode().splitlines()
for row in manifest:
    _,key,digest=row.split()
    raw=(server/'plugins/BetterModel/models'/(key+'.bbmodel')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    lengths={a['name']:round(a['length']*20,3) for a in json.loads(raw)['animations']}
    for name,m in data[key]['timing'].items():
        ticks=m['windup']+m['active']+m['recovery']
        if lengths[name]>ticks+.5:
            targets[key+'/'+name]=dict(clipTicks=lengths[name],baseTicks=ticks)
assert len(targets)==25
(out/'ids.txt').write_text('\n'.join(sorted({k.split('/')[0] for k in targets})))
run('ComboClock',out/'ids.txt',out/'clock.json')
clock=json.loads((out/'clock.json').read_bytes())
for key,row in targets.items():
    pair=clock.get(key)
    row['observed']=pair
    row['overlap']=None if not pair else round(max(0,row['clipTicks']-pair['delay']),3)
    print(key,row['overlap'],pair and pair['next'])
(out/'pairs.json').write_text(json.dumps(targets,indent=2)+'\n')
