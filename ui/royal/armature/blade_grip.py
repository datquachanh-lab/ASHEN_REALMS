"""Apply held poses only to Atelier blades, around their actual voxel grip."""
from pathlib import Path
import hashlib, json, zipfile, sys, math
from itertools import product

BLADES = {'vanguard_greatsword': 5.5, 'vanguard_longsword': 4, 'warden_runic_blade': 5.5}
RACES = 'human high_elf dwarf drakari beastfolk umbrakin seraphim'.split()
HELD = {v+'person_'+h+'hand' for v in ['first','third'] for h in ['left','right']}
def pose(rot, scale, pivot, anchor):
    # R_x R_y R_z. Minecraft mirrors X translation, yaw and roll on the left.
    rx,ry,rz = map(math.radians,rot)
    c,s=math.cos,math.sin
    axis=(-c(ry)*s(rz), c(rx)*c(rz)-s(rx)*s(ry)*s(rz), s(rx)*c(rz)+c(rx)*s(ry)*s(rz))
    translate=[round(a-(pivot-8)*scale*d,5) for a,d in zip(anchor,axis)]
    assert all(abs(a)<16 for a in translate)
    assert all(abs(a-t-(pivot-8)*scale*d)<.00001 for a,t,d in zip(anchor,translate,axis))
    return dict(rotation=rot,translation=translate,scale=[scale]*3)
def transform(model,kind):
    pivot=-3+BLADES[kind]*.5
    assert any(all(a<=p<=b for a,p,b in zip(e['from'],[8,pivot,8],e['to'])) for e in model['elements'])
    # Java 1.21.4 handheld uses yaw -90 and roll 25 for a NE diagonal sprite.
    # The Atelier blade already points up. Subtract the sprite's 45 degree cant.
    # Keep the grip low, the broad face in the sagittal plane and the tip above the HUD.
    # A thicker voxel guard needs extra clearance compared with a one-pixel sprite.
    rotation=[0,-90,25-45]
    scale=min(.68,11.9/(max(e['to'][1] for e in model['elements'])-pivot))
    reach=-1.95
    for e in model['elements']:
        for x,y,z in product(*zip(e['from'],e['to'])):
            right=.56*16+.85+abs(z-8)*scale*.56
            depth=((x-8)*.72*math.cos(math.radians(20))+(y-pivot)*math.sin(math.radians(20)))*scale
            reach=min(reach,.72*16-depth-right/(math.tan(math.radians(35))*1080/680*.95))
    for h in ['left','right']:
        model['display']['thirdperson_'+h+'hand']=pose([58,-22,-19],.79,pivot,[0,0,0])
        model['display']['firstperson_'+h+'hand']=pose(rotation,scale,pivot,[.85,-.35,reach])
        # Fit the guard and bevels to the handheld sprite's narrower projected profile.
        model['display']['firstperson_'+h+'hand']['scale']=[scale*.72,scale,scale*.56]
def bake(source,dest):
    keys={f'assets/ashen/models/item/atelier/{r}_{k}_t{t}.json':k for r,k,t in product(RACES,BLADES,range(1,8))}
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(dest,'x') as out:
        for key in src.namelist():
            data=src.read(key)
            if key in keys:
                model=json.loads(data)
                transform(model,keys[key])
                data=json.dumps(model,separators=(',',':')).encode()
            out.writestr(zipfile.ZipInfo(key),data,zipfile.ZIP_DEFLATED,6)
    with zipfile.ZipFile(source) as src,zipfile.ZipFile(dest) as out:
        assert src.namelist()==out.namelist() and set(keys)<=set(out.namelist())
        for key in out.namelist():
            a,b=src.read(key),out.read(key)
            if key not in keys:
                assert a==b
                continue
            old,new=json.loads(a),json.loads(b)
            for context in HELD:
                assert old['display'].pop(context)!=new['display'].pop(context)
            assert old==new
    print(len(keys),hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':
    bake(*map(Path,sys.argv[1:]))

