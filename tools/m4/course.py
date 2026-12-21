"""V4 grade fixture. Only generates a placement list under a newly copied QA server."""
from pathlib import Path
from portal_check import sites, FLOORS, HUB, END, require
import hashlib,json
JAR='7ce97eddc33e537ad09808e0e6405e16869b3beb7adc105684b4ca7834f7edb1'
def sections():
    data=json.loads(Path('review/m4/grade-book.json').read_bytes())
    for f,world in zip(data['floors'],FLOORS,strict=True):
        require(world==f['world'],'wrong floor')
        for z,x0,x1,y,air,mode in f['cross_sections']:
            require(-1000<=x0<=x1<=1000 and -1000<=z<=1000 and 60<=y<=112 and 3<=air<=26 and mode in range(6),'bounds')
            yield world,z,x0,x1,y,air,mode
    for world in (HUB,END):
        gold=set()
        for w,target,(x,y,z),r in sites(7,True,(95,66,175)):
            if w==world:
                require(y==100,'nexus height')
                gold.update((u,v) for u in range(x-r,x+r+1) for v in range(z-r,z+r+1))
        for z in range(-54 if world==HUB else -4,55 if world==HUB else 29):
            for x in range(-40,41) if world==HUB and z>=40 else range(-4,5):
                yield world,z,x,x,100,3,2 if (x,z) in gold else 0

def prepare(server,jar):
    require(server.resolve()==Path('.runtime_sandbox/m4_bossbook/course/server').resolve() and server.resolve()==server,'QA copy only')
    require(hashlib.sha256(jar.read_bytes()).hexdigest()==JAR,'wrong core')
    with (server/'course.tsv').open('x',encoding='ascii') as out:
        for r in sections():print(*r,sep='\t',file=out)
