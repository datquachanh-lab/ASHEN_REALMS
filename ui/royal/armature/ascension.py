"""Human Vanguard T1..7. Bake local sculpted variants without touching RPG stacks."""
import hashlib,io,zipfile,sys,json
from pathlib import Path
import numpy as np
from PIL import Image
lab=Path(__file__).resolve().parents[3]/'.runtime_sandbox/m35_armature'
name='AshenRoyalRegalia.zip'
src=lab/'dual'/name
out=lab/('ascension2' if '--final' in sys.argv else 'ascension')
out.mkdir(exist_ok=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='11b031466aa0abe7c7fe1e55c2eef5c6fd9784e0858466cc74dcd3ca5a1b785c'
def unpack(data):
    a=np.array(Image.open(io.BytesIO(data)))
    w=len(a)
    flat=a[:w//2,w:].copy().reshape(-1,4)
    n=32768 if w==832 else 8192
    idx=flat[w:w+n,0].astype(int)+256*flat[w:w+n,1].astype(int)
    used=idx>0
    tiles=np.zeros((n,64,4),np.uint8)
    tiles[used]=flat[w+n+64*(idx[used,None]-1)+np.arange(64)]
    return a,tiles.reshape(-1,16,32,16,4,4,4,4).transpose(0,1,4,2,5,3,6,7).reshape(-1,64,128,64,4).copy()
def path(t,inner):
    return 'assets/ashen/textures/entity/equipment/humanoid'+('_leggings' if inner else '')+f'/sentinel/human_vanguard_t{t}.png'
if __name__=='__main__' and '--inspect' in sys.argv:
    with zipfile.ZipFile(src) as z:
        for inner in (False,True):
            print('fallback',Image.open(io.BytesIO(z.read(path(2,inner)))).size)
            for v in unpack(z.read(path(1,inner)))[1]:
                print('---')
                for y in reversed(range(0,128,4)):
                    row=v[:,y,:,3]>0
                    if not row.any():continue
                    x=np.nonzero(row.any(0))[0]
                    print(y,(x.min(),x.max()),(63-row[::-1].argmax(0))[8:57:8].tolist(),np.nonzero(row)[0].max())
    sys.exit()

# Gradated metal, enamel, gem and shadow ramps. Normal indices are from facets.glsl.
ramps=[
 ['503215','92602e','d28a32','ffc856','fff2ae'],
 ['30344a','59617a','939fb8','cbd8ee','fffafa'],
 ['0a1435','102963','153e96','2861c8','89b5ff'],
 ['071857','083598','0066db','42baff','dfffff']]
colors=np.array([[list(bytes.fromhex(x)) for x in p] for p in ramps],np.uint8)
def rivet(v,x,y,w,h,z,stone=3):
    for i in range(-w,w+1):
        for j in range(-h,h+1):
            q=abs(i)*h+abs(j)*w
            if q>w*h:continue
            band=(w*h-q)/min(w,h)
            m=0 if band<2 else stone
            l=(1 if i>0 else 2)+(1 if j>=0 else 0)
            if m==3:l=4 if j==h-3 and i==0 else (3 if j<0 else 1)+(i<=0)
            if band<1:l=1 if j<0 else 3
            tip=min(63,z+1+int(band*.43))
            column(v,x+i,y+j,tip,m,l)
def column(v,x,y,z,m,l):
    assert 0<=x<64 and 0<=y<128 and 0<=z<64
    col=v[:z+1,y,x]
    opaque=np.flatnonzero(col[:,3])
    low=max(0,z-4)
    if opaque.size:low=max(low,int(opaque[-1])+1)
    col[low:z]=[*colors[m,max(0,l-2)],188]
    col[z]=[*colors[m,l],188]
def line(v,x,y,dx,dy,length,z,m=0):
    for i in range(length):
        u=x+round(i*dx)
        b=y+round(i*dy)
        for j in (-1,0,1):
            column(v,u,b+j,z,m,j+2+(i%9==2))
def embellish(v,t,inner):
    if inner:
        thigh=v[0]
        rivet(thigh,28,68,4+(t>=4)*2+(t==7),6+(t>=4)*2+(t==7),58,1 if t<3 else 3)
        for j in range((t-1)//2):
            line(thigh,10,94+j*6,1,.45,16,56,0 if j!=1 else 2)
        if t>=6:
            for i in range(12):
                for j in range(3):column(thigh,14+i,82-i//2+j,56,0 if j==2 else 2,j+1)
        if t>=5:
            for y in range(83,111):
                column(thigh,34,y,62,0,2+(y%6<3))
                column(thigh,35,y,62,0,1)
        return
    arm,body,crown,boot=v
    # Side blades of the open circlet grow in pairs, retaining the V5 central jewel.
    for side in [-1,1]:
        for k in range(1+(t>=4)+(t>=6)):
            for i in range(4+t+k):
                x=(31 if side<0 else 32)+side*(10+k*5+i//4)
                r=max(0,2-i//(3+t//3))
                for d in range(-r,r+1):
                    column(crown,x+d,82+i,56-k,0,4 if i==3+t+k else (2-d*side))
            if t>=3 and k==0:rivet(crown,(31 if side<0 else 32)+side*(10+k*5),80,3,4,57-k,3)
        for i in range(13):
            x=31-i if side<0 else 32+i
            y=49+min(i,9)//2
            for j in range(3):column(body,x,y+j,46,0,j+1)
        if t>=3:
            for k in range(1+(t>=5)+(t==7)):
                line(body,31 if side<0 else 32,72-3*k,side,.56,17-k*2,51,0 if k!=1 else 2)
        if t>=4:
            for i in range(11):
                x=29+side*i
                for dy in (-1,0,1):column(boot,x,36-i//2+dy,55,0,dy+2)
        if t>=6:
            for i in range(13):
                for j in (0,1):
                    column(crown,31+side*(i+1),85+i//2+j,57,0,2+j)
    rivet(body,31,50,4,4,47,2 if t<4 else 3)
    rivet(boot,29,46,3+(t>=4)+(t>=6),4+t,53,2 if t<5 else 3)
    if t>=3:
        for side in [-1,1]:
            line(boot,29+side*4,47,side,.55,7,52,0)
    if t>=3:star(body,t)
    if t>=4:shoulder(arm,t)
    back(body,t)
    # Layered epaulettes, enamel below gilt. Keep the elbow free.
    for k in range(1+(t>=3)+(t>=5)):
        for i in range(24):
            x=8+i
            y=98+7*k-i//5
            for j in range(-4,2):
                column(arm,x,y+j,55+k,0 if j>=-1 else 2, (3 if j==1 else 1 if j==-1 else 2)+(i in [5,6,16]))
    if t>=4:
        rivet(arm,22,103,5+(t>=6),7+(t>=6),58,3)
        # Layered fins sweep toward the outer edge, taper at their tips.
        for k in range(t-3):
            for i in range(13+k):
                x=18-i
                y=98+5*k+round(i*(.28+.05*k))
                h=max(0,4-i//3)
                for j in range(-h,h+1):
                    column(arm,x,y+j,53-k,0 if abs(j)==h else (1 if k%2==0 else 2),3 if j>0 else 1 if j<0 else 2)
    if t>=5:
        rivet(arm,28,47,6,10,54,3)
        for i in range(10):
            for sign in [-1,1]:
                line(arm,28+sign*i,59-i//2,sign,0,2,54)
    if t>=4:
        for side in [-1,1]:
            for n in range(1+(t>=6)):
                for i in range(9):
                    x=(31 if side<0 else 32)+side*(7+i)
                    for j in range(4):
                        column(body,x,60+i//2+j-n*6,48-i//4,0 if j==0 else 2,2+(j==3))
    if t>=6:
        for i in range(12):
            for j in range(4):
                column(boot,23+i,24+abs(6-i)//2+j,60,2 if j in (1,2) else 0,2+(j==3))
    if '--final' in sys.argv and t>=5:
        # Heraldic blue edging above the temples, following the original V5 band.
        for i in range(7,23):
            for sign in (-1,1):
                x=31+sign*i
                for j in range(4):
                    column(crown,x,73+i//7+j,57,0 if j==0 else 2,1+j%3)
                if i in [12,19]:column(crown,x,76+i//7,58,0,4)
    if '--final' in sys.argv and t==7:
        for sign in [-1,1]:
            for i in range(12):
                for j in range(5):
                    column(boot,30+sign*i,48+i//2+j,55,0 if j in [0,4] else 2,2+(j==4))
                for j in range(4):
                    column(boot,30+sign*i,19+i//4+j,60,0 if j==3 else 2,1+j)
        rivet(boot,30,26,4,5,59,3)
    if t==7:
        rivet(crown,31,92,4,8,57,3)
        for side in [-1,1]:
            for i in range(12):
                x=31+side*(7+i)
                for j in range(4):
                    column(body,x,78+i//2+j,51,0 if j==3 else 2,min(4,j+1))
from itertools import product
def star(body,t):
    # Four long gold points above a deep blue inset, with restrained split facets.
    for i in range(-11,12):
        for j in range(-10,10):
            q=max(abs(i)/11,abs(j)/10)+min(abs(i),abs(j))*.16
            if q>1:continue
            light=(4 if j>=0 else 2) if abs(i)>abs(j) else (3 if i<=0 else 1)
            if abs(i)+abs(j)<4:light=4
            if q>.85:light=1 if j<0 else 3
            column(body,31+i,78+j,55+int(3*(1-q)),0,light)
    if t>=5:rivet(body,31,78,3 if t<7 else 4,4 if t<7 else 5,59,3)

def shoulder(arm,t):
    # Wrap around the lateral and rear faces of each pauldron. Outer flutes
    # meet both the V5 shell and the front crest, instead of a single decal.
    for z in range(10,54):
        arch=max(0,5-abs(z-31)//4)
        for k in range(t-3):
            for i in range(11):
                x=12-i
                if x<max(2,8-2*(t-4)) or abs(z-31)>17-i//2:continue
                y=90+4*k+arch+i//2
                for j in range(5):
                    m=0 if j in [0,1] else (2 if k%2 else 1)
                    arm[z,y+j,x]=[*colors[m,1 if not j else 3 if j==1 else 2+(z%11==0)],243]
        if t>=6 and abs(z-31)<=10:
            for x in range(2,19):
                y=111+(18-x)*(t-5)//3-abs(z-31)//2
                for j in range(5):
                    m=0 if j==4 or abs(z-31)>8 else 2
                    arm[z,y+j,x]=[*colors[m,3 if j==4 else 1+j//2],243]
    side=arm.transpose(2,1,0,3)[::-1]
    if t>=5:rivet(side,31,103,7,9,60,2 if t<7 else 3)

def back(body,t):
    # Frame the existing lion without covering the charge.
    for side in (-1,1):
        for i in range(9+t):
            x=(31 if side<0 else 32)+side*i
            y=75-i//3
            for j in range(2+(t>=4)):
                column(body[::-1],x,y+j,48,0 if j!=2 else 2,2+(i%6==0)+j%2)
        if t>=4:
            for i in range(10+t):
                x=32+side*15
                y=70-i
                column(body[::-1],x,y,49,0,3 if i%5==0 else 2)
    if t>=5:rivet(body[::-1],31,78,3,4,49,3)
def weld(old,v):
    # Require each new connected component to touch existing material on a face.
    dirs=[(a,b,c) for a,b,c in product([-1,0,1],repeat=3) if abs(a)+abs(b)+abs(c)==1]
    added=set(map(tuple,np.argwhere((old[...,3]==0)&(v[...,3]>0)).tolist()))
    loose=[]
    while added:
        group=[added.pop()]
        attached=False
        for z,y,x in group:
            for a,b,c in dirs:
                p=z+a,y+b,x+c
                if p in added:
                    group.append(p);added.remove(p)
                elif 0<=p[0]<64 and 0<=p[1]<128 and 0<=p[2]<64 and old[p][3]:
                    attached=True
        if not attached:loose.append(group)
    return loose

def repack(a,v,base):
    w=len(a)
    baseline=np.array(Image.open(io.BytesIO(base)))
    if baseline.shape==(128,256,4):baseline=baseline.repeat(2,0).repeat(2,1)
    assert baseline.shape==(256,512,4) and not baseline[:128,256:].any()
    row=(np.arange(w)*2+1)*128//w
    image=baseline[row[:,None],(np.arange(w*2)*2+1)*128//w]
    tiles=v.reshape(-1,16,4,32,4,16,4,4).transpose(0,1,3,5,2,4,6,7).reshape(-1,64,4)
    used=tiles.any(axis=(1,2))
    unique,pages=np.unique(tiles[used].reshape(-1,256),axis=0,return_inverse=True)
    data=unique.reshape(-1,4)
    start=w+len(tiles)
    flat=np.zeros((w*w//2,4),np.uint8)
    flat[w-1]=a[0,-1]
    idx=np.zeros(len(used),np.int32)
    idx[used]=pages.ravel()+1
    flat[w:start,0]=idx%256
    flat[w:start,1]=idx//256
    flat[w:start,3]=255
    assert len(data)<=len(flat)-start,(len(data),len(flat)-start)
    flat[start:start+len(data)]=data
    image[:w//2,w:]=flat.reshape(w//2,w,4)
    buf=io.BytesIO()
    Image.fromarray(image).save(buf,format='PNG')
    raw=buf.getvalue()
    check,restored=unpack(raw)
    assert np.array_equal(restored,v)
    center=((np.arange(512)+.5)*w/256).astype(int)
    fallback=check[center[:256,None],center]
    fallback[:128,256:]=0
    assert np.array_equal(fallback,baseline)
    return raw
def build():
    changes={}
    with zipfile.ZipFile(src) as z:
        for inner in (False,True):
            a,original=unpack(z.read(path(1,inner)))
            for tier in range(2,8):
                blocks=original.copy()
                embellish(blocks,tier,inner)
                for index,block in enumerate(blocks):
                    loose=weld(original[index],block)
                    for island in loose:
                        assert len(island)<=15
                        for loc in island:block[loc]=0
                    if loose:assert not weld(original[index],block)
                k=path(tier,inner)
                changes[k]=repack(a,blocks,z.read(k))
                print(k,len(changes[k]))
        k='assets/ashen/shaders/core/armature.fsh'
        def extend(s):
            return s.replace('7,25,6','0,25,6').replace('54,119,59','54,128,64').replace('7,67,8','0,67,8').replace('57,97,63','64,104,64')
        changes[k]=extend(z.read(k).decode()).encode()
        (out/'test.fsh').write_text(extend((lab/'dual/test.fsh').read_text()))
        for f in ['test.vsh','reel.tsv']:(out/f).write_bytes((lab/'dual'/f).read_bytes())
        full='--pack' in sys.argv
        with zipfile.ZipFile(out/(name if full else 'study.zip'),'x' if full else 'w') as dest:
            for key in z.namelist():
                if full or key in changes or key in (path(1,False),path(1,True)):
                    dest.writestr(zipfile.ZipInfo(key),changes[key] if key in changes else z.read(key),zipfile.ZIP_DEFLATED,9)
if __name__=='__main__':build()

