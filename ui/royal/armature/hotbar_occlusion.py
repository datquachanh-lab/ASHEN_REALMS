"""Check HUD occlusion separately from frustum visibility. No game or player writes."""
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from grip08 import KEY, digest, frame, load
from grip07 import cloud
from swing_study import motion


def vanilla_bounds(client):
    # Geometric upper bound for an extruded 16x16 icon, not a client capture.
    with zipfile.ZipFile(client) as z:
        sword = json.loads(z.read('assets/minecraft/models/item/iron_sword.json'))
        assert sword['parent'] == 'minecraft:item/handheld'
        hand = json.loads(z.read('assets/minecraft/models/item/handheld.json'))
        alpha = np.asarray(Image.open(io.BytesIO(z.read(
            'assets/minecraft/textures/item/iron_sword.png'))).convert('RGBA'))[:,:,3]
        assert alpha.shape == (16,16)
    rows, cols = np.where(alpha)
    boxes = [{'from':[x,15-y,7.5], 'to':[x+1,16-y,8.5]} for x,y in zip(cols,rows)]
    return cloud({'elements':boxes,'display':hand['display']}, 'firstperson_righthand')


def projection(points, t, drop):
    anchor = np.array([.56,-.52,-.72])*16
    rotation,delta = motion(t,1)
    p = (points-anchor) @ rotation.T + anchor + delta - [0,9.6*drop,0]
    assert p[:,2].max() < -.8
    return [540,340] + p[:,:2] / -p[:,2,None] * [1,-1]*340/math.tan(math.radians(35))


def below_or_in_bar(xy):
    # Clip each projected box at y=680. Test the complete clipped silhouette,
    # including intersections on edges. A box projects into a convex hull.
    boxes = xy.reshape(-1,8,2)
    if xy[:,1].min() < 636:
        return False
    visible = boxes[:,:,1] < 680
    bad_x = (boxes[:,:,0] < 358) | (boxes[:,:,0] >= 722)
    if (visible & bad_x).any():
        return False
    for box in boxes[visible.any(axis=1) & ~visible.all(axis=1)]:
        for i,(x,y) in enumerate(box):
            if y>=680:
                continue
            for bit in (1,2,4):
                x2,y2 = box[i^bit]
                if y2>=680 and not 358 <= x + (680-y)*(x2-x)/(y2-y) < 722:
                    return False
    return True


def check(client,pack,label='grip08'):
    with zipfile.ZipFile(pack) as z:
        model,atlas = load(z,KEY)
    reference = vanilla_bounds(client)
    points = cloud(model,'firstperson_righthand')
    result = dict(client_sha256=digest(client), pack_sha256=digest(pack),
        viewport=[1080,680], fov=70, gui_scale=2, hotbar_xyxy=[358,636,722,680],
        scope='61 poses at each independent equip drop, no camera bob. Hotbar rectangle includes translucent pixels. Vanilla uses bounds only.',
        sweeps={})
    for drop in [0,.6,.8,.9,.95,1]:
        samples = []
        for i,t in enumerate(np.linspace(0,1,61)):
            xy = projection(reference,t,drop)
            raw = np.asarray(frame(model,atlas,t,drop))[:,:,3]
            y,x = np.where(raw)
            inside = (x>=358)&(x<722)&(y>=636)
            outline = projection(points,t,drop)
            assert x.size and x.min()+.5>=outline[:,0].min()-.01 and y.min()+.5>=outline[:,1].min()-.01
            samples.append(dict(index=i,raw=int(x.size), outside_hotbar=int((~inside).sum()),
                box=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)],
                vanilla_entirely_below=bool(xy[:,1].min()>=680),
                vanilla_below_or_in_bar=below_or_in_bar(xy),
                grip08_below_or_in_bar=below_or_in_bar(outline)))
        sweep = dict(
            vanilla_below_count=sum(r['vanilla_entirely_below'] for r in samples),
            vanilla_bounds_in_or_below_bar=sum(r['vanilla_below_or_in_bar'] for r in samples),
            least_visible=min(samples,key=lambda r:(r['outside_hotbar'],r['raw'])))
        sweep[label+'_bounds_in_or_below_bar']=sum(r['grip08_below_or_in_bar'] for r in samples)
        sweep[label+'_inside_hotbar_indices']=[r['index'] for r in samples if not r['outside_hotbar']]
        least=sweep['least_visible']
        least[label+'_below_or_in_bar']=least.pop('grip08_below_or_in_bar')
        result['sweeps'][str(drop)]=sweep
    if label=='grip08':
        assert result['sweeps']['1']['least_visible']['raw']==164
    return result


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    print(json.dumps(check(*map(Path,sys.argv[1:])),indent=2))
