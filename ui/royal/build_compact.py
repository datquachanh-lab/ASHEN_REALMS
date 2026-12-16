"""Add one fractional spacing glyph to Guide without altering existing bitmaps."""
from pathlib import Path
from hashlib import sha1
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

base = Path(__file__).resolve().parent
source = base / "AshenRoyalGuide.zip"
out = base / "AshenRoyalCompact.zip"
if sha1(source.read_bytes()).hexdigest() != "a793ae15ce4aa772b82e9f1f4a52a09e4eea9a33":
    raise ValueError("Unexpected Guide archive")
font = "assets/ashen/font/royal.json"
with ZipFile(source) as src, ZipFile(out, "x") as dst:
    data = json.loads(src.read(font))
    spacing = next(p["advances"] for p in data["providers"] if p["type"] == "space")
    if "\ue390" in json.dumps(data, ensure_ascii=False):
        raise ValueError("Glyph already reserved")
    spacing["\ue390"] = -0.5
    for name in sorted(src.namelist()):
        content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode() if name == font else src.read(name)
        dst.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
print(sha1(out.read_bytes()).hexdigest())
