"""Audit the pinned seven-floor sample without starting Paper or changing models."""
from pathlib import Path
from PIL import Image
from hashlib import sha256
from collections import Counter
import base64, io, json

if not __debug__:
    raise RuntimeError("Assertions required")
root = Path('.runtime_sandbox/m4_tower_roster/play/server/plugins/BetterModel/models')
manifest = Path('src/main/resources/config/mob_models.sha256')
rows = [line.split() for line in manifest.read_text().splitlines()]
assert Counter(n for n, _, _ in rows) == {str(i): 23 for i in range(1, 8)}
assert len({name for _, name, _ in rows}) == len(rows)
assert {f.stem for f in root.rglob('*.bbmodel')} == {name for _, name, _ in rows}
assert len(list(root.rglob('*.bbmodel'))) == len(rows)

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()

def pixels(texture):
    prefix, data = texture['source'].split(',', 1)
    assert prefix == 'data:image/png;base64'
    with Image.open(io.BytesIO(base64.b64decode(data, validate=True))) as img:
        return img.size, sha256(img.convert('RGBA').tobytes()).hexdigest()

seen = {}
records = {}
for floor, name, expected in rows:
    raw = (root / (name + '.bbmodel')).read_bytes()
    assert sha256(raw).hexdigest() == expected, name
    d = json.loads(raw)
    boxes = d['elements']
    assert boxes and all(b['type']=='cube' for b in boxes)
    origin = [min(b['from'][i] for b in boxes) for i in range(3)]
    # Compare local boxes independently of element order, UUID, translation and filenames.
    shapes = sorted(tuple(round(b[k][i]-origin[i], 5) for k in ('from','to') for i in range(3)) for b in boxes)
    assert d['textures']
    record = dict(floor=int(floor), boxes=len(boxes), geometry=digest(shapes),
                  pixels=digest(sorted(map(pixels, d['textures']))))
    for kind in ('geometry','pixels'):
        key = kind, record[kind]
        assert key not in seen, (kind, name, seen.get(key))
        seen[key] = name
    records[name] = record

report = dict(manifest=sha256(manifest.read_bytes()).hexdigest(), models=records)
output = Path('review/m4/species-audit.json')
if output.exists():
    assert json.loads(output.read_text()) == report
else:
    output.write_text(json.dumps(report, indent=2), encoding='utf8')
print(len(records), 'distinct cube layouts and atlas sets')
