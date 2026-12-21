"""Grip09: isolated Human Vanguard T3 hand transforms, verified against Grip08."""
import json
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from grip08 import HANDS, KEY, frame, inspect, load, digest
from hotbar_occlusion import check
from hud_clearance import check as hud_check

BASE = '66f696d994b573e5ce8966e2046a26aede5b58ba3f73cf59d487bdeaaa0a7a21'


def build(src,dest):
    assert digest(src)==BASE
    dest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dest,'x') as target:
        target.comment=b'Ashen Realms M3 Grip09 - Human Vanguard Greatsword T3'
        for n in z.namelist():
            data=z.read(n)
            if n==KEY:
                model=json.loads(data)
                for hand in HANDS:
                    view=model['display'][hand]
                    view.update(rotation=[-12,-95,-20],translation=[2.285,7.41,-3])
                    view['scale'][1]=.7616
                data=json.dumps(model,separators=(',',':')).encode()
            target.writestr(zipfile.ZipInfo(n),data,zipfile.ZIP_DEFLATED,6)
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dest) as new:
        assert z.namelist()==new.namelist()
        assert [k for k in z.namelist() if z.read(k)!=new.read(k)]==[KEY]
        original=json.loads(z.read(KEY))
        result=json.loads(new.read(KEY))
        for hand in HANDS:
            old=original['display'].pop(hand)
            updated=result['display'].pop(hand)
            assert updated['scale'][::2]==old['scale'][::2]
            assert np.isclose(updated['scale'][1],1.2*old['scale'][1])
        assert original==result
    print(dest.stat().st_size,digest(dest),flush=True)


def study(src,dest,client,hud,out):
    out.mkdir(parents=True,exist_ok=True)
    prior=json.loads(hud.read_text(encoding='utf-8-sig'))['after']
    assert prior['pack_sha256']==BASE and prior['client_jar_sha256']==digest(client)
    profile=hud_check(client,dest,prior['lines'])
    for prev,row in zip(prior['rows'],profile['rows'],strict=True):
        assert prev['screen']==row['screen'] and prev['gui']==row['gui']
        row['change_px']=row['blade_x']-prev['blade_x']
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dest) as new:
        old,atlas=load(z,KEY)
        model,_=load(new,KEY)
    info=inspect(model,atlas)
    report=check(client,dest,'grip09')
    assert not report['sweeps']['1']['grip09_inside_hotbar_indices']
    assert profile['rows'][1]['gap']['hit']>0
    summary=dict(source=BASE,model=KEY,client='NOT_RUN',hud=profile,pose=info,occlusion=report)
    (out/'measurements.json').write_text(json.dumps(summary,indent=2))
    worst=report['sweeps']['1']['least_visible']['index']
    board=Image.new('RGB',(1110,1210),'#101926')
    pen=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',19)
    for i,(name,sword) in enumerate([('Grip08',old),('Grip09',model)]):
        x=10+550*i
        for j,(phase,drop,title) in enumerate([(0,0,'CD + RES'),(20,1,'20 / 60'),(worst,1,f'{worst} / 60')]):
            top=400*j
            pen.text((x+4,top+12),name+'    /    '+title+'    /    Offline',font=font,fill='#ead098')
            image=frame(sword,atlas,phase/60,drop).convert('RGB')
            draw=ImageDraw.Draw(image)
            draw.rectangle((358,636,721,679),fill='#151c28',outline='#ab9364',width=2)
            if j==0:
                half=prior['widths']['hit']+2
                draw.rectangle((540-half,532,540+half-1,555),outline='#ffdc8a',width=2)
            board.paste(image.resize((540,340),Image.Resampling.LANCZOS),(x,top+46))
    board.save(out/'comparison.png')
    print(profile['rows'][1],report['sweeps']['1'])


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    args=list(map(Path,sys.argv[1:]))
    build(*args[:2])
    study(*args)
