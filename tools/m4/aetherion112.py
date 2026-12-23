"""Read only the stopped Summit110b copy, including a one-block buffer."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from walk_roads import reader, require

root = Path(__file__).resolve().parents[2]
world = root / ".runtime_sandbox/m4_summit110b/server/world_eternal_nexus"
files = [world / "region" / f"r.{x}.-1.mca" for x in (-1, 0)]


def pins():
    result = {}
    for path in files:
        require(path.resolve(strict=True) == path, "redirected world")
        result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


before = pins()
block = reader(world)
floor = Counter()
overhead = []
for x in range(-15, 16):
    for z in range(-49, -18):
        if x*x + (z+34)**2 > 225:
            continue
        floor[block(x, 99, z)] += 1
        for y in range(100, 108):
            material = block(x, y, z)
            require(material == "minecraft:air" or y >= 106 and material in
                    {"minecraft:sea_lantern", "minecraft:purple_stained_glass"}, (x,y,z,material))
            if material != "minecraft:air":
                overhead.append([x,y,z,material])
require(set(floor) <= {"minecraft:calcite", "minecraft:quartz_block", "minecraft:polished_diorite",
                       "minecraft:lapis_block"} and sum(floor.values()) == 709, floor)
require(before == pins(), "regions changed")
print(json.dumps(dict(world=world.name, center=[0.5,100,-33.5], radius=14, buffer=1, regions=before,
                      floor=floor, air_y_inclusive=[100,105], overhead=overhead,
                      scope="Summit110b stopped copy, terrain only"), indent=2))
