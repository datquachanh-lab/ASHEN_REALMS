"""Render both hands independently, for the local M3 review page."""
import base64, hashlib, io, json, sys, zipfile
from itertools import product
from pathlib import Path
import numpy as np
from PIL import Image
from blade_grip import RACES, BLADES
from blade_view import render

EXPECTED = {
    'grip04':'922a07441172f1186697845757714bc628f0c164a560d6332304797968fd17d6',
    'grip06':'c98a337853c6562fc835e523fc98496f32d1a27492af944df8bcf66e8cc103fa',
}

def frames(folder):
    result={}
    for version,digest in EXPECTED.items():
        pack=folder/version/'AshenRoyalRegalia.zip'
        if hashlib.sha256(pack.read_bytes()).hexdigest()!=digest:
            raise ValueError(pack)
        with zipfile.ZipFile(pack) as z:
            for race,kind,tier in product(RACES,BLADES,range(1,8)):
                key=f'{race}_{kind}_t{tier}'
                model=json.loads(z.read('assets/ashen/models/item/atelier/'+key+'.json'))
                texture=model['textures']['0'].split(':')[-1]
                atlas=np.array(Image.open(io.BytesIO(z.read('assets/ashen/textures/'+texture+'.png'))).convert('RGB'))
                assert atlas.shape==(64,64,3)
                assert not any('rotation' in e or any(f.get('rotation') for f in e['faces'].values()) for e in model['elements'])
                for side in ['right','left']:
                    image=render(model,atlas,side,True)
                    box=image.getbbox()
                    assert box and box[1]>0 and (box[0]>540 if side=='right' else box[2]<540), (key,side,box)
                    buf=io.BytesIO()
                    image.crop(box).save(buf,format='PNG')
                    result[version+'_'+key+'_'+side]=[*box,base64.b64encode(buf.getvalue()).decode()]
    assert len(result)==588
    return result

if __name__=='__main__':
    data=frames(Path(sys.argv[1]))
    template=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    Path(sys.argv[2]).write_text(template.replace('/*FRAMES*/null',json.dumps(data,separators=(',',':'))),encoding='utf8')
