"""Check the M4 farm rings on a design grid or a trusted stopped 1.21.4 server copy."""
import math, json, hashlib, yaml, argparse, csv, io
from functools import cache
from pathlib import Path
from portal_check import FLOORS, require, inspect
from walk_roads import reader, BASE
from arena_check import EMPTY, SUPPORT

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/'review/m4'
CFG=ROOT/'src/main/resources/config'
SAFE=BASE|SUPPORT
BAD=EMPTY|{'minecraft:magma_block','minecraft:lava','minecraft:water','minecraft:short_grass','void'}

@cache
def inputs():
    page=(DOC/'FARM_ROUTE_V4.html').read_bytes()
    require(hashlib.sha256(page).hexdigest()=='ddba20e0f9d972417c3ab9446a00c99e55fe80bb3ad4644421b70b03bb96ffb2','recheck zone spans')
    rings=json.JSONDecoder().raw_decode(page.decode().split('const spans=',1)[1])[0]
    require(len(rings)==42,'42 zones')
    return (rings,yaml.safe_load((CFG/'hunting_atlas.yml').read_bytes()),
        yaml.safe_load((CFG/'valthera.yml').read_bytes())['mobs'],json.loads((CFG/'tower_mobs.json').read_bytes()))

def roster(zone):
    _,atlas,first,upper=inputs()
    f=zone['floor']
    z=atlas[f'world_0{f}']['zones'][zone['zone']-1]
    require(z['elite']==zone['elite'] and z['elite_pct']==zone['elite_pct'],'elite')
    group=[]
    for key in [*z['normal'],z['elite']]:
        if f==1:
            spec=first[key]
            b=spec['visual_bounds_blocks']
            r=math.ceil((math.hypot(b['width'],b['depth'])-1)/2)
            h=math.ceil(b['height'])
            require(spec['world_id']=='world_01','world')
        else:
            spec=upper[key]
            require(spec['floor']==f,'world')
            r,h=spec['width']//2,spec['height']
        require(spec['tier']==('ELITE' if key==z['elite'] else 'NORMAL'),'tier')
        group.append(dict(id=key,tier=spec['tier'],width=2*r+1,air=max(2,h)))
    require(len(set(v['id'] for v in group))==5,'roster')
    return group

def ring(zone):
    a,b=zone['center']
    spans=inputs()[0][6*(zone['floor']-1)+zone['zone']-1]
    for z,left,right in spans:
        for x in range(left,right+1):
            if 324<=(x-a)**2+(z-b)**2<=1936:yield x,z

def height(at,x,z,y):
    # The first candidate with empty feet wins. A low ceiling then rejects the whole column.
    for dy in [0]+[n for i in range(1,9) for n in (-i,i)]:
        h=y+dy
        if not -64<h<320:continue
        base=at(x,h-1,z)
        if base in BAD:continue
        feet=at(x,h,z)
        if feet.startswith('?') or (base not in SAFE and feet in EMPTY):return '?'
        if feet not in EMPTY:continue
        if h+1>=320:return None
        head=at(x,h+1,z)
        if head.startswith('?'):return '?'
        return h if head in EMPTY else None
    return None

def fits(at,x,y,z,r,h):
    if y+h>320 or y<=-64:return False
    unknown=False
    for a in range(x-r,x+r+1):
        for b in range(z-r,z+r+1):
            base=at(a,y-1,b)
            if base in BAD:return False
            unknown |= base not in SAFE
            for i in range(h):
                value=at(a,y+i,b)
                if value.startswith('?'):unknown=True
                elif value not in EMPTY:return False
    return None if unknown else True

def evaluate(zone,at,feet):
    x,z=zone['center']
    anchor=height(at,x,z,feet)
    columns=list(ring(zone))
    require(columns,'empty ring')
    out=dict(zone=zone['zone'],center=[x,anchor,z],referenceFeet=feet,columns=len(columns))
    if type(anchor)!=int:
        return dict(out,status='UNKNOWN' if anchor=='?' else 'CHECK_CENTER')
    candidates=[]
    absent=0
    for a,b in columns:
        h=height(at,a,b,anchor)
        if h=='?':absent+=1
        elif h is not None:candidates.append((a,h,b))
    @cache
    def survey(width,air):
        passed,unknown=0,absent
        example=None
        for a,h,b in candidates:
            good=fits(at,a,h,b,width//2,air)
            if good:
                passed+=1
                if example is None:example=[a,h,b]
            elif good is None:unknown+=1
        return dict(valid=passed,unknown=unknown,example=example)
    mobs=[dict(**v,**survey(v['width'],v['air'])) for v in roster(zone)]
    state='CHECK_SPACE' if any(not (m['valid']+m['unknown']) for m in mobs) else (
        'UNKNOWN' if any(m['unknown'] for m in mobs) else 'WITNESS')
    return dict(out,status=state,openColumns=len(candidates),unknownColumns=absent,mobs=mobs)

def planned(f,cells):
    def at(x,y,z):
        c=cells.get((x,z))
        if c is None:return 'void'
        base,air,_=c
        return 'minecraft:stone' if y<base or y>=base+air else 'minecraft:air'
    rows=[evaluate(zone,at,f['city'][1]) for zone in f['zones']]
    require(all(row['status']=='WITNESS' for row in rows),'no valid model site')
    for row in rows:
        require(row['columns']==row['openColumns'] and all(m['valid']==row['columns'] for m in row['mobs']),
                f"Missing footprint floor {f['floor']} zone {row['zone']}")
    return rows

def export(report):
    buf=io.StringIO()
    w=csv.writer(buf)
    w.writerow('world zone mob tier width depth air center_x feet_y center_z ring_columns fits example_x example_y example_z'.split())
    for floor in report:
        for z in floor['spawn']:
            for m in z['mobs']:
                w.writerow([floor['world'],z['zone'],m['id'],m['tier'],m['width'],m['width'],m['air'],
                            *z['center'],z['columns'],m['valid'],*m['example']])
    return buf.getvalue().encode()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stopped_copy',type=Path)
    p.add_argument('--floors',type=int,choices=range(1,8),default=7)
    args=p.parse_args()
    root=args.stopped_copy.resolve(strict=True)
    inspect(root,args.floors)
    result={}
    for f in json.loads((DOC/'grade-book.json').read_bytes())['floors'][:args.floors]:
        world=f['world']
        require(world==FLOORS[f['floor']-1],'world order')
        at=reader(root/world)
        result[world]=[evaluate(z,at,f['city'][1]) for z in f['zones']]
    print(json.dumps(result,indent=2))
    if any(z['status']!='WITNESS' for rows in result.values() for z in rows):raise SystemExit(2)
