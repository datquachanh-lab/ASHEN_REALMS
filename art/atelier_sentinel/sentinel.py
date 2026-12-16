"""Sentinel atelier. Standalone inventory art. Integer local x,y grid, depth in half units."""
from pathlib import Path
import math, io, sys, hashlib, json, zipfile
from PIL import Image, ImageDraw
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'atelier_t1'))
import atelier as a

roles=['Vanguard','Ranger','Arcanist','Warden']
slots=['helmet','chestplate','leggings','boots','ring','amulet']
labels=['Mũ','Giáp thân','Giáp chân','Giày','Nhẫn','Dây chuyền']
# House crests in local coordinates relative to the mounting point
crests=[
 [(0,0),(0,4),(2,4),(3,7),(4,4),(6,4),(6,1),(3,-1)],
 [(0,0),(1,4),(7,10),(6,4),(4,1)],
 [(0,0),(0,5),(6,5),(6,2),(4,2),(4,-1)],
 [(0,0),(2,4),(3,2),(7,9),(6,1),(4,-2)],
 [(0,0),(1,5),(3,2),(5,6),(6,1),(4,-3),(3,0)],
 [(0,0),(2,5),(6,8),(4,3),(7,4),(3,-2)],
 [(0,0),(1,5),(8,9),(8,8),(6,5),(8,5),(5,2),(6,2),(3,-1)]]

