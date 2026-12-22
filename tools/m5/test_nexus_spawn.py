"""Run with python -B tools/m5/test_nexus_spawn.py from the project root."""
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/m4'))
from nexus_spawn import check_column, check_fresh_nexus
from portal_check import read_chunk, block


class NexusSpawnTest(unittest.TestCase):
    def test_clock_and_plaza_in_release(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve() / 'world_nexus'
            with ZipFile(ROOT / 'review/m5/nexus04/Ashen-9-worlds-Regions.zip') as archive:
                archive.extract('world_nexus/region/r.0.0.mca', directory)
            check_fresh_nexus(folder)
            sections = read_chunk(folder, 0, 0)
            with self.assertRaisesRegex(ValueError, '0 140 0'):
                check_column(lambda x, y, z: block(sections, x, y, z), 0, 100, 0)

    def test_new_overhang_and_missing_floor(self):
        for obstacle in (100, 101, 140, 319, None):
            with self.subTest(obstacle=obstacle):
                def get(x, y, z):
                    if y == 99 and obstacle is not None:
                        return 'minecraft:stone_bricks'
                    return 'minecraft:stone' if y == obstacle else 'minecraft:air'
                with self.assertRaisesRegex(ValueError, 'floor' if obstacle is None else f'0 {obstacle} 12'):
                    check_column(get, 0, 100, 12)


if __name__ == '__main__':
    unittest.main()
