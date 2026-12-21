"""Bake walkable town tiles for the seven reviewed V4 layouts. Does not touch worlds."""
from resident_guide import guide
from pathlib import Path
import json
def export():
    rows=[]
    for town in guide()[1:]:
        tiles=town['tiles']
        gates=[(i,j) for j,row in enumerate(tiles) for i,v in enumerate(row) if v=='2']
        assert len(gates)==9
        # Leave an extra block of clearance around the 3x3 return portal.
        def safe(i,j):
            return tiles[j][i]=='1' and all(max(abs(i-x),abs(j-z))>1 for x,z in gates)
        rows.append(dict(x=town['a'],z=town['b'],city=town['start'],
            tiles=[''.join('.' if safe(i,j) else '#' for i in range(len(row))) for j,row in enumerate(tiles)]))
    return json.dumps(rows,indent=1)+'\n'
if __name__=='__main__':
    import sys
    path=Path('src/main/resources/config/town_walk_v4.json')
    data=export()
    if sys.argv[1:]==['--write']:path.write_text(data,encoding='utf8')
    else:assert path.read_text(encoding='utf8')==data