def pattern(r,c,t,k):
    v={}
    plate=[0,4,2,5][c]
    under=[5,2,5,0][c]
    def put(x,y,m,d):
        for i in {x,-x}:v[i,y]=(m,d)
    def bar(l,h,y,m,d):
        for x in range(l,h+1):put(x,y,m,d)
    def poly(p,m,d,edge=None):
        mask=Image.new('L',(64,64))
        ImageDraw.Draw(mask).polygon([(x+24,y+8) for x,y in p],1,2 if edge!=None else 1)
        for j,i in np.argwhere(np.array(mask)):
            put(int(i)-24,int(j)-8,m if mask.getpixel((int(i),int(j)))==1 else edge,d)
    def gem(x,y,n,d,m=3):
        for i in range(-n,n+1):
            w=n-abs(i)
            bar(x-w,x+w,y+i,1,d)
            if w:bar(x-w+1,x+w-1,y+i,m,d+1)
        if n>=3:put(x,y+1,7,d+2)
    def wing(x,y,d):
        poly([(x+i,y+j) for i,j in crests[r]],0 if c!=2 else 2,d,1)
        if t>=2:gem(x+2,y+2,1,d+1)
        if t>=4:
            poly([(x,y),(x+3,y-2),(x+5,y-2),(x+2,y-5)],2,d+1,1)
        if t>=6:
            poly([(x,y+2),(x+1,y+7),(x+3,y+10),(x+3,y+5)],3,d+1,1)
    def clasp(x,y,d):
        if c==0:
            for i in range(-5,6):
                put(x+i,y,1,d)
                put(x,y+i,1,d)
                if abs(i)<3:bar(x-3+abs(i),x+3-abs(i),y+i,1,d+1)
        elif c==1:
            poly([(x-3,y-1),(x-4,y+5),(x,y+2),(x+4,y+5),(x+3,y-1),(x,y-5)],2,d,1)
        elif c==2:
            for i in range(-4,5):
                j=round(math.sqrt(16-i*i))
                for h in {j,-j}:put(x+i,y+h,1,d)
        else:
            poly([(x-4,y+3),(x+4,y+3),(x+3,y-2),(x,y-5),(x-3,y-2)],0,d,1)
        gem(x,y,1+(t>=3)+(t>=5)+(t==7),d+2,1 if c==0 and k==1 and t<3 else 3)
    if k==0:
        # Circlet, hunting hood, moon diadem or closed guard.
        for i in range(13):
            top=[29-i//4,36-i//2,28+i//3,32-i//3][c]
            bottom=[20-i//3,13-(i-9),18-(i-9),11][c] if i>=9 else (21 if c!=3 else 22)
            for y in range(bottom,top+1):
                m=1 if y in (bottom,23,top) else (2 if y<23 else plate)
                put(i,y,m,8-i*i//28+(y in (23,bottom)))
        if c==3:
            for i in range(10):
                for y in range(9+i//3,19):
                    put(i,y,5 if i%3==1 and y<17 else 0,9-i//3)
            for y in range(14,24):bar(0,1,y,1,10)
        if c==1:poly([(0,22),(8,26),(11,18),(9,9),(7,20)],4,8,1)
        wing(9,24,6)
        poly([(0,33+t),(3,26),(6,24),(0,18)],1,10)
        gem(0,24,3+(t>=3)+(t==7),11)
    elif k==1:
        for i in range(12):
            for y in range(7+i//3,34-max(0,5-i)):
                if i>8 and y<16:continue
                seam=(y-i//2)%5
                m=plate if seam else under
                if y>=26:m=2 if i<6 else 0
                if y==26:m=1
                put(i,y,m,6-i//5+(seam==1)+(y>=21))
        for y in range(9,13):bar(0,9,y,4,7)
        for y in range(9,13):bar(0,2,y,1 if y in (9,12) else 5,8);put(2,y,1,8)
        for j in reversed(range([3,2,1,4][c])):
            x=10+j;y=31-4*j
            poly([(x-2,y),(x+3,y+1),(x+6,y-5),(x+3,y-5),(x,y-4)],plate if j%2 else 0,8-j,1)
        wing(10,28,8)
        for i in range(10):put(i,23+i//2,1,9)
        clasp(0,23,10)
    elif k==2:
        for y in range(6,31):
            w=9+(y>20)+(y>24)
            bar(int(y<20),w,y,under,4)
            if y in (7,18,26):bar(1,w,y,1,5)
            if y>=27:bar(0,w,y,4,6)
        for i in range(3):
            poly([(4,28-i*4),(10,29-i*4),(13,23-i*4),(6,21-i*4)],plate,8-i,1)
        wing(7,26,8)
        gem(6,11,4,7,0)
        poly([(0,27),(4,27),(3,8),(0,5)],2,9,1)
        for y in range(10,19):put(0,y,1,10)
        bar(0,2,13,1,10)
        gem(0,28,3,10)
    elif k==3:
        for y in range(6,29):
            w=4+int(y>20)+int(y<11)
            bar(8-w,8+w,y,plate,5+(y<12)*2)
            if y in (6,7,15,23,28):bar(8-w,8+w,y,5 if y<8 else 1,7)
            if 15<y<23:bar(7,9,y,0,6)
        wing(9,25,6)
        poly([(3,12),(7,16),(11,14),(15,11),(15,8),(4,8)],0,9,1)
        gem(8,23,3,8,2)
    elif k==4:
        for i in range(14):
            for y in range(5,33):
                q=math.hypot(i,y-18)
                if 8.5<=q<13.5:
                    put(i,y,1 if q<10 or q>=12 else plate,3+(q>=10 and q<12))
        wing(8,24,5)
        poly([(0,35),(7,30),(6,25),(0,23)],2,5,1)
        clasp(0,29,7)
    else:
        for i in range(16):
            y=25+i*i//21
            for j in range(-1,2):put(i,y+j,1 if (i+j)%3 else 4,2)
            if i%3==0:bar(i,i+1,y,1,3)
        poly([(0,27),(10,19),(0,6)],plate,4,1)
        poly([(0,23),(7,18),(0,9)],2,5,1)
        wing(6,20,5)
        clasp(0,17,6)
        gem(0,25,2,5)
    # Cumulative tier milestones. Each new rank changes real geometry.
    x,y=[(6,24),(6,20),(6,17),(8,18),(11,18),(6,17)][k]
    if t>=2:gem(x,y,1,9)
    if t>=3:gem(x,y,2,9)
    if t>=4:gem(x,y,2,10)
    if t>=5:
        for j in range(3):put(x,y-3-j,1,8-j)
    if t>=6:gem(x,y-4,1,10)
    if t==7:
        gem(x,y,3,11)
        gem(x,y-4,2,10)
    # Different cuts extend below the base silhouette, with separate trim per milestone.
    if k==1:
        if c==1:
            for i in range(9):
                for j in range(2):put(i,12+i+j,4,10)
        if c==2:
            poly([(0,10),(6,10),(9,1),(3,5),(0,1)],2,4,1)
        if c==3:poly([(0,8),(9,8),(10,4),(3,5),(0,2)],0,4,5)
    if k==2 and c in (1,2):
        poly([(9,23),(13,23),(16,2+c),(11,7)],2,3,1)
    if k==3 and c==1:
        for j in range(2):
            for i in range(5):put(6+i,16+i+j,4,9)
    if t>=2:
        x,y=[(9,21),(9,15),(10,11),(11,17),(10,15),(7,14)][k]
        poly([(x-1,y+2),(x+3,y+2),(x+4,y-3),(x,y-1)],0,5,5)
    if t>=3:
        x,y=[(10,26),(12,31),(9,29),(10,27),(9,26),(8,24)][k]
        poly([(x,y),(x+8,y+7),(x+6,y+1),(x+2,y-2)],2,4,1)
    if t>=4:
        x,y=[(10,18),(11 if c==2 else 15,23),(12,19),(12,22),(13,21),(9,18)][k]
        poly([(x-1,y),(x+5,y+3),(x+3,y-3),(x+1,y-6)],plate,4,1)
    if t>=5:
        x,y=[(10,17),(7,10),(6,8),(8,15),(0,8),(0,10)][k]
        poly([(x-2,y),(x+2,y),(x+3,y-6),(x,y-8),(x-2,y-5)],2,4,1)
        gem(x,y-5,1,5)
    if t>=6:
        x,y=[(10,26),(12,31),(9,29),(10,27),(9,26),(8,24)][k]
        poly([(x+3,y+1),(x+11,y+6),(x+11,y+5),(x+8,y+1),(x+4,y-2)],0,3,5)
    if t==7:
        x,y=[(10,26),(12,31),(9,29),(10,27),(9,26),(8,24)][k]
        poly([(x,y+1),(x+8,y+13),(x+8,y+11),(x+7,y+6),(x+2,y+1)],3,3,1)
        gem(x+4,y+5,2,6)
    return {p:(m,max(1,(d+1)//2)) for p,(m,d) in v.items()}

def item(r,c,t,k):
    v=pattern(r,c,t,k)
    name=f'{a.races[r]}_{roles[c].lower()}_{slots[k]}_t{t}'
    ref='ashen:item/sentinel/'+name
    tex=a.finish(v,r)
    obj=dict(textures={'0':ref,'particle':'#0'},gui_light='front',elements=list(a.elements(v)))
    pts=np.array([p for e in obj['elements'] for p in a.itertools.product(*zip(e['from'],e['to']))])
    angle=math.radians(193)
    proj=(pts-8)@np.array([[math.cos(angle),0,math.sin(angle)],[0,1,0]]).T
    scale=round(14.3/max(np.ptp(proj,axis=0)),5)
    offset=[round(float(z),4) for z in -scale*(proj.min(0)+proj.max(0))/2]
    obj['display']=dict(gui=dict(rotation=[0,193,0],translation=offset+[0],scale=[scale]*3))
    got,islands=a.inspect(obj,tex)
    assert set(v)==set(got) and all(got[p][1]==v[p][1] for p in v)
    assert len(islands)==1+(k==3),(name,islands)
    return name,obj,tex

def encode(o):return json.dumps(o,separators=(',',':')).encode()
def digest(data):return hashlib.sha256(data).hexdigest()
def board(title,cols,rows):
    im=Image.new('RGB',(170+182*len(cols),140+169*len(rows)),'#131824')
    d=ImageDraw.Draw(im)
    d.text((30,17),'ASHEN REALMS    /    SENTINEL                                     M3     •     ATELIER  III',font=a.font(15,True),fill='#deb36f')
    d.text((27,40),title,font=a.font(32,True),fill='#fff0cc')
    d.line((30,88,im.width-30,88),fill='#896343',width=2)
    for i,col in enumerate(cols):d.text((244+i*182,112),col,font=a.font(18,True),fill='#edc88b',anchor='mm')
    for j,row in enumerate(rows):
        y=214+j*169
        d.text((25,y),row,font=a.font(19,True),fill='#fee3b9',anchor='lm')
        for i in range(len(cols)):
            x=244+i*182
            d.rounded_rectangle((x-88,y-81,x+88,y+81),8,fill=['#252d3c','#293142'][j%2],outline='#494348')
    return im
def sprite(args):
    r,c,t,k=args
    name,obj,tex=item(*args)
    canvas=Image.new('RGB',(144,144),'#000000')
    a.render(canvas,72,72,140,obj,tex,.18,.09)
    return name,obj,tex,canvas

def build():
    from concurrent.futures import ProcessPoolExecutor
    folder=here/'preview'
    folder.mkdir(exist_ok=True)
    data=[]
    compare=board('Bảy tộc   /   Vanguard    •    T3',labels,a.houses)
    cuts=board('Human   /   Bốn hệ trang bị    •    T1',labels,roles)
    path=here/'Sentinel.zip'
    with ProcessPoolExecutor(max_workers=4) as pool, zipfile.ZipFile(path,'w') as z:
        def add(p,b):z.writestr(zipfile.ZipInfo(p),b,compress_type=zipfile.ZIP_DEFLATED)
        for r,race in enumerate(a.races):
            for c,role in enumerate(roles):
                sheet=board(a.houses[r]+'    /    '+role,['T'+str(i) for i in range(1,8)],labels)
                sprites=pool.map(sprite,[(r,c,t,k) for k in range(6) for t in range(1,8)],chunksize=3)
                for k,slot in enumerate(slots):
                    for t in range(1,8):
                        name,obj,tex,canvas=next(sprites)
                        path0='assets/ashen/'
                        ref=obj['textures']['0']
                        buf=io.BytesIO()
                        tex.save(buf,format='PNG')
                        add(path0+'textures/item/sentinel/'+name+'.png',buf.getvalue())
                        add(path0+'models/item/sentinel/'+name+'.json',encode(obj))
                        add(path0+'items/sentinel/'+name+'.json',encode(dict(model=dict(type='minecraft:model',model=ref))))
                        data.append(dict(name=name,mesh=digest(encode(obj['elements'])),texture=digest(buf.getvalue()),cuboids=len(obj['elements'])))
                        mask=canvas.convert('L').point(lambda v:255 if v else 0)
                        sheet.paste(canvas,(172+182*(t-1),142+169*k),mask)
                        if c==0 and t==3:compare.paste(canvas,(172+182*k,142+169*r),mask)
                        if r==0 and t==1:cuts.paste(canvas,(172+182*k,142+169*c),mask)
                sheet.save(folder/(race+'_'+role.lower()+'.png'))
                print(race,role,flush=True)
                if r==0:cuts.save(folder/'classes.png')
        add('manifest.json',encode(data))
    compare.save(folder/'houses.png')
    assert len(data)==len(set(m['name'] for m in data))==1176
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(set(z.namelist()))==3529
    print(digest(path.read_bytes()),len(set((m['mesh'],m['texture']) for m in data)),max(m['cuboids'] for m in data))
if __name__=='__main__':build()
