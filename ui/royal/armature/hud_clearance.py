"""Offline HUD clearance estimates, actual 1.21.4 ASCII advances, static sword only."""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from blade_view import render
from grip08 import KEY, digest, load

BASE = 'HP 447/705 | MP 102/104 | STA 120/126 | POISE 127/184'
SUFFIXES = {'base': '', 'cooldown': ' | CD 0.9s', 'combat_cd': ' | COMBAT 5.0s | CD 0.9s'}
SCREENS = [(1080,680), (1024,768), (1280,720), (1920,1080), (2560,1440)]


def widths(jar, lines):
    with zipfile.ZipFile(jar) as game:
        def providers(name):
            return json.loads(game.read('assets/minecraft/font/include/'+name+'.json'))['providers']
        glyphs = next(p for p in providers('default') if p.get('file') == 'minecraft:font/ascii.png')
        advances = dict(providers('space')[0]['advances'])
        data = game.read('assets/minecraft/textures/font/ascii.png')
        alpha = np.asarray(Image.open(io.BytesIO(data)).convert('RGBA'))[:,:,3]
        assert alpha.shape == (128,128)
        for y,row in enumerate(glyphs['chars']):
            for x,ch in enumerate(row):
                mask = alpha[y*8:y*8+8,x*8:x*8+8]
                if ch not in advances and mask.any():
                    advances[ch] = int(np.where(mask)[1].max())+2
        return {k:sum(advances[c] for c in text) for k,text in lines.items()}


def check(jar, archive, lines=None):
    if lines is None:
        lines = {k: BASE+suffix for k,suffix in SUFFIXES.items()}
    lengths = widths(jar, lines)
    with zipfile.ZipFile(archive) as z:
        assert not any('assets/minecraft/'+n in z.namelist() for n in
                       ['font/default.json','font/include/default.json','font/include/space.json','textures/font/ascii.png'])
        model, atlas = load(z, KEY)
    rows = []
    for w,h in SCREENS:
        mask = np.asarray(render(model,atlas,transparent=True,width=w,height=h))[:,:,3]
        for scale in range(1,min(w//320,h//240)+1):
            # Same conservative vertical band as the Grip07 F2 capture at GUI 2.
            strip = mask[h-74*scale:h-62*scale]
            nearest = int(np.where(strip)[1].min())
            # Allow for shadow and integer centering, including non-divisible viewports.
            gui_width = (w+scale-1)//scale
            right = {k:round((gui_width//2 + n-n//2 + 1)*w/gui_width) for k,n in lengths.items()}
            rows.append(dict(screen=[w,h],gui=scale,blade_x=nearest,
                             gap={k:nearest-x for k,x in right.items()}))
    return dict(pack_sha256=digest(archive),client_jar_sha256=digest(jar),
                status='OFFLINE_ESTIMATE',lines=lines,widths=lengths,rows=rows)


if __name__ == '__main__':
    print(json.dumps(check(*map(Path,sys.argv[1:])),indent=2))
