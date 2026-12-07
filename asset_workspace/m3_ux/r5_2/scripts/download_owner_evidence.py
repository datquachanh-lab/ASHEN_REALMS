import hashlib
import json
import pathlib
import requests
from PIL import Image

base = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\asset_workspace\m3_ux\r5_2")
for d in [
    "owner_evidence", "research",
    "candidates/human_male", "candidates/human_female", "candidates/dwarf_female",
    "textures", "blender", "bbmodel",
    "renders/clay", "renders/textured", "renders/comparison",
    "client_qa/pilots", "client_qa/helmets", "client_qa/camera", "client_qa/animations",
    "manifests", "scripts"
]:
    (base / d).mkdir(parents=True, exist_ok=True)

files = [
    ("1ypyQ27lbAdmMo1K2h_HZbuQN8YYF705b", "Screenshot 2026-12-07 045841.png"),
    ("1LvLhTR55L1MPX445GcKD_gio_hIXhhoS", "Screenshot 2026-12-07 045917.png"),
    ("1tc0bnhRF6iaaczwPlK8vGd1EwJKo8CdK", "Screenshot 2026-12-07 050240.png"),
    ("1qSNWxrslmbBqJ7zqkV9LPJsPhoM3xkNU", "Screenshot 2026-12-07 050314.png"),
    ("1L21Oyn11yyMi7euRxCTW6qd0THSBx_FB", "Screenshot 2026-12-07 050437.png"),
    ("1b4TpqwgKCB1i1CEH3AePLimu_ZNyqMGJ", "Screenshot 2026-12-07 050547.png"),
    ("1nIPR46RlgeILMhfD7nsyBH8rki4cIzpo", "Screenshot 2026-12-07 050644.png"),
    ("1G50akCuRTO0KK9tu3RqdEB7njNkdpFz7", "Screenshot 2026-12-07 050728.png"),
]

results = []
for fid, fname in files:
    url = f"https://drive.google.com/uc?export=download&id={fid}"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    out = base / "owner_evidence" / fname
    out.write_bytes(r.content)
    with Image.open(out) as im:
        im.verify()
    with Image.open(out) as im2:
        w, h = im2.size
        mode = im2.mode
    sha = hashlib.sha256(r.content).hexdigest().upper()
    print(f"OK {fname}: {len(r.content)} bytes, {w}x{h} {mode}, SHA256={sha}")
    results.append({
        "drive_id": fid,
        "filename": fname,
        "local_path": str(out),
        "size_bytes": len(r.content),
        "width": w,
        "height": h,
        "mode": mode,
        "sha256": sha,
    })

(base / "manifests" / "owner_downloads.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
