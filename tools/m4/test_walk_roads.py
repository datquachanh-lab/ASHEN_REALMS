import unittest
from walk_roads import walk

class WalkRoads(unittest.TestCase):
    def run_path(self, changes, end_y=66, points=None):
        def get(x,y,z):
            return changes.get((x,y,z),'minecraft:stone' if y==65 else 'minecraft:air')
        return walk(get,[0,66,0],points or [[0,0],[10,0]],end_y)
    def test_practice_and_rally_are_solid_but_require_headroom(self):
        for block in ('minecraft:crying_obsidian','minecraft:lodestone'):
            foot={(10,65,0):block}
            self.assertEqual(self.run_path(foot)['status'],'WITNESS')
            foot[10,67,0]='minecraft:stone'
            self.assertNotEqual(self.run_path(foot)['status'],'WITNESS')
    def test_waypoint_order(self):
        row=self.run_path({},points=[[0,0],[6,0],[2,0],[10,0]])
        self.assertEqual(row['steps'],18)
        self.assertEqual(row['path'][10],(2,66,0))
    def test_jump_and_headroom(self):
        wall={(5,66,z):'minecraft:stone' for z in range(-4,5)}
        self.assertEqual(self.run_path(wall)['rises'],1)
        for z in range(-4,5):wall[4,68,z]='minecraft:stone'
        self.assertEqual(self.run_path(wall)['status'],'CHECK_ROAD')
    def test_altitude_and_support(self):
        self.assertEqual(self.run_path({},74)['status'],'CHECK_ROAD')
        for material,expected in [('minecraft:water','CHECK_ROAD'),('?incomplete','UNKNOWN')]:
            self.assertEqual(self.run_path({(5,65,z):material for z in range(-4,5)})['status'],expected)
    def test_portal(self):
        row=self.run_path({(x,66,z):'portal' for x in range(4,7) for z in range(-1,2)})
        self.assertEqual(row['steps'],14)
        self.assertTrue(all(abs(x-5)>1 or abs(z)>1 for x,_,z in row['path']))
if __name__=='__main__':unittest.main()
