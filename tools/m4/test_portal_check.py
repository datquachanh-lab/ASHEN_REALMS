"""Synthetic Paper-format terrain only. No player or server needed."""
import gzip
import struct
import tempfile
import unittest
import uuid
import zlib
from collections import defaultdict
from pathlib import Path

import portal_check as pc


def string(s):
    return struct.pack(">H", len(s)) + s.encode()


def tag(kind, name, value):
    return bytes([kind]) + string(name) + value


def number(name, value):
    return tag(3, name, struct.pack(">i", value))


def chunk(cx, cz, sections):
    items = []
    for y, indices in sections.items():
        words = [0]*342
        for i, val in indices.items():
            words[i//12] |= val << (5*(i % 12))
        palette = [pc.AIR, pc.GOLD] + ["minecraft:stone"]*12
        entries = b"".join(tag(8, "Name", string(name))+b"\0" for name in palette)
        for layers in ("1", "2"):
            entries += tag(8, "Name", string("minecraft:snow"))
            entries += tag(10, "Properties", tag(8, "layers", string(layers))+b"\0")+b"\0"
        entries += tag(8, "Name", string("minecraft:cave_air"))+b"\0"
        states = tag(9, "palette", struct.pack(">Bi", 10, 17)+entries)
        states += tag(12, "data", struct.pack(">i342Q", 342, *words))
        items.append(tag(1, "Y", struct.pack(">b", y))+tag(10, "block_states", states+b"\0")+b"\0")
    body = number("xPos", cx)+number("zPos", cz)+number("DataVersion", 4189)
    body += tag(8, "Status", string("minecraft:full"))
    body += tag(9, "sections", struct.pack(">Bi", 10, len(items))+b"".join(items))
    data = zlib.compress(tag(10, "", body+b"\0"))
    return struct.pack(">IB", len(data)+1, 2)+data


def sample(root, changes=(), arrival=(95, 66, 175)):
    chunks = defaultdict(lambda: defaultdict(dict))

    def put(world, x, y, z, value):
        chunks[world, x//16, z//16][y//16][y%16*256+z%16*16+x%16] = value

    for world, _, (x, y, z), radius in pc.sites(7, True, arrival):
        for dx in range(-radius, radius+1):
            for dz in range(-radius, radius+1):
                for dy in (-1, 0, 1):
                    put(world, x+dx, y+dy, z+dz, int(dy == -1))
    for change in changes:
        put(*change)
    regions = defaultdict(lambda: bytearray(8192))
    for (world, cx, cz), states in chunks.items():
        folder = root/world
        (folder/"region").mkdir(parents=True, exist_ok=True)
        (folder/"uid.dat").write_bytes(uuid.uuid5(uuid.NAMESPACE_DNS, world).bytes)
        (folder/"level.dat").write_bytes(gzip.compress(b"\x0a\0\0\0"))
        buf = regions[folder/"region"/f"r.{cx//32}.{cz//32}.mca"]
        data = chunk(cx, cz, states)
        assert len(data) <= 4096
        struct.pack_into(">I", buf, (cx%32+32*(cz%32))*4, len(buf)//4096*256+1)
        buf.extend(data.ljust(4096, b"\0"))
    for path, buf in regions.items():
        path.write_bytes(buf)


class Terrain(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_weathered_nexus_return_only(self):
        for y, index, status in [(100, 14, "OK"), (101, 14, "FIX"), (100, 15, "FIX"), (99, 14, "FIX")]:
            sample(self.root, [(pc.HUB, 0, y, 44, index), (pc.HUB, -36, 100, 50, 14)])
            self.assertEqual("FIX", pc.audit(self.root, 1, False)[0]["status"])
            rows = pc.audit(self.root, 1, False, weathered=True)
            self.assertEqual(status, rows[0]["status"])
            self.assertEqual("FIX", rows[1]["status"])

    def test_complete(self):
        sample(self.root)
        self.assertEqual(["OK"]*25, [r["status"] for r in pc.audit(self.root, 7, True)])
        self.assertEqual(4, len(pc.audit(self.root, 1, False)))

    def test_negative_corner_and_head(self):
        sample(self.root, [(pc.HUB, -37, 99, 49, 0), (pc.END, 0, 101, 0, 16)])
        rows = pc.audit(self.root, 7, True)
        self.assertEqual(2, sum(r["status"] == "FIX" for r in rows))
        self.assertEqual([-37, 99, 49], rows[1]["issues"][0]["xyz"])
        self.assertEqual("minecraft:cave_air", rows[-2]["issues"][0]["actual"])

    def test_moved_waystone(self):
        sample(self.root, arrival=(-15, -16, 175))
        layout = self.root/"plugins/AshenRPG/valthera-layout.yml"
        layout.parent.mkdir(parents=True)
        layout.write_text("npcs:\n  npc_world_01_waystone: [-15, -16, 175]\n")
        self.assertEqual("OK", pc.audit(self.root, 1, False)[2]["status"])
        layout.write_text("npcs: {}\nnpcs: {}\n")
        with self.assertRaises(ValueError):
            pc.audit(self.root, 1, False)

    def test_invalid_header_cannot_pass(self):
        sample(self.root)
        region = self.root/pc.HUB/"region/r.0.0.mca"
        with region.open("r+b") as file:
            file.write(bytes(4096))
        self.assertEqual("UNKNOWN", pc.audit(self.root, 1, False)[0]["status"])

    def test_duplicate_uid(self):
        sample(self.root)
        (self.root/pc.HUB/"uid.dat").write_bytes((self.root/pc.END/"uid.dat").read_bytes())
        with self.assertRaises(ValueError):
            pc.audit(self.root, 7, True)


if __name__ == "__main__":
    unittest.main()
