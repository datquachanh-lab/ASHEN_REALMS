"""Bake Nexus04 Y100 walk hints from a stopped sandbox. Never edit world files."""
from town_accept import *
from walk_roads import BASE,reader
def grid():
    base=BASE|{'minecraft:'+k for k in 'lapis_block waxed_cut_copper waxed_oxidized_cut_copper ochre_froglight sea_lantern emerald_block red_wool amethyst_block'.split()}
    get=reader(c.server/'world_nexus')
    def free(x,z):
        return get(x,99,z) in base and all(get(x,h,z)=='minecraft:air' for h in (100,101))
    return [''.join('.' if free(x,z) else '#' for x in range(-60,61)) for z in range(-60,61)]
if __name__=='__main__':
    target=Path('src/main/resources/config/nexus_walk_v4.txt')
    content='\n'.join(grid())+'\n'
    if sys.argv[1:]==['--write']:
        with target.open('x') as f:f.write(content)
    else:assert target.read_text()==content
