"""Verify the public GB trace and HUD captures. Private server data is out of scope."""
from pathlib import Path
import hashlib
import json

base = Path(__file__).parent
meta = json.loads((base / "gb.json").read_bytes())
if not __debug__:
    raise SystemExit("Run without -O")
for name, digest in zip(["gb.tsv", "gb.png", "gb-full.png"], [meta["tsv"], *meta["hud"]], strict=True):
    raw = (base / name).read_bytes()
    if name.endswith(".tsv"):
        raw = raw.replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest().upper() == digest, name
rows = [line.split() for line in (base / "gb.tsv").read_text().splitlines()]
def sec(x):
    return int(x[1]) / 1e9

assert rows == sorted(rows, key=sec)
cast, = [x for x in rows if x[2] == "consume"]
assert cast[1:] == ["0", "consume", "MP", "22.0", "68.0"]
samples = [x for x in rows if x[2] == "sample"]
wall = [x for x in rows if x[2] == "wall"]
assert (len(samples), len(wall)) == (meta["samples"], meta["cooldown_samples"])
assert {x[3] for x in samples} == {"1"}
assert {x[4] for x in samples} == {x[3] for x in wall} == {"1", "2"}
a = [x for x in samples if x[4] == "1"][-1]
b = [x for x in samples if x[4] == "2"]
assert 0 < sec(a) < sec(b[0]) == meta["first_session2_s"] < 2.5
assert a[7:] == b[0][7:] and a[7] == "true" and a[10] == "68.0"
off = next(sec(x) for x in b if x[7] == "false")
assert 6 <= off == meta["tag_off_s"] < 6.1
assert all((x[7] == "true") == (sec(x) < off) for x in b)
mp = [x for x in rows if x[2:4] == ["restore", "MP"] and sec(x) > 0]
assert 2.5 <= sec(mp[0]) == meta["first_mp_s"] < 2.7
assert all(float(x[10]) == 68 for x in b if sec(x) < sec(mp[0]))
assert float(mp[-1][5]) == float(b[-1][10]) == 90
for start, end, expected in [(2.7, 5.8, 1.95), (6.2, 8.7, 5.4)]:
    segment = [x for x in mp if start < sec(x) < end]
    first, last = segment[0], segment[-1]
    assert len(segment) > 40
    rate = (float(last[5]) - float(first[5])) / (sec(last) - sec(first))
    assert abs(rate - expected) < .001, rate
assert 18 <= next(sec(x) for x in wall if x[4] == "0") == meta["first_cd_zero_s"] < 18.1
assert all(abs(int(x[4]) / 1e9 - max(0, 18 - sec(x))) < .002 for x in wall)
print("GB verified", len(samples), "resource samples and", len(wall), "cooldown observations")
