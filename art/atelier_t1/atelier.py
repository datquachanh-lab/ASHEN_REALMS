"""Ashen Realms / T1 Atelier. Procedural voxel solids, not gameplay assignments."""
from pathlib import Path
import hashlib, json, math, itertools, yaml
from PIL import Image,ImageDraw,ImageFont
import numpy as np

base=Path(__file__).resolve().parent
root=base.parents[1]
cfg=yaml.safe_load((root/'src/main/resources/config/items.yml').read_bytes())
ids=[a['id'][4:] for a in cfg['items'] if a['id'].startswith('wpn_')]
assert ids == ('vanguard_greatsword vanguard_longsword vanguard_warhammer arcanist_staff arcanist_grimoire arcanist_wand '
               'ranger_longbow ranger_crossbow ranger_twin_daggers warden_tower_mace warden_halberd warden_runic_blade').split()
races='human high_elf dwarf drakari beastfolk umbrakin seraphim'.split()
houses=['Valthera','Sylvaris','Khaz Drumm',"Drak’Thar",'Fenrir','Noctharis','Aurelion']
# edge, frame, enamel, stone, grip, shadow
palette=[
'dae2fc ffc04b 284aa7 42afff 77422c 3a405a',
'dbffeb ebc16c 147864 9cff74 835235 29444e',
'b4c3d6 f09647 804029 ffcb46 552a28 3e4050',
'e7b49c e66538 852038 ff562c 4a1b23 392938',
'ffe2aa b77e46 28666a 70ffdb 84462c 403637',
'a79ee4 b881de 472873 e858ff 332042 28233e',
'fffbee ffd575 8bb9dd 71efff 606698 515f8b']
# Hilt ornaments are outlines in the local up/out plane.
crests=[
[(0,-1),(6,-1),(8,-3),(8,1),(6,2),(5,1),(2,2),(0,1)],
[(0,0),(5,-2),(9,1),(11,6),(7,3),(4,2),(2,3)],
[(0,-2),(8,-2),(8,3),(5,3),(5,1),(0,2)],
[(0,-1),(4,-3),(9,-4),(7,0),(11,6),(6,4),(3,1),(0,3)],
[(0,0),(3,-2),(6,-5),(7,0),(10,-1),(8,4),(5,2),(2,3)],
[(0,-1),(5,-3),(9,-7),(8,-1),(6,2),(8,5),(4,4),(2,2)],
[(0,-1),(4,-1),(9,1),(12,6),(7,4),(9,7),(5,5),(3,2),(0,2)]]
# Coordinates are in half Java model units. Each occupied (x,y) has integral half thickness.
def sculpt(r,k):
    v={}
    def box(x,y,w,h,m,d):
        for a in range(x,x+w):
            for b in range(y,y+h):v[a,b]=(m,d)
    def bar(x,y,w,h,m,d):box(x-w,y,2*w+1,h,m,d)
    def taper(x,y,rows,m,d):
        for i,w in enumerate(rows):bar(x,y+i,w,1,m,d)
    def line(x,y,X,Y,m,d,w=0):
        n=max(abs(x-X),abs(y-Y),1)
        for i in range(n+1):bar(round(x+(X-x)*i/n),round(y+(Y-y)*i/n)-w,w,w*2+1,m,d)
    def gem(x,y,w,d=4,m=3):
        for i in range(-w,w+1):
            bar(x,y+i,w-abs(i),1,1,d)
            if abs(i)<w:bar(x,y+i,w-abs(i)-1,1,m,d+1)
    def crest(x,y,s=1):
        for sign in [1,-1]:
            pts=[(round(a*s),round(b*s)) for a,b in crests[r]]
            for a in range(max(p[0] for p in pts)+1):
                for b in range(-8,9):
                    if sum((j>b)!=(l>b) and a<(q-i)*(b-j)/(l-j)+i for (i,j),(q,l) in zip(pts,pts[1:]+pts[:1]))%2:
                        v[x+a*sign,y+b]=(1,3)
            if s>=.9:
                for a,b in [[(5,0),(6,0)],[(5,0),(6,1),(7,2)],[(6,0),(6,1)],[(7,2),(8,3)],[(6,0)],[(5,0),(6,-1)],[(5,1),(6,2),(7,3)]][r]:
                    if (x+sign*a,y+b) in v:v[x+sign*a,y+b]=(2,3)
        gem(x,y,2 if s<.9 else 3)
    def grip(x,y,h):
        bar(x,y,1,h,4,2)
        for j in range(2,h-1,3):bar(x,y+j,1,1,2,2)
        for j in [0,h-2]:bar(x,y+j,2,2,1,3)
        gem(x,y-1,2,3)
    def spike(x,y,w,h,m):
        for i in range(h):bar(x,y+i,max(0,round(w*(1-i/h)-.35)),1,m,2 if i<h-2 else 1)
    if k in (0,1,11):
        h=[42,44,39,43,40,44,43][r]-(4 if k==1 else 0)
        grip(0,0,12 if k!=1 else 9)
        j=11 if k!=1 else 8
        w=(5 if k==0 else 2 if k==1 else 4)+(r==2)
        for y in range(j,h+1):
            i=y-j
            a=min(w,round((h-y)*w/[8,11,4,7,8,12,9][r]))
            if r==1 and i<11:a-=1
            if r==3 and i in (6,7,12,17,18):a+=1
            if r==4 and i%6==1 and i<19:a-=1
            if r==5 and i in (4,5,16,17):a-=1
            if r==6 and i<8:a+=int(i in (4,5))
            a=max(0,a)
            bar(0,y,a,1,0,1)
            if a>1:bar(0,y,a-1,1,0,2)
            if a>=2 and i>1:bar(0,y,int(k!=1 and a>=3),1,2 if k!=1 else 5,2)
            if k==11 and i%5 in (1,2,3) and a>1:v[i%5-2,y]=(3,3)
            if r in (3,4,5) and i in (8,9,14,15):box(a+1,y,1,1,0,1)
        crest(0,j,.82 if k==1 else 1)
    if k in (2,9):
        grip(0,0,12)
        bar(0,11,1,18,5,2)
        for y in (12,17,23,26):bar(0,y,2,2,1,3)
        w=[11,10,13,12,10,11,10][r] if k==2 else [5,4,6,5,5,4,5][r]
        h=9 if k==2 else 15
        bar(0,27,w,h,5,4)
        for s in (-1,1):
            for i in range(1,w+1):
                cap=i>=w-2
                ext=(1 if cap else 0)+(i==w-1 and r==2)
                if r==1:ext+=i//4
                if r==3:ext+=2*(i%4==2)
                if r==4:ext+=int(i%3==1)
                if r==5:ext+=int(i>=w-1)*2
                if r==6:ext+=int(i in (w-3,w-2))*2
                box(s*i,27-ext,1,h+2*ext,0 if cap or k==2 else 2,5 if cap else 4)
                if i in (w-3,w-1):box(s*i,27-ext,1,h+2*ext,1,5)
        bar(0,26,2,h+2,1,5)
        bar(0,27,1,h,2,5)
        if k==9:
            for y in [26,40]:bar(0,y,w+1,2,1,6)
            for i in (-w,0,w):spike(i,42,1,4+(i==0)*2,0)
        else:
            for s in (-1,1):line(0,32,s*5,35,1,5)
        gem(0,27+h//2,3,6)
    if k in (3,5):
        j=31 if k==3 else 17
        grip(0,0,10)
        bar(0,9,1,j-9,2,2)
        for y in range(11,j-1,6):line(-1,y,1,y+2,1,3)
        crest(0,j,.9 if k==3 else .57)
        w=4 if k==3 else 3
        for i in range(1,3*w+1):
            a=min(w,i,(3*w-i+1)//2)
            bar(0,j+i+1,a,1,3 if r else 6,1+a)
            if a>1:box(-1,j+i+1,1,1,0 if i>2*w else 7,a+2)
        if k==3:
            for s in [-1,1]:
                for i in range(6):box(s*(3+i//2),j+1+i,1,1,1 if i<3 else 2,2)
        gem(0,j,2,5)
    if k==4:
        bar(0,3,11,27,2,3)
        box(-12,4,3,25,4,4)
        for y in (3,6,25,28):box(-12,y,4,2,1,5)
        box(11,5,2,23,8,2)
        for s in [-1,1]:
            for y,t in [(3,1),(29,-1)]:
                for i in range(6):box(s*(10-i),y if t>0 else y-5+i,1,6-i,1,4)
            box(9*s,8,1,17,1,4)
        for y in (5,27):bar(0,y,8,1,1,4)
        for i in range(11):
            for s in [-1,1]:
                x=s*(6-abs(i-5))
                box(x,11+i,1,1,1,4)
        box(9,15,5,3,4,5)
        box(-5,-2,3,5,2,1)
        crest(0,16,.82)
        gem(0,16,4,5)
        for j in range(r%3+1):bar(0,22+j*2,j,1,1,4)
    if k==6:
        reach=[12,14,10,13,13,15,14][r]
        for s in [-1,1]:
            for i in range(22):
                x=round(reach*(1-math.cos(i/21*1.54)))
                w=(2 if i<=12 else 1)+(r==2 and i in range(6,16))
                if r in (3,4,5) and i in (8,12,16):w+=1
                bar(x,22+i*s,w,1,2 if r else 9,2)
                box(x-w,22+i*s,1,1,1,2)
                if i in (6,17,20):bar(x,22+i*s,w+1,1,1,2)
            gem(reach,22+s*21,1,2)
            line(reach,22+s*21,reach,22,8,1)
            for i in range(5):
                box(-2-i//2,22+s*(7+i),2,1,1,1)
        bar(0,18,1,9,4,2)
        gem(0,16,2,3)
        gem(0,28,2,3)
    if k==7:
        bar(0,0,2,31,4,3)
        bar(0,1,1,30,5,3)
        for y in (1,10,24):bar(0,y,3,2,1,4)
        w=[14,16,13,15,15,16,16][r]
        for s in [-1,1]:
            for i in range(2,w+1):
                y=25-round((i/w)**2*(4+r%4))
                box(s*i,y,1,3+(r==2),0,2)
                if i in (4,w-1):box(s*i,y-1,1,5,1,3)
            line(s*w,y,0,13,8,1)
        crest(0,26,.62)
        bar(0,13,0,19,8,5)
        spike(0,30,2,6,0)
        gem(0,8,3,4)
    if k==8:
        for s in [-1,1]:
            x=6*s
            grip(x,1,7)
            for i in range(19):
                a=max(0,min(3,(18-i)//2))
                t=x+s*round((i/18)**2*(3+r%4))
                bar(t,8+i,a,1,0,1)
                if a>1:bar(t,8+i,a-1,1,0,2)
                if a>1 and i<11:box(t,8+i,1,1,2,2)
            crest(x,8,.5)
    if k==10:
        grip(0,0,10)
        bar(0,9,1,26,2,2)
        for i in range(10,32,5):bar(0,i,2,1,1,3)
        spike(0,33,3,14,0)
        for i in range(14):
            a=round(10-math.sqrt(max(0,49-(i-6)**2))*.72)
            box(-a,27+i,a-2,1,0,2)
            box(-a,27+i,1,1,1,2)
            if i<9:box(2,29+i,7-i//2,1,0,2)
        crest(0,32,.78)
    # Distinct structural profiles for each house, independent of colour.
    if k==4:
        for s in [-1,1]:
            if r==1:
                for i in range(7):box(s*(9+i//2),29+i,2,1,1 if i%3==0 else 2,2)
            if r==2:
                for y in (4,13,23):bar(s*11,y,3,5,1,5);bar(s*11,y+1,1,3,5,6)
            if r==3:
                spike(s*9,28,3,9,0)
                for y in (7,20):bar(s*12,y,2,2,1,3)
            if r==4:
                for x in (5,9):taper(s*x,-2,[0,1,1,2,2,2],8,2)
            if r==5:
                for x in (4,8):taper(s*x,29,[2,2,1,1,0],5,3)
                taper(s*6,-3,[0,0,1,1,2,2,2],1,2)
            if r==6:
                for j in range(3):
                    for i in range(8-j):box(s*(11+i),21-4*j+i,1,4,1 if i==0 else 0,2)
        if r==0:bar(0,9,3,1,1,4);bar(0,8,1,3,1,4)
    if k in (3,5):
        for s in (-1,1):
            if r==1:
                for i in range(10):box(s*(3+int(3*math.sin(i*.32))),j+i,1,2,1,2)
            if r==2:
                for i in range(0,7,3):bar(0,j+i,4-i//3,1,1,4)
                gem(0,j+5,3,5)
            if r==3:
                for i in range(9):box(s*(3+i//2),j+i,1,3,0 if i>5 else 1,2)
            if r==4:spike(s*3,j+1,2,6,8)
            if r==5 and s==1:
                for i in range(13):box(-4-round(3*math.sin(i*.25)),j+i,2,2,1,2)
            if r==6:
                for q in range(2):
                    for i in range(5):box(s*(4+q+i),j+i-3*q,1,3,0,2)
    if k==6:
        for s in [-1,1]:
            if r==1:
                for i in range(9):box(i-4,22+s*(9+i),1,3,9,1)
            if r==3:
                for i in [8,12,16]:taper(round(reach*(1-math.cos(i/21*1.54)))-2,22+s*i,[2,2,1,0],1,2)
            if r==4:
                for i in range(6):box(3-i,22+s*(16+i),1,2,8,2)
            if r==5:
                for i in range(7):box(-5+i//2,22+s*(9-i),1,2,1,2)
            if r==6:
                for j in range(3):
                    for i in range(6-j):box(-1+j-i,22+s*(6+j*4+i),1,2,0,2)
    if k==10:
        if r==1:
            for i in range(10):box(6-i//2,35+i,1,2,1,1)
        if r==2:box(-10,28,6,12,0,3);box(-9,28,1,12,1,4);box(4,30,6,8,5,3)
        if r==3:
            for i in (27,33,38):box(-10,i,6,2,1,2)
        if r==4:
            taper(6,23,[0,1,1,2,2,2,2],8,2)
        if r==5:
            for i in range(9):box(-10+i//2,26-i,2,2,1,2)
        if r==6:
            for j in range(3):
                for i in range(7-j):box(5+i,35-j*3+i,1,2,0,2)
    if k in (9,2):
        if r==3:
            for s in [-1,1]:
                for i in range(7):box(s*(w-2+i//2),26+h+i,1,3,1 if i<4 else 0,3)
        if r==6:
            for s in [-1,1]:
                for j in range(3):
                    for i in range(4):box(s*(w+i),27+j*3+i,1,2,0,2)
        if r==4:
            for s in [-1,1]:taper(s*(w-2),21,[0,1,1,2,2,2,2],8,2)
    if k==6:
        for s in (-1,1):
            if r==4:box(3,22+s*16,4,1,1,2)
            if r==6:box(1,22+s*14,4,1,1,2)
    if k==10 and r==5:box(-10,26,4,2,1,2)
    if k==7:
        for s in (-1,1):
            if r==1:line(s*8,25,s*14,30,1,1)
            if r==2:bar(s*11,19,2,7,5,3);gem(s*11,22,2,4)
            if r==3:spike(s*11,22,2,9,0)
            if r==4:taper(s*10,16,[0,1,1,2,2,2,2,2],8,2)
            if r==5:line(s*14,21,s*18,28,1,2)
            if r==6:
                for i in range(3):line(s*(7+i*2),25-i,s*(11+i*2),30-i*2,0,2)
    if k==8:
        for s in (-1,1):
            if r==2:box(s*6-3,11,7,3,5,2);box(s*6-3,13,7,1,1,2)
            if r==3:
                for j in (12,16,20):box(9*s-1,j,4,1,1,1)
            if r==4:line(s*8,9,s*11,4,8,2)
            if r==5:line(s*9,14,s*14,19,1,2)
            if r==6:
                for i in range(2):line(s*(9-i),8+i*2,s*(13-i),12+i*2,0,2)
    # Join isolated diagonal stair steps through a face. Preserve deliberate dagger gap.
    for x,y in sorted(list(v)):
        for s in [-1,1]:
            if (x+s,y+1) in v and (x+s,y) not in v and (x,y+1) not in v:
                v[x+s,y]=v[x,y]
    return v

def finish(v,r):
    # Bake bevels and material ramps per exposed column. Separate indexed UV strips for side walls.
    cols=[tuple(bytes.fromhex(x)) for x in (palette[r]+' b959ff fff6be f3d699 36a862').split()]
    tex=Image.new('RGB',(64,64),(22,20,34))
    def lit(m,t):return tuple(max(0,min(255,round(a*t+max(t-1,0)*110))) for a in cols[m])
    for m in range(len(cols)):
        for i,t in enumerate([.48,.76,1.12]):tex.putpixel((m,60+i),lit(m,t))
    for (x,y),(m,d) in v.items():
        def edge(a,b):
            n=v.get((x+a,y+b))
            return not n or n[1]<d or (n[1]==d and n[0]!=m)
        t=.89+.07*math.sin(x*1.6+y*.28)+.035*math.sin(7*x+11*y)
        if m in (0,1,5):t+=.14*math.sin(.45*y-.77*x)
        if m in (3,6):t+=.24*math.sin(x*.87-y*.56)
        if edge(0,-1):t-=.26
        if edge(1,0):t-=.17
        if edge(-1,0):t+=.28
        if edge(0,1):t+=.31
        if m==4 and (x+y)%4==0:t*=.64
        if v.get((x,y+1),(0,0))[1]>d:t*=.55
        tex.putpixel((32+x,51-y),lit(m,t))
    return tex

def elements(v):
    left=v.copy()
    for x,y in sorted(v,key=lambda p:(p[1],p[0])):
        if (x,y) not in left:continue
        m,d=v[x,y]
        w=h=1
        while left.get((x+w,y))==(m,d):w+=1
        while all(left.get((x+i,y+h))==(m,d) for i in range(w)):h+=1
        for a in range(x,x+w):
            for b in range(y,y+h):del left[a,b]
        def uv(a,b,c,e):return dict(uv=[i/4 for i in [a,b,c,e]],texture='#0')
        faces={'south':uv(x+32,52-y-h,x+32+w,52-y),'north':uv(x+32+w,52-y-h,x+32,52-y)}
        for side,shade,adj in [('up',2,[(x+i,y+h) for i in range(w)]),('down',0,[(x+i,y-1) for i in range(w)]),
             ('west',1,[(x-1,y+i) for i in range(h)]),('east',1,[(x+w,y+i) for i in range(h)])]:
            if any(v.get(a,(0,0))[1]<d for a in adj):faces[side]=uv(m,60+shade,m+1,61+shade)
        yield {'name':f'voxel_{x}_{y}','from':[7.75+x*.5,-3+y*.5,8-d*.5],
               'to':[7.75+(x+w)*.5,-3+(y+h)*.5,8+d*.5],'faces':faces}

def inspect(model,tex):
    v={}
    for e in model['elements']:
        x,y,z=e['from']
        X,Y,Z=e['to']
        assert all(-16<=a<b<=32 for a,b in zip(e['from'],e['to']))
        for f in e['faces'].values():assert all(0<=n<=16 for n in f['uv'])
        u,t,_,_=e['faces']['south']['uv']
        for i in range(int(2*(X-x))):
            for j in range(int(2*(Y-y))):
                p=(round((x-7.75)*2)+i,round((y+3)*2)+j)
                assert p not in v
                v[p]=(tex.getpixel((int(u*4)+i,int(t*4)+int((Y-y)*2)-1-j)),int(Z-z))
    todo=set(v)
    islands=[]
    while todo:
        fringe=[todo.pop()]
        count=0
        while fringe:
            x,y=fringe.pop()
            count+=1
            for p in ((x+1,y),(x-1,y),(x,y-1),(x,y+1)):
                if p in todo:fringe.append(p);todo.remove(p)
        islands.append(count)
    return v,sorted(islands,reverse=True)
def render(board,cx,cy,size,model,tex,yaw,tilt):
    # Orthographic, Z buffered. Project the exported cuboids and sample their actual UVs.
    ca,sa=math.cos(yaw),math.sin(yaw)
    ct,st=math.cos(tilt),math.sin(tilt)
    rot=np.array([[ca,0,sa],[-sa*st,-ct,ca*st],[-sa*ct,st,ca*ct]])
    corners=np.array([p for e in model['elements'] for p in itertools.product(*zip(e['from'],e['to']))])@rot.T
    origin=(corners.max(0)+corners.min(0))/2
    scale=size/max(np.ptp(corners,axis=0)[:2])
    n=size+4
    depth=np.full((n,n),-999.)
    canvas=np.array(board.crop((cx-n//2,cy-n//2,cx+n//2,cy+n//2)))
    atlas=np.array(tex)
    axes={'south':(1,-2,3),'north':(-1,-2,-3),'west':(3,-2,-1),'east':(-3,-2,1),'up':(1,3,2),'down':(1,-3,-2)}
    for e in model['elements']:
        lo=np.array(e['from']); hi=np.array(e['to'])
        delta=hi-lo
        for side,face in e['faces'].items():
            a,b,c=axes[side]
            if rot[2,abs(c)-1]*c<.0001:continue
            p=lo.copy()
            for i in [a,b,-c]:
                if i<0:p[-i-1]=hi[-i-1]
            p=(rot@p-origin)*scale+n/2
            def vec(i):return rot[:,abs(i)-1]*scale*delta[abs(i)-1]*(1 if i>0 else -1)
            U,V=vec(a),vec(b)
            points=np.array([p,p+U,p+V,p+U+V])
            x,y=points.min(0)[:2].astype(int)
            X,Y=points.max(0)[:2].astype(int)+1
            j,i=np.mgrid[y:Y,x:X]+.5
            i-=p[0];j-=p[1]
            det=U[0]*V[1]-U[1]*V[0]
            u=(i*V[1]-j*V[0])/det;t=(j*U[0]-i*U[1])/det
            z=p[2]+u*U[2]+t*V[2]
            D=depth[y:Y,x:X]
            ok=(u>=-1e-7)&(u<1.0000001)&(t>=-1e-7)&(t<1.0000001)&(z>D)
            D[ok]=z[ok]
            x0,y0,x1,y1=np.array(face['uv'])*4
            def sample(a,b,q):return np.floor(a+(b-a)*q[ok].clip(.00001,.99999)).astype(int)
            canvas[y:Y,x:X][ok]=atlas[sample(y0,y1,t),sample(x0,x1,u)]
    board.paste(Image.fromarray(canvas),(cx-n//2,cy-n//2))

def font(n,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('constanb' if bold else 'segoeui')+'.ttf',n)
def board_for(r,view):
    sheet=Image.new('RGB',(1344,1456),'#14161f')
    dr=ImageDraw.Draw(sheet)
    def label(x,y,s,n,col,b=False):dr.text((x,y),s,font=font(n,b),anchor='mm',fill=col)
    gold='#efc988'
    label(672,35,'A S H E N   R E A L M S    /    T H E   E T E R N A L   T O W E R',16,gold)
    label(672,87,races[r].replace('_',' ').upper()+'   ·   '+houses[r],45,'#fff0d9',True)
    label(672,133,'TIER  I     /     '+view+'     /     ATELIER  01',17,gold)
    for i in range(4):
        cx=180+i*328
        label(cx,182,['VANGUARD','ARCANIST','RANGER','WARDEN'][i],23,gold,True)
        for j in range(3):
            cy=390+j*410
            dr.rounded_rectangle((cx-156,cy-178,cx+156,cy+217),radius=9,fill='#242733',outline='#534637',width=2)
            for a in range(138,0,-4):
                q=int((138-a)*.104)
                dr.ellipse((cx-a,cy-a,cx+a,cy+a),fill=(36+q,39+q,51+q))
            label(cx,cy+184,ids[i*3+j].split('_',1)[1].replace('_',' ').title(),24,'#ffe6be',True)
    return sheet

def build():
    path=base/'assets/ashen'
    for p in ['items/atelier','models/item/atelier','textures/item/atelier']:(path/p).mkdir(parents=True,exist_ok=True)
    (base/'preview').mkdir(exist_ok=True)
    records=[]
    for r,race in enumerate(races):
        boards=[board_for(r,angle) for angle in ('THREE QUARTER','FRONT','SIDE','BACK')]
        for k,id in enumerate(ids):
            name=race+'_'+id+'_t1'
            key='ashen:item/atelier/'+name
            v=sculpt(r,k)
            tex=finish(v,r)
            file=path/'textures/item/atelier'/(name+'.png')
            tex.save(file)
            def pose(x,y,z,h,s):return dict(rotation=[x,y,z],translation=[0,h,0],scale=[s]*3)
            gui=.56 if k not in (4,5,8) else .74
            display={'gui':pose(8,204,-32,0,gui),'ground':pose(0,0,0,3,.45),'fixed':pose(0,180,0,0,.6)}
            for hand in ['left','right']:
                display['thirdperson_'+hand+'hand']=pose(0,-90,55,3,.79)
                display['firstperson_'+hand+'hand']=pose(0,-90,25,2,.64)
            mod=path/'models/item/atelier'/(name+'.json')
            mod.write_text(json.dumps(dict(credit='Ashen Realms / Atelier 01',textures={'0':key,'particle':key},elements=list(elements(v)),display=display),separators=(',',':')))
            (path/'items/atelier'/(name+'.json')).write_text(json.dumps(dict(model=dict(type='minecraft:model',model=key))))
            model=json.loads(mod.read_bytes())
            with Image.open(file) as img:
                got,islands=inspect(model,img)
                assert set(got)==set(v) and all(got[p][1]==v[p][1] for p in v)
                for board,(yaw,tilt) in zip(boards,[(.51,.19),(0,0),(math.pi/2,0),(math.pi,0)]):
                    render(board,180+k//3*328,390+k%3*410,280,model,img,yaw,tilt)
            dim=[(max(p[i] for p in v)-min(p[i] for p in v)+1)/32 for i in [0,1]]+[max(d for m,d in v.values())/16]
            records.append(dict(name=name,cuboids=len(model['elements']),triangles=sum(2*len(e['faces']) for e in model['elements']),blocks=dim,
                                islands=islands,silhouette=hashlib.sha256(str(sorted(v)).encode()).hexdigest(),
                                jsonSHA256=hashlib.sha256(mod.read_bytes()).hexdigest()))
        for board,angle in zip(boards,['studio','front','side','back']):board.save(base/'preview'/(race+'_'+angle+'.png'))
        print(race,flush=True)
    overview=Image.new('RGB',(1540,1830),'#161823')
    ink=ImageDraw.Draw(overview)
    ink.text((770,38),'ASHEN REALMS     /     THE SEVEN HOUSES     ·     TIER I',font=font(28,True),anchor='mm',fill='#efc988')
    for r,race in enumerate(races):
        x=225+r*198
        ink.text((x,96),race.replace('_',' ').upper(),font=font(18,True),anchor='mm',fill='#fff1dc')
        for k,id in enumerate(ids):
            y=201+k*138
            ink.rounded_rectangle((x-97,y-67,x+97,y+67),radius=5,fill=['#242734','#2b2636','#202e32','#252938'][k//3])
            if r==0:
                ink.text((68,y-10),id.split('_')[0].upper(),font=font(12),anchor='mm',fill='#eec280')
                ink.text((68,y+12),id.split('_',1)[1].replace('_',' ').title(),font=font(15,True),anchor='mm',fill='#fff0d8')
            name=race+'_'+id+'_t1'
            with Image.open(path/'textures/item/atelier'/(name+'.png')) as img:
                render(overview,x,y,122,json.loads((path/'models/item/atelier'/(name+'.json')).read_bytes()),img,.45,.16)
    overview.save(base/'preview'/'all.png')
    assert len({t['silhouette'] for t in records})==84
    assert all(len(t['islands'])==1+int('daggers' in t['name']) for t in records)
    (base/'manifest.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':build()
