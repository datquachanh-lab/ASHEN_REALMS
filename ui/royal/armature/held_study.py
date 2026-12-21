"""Offline first-person study for the nine remaining Atelier forms. Never writes a pack."""
import hashlib, json, io, sys, zipfile
from itertools import product
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from blade_view import render
from blade_grip import RACES

# Grip in sculpt grid coordinates, XYZ rotation, uniform scale and hand location.
POSES = {
    'vanguard_warhammer': ((0,6),(-8,-63,-8),.62,(8.8,-8,-14)),
    'warden_tower_mace': ((0,6),(-6,-67,-12),.65,(9,-8,-14)),
    'warden_halberd': ((0,5),(-4,-66,-9),.59,(8.8,-8,-14)),
    'arcanist_staff': ((0,5),(-4,-58,-9),.59,(8.8,-8,-14)),
    'arcanist_wand': ((0,5),(-9,-58,-13),.77,(8,-7,-13)),
    'arcanist_grimoire': ((0,5),(-23,-28,-7),.61,(8.5,-8,-14)),
    'ranger_longbow': ((0,22),(-7,-70,-3),.58,(8.8,-4,-14)),
    'ranger_crossbow': ((0,8),(-55,5,0),.61,(8.8,-6.7,-13)),
    'ranger_twin_daggers': ((6,4),(-5,-39,-6),.81,(9.7,-9.8,-14)),
}

def study(model,kind,side):
    (x,y),rotation,scale,target=POSES[kind]
    pivot=np.array([8+x*.5,-3+y*.5,8])
    assert any(np.all(e['from']<=pivot) and np.all(pivot<=e['to']) for e in model['elements'])
    points=np.array([p for e in model['elements'] for p in product(*zip(e['from'],e['to']))])
    flip=np.array([side,1,1])
    # Preserve the actual model for the left hand, including asymmetrical decorations.
    angles=np.array(rotation)
    if side<0 and kind in ('ranger_longbow','ranger_twin_daggers','warden_halberd'):
        angles[2]*=-1
        angles[1]=180+angles[1]  # mirror across the thickness axis so the string stays near the player
    def matrix(deg):
        a,b,d=np.radians(deg)*[1,side,side]
        c,s=np.cos,np.sin
        return np.array([[1,0,0],[0,c(a),-s(a)],[0,s(a),c(a)]])@np.array([[c(b),0,s(b)],[0,1,0],[-s(b),0,c(b)]])@np.array([[c(d),-s(d),0],[s(d),c(d),0],[0,0,1]])
    key='firstperson_'+('right' if side>0 else 'left')+'hand'
    old=model['display'][key]
    hand=np.array([.56,-.52,-.72])*16
    old_center=((pivot-8)*old['scale'])@matrix(old['rotation']).T*flip+hand+old['translation']
    m=matrix(angles)
    cloud=(points-pivot)@m.T*scale*flip
    anchor=np.array(target,dtype=float)
    f=np.tan(np.radians(35))
    def project(v):
        assert v[:,2].max()<0
        return v[:,:2]/(-v[:,2,None]*f)*[680/1080,1]
    before=project(((points-8)*old['scale'])@matrix(old['rotation']).T*flip+hand+old['translation'])
    anchor[2]=min(anchor[2],np.min(-(cloud[:,0]+anchor[0])/(.94*f*1080/680)-cloud[:,2]),np.min(-(cloud[:,1]+anchor[1])/(.86*f)-cloud[:,2]))
    trans=anchor-hand-((pivot-8)@m.T*scale*flip)
    assert abs(trans).max()<16
    model['display'][key]=dict(rotation=angles.tolist(),translation=trans.tolist(),scale=[scale]*3)
    after=project((points-8)@m.T*scale*flip+hand+trans)
    assert after[:,0].min()>.1 and after[:,0].max()<.941 and after[:,1].max()<.861 and after[:,1].max()>-.7,(kind,after.min(0),after.max(0))
    # Test the right edge of the mirrored viewport only within its vertical span.
    def side_cut(uv):
        cubes=uv.reshape(-1,8,2)
        for a,b in ((i,i^j) for i in range(8) for j in (1,2,4) if i<(i^j)):
            x,y=cubes[:,a].T
            X,Y=cubes[:,b].T
            mask=(x>1)!=(X>1)
            if mask.any():
                at=y[mask]+(1-x[mask])*(Y-y)[mask]/(X-x)[mask]
                if (abs(at)<1).any():
                    return True
        return False
    return dict(old_side_cut=side_cut(before),new_side_cut=side_cut(after),old_grip=old_center.round(4).tolist(),new_grip=anchor.round(4).tolist(),
                old_bounds=np.r_[before.min(0),before.max(0)].round(5).tolist(),
                new_bounds=np.r_[after.min(0),after.max(0)].round(5).tolist(),pose=model['display'][key])

def main(pack,out):
    digest=hashlib.sha256(pack.read_bytes()).hexdigest()
    assert digest=='c98a337853c6562fc835e523fc98496f32d1a27492af944df8bcf66e8cc103fa'
    out.mkdir(exist_ok=True,parents=True)
    rows={}
    board=Image.new('RGB',(1440,9*246+70),'#111a24')
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',19)
    for i,title in enumerate(['HUMAN    /    T3','Grip06','Đề xuất   ·   Tay phải','Đề xuất   ·   Tay trái']):
        draw.text(([20,263,654,1046][i],21),title,font=font,fill='#efcf91')
    with zipfile.ZipFile(pack) as z:
        for race,kind,tier in product(RACES,POSES,range(1,8)):
            name=f'{race}_{kind}_t{tier}'
            model=json.loads(z.read('assets/ashen/models/item/atelier/'+name+'.json'))
            sample=race=='human' and tier==3
            if sample:
                atlas=np.array(Image.open(io.BytesIO(z.read('assets/ashen/textures/item/atelier/'+name+'.png'))).convert('RGB'))
                y=70+list(POSES).index(kind)*246
                cls,item=kind.split('_',1)
                draw.text((20,y+80),cls.title(),font=font,fill='#9cb2c7')
                draw.text((20,y+106),item.replace('_',' ').title(),font=font,fill='#f2dfbe')
                def paint(i,h):
                    board.paste(render(model,atlas,h).resize((378,238),Image.Resampling.LANCZOS),(260+i*391,y))
                paint(0,'right')
            rows[name]={h:study(model,kind,s) for h,s in [('right',1),('left',-1)]}
            if sample:
                paint(1,'right')
                paint(2,'left')
    assert len(rows)==441
    board.save(out/'held.png')
    (out/'poses.json').write_text(json.dumps(dict(pack=digest,poses=rows),separators=(',',':')),encoding='utf8')

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
