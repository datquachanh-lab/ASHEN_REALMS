"""Build a separate offline hand-pose candidate. No dependency on server or client."""
import json, hashlib, io, sys, zipfile, tempfile
from itertools import product
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from blade_view import render
from blade_grip import BLADES, RACES
from held_study import POSES, study

BASE = 'c98a337853c6562fc835e523fc98496f32d1a27492af944df8bcf66e8cc103fa'
FORMS = [*BLADES,*POSES]
KEYS = {f'assets/ashen/models/item/atelier/{r}_{k}_t{t}.json':(r,k,t)
        for r,k,t in product(RACES,FORMS,range(1,8))}
HANDS = {'firstperson_righthand':1,'firstperson_lefthand':-1}
F = np.tan(np.radians(35))
ASPECTS = {'4x3':4/3,'1080x680':1080/680,'16x9':16/9}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def cloud(model,key):
    sign=HANDS[key]
    pose=model['display'][key]
    a,b,c=np.radians(pose['rotation'])*[1,sign,sign]
    points=np.array([p for e in model['elements'] for p in product(*zip(e['from'],e['to']))])
    x,y,z=((points-8)*pose['scale']).T
    x,y=x*np.cos(c)-y*np.sin(c),y*np.cos(c)+x*np.sin(c)
    x,z=x*np.cos(b)+z*np.sin(b),z*np.cos(b)-x*np.sin(b)
    y,z=y*np.cos(a)-z*np.sin(a),z*np.cos(a)+y*np.sin(a)
    return np.stack([sign*x,y,z],axis=1)+pose['translation']+np.array([.56,-.52,-.72])*16

def fit(model,kind):
    for key,sign in HANDS.items():
        if kind in POSES:
            study(model,kind,sign)
        p=model['display'][key]
        x,y,z=cloud(model,key).T
        # One static pose across ratios. Move inward only while the widest
        # viewport has room near the reticle. Then increase depth if necessary.
        edge=F*min(ASPECTS.values())*.96
        inner=F*max(ASPECTS.values())*.095
        shift=(x+edge*z).max()
        depth=max(0,(shift-(x+inner*z).min())/(edge-inner))
        dx=np.clip(0.,shift-edge*depth,(x+inner*z).min()-inner*depth)
        # Keep the lowest point below the frame when backing away.
        dy=max(0,(y-F*(z-depth)).min()+.04)
        p['translation']=np.round(np.array(p['translation'])-[dx,dy,depth],6).tolist()

def verify(src,candidate):
    counts=Counter()
    with zipfile.ZipFile(src) as a,zipfile.ZipFile(candidate) as b:
        assert a.namelist()==b.namelist() and len(set(b.namelist()))==len(b.namelist())
        assert set(KEYS)<=set(b.namelist()) and len(KEYS)==588
        for n in a.namelist():
            before,after=a.read(n),b.read(n)
            if n not in KEYS:
                assert before==after
                counts['unchanged_other_entries']+=1
                continue
            old,new=json.loads(before),json.loads(after)
            for key in HANDS:
                x,y,z=cloud(new,key).T
                assert z.max()<0 and x.min()>0
                assert max(abs(t) for t in new['display'][key]['translation'])<16
                for name,aspect in ASPECTS.items():
                    u,v=x/(-z*F*aspect),y/(-z*F)
                    assert u.max()<.961 and u.min()>.094 and v.max()<.9 and v.min()<-1 and v.max()>-.7,(n,key,name,u.min(),u.max(),v.min(),v.max())
                    counts[name]+=1
                pa=old['display'].pop(key)
                pb=new['display'].pop(key)
                if KEYS[n][1] in BLADES:
                    assert pa['rotation']==pb['rotation'] and pa['scale']==pb['scale']
                counts['changed_hand_poses']+=int(pa!=pb)
            assert old==new
    return counts

def board(src,candidate,path):
    canvas=Image.new('RGB',(1192,68+12*199),'#121d28')
    d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',17)
    for x,title in zip([16,220,491,757],['HUMAN  /  T3','Grip06   ·   4:3','Grip07   ·   4:3','Grip07   ·   16:9']):
        d.text((x,21),title,font=font,fill='#efcf91')
    with zipfile.ZipFile(src) as a,zipfile.ZipFile(candidate) as b:
        for i,k in enumerate(FORMS):
            y=68+199*i
            key='item/atelier/human_'+k+'_t3'
            atlas=np.array(Image.open(io.BytesIO(a.read('assets/ashen/textures/'+key+'.png'))).convert('RGB'))
            cls,item=k.split('_',1)
            d.text((16,y+66),cls.title(),font=font,fill='#92b0ce')
            d.text((16,y+91),item.replace('_',' ').title(),font=font,fill='#efcf91')
            for z,x,aspect in [(a,220,4/3),(b,491,4/3),(b,757,16/9)]:
                model=json.loads(z.read('assets/ashen/models/'+key+'.json'))
                # Constant vertical FOV, independent of horizontal frame size.
                im=render(model,atlas,width=round(680*aspect))
                canvas.paste(im.resize((round(192*aspect),192),Image.Resampling.LANCZOS),(x,y))
    canvas.save(path)

def main(src,dest,report):
    if not __debug__ or digest(src)!=BASE:
        raise ValueError('Require verified Grip06 input and enabled assertions')
    dest.mkdir(parents=True,exist_ok=True)
    report.mkdir(parents=True,exist_ok=True)
    final=dest/src.name
    if final.exists():
        raise FileExistsError(final)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        path=Path(tmp)/src.name
        with zipfile.ZipFile(src) as a,zipfile.ZipFile(path,'x') as b:
            for n in a.namelist():
                data=a.read(n)
                if n in KEYS:
                    model=json.loads(data)
                    fit(model,KEYS[n][1])
                    data=json.dumps(model,separators=(',',':')).encode()
                b.writestr(zipfile.ZipInfo(n),data,zipfile.ZIP_DEFLATED,6)
        counts=verify(src,path)
        board(src,path,report/'compare.png')
        path.rename(final)
    result=dict(base=BASE,candidate=digest(final),poses_checked_by_ratio=sorted(ASPECTS),
                checks=counts,fov=70,at_rest=True,minecraft='NOT_RUN',server_integration='NOT_RUN')
    (report/'offline.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result)
if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

