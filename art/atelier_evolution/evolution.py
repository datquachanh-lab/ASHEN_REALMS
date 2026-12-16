"""Tier atelier. Export original assets and review boards, never modify the T1 library."""
from pathlib import Path
import sys, io, json, hashlib, math, zipfile
from PIL import Image, ImageDraw, ImageFont
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'atelier_t1'))
import atelier as a

# Local edge profiles. Left and right follow the weapon axis, independent of grip.
def evolve(r,k,t):
    v=a.sculpt(r,k)
    if t==1:return v
    jewel=6 if r==0 and k in (3,4,5) else 9 if r==0 and k in (6,7) else 3
    def pt(x,y,m,d=3):
        v[x,y]=(m,max(d,v.get((x,y),(0,0))[1]))
    def path(x,y,X,Y,m,d=3):
        n=max(1,abs(X-x),abs(Y-y))
        for i in range(n+1):
            p=(round(x+(X-x)*i/n),round(y+(Y-y)*i/n))
            if i and p[0]!=last[0] and p[1]!=last[1]:
                pt(p[0],last[1],m,d)
            pt(*p,m,d)
            last=p
    def inset(x,y,w,d=4,hue=jewel):
        for j in range(-w,w+1):
            for i in range(-w+abs(j),w-abs(j)+1):
                edge=abs(j)+abs(i)==w
                pt(x+i,y+j,1 if edge else hue,d+int(not edge))
    def facet(x,y,axis=1):
        # House finials: heraldic cross, leaf, riveted block, horn, fang, crescent, feathers.
        def L(i,j,u,f,m,d=3):path(x+axis*i,y+j,x+axis*u,y+f,m,d)
        if r==0:
            L(0,0,4,0,1);L(2,-2,2,4,1);L(1,1,3,1,0);L(2,0,2,1,3,4)
        if r==1:
            L(0,0,5,6,1);L(0,1,2,5,2);L(1,1,4,4,3,4)
        if r==2:
            for j in range(-2,3):L(0,j,4,j,1 if abs(j)==2 else 5,4)
            L(2,-1,2,1,3,5)
        if r==3:
            L(0,0,3,1,1);L(2,0,5,6,2);L(2,1,4,5,3,4);L(4,5,5,7,0)
        if r==4:
            L(0,0,4,0,1);L(3,-1,4,-5,8);L(1,-1,2,-3,0);L(1,0,3,0,3,4)
        if r==5:
            L(0,0,4,-2,1);L(4,-2,5,-5,1);L(4,-2,3,2,2);L(3,2,1,4,3)
        if r==6:
            for q in (0,1,2):L(0,-q,6-q,5-q*3,0)
            L(0,-2,4,-1,1);L(0,0,3,2,3,4)

    # Tier II: reinforcement follows functional groups, not a global scale.
    j=[11,8,31,31,16,17,22,25,8,33,32,11][k]
    reach=[7,6,8,5,10,4,0,10,3,4,6,7][k]
    anchors=(-6,6) if k==8 else (0,)
    for x in anchors:
        if k in (0,1,3,5,8,10,11,2,9):
            bottom=1 if k==8 else 0
            for h in [bottom+1,bottom+(5 if k==8 else 6)]:
                path(x-2,h,x+2,h,1,3)
                pt(x,h,2,4)
            if k!=8:inset(x,-1,3)
        if k in (0,1,11,8):
            for s in (-1,1):
                path(x+s,j,x+s*(reach+1),j-2,1,3)
                pt(x+s*(reach+1),j-1,0)
    for s in (-1,1):
        if k==4:
            path(11*s,7,11*s,26,1,4)
            for y in [4,28]:inset(10*s,y,2)
        elif k==6:
            inset(-2,j+s*4,2)
            for y in (6,11):
                q=round([12,14,10,13,13,15,14][r]*(1-math.cos(y/21*1.54)))
                path(q-3,j+s*y,q+2,j+s*y,1,3)
                pt(q,j+s*y,2,4)
        elif k==7:
            path(s*3,7,s*3,22,1,3)
            inset(s*3,10,2)
        elif k in (2,9):
            path(s*3,27,s*3,35 if k==2 else 40,1,5)
        elif k in (3,5,10):
            path(s*2,j-7,s*2,j-3,1,3)
    # III: a raised class-specific inlay.
    if t>=3:
        if k in (0,1,11,8):
            for x in anchors:
                h=9 if k==8 else 14 if k==1 else 19
                for i in range(3,h):
                    pt(x,j+i,jewel if i%5 else 7,3)
                for s in (-1,1):path(x+s*2,j+4,x,j+7,1,3)
                inset(x,j+4,2,4)
                inset(x,-2 if k==8 else -4,2,4)
        if k in (2,9,10):
            for s in (-1,1):
                path(s,15,s*2,22,1,3)
                inset(s*reach,j,2,6)
            inset(0,19,2)
        if k in (3,5):
            for s in [-1,1]:
                path(s*2,8,s*3,j-5,1,3)
                path(s*3,j-5,0,j,1,3)
            inset(0,j-6,2,4)
        if k==4:
            for s in [-1,1]:
                for u in [-1,1]:path(0,16+s*9,u*8,16,1,4)
            inset(0,16,5,5)
            path(3,4,3,-3,2,2)
            inset(3,-3,2)
        if k==6:
            for s in [-1,1]:
                path(-2,22+s*4,-4,22+s*11,1,2)
                inset(-3,22+s*9,2)
        if k==7:
            for s in [-1,1]:
                path(s*3,24,s*12,22,1,4)
                inset(9*s,23,2)
            inset(0,15,2,5)

    # IV: change the main profile for each line.
    if t>=4:
        for s in (-1,1):
            if k in (0,11,1):
                w=4 if k==1 else 7 if k==0 else 6
                for i in range(9):
                    e=w-max(0,i-3)//2
                    path(s*(e-2),j+i+2,s*e,j+i+2,0,2)
                    pt(s*e,j+i+2,1,3)
            if k==2:
                for y in [27,35]:path(s*4,y,s*12,y,1,6)
                path(s*11,26,s*11,36,0,6)
                inset(s*10,31,3,6)
                inset(s*12,31,2,6)
            if k in (3,5):
                w=7 if k==3 else 5
                path(0,j-3,s*w,j+2,1)
                path(s*w,j+2,s*(w-1),j+8,1)
                inset(s*w,j+3,2)
            if k==4:
                for y in (9,23):inset(11*s,y,3)
                path(0,28,s*6,33,1)
                path(6*s,33,8*s,28,1)
            if k==6:
                path(1,22+s*14,6,22+s*14,1)
                path(1,22+s*14,4,22+s*20,0)
                path(4,22+s*20,9,22+s*19,1)
            if k==7:
                path(s*6,26,s*13,30,1)
                path(s*13,30,s*12,23,0)
            if k==8:
                path(s*7,11,s*12,18,0)
                path(s*12,18,s*12,21,1)
                inset(s*9,13,2)
            if k==9:
                path(s*4,27,s*8,31,1,4)
                path(s*8,31,s*6,40,1,4)
                path(s*7,32,s*6,38,0,4)
            if k==10:
                path(s*3,31,s*11,29,1)
                path(s*11,29,s*8,38,0)
                path(s*8,38,s*2,36,1)
    # V: racial silhouettes extend past the original contour.
    if t>=5:
        for s in (-1,1):
            if k==6:facet(-3,j+s*9,-1)
            elif k==8:facet(s*9,j,s)
            else:
                x=[8,7,11,7,11,5,0,13,0,7,9,8][k]
                path(s*(x-3),j,s*x,j,1,4)
                facet(s*x,j,s)
    # VI: graduated constellation and reinforced spine.
    if t>=6:
        for x in anchors:
            if k not in (6,7):
                inset(x,j,3 if k==8 else 4,6)
                for s in [-1,1]:pt(x+s,j,7,7)
        for s in (-1,1):
            if k==6:
                path(0,j+s*4,-5,j+s*5,1)
                inset(-5,j+s*5,3,5)
            elif k==7:
                inset(0,25,4,6)
                inset(s*5,26,2,5)
            elif k in (2,3,5,9,10):
                path(s,j-12,s*4,j-9,1)
                path(s*4,j-9,0,j-5,1)
                inset(s*4,j-9,2)
            elif k==4:
                inset(0,16+s*10,3)
                inset(0,16+s*14,3)
                path(0,16+s*5,0,16+s*9,jewel,5)
            else:
                x=s*6 if k==8 else 0
                inset(x+s*6,j+9,2)
                path(x+s*2,j+8,x+s*6,j+9,1)
                path(x,j+5,x+s*(2 if k==8 else 4),j+9,1,4)
    # VII: crown, split arc, or halo, according to class.
    if t==7:
        for s in [-1,1]:
            if k in (0,1,11,8):
                x=s*6 if k==8 else 0
                w=6 if k in (1,8) else 8
                path(x+s*2,j+1,x+s*w,j+6,1,4)
                path(x+s*w,j+6,x+s*(w+1),j+14,1)
                path(x+s*(w+1),j+14,x+s*(w-2),j+11,0)
                path(x+s*w,j+7,x+s*(w-2),j+9,jewel)
                inset(x+s*w,j+6,2,5)
            if k in (3,4,5):
                x,h=(15,16) if k==4 else (10,8)
                y=16 if k==4 else j+4
                for n in range(25):
                    angle=math.pi*n/24
                    q=(s*round(x*math.sin(angle)),y+round(h*math.cos(angle)))
                    if n:path(*prev,*q,1,2)
                    prev=q
                inset(s*x,y,2,4)
                inset(0,y+h,2,4)
            if k==6:
                path(0,22+s*6,-8,22+s*12,1)
                path(-8,22+s*12,-10,22+s*20,0)
                path(-8,22+s*12,-2,22+s*16,jewel)
                inset(-8,22+s*12,2)
            if k==7:
                path(s*6,25,s*16,34,1)
                path(s*16,34,s*14,26,0)
                inset(s*10,29,2)
            if k in (2,9,10):
                w=10 if k==2 else 7
                path(s*w,j+1,s*(w+2),j+9,1,4)
                path(s*(w+2),j+9,s*4,j+6,0,3)
                path(s*4,j+6,0,j+12,1,4)
                inset(s*4,j+6,2,5)
                inset(0,j+11,2,4)
    # Reserve the brightest trim for focal points. Keep cold recesses around raised settings.
    if t>=3:
        for (x,y),(m,d) in list(v.items()):
            if m!=1:continue
            if any(v.get((x+dx,y+dy),(None,))[0] in (3,6,9) for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]):
                if y<j or abs(x)>2:v[x,y]=(5,d)
            elif abs(x)>3 and y>j+3 and k in (0,1,2,9,10,11):
                v[x,y]=(0 if abs(x)%3 else 2,d)
    if t==7 and k==11:
        for i in range(7):
            for s in (-1,1):
                path(s*3,25+i*2,s*5,26+i*2,2,2)
                pt(s*5,26+i*2,jewel,3)
    return v

