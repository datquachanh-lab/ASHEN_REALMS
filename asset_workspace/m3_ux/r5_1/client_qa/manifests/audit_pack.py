import zipfile
import json
import hashlib
import pathlib

r51_path = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip")
bm_path = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\.runtime_sandbox\m3_ux_r5_bettermodel\plugins\BetterModel\build.zip")
models_dir = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\.runtime_sandbox\m3_ux_r5_bettermodel\plugins\BetterModel\models")

with zipfile.ZipFile(bm_path) as zb, zipfile.ZipFile(r51_path) as zr:
    bm_names = set(zb.namelist())
    r51_names = set(zr.namelist())
    missing_from_r51 = sorted(n for n in bm_names if n not in r51_names and not n.endswith("/"))
    diff_bytes = []
    for n in sorted(bm_names & r51_names):
        if n.endswith("/"):
            continue
        if hashlib.sha256(zb.read(n)).digest() != hashlib.sha256(zr.read(n)).digest():
            diff_bytes.append(n)
    print("build.zip files:", len([n for n in bm_names if not n.endswith("/")]))
    print("R5.1 pack files:", len([n for n in r51_names if not n.endswith("/")]))
    print("Missing from R5.1 pack vs build.zip:", len(missing_from_r51), missing_from_r51[:10])
    print("Byte-different files vs build.zip:", len(diff_bytes), diff_bytes[:10])

    r4_checks = {
        "weapon_t1_item": "assets/ashen/items/weapon/human_vanguard_t1.json",
        "weapon_t7_item": "assets/ashen/items/weapon/human_vanguard_t7.json",
        "weapon_t1_model": "assets/ashen/models/item/weapon/human_vanguard_t1.json",
        "weapon_t7_model": "assets/ashen/models/item/weapon/human_vanguard_t7.json",
        "tooltip_frame": "assets/ashen/textures/gui/sprites/tooltip/bronze_frame.png",
    }
    for k, p in r4_checks.items():
        print(f"R4 check {k}: {p in r51_names} ({p})")
    weapons = [n for n in r51_names if n.startswith("assets/ashen/items/weapon/") and n.endswith(".json")]
    armors = [n for n in r51_names if n.startswith("assets/ashen/items/armor/") and n.endswith(".json")]
    skills = [n for n in r51_names if n.startswith("assets/ashen/items/skill/") and n.endswith(".json")]
    bm_items = [n for n in r51_names if n.startswith("assets/bettermodel/items/") and n.endswith(".json")]
    bm_textures = [n for n in r51_names if n.startswith("assets/bettermodel/textures/") and n.endswith(".png")]
    print(f"Counts in R5.1: weapons={len(weapons)}, armors={len(armors)}, skills={len(skills)}, bm_items={len(bm_items)}, bm_textures={len(bm_textures)}")

target_anims = ["idle","walk","run","jump","dodge","attack_light","attack_heavy","cast","turn","equip_interact","rpg_skill","death"]
bb_summary = {}
for bb in sorted(models_dir.glob("*.bbmodel")):
    data = json.loads(bb.read_text(encoding="utf-8"))
    anims = [a.get("name") for a in data.get("animations", [])]
    bb_summary[bb.stem] = anims
    missing = [a for a in target_anims if a not in anims]
    print(f"{bb.stem}: {len(anims)} anims | missing_from_12={missing}")

out = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\asset_workspace\m3_ux\r5_1\client_qa\manifests\bbmodel_animation_inventory.json")
out.write_text(json.dumps({"models": bb_summary, "target_12": target_anims}, indent=2), encoding="utf-8")
