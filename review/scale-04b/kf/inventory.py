"""Read-only RC-19B inventory. Run from repo root, redirect stdout to a fresh JSON file."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import yaml

review = Path("review/scale-04b")
compact = Path("ui/royal/AshenRoyalCompact.zip")
proto = Path("asset_workspace/m3_ux/prototype_pack")
jar = Path(sys.argv[1])


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def location(key, folder, suffix=".json"):
    namespace, path = key.split(":")
    return f"assets/{namespace}/{folder}/{path}{suffix}"


def inspect_direct(key, read):
    """Inspect the local simple-model subset only. Never resolve aliases by filename."""
    item = read(location(key, "items"))
    spec = json.loads(item)["model"]
    require(spec["type"] == "minecraft:model", key)
    data = read(location(spec["model"], "models"))
    model = json.loads(data)
    textures = model["textures"]
    elements = model.get("elements", [])
    if elements:
        require(all(e.get("faces") for e in elements), key)
        for element in elements:
            for face in element["faces"].values():
                ref = face["texture"]
                require(ref.startswith("#") and ref[1:] in textures, (key, ref))
    else:
        require(model.get("parent") in ("minecraft:item/generated", "minecraft:item/handheld") and "layer0" in textures, key)
    hashes = {}
    for tex in sorted(set(textures.values())):
        png = read(location(tex, "textures", ".png"))
        require(png.startswith(b"\x89PNG\r\n\x1a\n") and png[12:16] == b"IHDR", tex)
        hashes[tex] = sha(png)
    require(hashes, key)
    return dict(parent=model.get("parent"), elements=len(elements), definition=sha(item), model=sha(data), png=hashes)


core = sha(jar.read_bytes())
require(core == json.loads((review/"kc/result.json").read_bytes())["core"], "wrong KC binary")
require(hashlib.sha1(compact.read_bytes()).hexdigest() ==
        json.loads((review/"kd/result.json").read_bytes())["packSHA1"], "pack differs from KD")
config = {}
with ZipFile(jar) as binary:
    for name in ("config/items.yml", "config/runes.yml"):
        raw = binary.read(name)
        require(raw == (Path("src/main/resources")/name).read_bytes(), name)
        config.update(yaml.safe_load(raw))
assets = {x["id"]: x["asset"] for group in ("items", "stones", "materials", "runes")
          for x in config[group]}
seen = json.loads((review/"ke/result.json").read_bytes())["icons"]
require(len(assets) == 45 and {x["id"]: x["material"] for x in seen} ==
        {k: v["placeholder-key"] for k, v in assets.items()}, "KE mapping differs")
catalog = {}
with ZipFile(compact) as pack:
    require(pack.testzip() is None and len(pack.namelist()) == len(set(pack.namelist())), "bad pack")
    require(json.loads(pack.read("pack.mcmeta"))["pack"]["pack_format"] == 46, "wrong format")
    for ident, asset in assets.items():
        key = asset["model-key"]
        entry = dict(key=key, compactItem=location(key, "items") in pack.namelist(),
                     prototypeItem=(proto/location(key, "items")).is_file())
        if "armor-layer-key" in asset:
            layer = asset["armor-layer-key"]
            entry.update(layer=layer, compactEquipment=location(layer, "equipment") in pack.namelist())
        menu = "ashen:smith/" + ident
        if location(menu, "items") in pack.namelist():
            entry["menu"] = inspect_direct(menu, pack.read)
        catalog[ident] = entry
    contract = [f"ashenrealms:weapon/{a['model-key'].split('/')[-1].split('_',1)[1]}_t{t}"
                for i, a in assets.items() if i.startswith("wpn_") for t in range(1, 8)]
    require(len(set(contract)) == 84, "ambiguous tier lines")
    matches = [k for k in contract if location(k, "items") in pack.namelist()]

local = {}
for group in ("weapon", "armor"):
    for f in sorted((proto/"assets/ashen/items"/group).glob("human_*.json")):
        key = "ashen:" + group + "/" + f.stem
        local[key] = inspect_direct(key, lambda name: (proto/name).read_bytes())
print(json.dumps(dict(core=core, pack=sha(compact.read_bytes()), assets=catalog,
                      inferredContractWeaponKeys=contract, compactContractMatches=matches,
                      humanPrototypeOnly=local), indent=2))
