import unittest
from npc_walk import BOOK, plans, survey, candidate


def ground(y, changes):
    return lambda x,h,z: changes.get((x,h,z), 'minecraft:stone' if h < y else 'minecraft:air')


class Access(unittest.TestCase):
    def test_all_routes_and_portals(self):
        count = 0
        for d in plans(BOOK.read_bytes()):
            rows = survey(d, ground(d['city'][1], {}), True)
            bx, _, bz = d['back']
            for row in rows:
                self.assertEqual(row['status'], 'WITNESS')
                self.assertEqual(row.get('site', 'EXACT'), 'EXACT')
                self.assertEqual(list(row['finish']), row['goal'])
                self.assertTrue(all(max(abs(x-bx),abs(z-bz))>1 for x,_,z in row['path']))
                count += 1
        self.assertEqual(count, 24)

    def test_anvil_does_not_clear_planned_site(self):
        d = plans(BOOK.read_bytes())[0]
        smith = survey(d, ground(66, {(115,66,172):'minecraft:anvil'}))[1]
        self.assertEqual(smith['status'], 'CHECK_ROAD')
        self.assertEqual(smith['candidate'], [114,66,171])
        self.assertEqual(smith['alternative']['status'], 'WITNESS')

    def test_unknown_before_good_candidate(self):
        self.assertEqual(candidate(ground(66, {(0,66,0):'?missing'}), [0,66,0]), ('UNKNOWN', None))

    def test_plant_walkable_but_not_npc_air(self):
        self.assertEqual(candidate(ground(66, {(0,66,0):'minecraft:fern'}), [0,66,0]), ('NEARBY', [-1,66,-1]))

    def test_height_before_ring(self):
        self.assertEqual(candidate(ground(66, {(0,66,0):'minecraft:stone'}), [0,66,0]), ('NEARBY', [0,67,0]))

    def test_no_ground(self):
        self.assertEqual(candidate(lambda *_:'minecraft:air', [0,66,0]), ('CHECK_SITE', None))
