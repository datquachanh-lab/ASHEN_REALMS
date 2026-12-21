"""Render exact crops of the final Sylvaris volume from destination and approach poses."""
import sys,json,struct,subprocess
from pathlib import Path
from clearance import load
from sylvaris import source

def render(root,number=2):
    out=root/'views'
    out.mkdir(exist_ok='--streets' in sys.argv)
    (x,y,z),blocks,p=load(root)
    data=source(number)
    feet=data['city'][1]
    sites=json.loads((root/'features.json').read_bytes())['sites']
    cams={}
    for a in data['zones']:
        cx,cz=a['center']
        i,j=sites.get(str(a['zone']),(95,-281))
        cams['zone'+str(a['zone'])]=(cx+.5,feet+1.62,cz+.5,i,feet+16,j,83)
    for n,m in enumerate(data['minis']):
        i,h,j=m['stand']
        a,_,b=m['boss']
        cams['B'+str(n+1)]=(i+.5,h+1.62,j+.5,3*a-2*i,85,3*b-2*j,62)
    cams.update(warden=(0.5,73.62,842.5,0,105,921,89),gate=(.5,71.62,52.5,.5,80,84,89),
                court=(0,113,27,0,73,-24,88),canopy=(-95,132,85,12,70,-85,86))
    if number==3:
        cams.update(warden=(.5,63.62,846.5,0,102,940,91),gate=(.5,63.62,49.5,.5,73,84,84),
                    court=(0,108,42,0,70,-32,91),canopy=(-115,118,51,0,65,-25,86))
        if (root/'cutaway.npz').exists():
            for i in range(1,5):
                key='B'+str(i)
                cams[key]=(*cams[key][:4],85,cams[key][5],82)
            cams.update(court=(0,82,51,0,90,-80,89),canopy=(-130,78,78,-130,78,-16,87),
                        tracks=(-3,68,-22,5,66,-48,83),mine=(4.5,63.62,-91,4,67,-132,88),
                        entry=(.5,63.62,.5,0,87,-80,103))
    if number in (6,7):
        sky=number==7
        for i in range(1,5):
            key='B'+str(i)
            cams[key]=(*cams[key][:4],feet+19,cams[key][5],86)
        cams.update(warden=(.5,feet+3.62,data['guardian']['rally'][2]+.5,0,feet+26,993 if sky else 978,82),
                    gate=(.5,feet+1.62,30,.5,feet+22,84,97),court=(0,feet+6,43,0,feet+24,-64,98),
                    canopy=(-113,154,116,0,feet+5,-52,96),entry=(.5,feet+1.62,.5,0,feet+19,-62,106),
                    left=(-13,feet+1.62,6,-32,feet+13,-32,96),right=(14,feet+1.62,7,32,feet+13,-32,96))
        lots=json.loads((root/'features.json').read_bytes()).get('lots',[])
        for u in range(4) if lots else ():
            options=[]
            for i,j,t,k in lots:
                if k!=u:continue
                dx,dz=((0,1),(-1,0),(0,-1),(1,0))[t]
                dist=0
                for step in range(13,29):
                    a,b=i+step*dx,j+step*dz
                    if blocks[feet-y+2:feet-y+16,b-z-2:b-z+3,a-x-2:a-x+3].any():break
                    dist=step
                options.append((dist,i,j,dx,dz))
            dist,i,j,dx,dz=max(options)
            assert dist>=15
            cams['quarter'+str(u)]=(i+dx*dist+.5,feet+17,j+dz*dist+.5,i+.5,feet+12,j+.5,111)
    if number==5:
        for i in range(1,5):
            key='B'+str(i)
            cams[key]=(*cams[key][:4],90,cams[key][5],82)
        cams.update(warden=(.5,71.62,846.5,0,108,942,80),gate=(.5,71.62,39,.5,91,84,92),
                    court=(0,77,18,0,107,-67,103),canopy=(114,149,123,0,77,-49,99),
                    clock=(.5,74,-17,0,112,-77,105),abbey=(-18,71.62,2,-32,84,-32,91),corvus=(17,71.62,2,32,82,-31,90))
    if number==4:
        for i in range(1,5):
            key='B'+str(i)
            cams[key]=(*cams[key][:4],88,cams[key][5],82)
        cams.update(warden=(.5,67.62,842.5,0,105,944,77),gate=(.5,67.62,37,.5,84,84,94),
                    court=(57,118,-81,0,75,11,92),canopy=(-100,122,-136,27,66,86,94),
                    span=(2.5,67.62,74.5,0,74,1,89),water=(39,79,69,0,56,59,93),
                    zul=(16,67.62,-7,33,74,-28,90))
    if number==2 and (root/'polish.json').exists():
        for i in range(1,5):
            key='B'+str(i)
            cams[key]=(*cams[key][:4],89,cams[key][5],79)
        cams.update(court=(0,104,83,4,109,-50,82),canopy=(-108,140,111,0,91,-34,83),
                    moon=(6,71.62,-66,0,108,-91,110),lantern=(15,79,37,64,90,-12,85), plaza=(0.5,71.62,.5,5,109,-52,108))
    if number==3:
        cams={k:cams[k] for k in sorted(cams,key=lambda k:k not in ('court','entry','mine','tracks'))}
    (out/'cameras.json').write_text(json.dumps(cams,indent=2))
    for name,cam in cams.items():
        i,h,j,a,k,b,f=cam
        folder=out/name
        if '--streets' in sys.argv and not name.startswith('quarter'):continue
        folder.mkdir(exist_ok='--streets' in sys.argv)
        lo,top=int((a+i)/2)-150,int((b+j)/2)-150
        tile=blocks[:,top-z:top-z+300,lo-x:lo-x+300]
        (folder/'palette.json').write_text(json.dumps(p,indent=2))
        with (folder/'south.bin').open('xb') as fp:
            fp.write(struct.pack('>6i',lo,y,top,300,118,300))
            tile.tofile(fp)
        subprocess.run(['java','-XX:ActiveProcessorCount=4','-Xmx300m','tools/m5/Vista.java',str(folder),'880','view',*map(str,cam)],check=True)
        if number in (6,7):(folder/'south.bin').unlink()
        print(name,flush=True)
if __name__=='__main__':render(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 2)
