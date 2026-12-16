"""Extend the approved local HP archive without overwriting its entries."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import csv, hashlib, json, os, re, subprocess

os.chdir(Path(__file__).resolve().parent)
base = Path("AshenRoyal.zip")
if hashlib.sha1(base.read_bytes()).hexdigest() != "580a7a65ea36d66fed96af22c94152f0db40a7f9":
    raise ValueError("Expected the locked HP base")
if hashlib.sha256(Path("smith.png").read_bytes()).hexdigest() != "e0025c304b49d6936cf2de0379af389a3223db91500e5c360018b59fdf512f8f":
    raise ValueError("Check atlas registration before changing the artwork")
with ZipFile(base) as archive:
    payload = {k: archive.read(k) for k in archive.namelist()}
names = [row[0] for row in csv.reader(Path("smith.csv").read_text().splitlines())]
assert len(names) == len(set(names)) == 25 and all(re.fullmatch("[a-z0-9_]+",k) for k in names)
with TemporaryDirectory() as dest:
    subprocess.run(["java","-Djava.awt.headless=true","SmithSprites.java",dest],check=True)
    for k in names:
        path = "item/smith/" + k
        key = "ashen:" + path
        definition = {"model":dict(type="minecraft:model",model=key)}
        model = dict(parent="minecraft:item/generated",textures=dict(layer0=key))
        for entry, data in {
            f"items/smith/{k}.json": json.dumps(definition).encode(),
            f"models/{path}.json": json.dumps(model).encode(),
            f"textures/{path}.png": (Path(dest)/(k+".png")).read_bytes()
        }.items():
            entry = "assets/ashen/" + entry
            if entry in payload:
                raise ValueError(entry)
            payload[entry] = data
out = Path("AshenRoyalForge.zip")
with ZipFile(out,"w") as pack:
    for path, data in sorted(payload.items()):
        pack.writestr(ZipInfo(path),data,compress_type=ZIP_DEFLATED)
print(len(payload), hashlib.sha1(out.read_bytes()).hexdigest())
