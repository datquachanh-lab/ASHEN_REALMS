"""Offline standard main-hand swing study, no gameplay or game process."""
from pathlib import Path
import hashlib, io, json, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from blade_view import render
from grip07 import KEYS, BLADES, cloud, digest

# Java 1.21.4 glt.a(float,float,ffv,int,bvc) and glt.a(ffv,bvc,float).
# Math trig approximation. No walking bob, camera recoil, use or equip transition.
def rot(axis,degree):
    angle=np.deg2rad(degree)
    c,s=np.cos(angle),np.sin(angle)
    m=np.eye(3)
    a,b=(axis+1)%3,(axis+2)%3
    m[a,a]=m[b,b]=c
    m[a,b],m[b,a]=-s,s
    return m

def motion(t,sign):
    if t==0 or t==1: return np.eye(3),np.zeros(3)
    phase=np.pi*np.sqrt(t)
    h=np.sin(phase)
    delta=16*np.array([-.4*sign*h,.2*np.sin(2*phase),-.2*np.sin(np.pi*t)])
    return (rot(1,sign*(45-20*np.sin(np.pi*t*t)))@rot(2,-20*sign*h)@
            rot(0,-80*h)@rot(1,-45*sign)),delta

def posed(model,t,sign):
    hand='right' if sign==1 else 'left'
    p=model['display']['firstperson_'+hand+'hand']
    mirror=np.array([sign,1,1])
    a,b,c=np.array(p['rotation'])*[1,sign,sign]
    r,d=motion(t,sign)
    mat=r@rot(0,a)@rot(1,b)@rot(2,c)
    # Convert to XYZ to reuse the original static rasterizer.
    if t in (0,1):return model
    angles=np.rad2deg([np.arctan2(-mat[1,2],mat[2,2]),np.arcsin(np.clip(mat[0,2],-1,1)),np.arctan2(-mat[0,1],mat[0,0])])
    assert np.allclose(rot(0,angles[0])@rot(1,angles[1])@rot(2,angles[2]),mat)
    update=dict(p,rotation=angles*[1,sign,sign],translation=(r@(mirror*p['translation'])+d)*mirror)
    return dict(model,display={'firstperson_'+hand+'hand':update})

def load(z,key):
    return json.loads(z.read(key)),np.array(Image.open(io.BytesIO(z.read(key.replace('/models/','/textures/').replace('.json','.png')))).convert('RGB'))

def scan(z):
    ts=np.linspace(0,1,61)
    counts={'models':0,'hand_samples':0,'outside_entire_frame':0,'near_plane':0}
    near=-100
    for k,(_,kind,_) in KEYS.items():
        if kind not in BLADES:continue
        counts['models']+=1
        model=json.loads(z.read(k))
        for sign,hand in [(1,'right'),(-1,'left')]:
            key='firstperson_'+hand+'hand'
            anchor=np.array([.56*sign,-.52,-.72])*16
            mirror=np.array([sign,1,1])
            local=cloud(model,key)*mirror-anchor
            for t in ts:
                r,d=motion(t,sign)
                q=local@r.T+anchor+d
                near=max(near,q[:,2].max())
                if q[:,2].max()>=-.8:counts['near_plane']+=1
                uv=q[:,:2]/(-q[:,2,None]*np.tan(np.radians(35)))*[.75,1]
                if (uv.min(0)>1).any() or (uv.max(0)<-1).any():counts['outside_entire_frame']+=1
                counts['hand_samples']+=1
    counts['nearest_z']=round(float(near),4)
    return counts

def compare(base,out):
    paths=[base/g/'AshenRoyalRegalia.zip' for g in ('grip04','grip07')]
    assert [digest(p) for p in paths]==['922a07441172f1186697845757714bc628f0c164a560d6332304797968fd17d6','eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7']
    with zipfile.ZipFile(paths[1]) as z: stats=scan(z)
    print(stats,flush=True)
    assert stats['near_plane']==0
    label=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',19)
    board=Image.new('RGB',(1220,80+5*344),'#101923')
    draw=ImageDraw.Draw(board)
    key='assets/ashen/models/item/atelier/human_vanguard_greatsword_t3.json'
    for col,path in enumerate(paths):
        with zipfile.ZipFile(path) as z:model,atlas=load(z,key)
        x=104+col*552
        draw.text((x,22),['Grip04    /    Trước','Grip07    /    Hiện tại'][col],font=label,fill='#efcf91')
        for row,t in enumerate([0,.08,.25,.55,.84]):
            y=66+row*344
            im=render(posed(model,t,1),atlas)
            board.paste(im.resize((540,340),Image.Resampling.LANCZOS),(x,y))
            if not col:draw.text((20,y+150),f'{t:.0%}',font=label,fill='#b9d2ea')
    board.save(out/'swing.png')
    (out/'swing.json').write_text(json.dumps(dict(stats,grip07=digest(paths[1]),projection='4:3 70 degrees, 61 phases, both hands, bounds only',client='NOT_RUN'),indent=2))

if __name__=='__main__': compare(*map(Path,sys.argv[1:]))
