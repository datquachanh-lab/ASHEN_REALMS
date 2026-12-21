"""Read literal data from the pinned model handover without running its asset builders."""
import ast
import subprocess
from pathlib import Path
import yaml
from export_valthera import REV, ROOT

source = 'asset_workspace/m4_mobs/world_01_valthera/scripts/upgrade_world_01_movement_and_skills.py'
tree = ast.parse(subprocess.check_output(['git','show',f'{REV}:{source}'],cwd=ROOT))
spec = ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.AnnAssign) and n.target.id=='MOBS_SPEC'))
config = ROOT / 'src/main/resources/config'
registry = yaml.safe_load((config/'valthera.yml').read_text(encoding='utf8'))['mobs']
profiles = {}
for mob in spec:
    name = mob['id']
    assert name not in profiles
    if registry[name]['tier'] not in ['NORMAL','ELITE']:
        continue
    clips = [s['clip'] for s in mob['skills']]
    assert sorted(clips)==sorted(c for c in registry[name]['animation_clips'] if c.startswith('skill_'))
    profiles[name] = dict(movement=mob['movement'], attack=mob['attack_clip'], skills=mob['skills'])
assert len(profiles)==18
(config/'valthera_behaviour.yml').write_text(yaml.safe_dump(dict(revision=REV,source=source,profiles=profiles),
        allow_unicode=True,sort_keys=False,width=120), encoding='utf8', newline='\n')
