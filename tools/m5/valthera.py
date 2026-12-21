"""Assemble the full 2500x2500 Valthera design frame in world coordinates."""
import sys
from pathlib import Path
import south as s
import warhound, market, dawnwatch
if __name__=='__main__':
    s.W=s.D=2500
    s.X0=s.Z0=-1250
    s.H=118
    coords=s.np.arange(-1250,1250,dtype=s.np.int32)
    s.X,s.Z=s.np.meshgrid(coords,coords)
    s.export(Path(sys.argv[1]),(warhound,market,dawnwatch))
