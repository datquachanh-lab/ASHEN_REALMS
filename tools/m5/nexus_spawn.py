"""Check a freshly extracted Nexus before Paper computes a first-login position."""
from portal_check import block, read_chunk, require

PLAZA = (0, 100, 12)


def check_column(get, x, y, z):
    # On the primary world the login search can choose a roof far above head level.
    for h in range(319, y - 1, -1):
        require(get(x, h, z) == 'minecraft:air', f'Nexus spawn obstructed at {x} {h} {z}')
    require(get(x, y - 1, z) == 'minecraft:stone_bricks', 'Nexus plaza floor')


def check_fresh_nexus(folder):
    sections = read_chunk(folder.resolve(strict=True), 0, 0)
    def get(x, y, z):
        return block(sections, x, y, z)
    check_column(get, *PLAZA)
    require(get(0, 140, 0) == 'minecraft:gold_block'
            and get(0, 139, 0) == 'minecraft:polished_blackstone_bricks', 'Nexus clock cap')
