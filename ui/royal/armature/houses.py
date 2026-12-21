"""Derive worn sets from Sentinel designs and the dual arm fit. No game data writes."""
from ascension import lab, name, path, unpack, repack, weld, np, Image, io, sys, zipfile, hashlib, json
from pathlib import Path
from functools import lru_cache
from PIL import ImageDraw
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'art/atelier_sentinel'))
import sentinel as s
src=lab/'ascension2'/name
out=lab/'houses'
races=s.a.races
roles=[x.lower() for x in s.roles]
def sha(b):return hashlib.sha256(b).hexdigest()
def key(r,c,t):return f'{races[r]}_{roles[c]}_t{t}'
def target(r,c,t,inner):
    return path(t,inner).replace('human_vanguard_t'+str(t),key(r,c,t))
def pigment(r):
    p=np.array([list(bytes.fromhex(k)) for k in s.a.palette[r].split()],float)
    shade=np.array([.37,.55,.75,.97,1.15])[None,:,None]
    return np.minimum(255,p[:,None,:]*shade+np.array([0,0,0,1,26])[None,:,None]).astype(np.uint8)
def dye(v,r,c,slot):
    pal=pigment(r)
    z,y,x=np.where(v[...,3]>0)
    rgb=v[z,y,x,:3].astype(float)
    red,green,blue=rgb.T
    warm=(red-blue>17)&(red>green*1.04)
    fabric=(blue-red>36)&(blue>green*1.16)
    material=np.where(fabric,np.where(green>106,3,2),np.where(warm,np.where(green>red*.61,1,4),np.where(red<99,5,0)))
    # Respect the class metal and underlayer from sentinel.pattern.
    if c==1:
        material[(material==0)&(y<103 if slot==0 else True)]=4
        material[material==5]=2
    if c==2:
        material[(material==0)&((y<95) if slot==0 else (y<74 if slot==1 else True))]=2
    if c==3:
        material[material==0]=5
        material[(material==2)&(slot!=1)]=0
    light=rgb.max(1)/np.where(fabric,155,np.where(warm,220,np.where(red<99,98,221)))
    light=np.clip(light,.31,1.21)
    color=pal[material,3]*light[:,None]
    color+=np.maximum(light[:,None]-.97,0)*140
    v[z,y,x,:3]=np.clip(color,0,255).astype('u1')
def plate(v,p,x,y,z,m,light=3,length=4,normal=188):
    assert 0<=x<64 and 0<=y<128 and 0<=z<64,(x,y,z)
    col=v[z-length:z,y,x]
    col[col[:,3]==0]=[*p[m,max(0,light-2)],normal]
    v[z,y,x]=[*p[m,light],normal]
