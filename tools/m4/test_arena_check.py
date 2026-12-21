import unittest
from arena_check import evaluate, SHAPES

class ArenaTest(unittest.TestCase):
    def run_site(self,n=1,override=None,x=0,y=70,z=0,base="stone",flanks=False):
        rz=z-(SHAPES[n-1][0]+7 if n>=4 else 8)
        def at(i,j,k):
            v="air" if j>=y else base
            if (i,j,k)==(x,y-1,rz):v="crying_obsidian"
            return "minecraft:"+(override or {}).get((i,j,k),v)
        return evaluate(n,"map","guardian",[x,y,z],at,flanks)

    def test_flanks(self):
        for n,gap in enumerate((5,6,6,14,9,29,30),1):
            site=self.run_site(n,flanks=True)
            self.assertEqual(site["flanks"],[[-gap,70,0],[gap,70,0]])
        holes={(i,69,k):"air" for i in range(29,41) for k in range(-10,11)}
        self.assertEqual(self.run_site(7,holes,flanks=True)["flanks"][1],[30,69,0])
        holes.update({(i,j,k):"air" for i in range(29,41) for k in range(-10,11) for j in range(66,69)})
        site=self.run_site(7,holes,flanks=True)
        self.assertEqual(site["spawn"],[0,70,0])
        self.assertEqual(site["flanks"],[[-30,70,0],None])
        self.assertEqual(site["status"],"FIX")

    def test_native(self):
        for n in range(1,8):
            site=self.run_site(n)
            self.assertEqual(site["status"],"OK")
            self.assertEqual(site["spawn"],[0,70,0])
    def test_buried(self):
        row=self.run_site(3,{(i,j,k):"dirt" for i in range(-14,15) for j in range(70,74) for k in range(-14,15)})
        self.assertEqual(row["status"],"FIX")
        self.assertIsNone(row["spawn"])
    def test_registration(self):
        for cells in [{(0,69,-8):"stone"},{(1,70,-8):"stone"},{(1,69,-8):"crying_obsidian",(-1,69,-8):"crying_obsidian"}]:
            self.assertEqual(self.run_site(override=cells)["status"],"FIX")
    def test_uncertain(self):
        self.assertEqual(self.run_site(base="unlisted")["status"],"UNKNOWN")
        self.assertEqual(self.run_site(base="magma_block")["status"],"FIX")
    def test_edges(self):
        self.assertEqual(self.run_site(7,x=999)["status"],"FIX")
        self.assertEqual(self.run_site(7,y=310)["status"],"FIX")
        self.assertEqual(self.run_site(z=-997)["status"],"FIX")
    def test_obstacle(self):
        self.assertEqual(self.run_site(override={(0,70,0):"soul_campfire"})["spawn"],[-3,70,-3])

if __name__=="__main__":
    unittest.main()
