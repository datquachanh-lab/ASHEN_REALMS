"""Illustrate the offline layout using the stopped probe's actual Dawnwatch blocks."""
import sys, math, io
from PIL import Image,ImageDraw,ImageFont
from atlas123 import s,server,dest,review,rim,yaml
sys.path.insert(0,str(s.ROOT/'tools/m4'))
from portal_check import read_chunk,block

world='floor_01_valthera'
chunks={}
def top(x,z):
    c=x//16,z//16
    if c not in chunks:chunks[c]=read_chunk(server/world,*c)
    for y in range(126,30,-1):
        name=block(chunks[c],x,y,z).split(':')[1]
        if name not in ('air','cave_air','void_air','light','barrier'): return y,name
    raise ValueError((x,z))

colors={'leaves':'346955','grass':'659152','moss':'789c59','water':'39779f','copper':'3f918a',
        'dark_oak':'694236','spruce':'84553d','oak':'c79053','lantern':'ffce62','gold':'ffcb61',
        'deepslate':'484456','stone':'969091','andesite':'948787','dirt':'b38457','gravel':'b5a99f',
        'white':'f0e3c7','red':'ae4339','brick':'a45745','wood':'946344','blue':'345ea1'}
points=yaml.safe_load((dest/'config.yml').read_bytes())['static-markers']
strip=Image.open(io.BytesIO(rim()))
def icon(name):
    return Image.open(server/'plugins/NMinimap/markers'/(name+'.png')).convert('RGBA')
def atlas(cx,cz):
    im=Image.new('RGBA',(144,144))
    for z in range(-32,32):
        for x in range(-32,32):
            y,key=top(cx+x,cz+z)
            base=next((v for k,v in colors.items() if k in key),'93877d')
            light=1+max(-.3,min(.22,.15*(y-top(cx+x,cz+z-1)[0])))
            im.paste(tuple(min(255,int(i*light)) for i in bytes.fromhex(base)),(72+x*2,72+z*2,74+x*2,74+z*2))
    for p in points.values():
        if p['world']!=world:continue
        dx,dz=2*(p['x']-cx),2*(p['z']-cz)
        if math.hypot(dx,dz)<59:im.alpha_composite(icon(p['icon']),(68+dx,68+dz))
    im.alpha_composite(icon('player'),(68,68))
    for j in range(144):
        for i in range(144):
            x,y=i-71.5,j-71.5
            r=math.hypot(x,y)
            if r>=69:im.putpixel((i,j),(0,0,0,0))
            elif r>=63:im.putpixel((i,j),strip.getpixel((int(200+200*math.atan2(-x,y)/math.pi)%400,int(69-r))))
    return im.resize((432,432),Image.Resampling.NEAREST)
canvas=Image.new('RGB',(1040,628),'#101924')
draw=ImageDraw.Draw(canvas)
def text(x,y,label,size,c='#f9ebcf',font='arialbd'):
    draw.text((x,y),label,font=ImageFont.truetype(font+'.ttf',size),fill=c,anchor='mm')
gold='#ffca73'
text(520,36,'DAWNWATCH    /    VALTHERA',25,gold)
for x,z,label in [(260,175,'Quảng trường'),(780,203,'Đường về Nexus')]:
    view=atlas(95,z)
    canvas.paste(view,(x-216,58),view)
    text(x,510,label,21)
draw.line((45,539,995,539),'#5f5144')
for i,(name,title) in enumerate([('quest','Nhiệm vụ'),('blacksmith','Lò rèn'),('merchant','Thương nhân'),('vault','Kho'),('gatekeeper','Giữ cổng'),('white_banner','Cổng')]):
    x=100+168*i
    glyph=icon('ashen_'+name if i<5 else name).resize((36,36),Image.Resampling.NEAREST)
    canvas.paste(glyph,(x-18,549),glyph)
    text(x,603,title,17,gold)
canvas.save(review/'atlas123-preview.png')
