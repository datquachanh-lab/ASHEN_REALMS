"""Inspect explicit World 01 overlay writes. Unknown base terrain stays unknown."""
import json
import math
import subprocess
import yaml
from export_valthera import ROOT, REV

base = "design_workspace/M4_WORLDS_MAP_QUEST_LORE/datapack/ashen_w01_valthera_overlay/data/ashen_w01/function"
world = yaml.safe_load((ROOT / "src/main/resources/config/valthera.yml").read_text(encoding="utf8"))
if world["source"] != REV:
    raise ValueError("Version mismatch")

points = {n["id"]: n["pos"] for n in world["npcs"]}
sanctum = world["world"]["guardian_sanctum"]
points[sanctum["boss_mob_id"]] = sanctum["center"]
lairs = {m["mob_id"]: m["pos"] for area in world["world"]["wild_regions"]
         for m in area.get("mini_boss_lairs", [])}
points.update(lairs)
anchors = dict(points)
for key,(cx,cy,cz) in anchors.items():
    for dx in range(-9,10):
        for dz in range(-9,10):
            points[key,dx,dz] = (cx+dx,cy,cz+dz)
columns = {key: [None]*8 for key in points}
for file in ("01_city_landmarks", "02_boss_sanctum", "03_miniboss_lairs"):
    text = subprocess.check_output(["git","show",f"{REV}:{base}/{file}.mcfunction"],cwd=ROOT).decode("utf8")
    for command in text.splitlines():
        parts = command.split()
        if not parts or parts[0].startswith("#") or parts[0] in ("say","forceload","schedule"):
            continue
        hollow = parts[0] == "fill" and len(parts)==9 and parts[-1]=="hollow"
        if hollow or (parts[0] == "fill" and len(parts) == 8):
            x,y,z,u,v,w = map(int,parts[1:7])
        elif parts[0] == "setblock" and len(parts) == 5:
            x,y,z = u,v,w = tuple(map(int,parts[1:4]))
        else:
            raise ValueError(command)
        for key,(px,py,pz) in points.items():
            if min(x,u)<=px<=max(x,u) and min(z,w)<=pz<=max(z,w):
                for i in range(len(columns[key])):
                    if min(y,v)<=py+i-1<=max(y,v):
                        inside = hollow and px not in (x,u) and pz not in (z,w) and py+i-1 not in (y,v)
                        columns[key][i]="air" if inside else parts[-2 if hollow else -1].removeprefix("minecraft:")

city = world["world"]["safe_city"]["center"]
report = {k: dict(pos=p, radius_from_city=round(math.dist(p[::2],city[::2]),2),
                  support=columns[k][0], body=columns[k][1:]) for k,p in anchors.items()}
solid = {"stone_bricks","polished_andesite","gold_block","coarse_dirt","gilded_blackstone",
         "deepslate_tiles","deepslate_bricks","polished_deepslate","polished_blackstone_bricks"}
for key,entry in report.items():
    bounds = world["mobs"].get(key,{}).get("visual_bounds_blocks")
    radius = math.ceil((math.hypot(bounds["width"],bounds["depth"])-1)/2) if bounds else 0
    height = math.ceil(bounds["height"]) if bounds else 2
    if height>7 or radius>3:
        raise ValueError(key)
    def clear(dx,dz):
        cells = columns[key,dx,dz]
        return cells[0] in solid and all(cell=="air" for cell in cells[1:height+1])
    offsets = sorted((x*x+z*z,x,z) for x in range(-6,7) for z in range(-6,7))
    entry["overlay_candidate"] = None
    for _,dx,dz in offsets:
        if all(clear(dx+x,dz+z) for x in range(-radius,radius+1) for z in range(-radius,radius+1)):
            entry["overlay_candidate"] = points[key,dx,dz]
            break
print(json.dumps(report,ensure_ascii=False,indent=2))