def digest(b):
    return hashlib.sha256(b).hexdigest()

def encode(obj):
    return json.dumps(obj,separators=(',',':')).encode()

def fit_gui(obj):
    # Orthographic GUI, rotation about the centre of the item. Only the preview pose changes.
    yaw,roll=map(math.radians,(198,-30))
    c,s=math.cos(roll),math.sin(roll)
    cy,sy=math.cos(yaw),math.sin(yaw)
    matrix=np.array([[cy*c,-cy*s,sy],[s,c,0]])
    points=np.array([p for e in obj['elements'] for p in a.itertools.product(*zip(e['from'],e['to']))])
    xy=(points-8)@matrix.T
    factor=min(1.05,14.25/float(np.ptp(xy,axis=0).max()))
    offset=-(xy.max(0)+xy.min(0))*factor*.5
    pose=dict(rotation=[0,198,-30],translation=[round(float(q),4) for q in offset]+[0],scale=[round(factor,5)]*3)
    assert np.max(abs(xy*pose['scale'][0]+pose['translation'][:2]))<7.13
    obj['display']['gui']=pose
    obj['gui_light']='front'

def output(z,name,t,v,r,k):
    root='assets/ashen/'
    model='item/atelier/'+name
    t1=model[:-1]+'1'
    files=[root+'items/'+model[5:]+'.json',root+'models/'+model+'.json',root+'textures/'+model+'.png']
    originals=[(a.base/f.replace(name,t1.split('/')[-1])).read_bytes() for f in files]
    item,mesh,png=originals
    if t>1:
        key='ashen:'+model
        item=encode(dict(model=dict(type='minecraft:model',model=key)))
        obj=json.loads(mesh)
        obj.update(credit='Ashen Realms / Atelier II',textures={'0':key,'particle':key},elements=list(a.elements(v)))
        mesh=encode(obj)
        buf=io.BytesIO()
        a.finish(v,r).save(buf,format='PNG')
        png=buf.getvalue()
    adjusted=json.loads(mesh)
    fit_gui(adjusted)
    mesh=encode(adjusted)
    for f,b in zip(files,[item,mesh,png]):
        info=zipfile.ZipInfo(f)
        z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED)
    obj=json.loads(mesh)
    img=Image.open(io.BytesIO(png))
    got,islands=a.inspect(obj,img)
    assert len(islands)==1+(k==8) and set(got)==set(v)
    assert all(got[p][1]==v[p][1] for p in v)
    assert json.loads(item)['model']['model']==obj['textures']['0']=='ashen:'+model
    assert all(f['texture']=='#0' for e in obj['elements'] for f in e['faces'].values())
    assert all(img.getpixel((32+x,51-y))==got[x,y][0] for x,y in got)
    size=[(max(p[i] for p in v)-min(p[i] for p in v)+1)/32 for i in [0,1]]+[max(d for m,d in v.values())/16]
    record=dict(race=a.races[r],template='wpn_'+a.ids[k],tier=t,visual='ashen:atelier/'+name,
                mesh=digest(mesh),atlas=digest(png),silhouette=digest(encode(sorted(got))),
                components=len(islands),cuboids=len(obj['elements']),triangles=sum(2*len(e['faces']) for e in obj['elements']),blocks=size)
    return record,obj,img

