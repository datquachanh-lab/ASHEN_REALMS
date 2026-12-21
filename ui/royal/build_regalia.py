"""Java 1.21.4. Build only new humanoid UVs from the approved Sentinel voxel material grid."""
from pathlib import Path
import hashlib, io, json, sys, zipfile
from PIL import Image, ImageDraw
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'art/atelier_sentinel'))
import sentinel as s
a=s.a
base=here/'AshenRoyalFoundry.zip'
assert hashlib.sha1(base.read_bytes()).hexdigest()=='96ddbcc27c53323862be476318cc2402d3f41e7b'

def png(im):
    buf=io.BytesIO()
    im.save(buf,format='PNG')
    return buf.getvalue()

def piece(r,c,t,k):
    v=s.pattern(r,c,t,k)
    tex=a.finish(v,r)
    def panel(w,h,x0,y0,x1,y1):
        im=Image.new('RGBA',(x1-x0,y1-y0))
        for x,y in v:
            if x0<=x<x1 and y0<y<=y1:
                im.putpixel((x-x0,y1-y),tex.getpixel((32+x,51-y)))
        return im.resize((w,h),Image.Resampling.NEAREST)
    return panel

def layers(r,c,t):
    outer=Image.new('RGBA',(256,128))
    legs=Image.new('RGBA',outer.size)
    colors=['#'+s for s in a.palette[r].split()]
    metal=[0,4,2,5][c]
    def band(im,x,y,w,h,m):
        draw=ImageDraw.Draw(im)
        for i in range(w):
            strength=.68+.30*(1-abs((i%16)-7.5)/7.5)+(.17 if i%16 in (4,5) else 0)
            rgb=tuple(min(255,round(b*strength)) for b in bytes.fromhex(colors[m][1:]))
            draw.line((x+i,y,x+i,y+h-1),fill=rgb)
    def edge(im,x,y,w,m=1):
        band(im,x,y,w,2,m)
        band(im,x,y+2,w,1,5)
    head,body,thigh,boot=[piece(r,c,t,k) for k in range(4)]
    # 8x8 face. Keep the eyes clear on the open variants.
    band(outer,0,32,128,11,metal)
    edge(outer,0,39,128)
    if c in (1,3):
        band(outer,32,0,64,32,metal)
        for x,w in [(0,32),(64,64)]:band(outer,x,32,w,32,metal)
    outer.alpha_composite(head(32,32,-12,9,13,38),(32,32))
    outer.paste((0,0,0,0),(37,49,59,64 if c!=3 else 55))
    for x in [0,64,96]:
        outer.alpha_composite(head(32,14,-12,19,13,34),(x,32))
    if c in (0,2):
        # Leave hair visible between the points of the circlet.
        for start in (0,32,64,96):
            for i in range(32):
                h=min(9,2+min(abs(i-15),abs(i-16),abs(i-2)+2,abs(i-29)+2))
                outer.paste((0,0,0,0),(start+i,32,start+i+1,32+h))
                outer.putpixel((start+i,32+h),tuple(bytes.fromhex(a.palette[r].split()[1]))+(255,))
    # Chest and arms, with distinct front/back and side projections.
    band(outer,80,64,64,16,metal)
    band(outer,64,80,96,48,metal)
    band(outer,64,115,96,10,4)
    edge(outer,64,124,96)
    outer.alpha_composite(body(32,48,-10,5,11,33),(80,80))
    band(outer,128,80,32,36,2)
    outer.alpha_composite(body(32,28,-12,13,13,33),(128,82))
    if r==0:
        # Human standard. A rampant lion woven onto the cloth panel, with a stepped gold hem.
        d=ImageDraw.Draw(outer)
        for x in range(30):
            bottom=119-abs(x-14)//2
            d.line((129+x,87,129+x,bottom),fill=['#1a306e','#24449b','#294eaa','#1f3981','#172960'][(x//2)%5])
            d.line((129+x,bottom,129+x,bottom+1),fill=colors[1])
        for x in (129,157):d.line((x,87,x,112),fill=colors[1],width=2)
        d.line((130,87,144,92,158,87),fill=colors[1],width=2)
        gold=colors[1]
        d.line((149,105,153,102,154,99,152,96,153,94),fill=gold,width=2)
        d.polygon([(143,93),(145,94),(147,93),(147,95),(149,98),(147,98),(149,100),(146,100),
                   (149,104),(150,107),(147,107),(145,105),(141,103),(143,100),(142,98),
                   (139,98),(139,96),(142,95)],fill=gold)
        for path in [(144,100,141,102,137,100,136,98),(144,103,139,106,136,105),
                     (149,106,148,109,151,111,148,112),(146,105,144,109,140,110,139,112)]:
            d.line(path,fill=gold,width=2)
        for x,y in [(143,95),(139,96),(145,100),(147,104),(152,96),(136,98)]:
            d.point((x,y),fill='#ffefad')
        d.point((142,96),fill='#4d311f')
    band(outer,176,64,32,16,metal)
    band(outer,160,80,64,42,5)
    for x in (160,176,192,208):
        outer.alpha_composite(body(16,26,8,16,19,35),(x,80))
        band(outer,x,106,16,13,metal)
        edge(outer,x,106,16)
        edge(outer,x,118,16)
    # Both biped legs sample the same mirrored cuboid. Boots draw on the larger shell.
    band(legs,64,114,96,14,4)
    edge(legs,64,115,96)
    band(legs,16,64,32,16,metal)
    band(legs,0,80,64,48,5)
    band(outer,32,64,16,16,5)
    band(outer,0,110,64,18,metal)
    for x in (0,16,32,48):
        legs.alpha_composite(thigh(16,38,0,5,12,32),(x,80))
        outer.alpha_composite(boot(16,20,1,5,15,30),(x,108))
    edge(outer,0,125,64,5)
    return outer,legs

def preview(board,x,y,outer,legs):
    def cut(im,u,v,w,h,dx,dy,mirror=False):
        tile=im.crop((u,v,u+w,v+h))
        if mirror:tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        board.alpha_composite(tile,(x+dx,y+dy))
    cut(outer,32,32,32,32,16,0)
    cut(outer,80,80,32,48,16,32)
    for i in [0,1]:
        cut(outer,176,80,16,48,48*i,32,i)
        cut(legs,16,80,16,48,16+16*i,80,i)
        cut(outer,16,80,16,48,16+16*i,80,i)

def build():
    board=Image.new('RGBA',(4*80,3*144),'#272937')
    out=here/'AshenRoyalRegalia.zip'
    assets={}
    for r,race in enumerate(a.races):
        for c,role in enumerate(s.roles):
            for t in range(1,8):
                key=f'sentinel/{race}_{role.lower()}_t{t}'
                outer,legs=layers(r,c,t)
                if t==1:
                    badges=root/'src/main/resources/r4_badges'
                    badges.mkdir(exist_ok=True)
                    mark=outer.crop((80,84,112,104)).resize((64,40),Image.Resampling.NEAREST)
                    for y in range(40):
                        for x in range(64):
                            if abs(x-31.5)>min(31,(40-y)*1.4+3):mark.putpixel((x,y),(0,0,0,0))
                    (badges/f'{race}_{role.lower()}.png').write_bytes(png(mark))
                if r==0 and t in [1,4,7]:preview(board,8+c*80,8+144*((t-1)//3),outer,legs)
                desc={}
                for kind,im in [('humanoid',outer),('humanoid_leggings',legs)]:
                    desc[kind]=[{'texture':'ashen:'+key}]
                    assets[f'assets/ashen/textures/entity/equipment/{kind}/{key}.png']=png(im)
                assets[f'assets/ashen/equipment/{key}.json']=json.dumps({'layers':desc},separators=(',',':')).encode()
    assert len(assets)==588
    board.resize((960,1296),Image.Resampling.NEAREST).save(here/'regalia_uv.png')
    with zipfile.ZipFile(base) as z,zipfile.ZipFile(out,'w') as dest:
        assert not assets.keys() & set(z.namelist())
        for name in sorted(z.namelist()+list(assets)):
            data=assets[name] if name in assets else z.read(name)
            dest.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for n,v in assets.items():assert z.read(n)==v
    print(hashlib.sha1(out.read_bytes()).hexdigest())
if __name__=='__main__':build()
