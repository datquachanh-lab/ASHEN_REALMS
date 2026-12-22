"""Read portal blocks on trusted, stopped Paper 1.21.4 copies. No server or database access."""
import argparse
import json
import struct
import sys
import uuid
import zlib
from pathlib import Path

from map_pins import FLOORS, inspect

HUB = "world_nexus"
END = "world_eternal_nexus"
LIMIT = 16 * 1024 * 1024
GOLD, AIR = "minecraft:gold_block", "minecraft:air"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


class Nbt:
    def __init__(self, data):
        self.data = memoryview(data)
        self.pos = 0
        self.budget = 400000

    def take(self, n):
        require(0 <= n <= len(self.data) - self.pos, "truncated NBT")
        self.pos += n
        return self.data[self.pos-n:self.pos]

    def num(self, fmt):
        return struct.unpack(">" + fmt, self.take(struct.calcsize(">" + fmt)))[0]

    def string(self):
        return bytes(self.take(self.num("H"))).decode("utf8", "surrogateescape")

    def value(self, tag, depth=0):
        self.budget -= 1
        require(depth < 64 and self.budget >= 0, "NBT limit")
        if 1 <= tag <= 6:
            return self.num("bhiqfd"[tag-1])
        if tag == 8:
            return self.string()
        if tag == 10:
            out = {}
            while (kind := self.num("B")):
                key = self.string()
                require(key not in out, "duplicate NBT key")
                out[key] = self.value(kind, depth+1)
            return out
        if tag == 9:
            kind, n = self.num("B"), self.num("i")
            require(0 <= n <= self.budget, "NBT list length")
            return [self.value(kind, depth+1) for _ in range(n)]
        require(tag in (7, 11, 12), "invalid NBT tag")
        return self.take(self.num("i") * {7: 1, 11: 4, 12: 8}[tag])

    def root(self):
        require(self.num("B") == 10, "invalid chunk root")
        self.string()
        result = self.value(10)
        require(self.pos == len(self.data), "trailing bytes")
        return result


def read_chunk(folder, cx, cz):
    file = folder / "region" / f"r.{cx//32}.{cz//32}.mca"
    require(file.resolve(strict=True) == file, "redirected region")
    with file.open("rb") as f:
        header = f.read(4096)
        entries = struct.unpack(">1024I", header)
        slot = cx % 32 + 32 * (cz % 32)
        sector, count = divmod(entries[slot], 256)
        require(sector >= 2 and count and (sector+count)*4096 <= file.stat().st_size, "missing or incomplete chunk")
        for i, v in enumerate(entries):
            start, size = divmod(v, 256)
            if i != slot and size:
                require(start >= sector+count or start+size <= sector, "overlapping sectors")
        f.seek(sector * 4096)
        length, kind = struct.unpack(">IB", f.read(5))
        require(1 < length <= count*4096-4 and kind in (1, 2, 3), "unsupported chunk length/compression")
        data = f.read(length-1)
        require(len(data) == length-1, "short read")
    if kind != 3:
        decoder = zlib.decompressobj(31 if kind == 1 else 15)
        data = decoder.decompress(data, LIMIT)
        require(decoder.eof and not decoder.unused_data, "incomplete or oversized chunk")
    chunk = Nbt(data).root()
    require(chunk["DataVersion"] == 4189 and chunk["Status"] == "minecraft:full",
            f'chunk {cx},{cz} version {chunk["DataVersion"]} status {chunk["Status"]}, expected 4189 minecraft:full')
    require((chunk["xPos"], chunk["zPos"]) == (cx, cz), "chunk coordinates mismatch")
    sections = {}
    for section in chunk["sections"]:
        y = section["Y"]
        require(y not in sections, "duplicate section")
        sections[y] = section.get("block_states")
    return sections