def board(label,rows):
    b=Image.new('RGB',(1750,195+len(rows)*206),'#12141e')
    draw=ImageDraw.Draw(b)
    def title(x,y,s,size,color='#ffebc6',bold=True):
        draw.text((x,y),s,font=a.font(size,bold),anchor='mm',fill=color)
    title(875,35,'A S H E N   R E A L M S     /     A T E L I E R   I I',19,'#dca862',False)
    title(875,85,label,37)
    for i in range(7):
        title(327+i*216,143,'T'+str(i+1),26,'#f7c982')
    for j,(role,weapon) in enumerate(rows):
        cy=269+206*j
        title(110,cy-18,role.upper(),15,'#dcb678',False)
        title(110,cy+12,weapon.title(),24)
        for i in range(7):
            cx=327+216*i
            draw.rounded_rectangle((cx-106,cy-101,cx+106,cy+101),radius=7,
                fill=['#242734','#2b2636','#202e32','#252938'][(j//3)%4],outline='#72502e' if i==6 else '#343441')
    return b

def build():
    preview=HERE/'preview'
    preview.mkdir(exist_ok=True)
    samples=[0,3,2,10,6,4,11]
    compare=board('Seven houses    /    Tier evolution',[(race.replace('_',' '),a.ids[k].split('_',1)[1].replace('_',' ')) for race,k in zip(a.races,samples)])
    data=[]
    with zipfile.ZipFile(HERE/'Ashen_T1_T7.zip','w') as z:
        for r,race in enumerate(a.races):
            sheet=board(race.replace('_',' ').upper()+'   /   '+a.houses[r],[(i.split('_')[0],i.split('_',1)[1].replace('_',' ')) for i in a.ids])
            for k,id in enumerate(a.ids):
                row=[]
                for t in range(1,8):
                    v=evolve(r,k,t)
                    record,obj,img=output(z,f'{race}_{id}_t{t}',t,v,r,k)
                    data.append(record)
                    row.append((obj,img))
                # Common projection scale within each seven-tier row.
                def extent(obj):
                    ca,sa=math.cos(.42),math.sin(.42)
                    ct,st=math.cos(.15),math.sin(.15)
                    rot=np.array([[ca,0,sa],[-sa*st,-ct,ca*st]])
                    pts=np.array([p for e in obj['elements'] for p in a.itertools.product(*zip(e['from'],e['to']))])
                    return max(np.ptp(pts@rot.T,axis=0))
                widths=[extent(o) for o,_ in row]
                for i,(obj,img) in enumerate(row):
                    size=2*round(93*widths[i]/max(widths))
                    x=327+i*216
                    a.render(sheet,x,269+206*k,size,obj,img,.42,.15)
                    if samples[r]==k:a.render(compare,x,269+206*r,size,obj,img,.42,.15)
            sheet.save(preview/(race+'.png'))
            print(race,flush=True)
        assert len(data)==588 and all(len({m[key] for m in data})==588 for key in ['mesh','visual','silhouette'])
        z.writestr(zipfile.ZipInfo('pack.mcmeta'),encode(dict(pack=dict(pack_format=46,description="Ashen Realms / Atelier II / Java 1.21.4"))))
        z.writestr(zipfile.ZipInfo('manifest.json'),encode(data),compress_type=zipfile.ZIP_DEFLATED)
    compare.save(preview/'comparison.png')
    with zipfile.ZipFile(HERE/'Ashen_T1_T7.zip') as z:
        assert z.testzip() is None and len(z.namelist())==1766
    print(digest((HERE/'Ashen_T1_T7.zip').read_bytes()))

if __name__=='__main__':build()
