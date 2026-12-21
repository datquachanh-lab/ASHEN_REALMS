"""Grip08 offline candidate. Preserve the tested pack and all third-person transforms."""
import json
import sys
import zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from grip07 import HANDS, ASPECTS, F, cloud, digest
from swing_study import load, posed
from blade_view import render

KEY = 'assets/ashen/models/item/atelier/human_vanguard_greatsword_t3.json'
SOURCE = 'eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7'


def frame(model, atlas, t, drop, hand='right'):
    sample = posed(model, t, 1 if hand == 'right' else -1)
    key = 'firstperson_' + hand + 'hand'
    p = sample['display'][key]
    # glt: -0.52 - 0.6 * equipProgress. Translation follows swing in camera axes.
    offset = np.array(p['translation']) - [0, 16 * .6 * drop, 0]
    sample = dict(sample, display={key: dict(p, translation=offset)})
    return render(sample, atlas, hand, transparent=True)


def inspect(model, atlas):
    mask = np.asarray(frame(model, atlas, 0, 0))[:, :, 3] > 0
    left = np.asarray(frame(model, atlas, 0, 0, 'left'))[:, :, 3] > 0
    assert np.array_equal(mask, left[:, ::-1])
    # Conservative bounds from first.png at GUI scale 2. Excludes extended status lines.
    edge = int(np.where(mask[532:555])[1].min())
    regions = {}
    for key in HANDS:
        x,y,z = cloud(model,key).T
        assert z.max() < -.8 and (y / (-z*F)).min() < -1
        for name,aspect in ASPECTS.items():
            u = x / (-z*F*aspect)
            assert u.min() > .094 and u.max() < .961
            regions[key + '/' + name] = [float(u.min()),float(u.max())]
    results = {}
    for drop in (0, .6, 1):
        sizes = []
        for t in np.linspace(0, 1, 61):
            pixels = np.asarray(frame(model, atlas, t, drop))[:, :, 3]
            sizes.append(int(np.count_nonzero(pixels)))
        results[str(drop)] = dict(empty=sizes.count(0), min_pixels=min(sizes),
                                  worst_phase=sizes.index(min(sizes))/60)
    return dict(gap_px=edge-825, right_hand_sweep=results, rest_bounds=regions)


def build(src, out):
    assert digest(src) == SOURCE
    out.mkdir(parents=True,exist_ok=False)
    dest = out/'Grip08.zip'
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dest,'x') as target:
        before,atlas = load(z,KEY)
        for n in z.namelist():
            data = z.read(n)
            if n == KEY:
                m = json.loads(data)
                for key in HANDS:
                    m['display'][key].update(rotation=[-9,-90,-20],translation=[.70,6.15,-1.5])
                data = json.dumps(m,separators=(',',':')).encode()
            target.writestr(zipfile.ZipInfo(n),data,zipfile.ZIP_DEFLATED,6)
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dest) as target:
        assert z.namelist() == target.namelist()
        assert [n for n in z.namelist() if z.read(n)!=target.read(n)] == [KEY]
        after,_ = load(target,KEY)
        expected = json.loads(z.read(KEY))
        for key in HANDS:
            for attr in ('rotation','translation'):
                expected['display'][key][attr] = after['display'][key][attr]
        assert expected == after
    info = dict(source=SOURCE, candidate=digest(dest), changed=KEY,
                grip07=inspect(before,atlas), grip08=inspect(after,atlas),
                client='NOT_RUN', projection='1080x680, 70 deg, no bob, separate fixed equip drops')
    assert info['grip08']['gap_px'] >= 10
    assert all(not r['empty'] for r in info['grip08']['right_hand_sweep'].values())
    board = Image.new('RGB',(1104,1192),'#111c29')
    pen = ImageDraw.Draw(board)
    face = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',20)
    worst = info['grip07']['right_hand_sweep']['1']['worst_phase']
    low = info['grip08']['right_hand_sweep']['1']['worst_phase']
    for x,model,key in [(8,before,'grip07'),(556,after,'grip08')]:
        pen.text((x+8,10),key.title()+'    /    '+str(info[key]['gap_px'])+' px',font=face,fill='#f4d8a7')
        for y,t,dip in [(48,0,0),(442,worst,1),(836,low,1)]:
            im = frame(model,atlas,t,dip).convert('RGB')
            if y == 48:
                ImageDraw.Draw(im).rectangle((255,532,824,554),outline='#ffde95',width=2)
            board.paste(im.resize((540,340),Image.Resampling.LANCZOS),(x,y))
    pen.text((16,400),f'Equip drop 100%   /   swing {worst:.1%}   /   offline',font=face,fill='#cee2ee')
    pen.text((16,794),f'Equip drop 100%   /   swing {low:.1%}   /   minimum Grip08',font=face,fill='#cee2ee')
    board.save(out/'comparison.png')
    (out/'analysis.json').write_text(json.dumps(info,indent=2))
    print(info['candidate'])


if __name__ == '__main__':
    build(*map(Path,sys.argv[1:]))
