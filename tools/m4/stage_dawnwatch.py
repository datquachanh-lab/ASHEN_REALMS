"""Compile only pinned geometry into bounded, manually invoked functions for a fresh flat M4 sandbox."""
from pathlib import Path
import hashlib, json, re, subprocess, sys, math
import yaml
from export_valthera import ROOT, REV

def compile_map():
    cfg=yaml.safe_load((ROOT/'src/main/resources/config/valthera.yml').read_text(encoding='utf8'))
    if cfg['source']!=REV: raise ValueError('revision')
    cx,cy,cz=cfg['world']['safe_city']['center']
    city=(cx,cy-65,cz)
    source='design_workspace/M4_WORLDS_MAP_QUEST_LORE/datapack/'
    parts=[('ashen_m4_world_builder/data/ashen_maps/function/',n,city)
           for n in ['valthera_01_citadel_walls','valthera_02_citadel_districts']]
    parts += [('ashen_w01_valthera_overlay/data/ashen_w01/function/',n,(0,0,0))
              for n in ['01_city_landmarks','02_boss_sanctum','03_miniboss_lairs']]
    batches=[]
    manifest={}
    def emit(coords,block,hollow=False):
        a,b,c,x,y,z=coords
        if not (-400<=a<=x<=550 and -400<=c<=z<=550 and 54<=b<=y<=110):raise ValueError(coords)
        if not re.fullmatch(r'minecraft:[a-z0-9_]+(?:\[[a-z0-9_=,]+\])?',block):raise ValueError(block)
        volume=(x-a+1)*(y-b+1)*(z-c+1)
        if volume>32768:raise ValueError(volume)
        keys={(i,j) for i in range(a//16,x//16+1) for j in range(c//16,z//16+1)}
        if not batches or len(keys|batches[-1][0])>20 or batches[-1][1]+volume>62000 or len(batches[-1][2])>=120:
            batches.append([set(),0,[]])
        batch=batches[-1]
        batch[0].update(keys)
        batch[1]+=volume
        cmd=f'setblock {a} {b} {c} {block}' if volume==1 else f'fill {a} {b} {c} {x} {y} {z} {block}'+(' hollow' if hollow else '')
        batch[2].append(cmd)
    for folder,name,(dx,dy,dz) in parts:
        file=source+folder+name+'.mcfunction'
        raw=subprocess.check_output(['git','show',REV+':'+file],cwd=ROOT)
        manifest[file]=hashlib.sha256(raw).hexdigest()
        for line in raw.decode().splitlines():
            t=line.split()
            if not t or t[0].startswith('#') or t[0] in ('say','forceload','schedule'):continue
            if t[0]=='setblock' and len(t)==5:t=['fill']+t[1:4]*2+t[4:]
            if t[0]!='fill' or not (len(t)==8 or len(t)==9 and t[8]=='hollow'):raise ValueError(line)
            p=[int(v)+delta for v,delta in zip(t[1:7],[dx,dy,dz]*2)]
            emit([op(i,j) for op in [min,max] for i,j in zip(p[:3],p[3:])],t[7],len(t)==9)
    # Join the raised combat pads to grass Y65 without disturbing the authored perimeter.
    lairs=[l for a in cfg['world']['wild_regions'] for l in a.get('mini_boss_lairs',[])]
    for lair in lairs:
        x,y,z=lair['pos']
        for i in range(y-66):
            emit((x-2,65,z-17-i,x+2,y-1-i,z-17-i),'minecraft:mossy_stone_bricks')
    # Leave the west towers intact. The authored entrance faces north.
    def road(x,z,u,w):
        for margin,material in [(2,'stone_bricks'),(1,'gravel'),(0,'coarse_dirt')]:
            emit((x-margin,65,z-margin,u+margin,65,w+margin),'minecraft:'+material)
    road(95,285,95,370)
    road(95,370,480,370)
    road(480,370,480,417)
    for x,z in [(99,z) for z in range(296,369,24)]+[(x,366) for x in range(115,476,24)]+[(476,394)]:
        emit((x,66,z,x,66,z),'minecraft:cobblestone')
        emit((x,67,z,x,69,z),'minecraft:spruce_fence')
        emit((x,70,z,x,70,z),'minecraft:lantern')
    for i in range(8):
        z=433-i*2
        emit((477,65,z,483,73-i,z+1),'minecraft:stone_bricks')
        emit((478,73-i,z,482,73-i,z+1),'minecraft:polished_andesite')
    for x,u in [(477,479),(481,483)]:
        emit((x,65,435,u,73,435),'minecraft:deepslate_tiles')
    return batches,manifest,lairs

if __name__=='__main__':
    d=Path(sys.argv[1]).resolve()
    if not d.is_relative_to((ROOT/'.runtime_sandbox').resolve()) or d.exists():raise ValueError('new sandbox folder only')
    batches,manifest,lairs=compile_map()
    f=d/'data/ashen_survey/function'
    f.mkdir(parents=True)
    (d/'pack.mcmeta').write_text(json.dumps({'pack':{'pack_format':61,'description':'Dawnwatch isolated terrain QA'}}))
    plan=[]
    for n,(keys,volume,commands) in enumerate(batches):
        name=f'site_{n:03d}'
        (f/(name+'.mcfunction')).write_text('\n'.join(commands)+'\n',encoding='ascii')
        plan.append(name+' '+' '.join(f'{x},{z}' for x,z in sorted(keys)))
    (d/'plan.txt').write_text('\n'.join(plan)+'\n')
    (d/'lairs.txt').write_text(''.join(l['mob_id']+' '+' '.join(map(str,l['pos']))+'\n' for l in lairs))
    (d/'sources.json').write_text(json.dumps(manifest,indent=2))
    print(len(plan),'functions',sum(len(b[2]) for b in batches),'block commands')
