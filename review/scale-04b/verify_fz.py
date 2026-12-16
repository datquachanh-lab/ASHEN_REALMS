"""Check both exported Paper traces. No access to player files or databases."""
from pathlib import Path
from hashlib import sha256
from math import isclose
import json

root = Path(__file__).resolve().parent


def check(ok):
    if not ok:
        raise ValueError("Inconsistent reconnect trace")


def verify(name):
    info = json.loads((root / (name + ".json")).read_bytes())
    data = (root / (name + ".tsv")).read_bytes().replace(b"\r\n", b"\n")
    check(sha256(data).hexdigest().upper() == info["tsv"])
    rows = [line.split() for line in data.decode("ascii").splitlines()]
    check(all(int(a[1]) <= int(b[1]) for a, b in zip(rows, rows[1:])))
    hit, = [r for r in rows if r[2] == "hit"]
    check(hit[5] == "true")
    samples = [r for r in rows if r[2] == "sample"]
    check(len(samples) == info["samples"])
    a, b = ([r for r in samples if r[4] == epoch] for epoch in ("1", "2"))
    check(samples == a + b and a[-1][7] == "true")
    for part in (a, b):
        check(all(int(r[0]) == int(part[0][0]) + i and r[3] == "1"
                  and r[5:7] == ["true", "false"] for i, r in enumerate(part)))

    def seconds(row):
        return (int(row[1]) - int(hit[1])) / 1e9

    check(0 < seconds(a[-1]) < seconds(b[0]) < 4)
    off = seconds(next(r for r in b if r[7] == "false"))
    check(all((r[7] == "true") == (seconds(r) < off) for r in b))
    check(6 <= off < 6.15 if name == "fz" else off == seconds(b[0]))
    delays = {}
    for key, col, limit in (("HP", 8, 6), ("POISE", 14, 4)):
        debit, = [r for r in rows if r[2:4] == ["consume", key]]
        check(float(debit[5]) == float(a[-1][col]))
        gains = [r for r in rows if r[2:4] == ["restore", key] and seconds(r) > 0]
        delays[key] = seconds(gains[0])
        check(isclose(sum(float(r[4]) for r in gains), float(debit[4])))
        check(b[-1][col] == b[-1][col+1])
        if name == "fz":
            check(limit <= delays[key] < limit + .15)
            check(all(r[col] == a[-1][col] for r in b if seconds(r) < limit))
        else:
            check(delays[key] < limit and float(b[0][col]) > float(a[-1][col]))
    print(name, len(samples), seconds(b[0]), off, delays)
    return info, hit[3:]


before, old_hit = verify("fx")
after, new_hit = verify("fz")
check(before["probe"] == after["probe"] and old_hit == new_hit)
check(after["jar"] == json.loads((root / "fy.json").read_bytes())["jar"])
check(sha256((root / "fz.png").read_bytes()).hexdigest().upper() == after["hud"])
