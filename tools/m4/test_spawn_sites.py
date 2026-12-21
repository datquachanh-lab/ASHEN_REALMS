import unittest
from spawn_sites import height, fits, roster, ring, DOC, json

def terrain(changes):
    return lambda x,y,z:changes.get((x,y,z),'minecraft:stone' if y<70 else 'minecraft:air')

class FarmGeometry(unittest.TestCase):
    def test_ceiling_not_roof(self):
        self.assertIsNone(height(terrain({(0,71,0):'minecraft:stone'}),0,0,70))
        self.assertIsNone(height(terrain({(0,69,0):'minecraft:magma_block'}),0,0,70))
        self.assertEqual(height(terrain({}),0,0,78),70)
        self.assertIsNone(height(terrain({}),0,0,79))

    def test_edges(self):
        at=terrain({(4,73,-4):'minecraft:oak_leaves'})
        self.assertTrue(fits(at,0,70,0,4,3))
        self.assertFalse(fits(at,0,70,0,4,4))
        self.assertTrue(fits(at,0,70,0,3,4))
        self.assertFalse(fits(terrain({(1,69,1):'minecraft:air'}),0,70,0,1,2))

    def test_missing_or_unclassified(self):
        self.assertEqual(height(terrain({(0,69,0):'?missing chunk'}),0,0,70),'?')
        self.assertIsNone(fits(terrain({(-1,69,0):'minecraft:decorated_pot'}),0,70,0,1,2))
        self.assertIsNone(fits(terrain({(-1,70,0):'?bad section'}),0,70,0,1,2))

    def test_regions(self):
        floors=json.loads((DOC/'grade-book.json').read_bytes())['floors']
        zones=[z for f in floors for z in f['zones']]
        self.assertEqual(len(zones),42)
        self.assertEqual(len({m['id'] for z in zones for m in roster(z)}),126)
        self.assertEqual(sum(z['spawn_air']==4 for z in zones),20)
        for z in zones:
            team=roster(z)
            self.assertEqual(z['spawn_width'],max(m['width'] for m in team))
            self.assertEqual(z['spawn_air'],max(3,max(m['air'] for m in team)))
            self.assertEqual((z['elite_width'],z['elite_air']),(team[-1]['width'],team[-1]['air']))
            points=list(ring(z))
            self.assertEqual(len(set(points)),len(points))
            self.assertNotIn(tuple(z['center']),points)
            self.assertNotIn(tuple(z['gate']),points)

if __name__=='__main__':unittest.main()
