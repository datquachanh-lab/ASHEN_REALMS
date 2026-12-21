"""Read the stopped Summit V5 sandbox and check the Eternal Nexus plaza resource."""
from trail_paper import c,archive,read,out
from walk_roads import reader
from pathlib import Path
import sys

def grid():
    ref=read(out/'paper.json')
    c.dst=c.pf.sandbox/'m4_townwalk29'/'summit-ret02'
    assert c.pf.sha(archive)==ref['archive'] and c.verify('fit','false')==ref['worlds']
    block=reader(c.server/'world_eternal_nexus')
    paving={'minecraft:'+s for s in ('quartz_block calcite polished_diorite gold_block lapis_block '
        'waxed_oxidized_cut_copper waxed_cut_copper sea_lantern emerald_block red_wool amethyst_block').split()}
    def clear(x,z):
        return block(x,99,z) in paving and all(block(x,y,z)=='minecraft:air' for y in (100,101))
    assert all(clear(x,z) for x in (-1,0,1) for z in range(21,26))
    assert all(block(x,99,z)=='minecraft:gold_block' for x in (-1,0,1) for z in (23,24,25))
    return '\n'.join(''.join('.' if clear(x,z) else '#' for x in range(-60,61)) for z in range(-60,61))+'\n'

if __name__=='__main__':
    target=Path('src/main/resources/config/eternal_walk_v5.txt')
    data=grid()
    if sys.argv[1:]==['--write']:
        with target.open('x',newline='\n') as f:f.write(data)
    assert target.read_text()==data
    print(data.count('.'),c.pf.sha(target))