def block_state(sections, x, y, z):
    states = sections.get(y // 16)
    require(isinstance(states, dict), "section not available")
    palette = states["palette"]
    require(isinstance(palette, list) and 1 <= len(palette) <= 4096, "bad palette")
    index = 0
    if len(palette) > 1:
        bits = max(4, (len(palette)-1).bit_length())
        per = 64 // bits
        word, pos = divmod((y % 16)*256 + (z % 16)*16 + x % 16, per)
        raw = states["data"]
        require(isinstance(raw, memoryview) and len(raw) == ((4096+per-1)//per)*8, "bad palette storage")
        index = (struct.unpack_from(">Q", raw, word*8)[0] >> (pos*bits)) & ((1 << bits)-1)
    else:
        require("data" not in states, "ambiguous single palette")
    return palette[index]


def block(sections, x, y, z):
    return block_state(sections, x, y, z)["Name"]


def layout(root):
    file = root / "plugins/AshenRPG/valthera-layout.yml"
    if not file.exists() and not file.is_symlink():
        return {}
    require(file.resolve(strict=True) == file and file.stat().st_size <= 16384, "invalid layout path/size")
    import yaml

    class Layout(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            obj = super().construct_mapping(node, deep)
            require(len(obj) == len(node.value), "duplicate layout key")
            return obj

    text = file.read_text(encoding="utf8")
    require(not any(isinstance(t, yaml.tokens.AliasToken) for t in yaml.scan(text)), "layout aliases")
    cfg = yaml.load(text, Loader=Layout)
    require(isinstance(cfg,dict) and cfg, "empty or invalid layout")
    return cfg


def waystone(root):
    cfg = layout(root)
    xyz = cfg.get("npcs", {}).get("npc_world_01_waystone", [95, 66, 175])
    require(isinstance(xyz, list) and len(xyz) == 3 and all(type(v) is int and -1000 <= v <= 999 for v in xyz)
            and -63 <= xyz[1] <= 310, "invalid Waystone")
    return tuple(xyz)


def sites(count, finale, arrival):
    yield HUB, "landing", (0, 100, 44), 0
    for i, world in enumerate(FLOORS[:count], 1):
        y = (66, 70, 62, 66, 70, 80, 108)[i-1]
        yield HUB, world, ((i-4)*12, 100, 50), 1
        yield world, "landing", arrival if i == 1 else (0, y, 0), 0
        yield world, HUB, (95, 66, 212) if i == 1 else (0, y, 84), 1
    if finale:
        yield HUB, END, (0, 100, -50), 1
        yield END, "landing", (0, 100, 0), 0
        yield END, HUB, (0, 100, 24), 1


def audit(root, count, finale, *, weathered=False):
    inspect(root, count, finale)
    cache, results = {}, []
    for world, destination, (x, y, z), radius in sites(count, finale, waystone(root)):
        folder = root / world
        issues = []
        unknown = False
        for bx in range(x-radius, x+radius+1):
            for bz in range(z-radius, z+radius+1):
                key = world, bx//16, bz//16
                for by, expected in ((y-1, GOLD), (y, AIR), (y+1, AIR)):
                    try:
                        if key not in cache:
                            cache[key] = read_chunk(folder, *key[1:])
                        state = block_state(cache[key], bx, by, bz)
                        actual = state["Name"]
                        if (weathered and world == HUB and destination == "landing"
                                and (bx, by, bz) == (0, 100, 44) and actual == "minecraft:snow"
                                and state.get("Properties", {}).get("layers") == "1"):
                            continue
                    except (ValueError, OSError, struct.error, zlib.error, KeyError, TypeError, AttributeError, IndexError) as exc:
                        unknown = True
                        issues.append(dict(xyz=[bx, by, bz], error=str(exc)))
                        break
                    if actual != expected:
                        issues.append(dict(xyz=[bx, by, bz], actual=actual, expected=expected))
        results.append(dict(world=world, uid=str(uuid.UUID(bytes=(folder/"uid.dat").read_bytes())),
                            site=destination, feet=[x, y, z], issues=issues,
                            status="UNKNOWN" if unknown else "FIX" if issues else "OK"))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("--floors", type=int, choices=range(1, 8), required=True)
    parser.add_argument("--finale", action="store_true")
    parser.add_argument("--weathered", action="store_true",
                        help="Townwalk48+ saved worlds only. Allow one snow layer on the Nexus return pad.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = audit(args.server.resolve(strict=True), args.floors, args.finale, weathered=args.weathered)
    except Exception as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, ensure_ascii=True))
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        for row in report:
            print(row["status"], row["world"], "→", row["site"], row["feet"])
            for issue in row["issues"]:
                print("  ", issue["xyz"], issue.get("error") or f'{issue["actual"]} → {issue["expected"]}')
    sys.exit(2 if any(r["status"] == "UNKNOWN" for r in report) else int(any(r["issues"] for r in report)))
