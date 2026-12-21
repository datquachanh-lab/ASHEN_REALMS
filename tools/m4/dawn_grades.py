"""Preview circular approach grades in memory only. Never write to a save."""
from walk_roads import *
import math,csv
root=Path('.runtime_sandbox/m4_dawnroads2/dawnroads/server').resolve(strict=True)
floor=book()[0]
raw=reader(root/floor['world'])
docs=Path('review/m4')
actual=json.loads((docs/'dawnwatch-paper.json').read_bytes())['afterRestart']
rings=[]
for i,m in enumerate(floor['minis'],1):
    x,y,z=m['boss']
    a,b,c=m['stand']
    require(actual['B'+str(i)]['last']==[a,66,c] and y==b,'review changed terrain')
    pad=math.ceil(math.hypot(x-a,z-c))+5
    rings.append((x,z,pad,y))
    print(i,x,z,pad,y,pad+4*(y-66))
for i,(x,z,r,y) in enumerate(rings):
    for u,v,s,h in rings[:i]:
        require(math.hypot(x-u,z-v)>r+s+4*(y+h-132),'overlap')
@lru_cache(maxsize=50000)
def grade(x,z):
    for u,v,r,h in rings:
        diff=math.hypot(x-u,z-v)-r
        target=h-max(0,math.ceil(diff/4))
        if target>66:return target
    return 66
def overlay(x,y,z):
    if abs(x-95)<=1 and abs(z-212)<=1 and y==66:return 'portal'
    block_id=raw(x,y,z)
    if 66<=y<grade(x,z) and block_id in CLEAR and raw(x,65,z) in BASE:
        return 'minecraft:stone'
    return block_id
for j in range(1,12):
    path=floor['paths'][f'0-{j}']
    height=None if j<=6 else floor['minis'][j-7]['stand'][1] if j<=10 else floor['guardian']['rally'][1]
    result=walk(overlay,floor['city'],path,height)
    require(result['status']=='WITNESS',str((j,result)))
    print(j,result['steps'],result['finish'])
with (docs/'dawnwatch-grades.csv').open('w',encoding='utf8',newline='') as out:
    w=csv.writer(out)
    w.writerow(['arena','center_x','center_z','radius_outer_inclusive','feet_y','top_block_y'])
    for i,(x,z,r,y) in enumerate(rings,1):
        for h in range(y,65,-1):
            w.writerow(['B'+str(i),x,z,r+4*(y-h),h,h-1])
