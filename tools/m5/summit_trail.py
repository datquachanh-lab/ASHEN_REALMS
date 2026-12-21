"""Eye-level checks on both Guardian approaches and deep farming routes."""
from pathlib import Path
import json,struct,subprocess,sys
from clearance import load
from sylvaris import source

def inspect(n,version,volume=None):
    root=Path('.runtime_sandbox')/(('draco' if n==6 else 'sky')+'world'+version)
    (x,y,z),blocks,p=volume or load(root)
    book=source(n)
    heights={(i,j):h for j,l,r,h,*_ in book['cross_sections'] for i in range(l,r+1)}
    cams={}
    for key,idx,k,f in [('approach',18,4,.45),('middle',18,6,.25),('threshold',18,6,.75),('deep',16,0,.44),('spur',24,0,.55)]:
        if n==7 and k==6:k=5
        if n==7 and idx==16:idx=17
        if idx==24:
            idx=26 if n==7 else 25
            f=.53 if n==7 else .56
        if key=='approach':f=.90 if n==7 else .04
        if key=='middle':f=.21 if n==7 else .19
        if key=='threshold':f=.64 if n==7 else .65
        line=book['roads_xz'][idx]
        (u,w),(a,b)=line[k:k+2]
        i,j=round(u+(a-u)*f),round(w+(b-w)*f)
        h=heights[i,j]
        assert not blocks[h-y:h-y+2,j-z,i-x].any()
        if key=='approach' and n==7:a,b=9,530
        cams[key]=(i+.5,h+1.62,j+.5,a,h+2+((i-a)**2+(j-b)**2)**.5*.27,b,87)
        folder=root/'trail4'/key
        folder.mkdir(parents=True,exist_ok=True)
        if (folder/'view-night.png').exists():continue
        lo,top=i-160,j-160
        (folder/'palette.json').write_text(json.dumps(p,indent=2))
        file=folder/'south.bin'
        with file.open('xb') as fp:
            fp.write(struct.pack('>6i',lo,y,top,320,118,320))
            blocks[:,top-z:top-z+320,lo-x:lo-x+320].tofile(fp)
        try:subprocess.run(['java','-XX:ActiveProcessorCount=4','-Xmx300m','tools/m5/Vista.java',str(folder),'800','view',*map(str,cams[key])],check=True)
        finally:file.unlink()
    (root/'trail4/cameras.json').write_text(json.dumps(cams,indent=2))
if __name__=='__main__':
    for n in [6,7]:inspect(n,sys.argv[1])