def crest(v,p,r,c,t,back):
    # Silhouette of the house sigil from the approved inventory stock.
    im=Image.new('L',(27,24))
    d=ImageDraw.Draw(im)
    for side in [-1,1]:
        d.polygon([(13+side*(1+x),14-y) for x,y in s.crests[r]],fill=1,outline=2)
    d.polygon([(13,7),(17,13),(13,20),(9,13)],fill=3,outline=2)
    if back:
        # Replace, rather than overpaint, the Human lion on other houses.
        if r==0:return
        z,y,x=np.where(v[:19,46:76,16:48,3]>0)
        y+=46;x+=16
        v[z,y,x,:3]=p[2,1+(x//3)%3]
        for j,i in np.argwhere(np.asarray(im)):
            m=int(im.getpixel((int(i),int(j))))
            plate(v[::-1],p,i+19,75-j,51,3 if m==3 else 1,4 if m==2 else 2+(j%3==0),5)
        return
    if c==0 and r==0:return
    insignia(v,p,c,t)
def insignia(v,p,c,t):
    # Clear the former central setting before inlaying the class motif.
    v[52:,69:87,22:42]=0
    for i in range(-10,11):
        for j in range(-9,10):
            a,b=abs(i),abs(j)
            if a+b>15:continue
            m=2 if c!=1 else 4
            l=1+(j>0)+(i<-3)
            depth=53
            if c==0:
                if max(a,b)+2*min(a,b)<=10:m,l,depth=1,2+(i<=0)+(j>=0),56
            elif c==1:
                if abs(a-(8-j)//2)<=1 and j>=-6 or a<=1 or (b==4 and j>0 and a<7):
                    m,l,depth=1,3+(i==0),56
                if 3<=j<=8 and a<=8-j:m,l,depth=0,3+(i<0),57
            elif c==2:
                if abs(4*a+3*b-25)<=4:m,l,depth=1,3+(j>2),56
                elif 4*a+3*b<19:m,l,depth=3,1+(i<=0)+(j<0)+(j==-2),58
            else:
                if a<=7 and a-8<=j<=6:
                    m,l,depth=0,2+(i<=0),55
                    if a>=6 or j>=5 or j<=a-7:m,l,depth=1,3+(j==6),57
                    elif a<=1 or j==2:m,l,depth=2,3,57
            if t>=5 and a+b<3:m,l,depth=3,3+(i==0),59
            plate(v,p,i+31,j+78,depth,m,l,12)
def hood(v,p,t):
    for i in range(-22,24):
        for j in range(54,87):
            fold=abs(i)+(j-54)//4
            low=54+abs(i)//4
            if j<low:continue
            m=1 if j-low==1 or abs(i)==21 else 2
            light=[1,1,2,2,3,2,1,2][fold%8]
            if abs(i)<2:m,light=4,2+(j%5==0)
            if m==1:light=3
            plate(v[::-1],p,31+i,j,53+(fold%8==4),m,light,2)
    for i in range(-21,23):
        for j in range(68,86):
            y=j-max(0,abs(i)-12)//2
            if y<68:continue
            fold=abs(i)+(j-65)//3
            m=2 if j>70 else 1
            light=(1,2,3,2,2,1,1)[fold%7] if m==2 else 3
            plate(v,p,31+i,y,57,m,light,5)
    for i in range(-6,7):
        for y in range(7+t//2-abs(i)):
            plate(v,p,31+i,76+y,60,1 if abs(i)+y>=5+t//2 else 3,2+(i<0)+(y==4))

def race_wings(helm,p,r,c,t):
    # Native biped crown plane; keep face clear. Shaped feathers, antlers, plates or horns.
    paths=[
      [(0,0),(4,1),(6,7),(8,1),(7,-2),(1,-4)],
      [(0,0),(6,4),(13,14),(12,7),(8,2),(12,4),(6,-3),(0,-5)],
      [(0,-3),(0,6),(4,6),(4,9),(9,9),(9,6),(12,6),(12,-3)],
      [(0,0),(6,4),(10,12),(9,16),(13,12),(12,4),(6,-4),(0,-6)],
      [(0,-4),(1,5),(10,14),(12,5),(10,-5),(7,2),(3,-5)],
      [(0,-4),(0,3),(8,6),(12,16),(13,9),(10,1),(13,3),(9,-4)],
      [(0,-4),(1,2),(13,12),(13,7),(8,3),(13,5),(12,1),(8,-1),(10,-1),(7,-5)]]
    mask=Image.new('L',(32,38));d=ImageDraw.Draw(mask)
    scale=.68+.045*t
    d.polygon([(int(i*scale),20-round(j*scale)) for i,j in paths[r]],fill=1,outline=2)
    for j,i in np.argwhere(np.asarray(mask)):
        for sign in [-1,1]:
            edge=mask.getpixel((int(i),int(j)))==2
            x=(31 if sign<0 else 32)+sign*(17+i)
            plate(helm,p,x,100-j,54-i//3,1 if edge else [0,2,5,2,4,5,0][r],(3 if j<=18 else 2)+int(edge and j%4==0),5)
def helmet(v,p,r,c,t):
    if c==1:
        # Hood over the hair, sharp bordered opening. Open at eyes.
        v[:,86:]=0
        for z in range(9,57):
            for i in range(-23,24):
                y=89-abs(i)//6+(z-9)//23
                m=1 if z==56 else 2
                v[z,y-2:y+1,i+31]=[*p[m,2+(i%9<5)],138]
        for sign in [-1,1]:
            for z in range(9,57):
                for j in range(53,87):
                    if z>50 and j<56:continue
                    for i in range(3):
                        x=(31 if sign<0 else 32)+sign*(21+i)
                        v[z,j,x]=[*p[1 if z>=55 else 2,1+(z//6)%3],243]
            for i in range(10):
                for j in range(4):
                    plate(v,p,31+sign*(12+i),70-i+j,56,1 if j==0 else 4,1+j,4)
        v[9:11,55:86,9:55]=[*p[2,2],188]
        hood(v,p,t)
    if c==2:
        # A low split diadem for the caster, with a pointed raised keel.
        v[:,85:]=0
        for i in range(-9,10):
            for j in range(0,13+t-abs(i)*2):
                plate(v,p,31+i,81+j,57,1 if abs(i)+1>=(13+t-j)//2 else 3,2+(i<=0)+(j%5==0))
    if c==3:
        for i in range(-19,20):
            for j in range(76,88-abs(i)//4):
                plate(v,p,31+i,j,57,1 if j in (76,77) or abs(i)<2 else 5,2+(i%7==0)+(j==82),5)
        # Cheek guards, vented gorget and brow ridge, with open eye line.
        for sign in [-1,1]:
            for i in range(19,24):
                for j in range(49,76):
                    plate(v,p,31+sign*i,j,55,1 if i==19 else 5,2+(i%2),10)
        for i in range(-19,20):
            for j in range(45+abs(i)//4,56):
                plate(v,p,31+i,j,57-abs(i)//7,1 if j==55 else (5 if i%4 else 0),2+(i<0))
    race_wings(v,p,r,c,t)
def adapt(v,r,c,t,inner):
    p=pigment(r)
    for index,block in enumerate(v):dye(block,r,c,4 if inner else index)
    if inner:
        leg=v[0]
        # A separate tasset tip and knee inset per lineage and class.
        for i in range(13):
            y=87+(i*[1,2,-1,0][c])//3
            for j in range(2+(t>=4)):
                plate(leg,p,12+i,y+j,56,[1,4,3,0][c],2+j,6)
        for i in range(-3,4):
            for j in range(5-abs(i)):
                plate(leg,p,28+i,67+j,61,3 if t>=4 else 2,2+(i<=0)+(j==1))
        return
    arm,body,head,boot=v
    crest(body,p,r,c,t,True)
    crest(body,p,r,c,t,False)
    helmet(head,p,r,c,t)
    for sign in [-1,1]:
        for i in range(14):
            # Class-specific lamellar, baldric, sash or reinforced fauld.
            for j in range(3 if c!=3 else 6):
                x=31+sign*i
                y=[57+i//4,60+sign*i//2,55+i//2,58+i//6][c]
                plate(body,p,x,y+j,49,[1,4,2,5][c] if j else 1,2+(i%7<3),8)
        for i in range(9):
            for j in range(3):
                plate(boot,p,29+sign*i,40+[0,i//2,-i//2,2][c]+j,54,1 if not j else [2,4,3,0][c],1+j)
    # Three-quarter depth on the outer face of the pauldron.
    for n in range([2,1,2,3][c]):
        for z in range(14,51):
            for j in range(6):
                y=92+n*7+j+[0,1,-1,0][c]*((z-30)//5)
                x=max(1,9-n-[0,-2,0,3][c]-t//3+abs(z-32)//9)
                plate(arm.transpose(2,1,0,3)[::-1],p,z,y,63-x,1 if j==0 else [0,4,2,5][c],2+(j==5),7,243)
    for n in range(1+t//3):
        for i in range(19):
            for j in range(3):
                y=92+7*n+j+[0,i//3,-i//3,0][c]
                plate(arm,p,10+i,y,55+n,1 if j==0 else [0,4,2,5][c],1+j,6)
def assemble(selected,stage):
    out.mkdir(exist_ok=True)
    assert sha(src.read_bytes())=='94084c0d9e320241f10ec2fadccc6df1fe312cc0299d586a9b7e21e1b5958084'
    layers={}
    with zipfile.ZipFile(src) as base:
        for t in sorted({t for _,_,t in selected}):
            for inner in (False,True):
                atlas,master=unpack(base.read(path(t,inner)))
                for r,c,tt in selected:
                    if tt!=t or (r,c)==(0,0):continue
                    k=target(r,c,t,inner)
                    v=master.copy()
                    adapt(v,r,c,t,inner)
                    for index,block in enumerate(v):
                        islands=weld(master[index],block)
                        for island in islands:
                            if len(island)>180:raise ValueError((k,index,len(island),island[0]))
                            for loc in island:block[loc]=0
                    layers[k]=repack(atlas,v,base.read(k))
            print('complete',t,len(layers),flush=True)
        k='assets/ashen/shaders/core/armature.fsh'
        def widen(s):
            assert '0,67,8' in s
            return s.replace('0,67,8','0,43,8').replace('48,62,62','48,62,63')
        layers[k]=widen(base.read(k).decode()).encode()
        (out/'test.fsh').write_text(widen((src.parent/'test.fsh').read_text()))
        for f in ['test.vsh','reel.tsv']:(out/f).write_bytes((src.parent/f).read_bytes())
        with zipfile.ZipFile(out/stage,'w' if stage=='study.zip' else 'x') as z:
            for k in base.namelist():
                if stage!='study.zip' or k in layers or '/human_vanguard_t' in k:
                    z.writestr(zipfile.ZipInfo(k),layers[k] if k in layers else base.read(k),zipfile.ZIP_DEFLATED,6)
    print(sha((out/stage).read_bytes()))
if __name__=='__main__':
    trial='--pack' not in sys.argv
    assemble([(r,c,t) for r in range(7) for c in range(4) for t in ([1,7] if trial else range(1,8))], 'study.zip' if trial else name)

