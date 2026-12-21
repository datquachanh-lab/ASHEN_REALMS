"""Locked mob inputs for world routing and physical clearance. No world generation."""
from pathlib import Path
from subprocess import check_output
import math, json, yaml
base=Path(__file__).resolve().parents[2]
src='8e9c0727119b4cce42716903985d58aa2031283b:asset_workspace/m4_mobs/config/m4_mobs_registry.yml'
reg=yaml.safe_load(check_output(['git','show',src],cwd=base))['mobs']
out={}
folder=base/'src/main/resources/config'
for line in (folder/'mob_models.sha256').read_text().splitlines():
    n,id,digest=line.split()
    m=reg[id]
    if m['world_id']!='world_0'+n or m['bettermodel_id']!=id:raise ValueError(id)
    b=m['visual_bounds_blocks']
    size=math.ceil((math.hypot(b['width'],b['depth'])-1)/2)*2+1
    s=m['stats']
    out[id]=dict(floor=int(n),tier=m['tier'],name=m['display_name'],minLevel=m['level_min'],maxLevel=m['level_max'],
        hp=s['max_hp'],defense=s['defense'],resistance=s['magic_resistance'],poise=s['max_poise'],
        damage=s['attack_damage'],speed=s['move_speed'],xp=s['xp_reward'],goldMin=s['gold_min'],goldMax=s['gold_max'],
        width=size,height=math.ceil(b['height']),element=m['elemental_affinity'])
if len(out)!=161 or set(out)!=set(reg):raise ValueError('Incomplete registry')
(folder/'tower_mobs.json').write_bytes((json.dumps(out,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode())
print('exported',len(out))
