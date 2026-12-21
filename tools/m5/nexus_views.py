from pathlib import Path
import sys,json,subprocess
from nexus_world import HUB,END
def views(root):
    shots={
        HUB:{
            'doors':(0.5,101.62,8.5,0,113,50,97),
            'arrival':(-30,126,8,4,110,51,95),
            'council':(1.5,101.62,-10,1,113,-53,92),
            'market':(-4.5,101.62,25,-43,107,5,89),
            'time':(11,102,33,0,125,0,81),
            'city':(-92,152,87,0,111,-1,89)},
        END:{
            'crown':(.5,101.62,.5,0,121,-47,108),
            'atrium':(3,114,18,0,119,-42,96),
            'garden':(-6,105,6,-44,111,15,87),
            'return':(.5,102,-9,0,118,24,94)}
    }
    for world,poses in shots.items():
        src=root/world
        for name,cam in poses.items():
            subprocess.run(['java','-XX:ActiveProcessorCount=4','-Xmx280m','tools/m5/Vista.java',str(src),'1040','view',*map(str,cam)],check=True)
            for suf in ['','-night']:(src/('view'+suf+'.png')).rename(src/(name+suf+'.png'))
            print(name,flush=True)
    (root/'cameras.json').write_text(json.dumps(shots,indent=2))
if __name__=='__main__':views(Path(sys.argv[1]))
