"""Reproduce the World 01 resource from local, pinned handover data."""
from pathlib import Path
import subprocess
import json
import yaml

ROOT = Path(__file__).resolve().parents[2]
REV = "8e9c0727119b4cce42716903985d58aa2031283b"


def read(group, name):
    raw = subprocess.check_output(["git", "show", f"{REV}:{group}/config/m4_{name}.yml"], cwd=ROOT)
    return yaml.safe_load(raw)


def build():
    art = "asset_workspace/m4_mobs"
    design = "design_workspace/M4_WORLDS_MAP_QUEST_LORE"
    world = read(design, "worlds_regions")["worlds"]["world_01"]
    quests = read(design, "quests_progression")["floors"]["world_01"]
    npcs = read(design, "npcs_cities")["city_npcs"]["world_01"]
    if not {q["giver_npc"] for q in quests["main_quests"]} <= {n["id"] for n in npcs}:
        raise ValueError("Unresolved Valthera NPC")
    spawn = read(art, "spawn_rules")["worlds"]["world_01"]
    mobs = {k: v for k, v in read(art, "mobs_registry")["mobs"].items() if v["world_id"] == "world_01"}
    for name, mob in mobs.items():
        path = mob["bbmodel_file"]
        model = json.loads(subprocess.check_output(["git", "show", f"{REV}:{path}"], cwd=ROOT))
        if name != mob["bettermodel_id"] or sorted(a["name"] for a in model["animations"]) != sorted(mob["animation_clips"]):
            raise ValueError(f"Model/animation mismatch: {name}")
    loot = read(art, "loot_tables")
    tables = {k: v for k, v in loot["loot_tables"].items() if k.startswith("world_01_")}
    mapping = dict(zip(("knight_steel", "valor_essence", "upgrade_stone_t1"),
                       [*world["canonical_materials"], world["canonical_drop_stone"]], strict=True))
    for table in tables.values():
        for roll in table["rolls"]:
            if roll["item"] in mapping:
                roll["item"] = mapping[roll["item"]]
    catalog = yaml.safe_load((ROOT / "src/main/resources/config/items.yml").read_text(encoding="utf-8"))
    if not set(mapping.values()) <= {item["id"] for group in ("materials", "stones") for item in catalog[group]}:
        raise ValueError("M3 catalog mismatch")
    return dict(source=REV, world=world, npcs=npcs, spawn=spawn, mobs=mobs, loot=tables,
                rules=loot["rules"], progression=quests)


if __name__ == "__main__":
    path = ROOT / "src/main/resources/config/valthera.yml"
    path.write_text(yaml.safe_dump(build(), allow_unicode=True, sort_keys=False), encoding="utf-8")
