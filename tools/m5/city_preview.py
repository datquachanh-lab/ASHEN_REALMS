"""Standalone Dawnwatch district preview. Regenerate masks in the larger city window."""
import sys
from pathlib import Path
import south as s
import warhound, market, dawnwatch
if __name__=='__main__':
    s.W=704
    s.Z0=64
    s.D=640
    s.Z,s.X=s.np.mgrid[s.Z0:s.Z0+s.D,s.X0:s.X0+s.W]
    s.export(Path(sys.argv[1]),(warhound,market,dawnwatch))
