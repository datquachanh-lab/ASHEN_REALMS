"""Draw the 21 wallet previews from pixel primitives and append to the optional Sentinel archive."""
from pathlib import Path
import hashlib, json, io, zipfile
import yaml
from PIL import Image, ImageDraw, ImageFont

ui=Path(__file__).resolve().parent
root=ui.parents[1]
cfg=yaml.safe_load((root/'src/main/resources/config/items.yml').read_bytes())
gold='673414 b26027 e59735 ffce60 fff3ae'
silver='303044 515373 898caa c2cbe2 fffaff'
ramps=[
 silver,'24373a 34564b 598332 99bd49 d5f483','593c32 a47255 dcae74 ffdca3 fffbdf',
 '512635 98402e d66e48 fd9c60 ffe2ad','45314d 873b41 e07324 ffaf20 fff299',
 '472540 982632 cc4324 ff8915 fff38c','244282 2f78ac 54c9df 96fbff f3fffc',
 '1d192e 302541 513f66 8d759d dcc1dd',gold,'100d32 292059 5947a2 b480ee f6e2ff',
 gold,'282342 403372 7252a6 b683cc f4d6ff','25355b 496094 75a3c8 bfe4ff ffffff',
 '37266b 5f47b1 8269e7 e590ff fffaff']
jewels=[silver,'162659 1347a4 1971ed 57baff c9faff','083844 036055 09b98d 55fbb6 dcffe0',
 '362058 7132b2 a965e6 e995ff fff4ff','172343 174462 218699 29e5e1 d5fffb',
 '4e162d 931642 e63439 ff704e ffe99d',gold]
def draw(n):
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    def colors(s):return ['#'+x for x in s.split()]
    a=colors((ramps+jewels)[n])
    g=colors(gold)
    b=colors(silver)
    dark='#1e131e'
    def shape(p,c,edge=None):d.polygon(p,fill=c,outline=edge)
    def line(p,c,w=1):d.line(p,c,width=w)
    def star(x,y,w):
        line((x-w,y,x+w,y),a[4])
        line((x,y-w,x,y+w),a[4])
        d.rectangle((x-1,y-1,x+1,y+1),'#fffbe6')
    def rock(x,y,s):
        def pt(i,j):return x+round(i*s),y+round(j*s)
        p=[pt(i,j) for i,j in [(-9,1),(-6,-6),(2,-9),(8,-5),(10,4),(3,9),(-5,8)]]
        for i,v in enumerate(p):shape([v,p[(i+1)%7],pt(1,-2)],a[[2,4,3,2,0,1,1][i]])
        line(p+[p[0]],dark)
        line([p[0],pt(1,-2),p[3]],a[3])
    def crystal(x,y,dx,h,w):
        tip=(x+dx,y-h);base=(x,y)
        p=[tip,(x+dx+w,y-h+6),(x+w,y-4),base,(x-w,y-3),(x+dx-w,y-h+7)]
        shape(p,a[1])
        shape([tip,p[5],p[4],base,(x+dx,y-h+9)],a[3])
        shape([p[5],tip,(x+dx,y-h+9)],a[4])
        shape([tip,p[1],(x+dx,y-h+9)],a[2])
        line([tip,p[1],p[2],base,p[4],p[5],tip],a[0])
    def ingot(x,y):
        p=[(x,y+7),(x+13,y),(x+20,y+3),(x+21,y+9),(x+7,y+16),(x-1,y+13)]
        shape(p,a[1],dark)
        shape([p[0],p[1],p[2],(x+7,y+10)],a[3],a[4])
        shape([p[0],(x+7,y+10),p[4],p[5]],a[2],a[0])
        line((x+8,y+11,x+19,y+5),a[2])
        line((x+6,y+6,x+12,y+7),a[4])
    if n==0:
        crystal(9,26,-3,17,4);crystal(17,28,3,25,6)
        line((11,24,18,19,19,21,24,18),a[0]);star(15,12,2)
    elif n==1:
        rock(15,17,1.28)
        for x,y in [(6,11),(9,13),(12,10),(15,9),(18,7),(23,11),(7,17),(21,22)]:
            d.rectangle((x,y,x+3,y+3),a[1]);line((x,y,x+2,y-1,x+3,y),a[3])
        line((17,14,14,18,17,19,15,25),dark)
    elif n==2:
        line((8,25,23,8),a[1],8);line((7,24,22,7),a[3],5)
        for x,y in [(6,22),(11,26),(20,6),(25,10)]:
            d.ellipse((x-4,y-4,x+3,y+3),a[2],a[0])
            d.ellipse((x-3,y-3,x+2,y+1),a[3]);line((x-2,y-2,x,y-2),a[4])
        line((13,14,17,15,15,17,19,18),a[0])
    elif n in [3,10,12]:
        if n!=3:ingot(4,12)
        ingot(6,4 if n!=3 else 8)
        if n==3:
            for x,y in [(8,17),(10,18),(21,18),(23,16)]:d.rectangle((x,y,x+1,y+1),'#55c2ab')
        if n==10:
            d.ellipse((11,13,24,26),g[3],g[0]);d.ellipse((13,15,22,24),g[1],g[4]);star(18,20,3)
        if n==12:star(17,10,4)
    elif n==4:
        shape([(5,18),(15,3),(17,3),(27,19),(21,27),(10,27)],a[2],a[0])
        d.ellipse((5,10,26,28),a[2],a[0]);d.ellipse((8,10,22,24),a[3])
        line((10,17,15,10),a[4],3);d.ellipse((17,18,20,21),a[1],a[4])
    elif n==5:
        shape([(4,21),(5,9),(10,15),(15,2),(19,14),(25,8),(26,21)],a[2],a[0])
        rock(15,20,1.0)
        shape([(13,10),(18,18),(20,15),(21,22),(14,25),(10,21)],a[3]);line((15,17,17,22,14,22),a[4],2)
    elif n==6:
        crystal(12,26,-6,17,4);crystal(20,27,6,19,4);crystal(16,29,0,27,5);star(13,11,2)
    elif n==7:
        for j in (6,0):
            shape([(4,10+j),(18,4+j),(28,10+j),(27,16+j),(14,23+j),(3,17+j)],a[0],dark)
            shape([(4,10+j),(18,4+j),(28,10+j),(14,18+j)],a[1],a[3])
            line((9,9+j,16,11+j,13,14+j,19,15+j),'#ad65df')
    elif n==8:
        for j in (0,5,10,15):
            d.ellipse((5,3+j,26,13+j),a[1],a[0],2)
            d.ellipse((8,5+j,23,9+j),dark,a[3])
            line((8,10+j,14,12+j,18,12+j),a[4])
        shape([(18,4),(10,18),(15,18),(12,27),(23,13),(17,13),(21,4)],'#92ecff','#304981')
    elif n==9:
        for j in range(5):
            d.ellipse((4+2*j,4+j,27-j*3,27-3*j),a[j])
        line((9,23,17,24,22,21),'#5addef');star(12,10,3)
    elif n==11:
        for j in (6,1):
            shape([(4,10+j),(13,3+j),(26,8+j),(28,15+j),(16,22+j),(4,17+j)],a[1],a[0])
            line((5,12+j,16,17+j,26,10+j),a[3],3)
            line((5,14+j,16,19+j,26,12+j),g[3])
        line((10,6,18,11,19,24),a[4],2);star(22,7,2)
    elif n==13:
        for side in (-1,1):
            shape([(16,29),(16+side*11,16),(16+side*10,7),(16+side*5,5),(16,10)],a[2],g[2])
            line((16,27,16+side*8,15,16+side*5,9,16,13),a[3],2)
        star(16,15,4)
    else:
        t=n-13
        for side in (-1,1):
            def p(x,y):return (16+side*x,y)
            if t>=3:shape([p(5,18),p(13,10),p(11,20),p(5,23)],g[2],g[0])
            if t>=5:line([p(6,13),p(12,5),p(11,13)],g[3],2)
            if t==7:line([p(4,10),p(8,2),p(8,8)],g[4],2)
            shape([p(0,3),p(9,11),p(8,21),p(0,29)],g[2] if t>1 else b[1])
            shape([p(0,5),p(7,12),p(6,20),p(0,27)],a[1] if side==1 else a[3])
            shape([p(0,5),p(7,12),p(0,10)],a[3] if side==1 else a[4])
            shape([p(0,27),p(6,20),p(0,22)],a[0] if side==1 else a[2])
        shape([(16,10),(22,13),(20,20),(16,22),(12,20),(10,13)],a[0])
        digits=['010110010010111','111001111100111','111001111001111','101101111001001',
                '111100111001111','111100111101111','111001010010010']
        for j,lit in enumerate(digits[t-1]):
            if lit=='1':d.point((15+j%3,14+j//3),a[4])
        star(12,9,2)
    return im

def build():
    base=ui/'AshenRoyalSentinel.zip'
    assert hashlib.sha1(base.read_bytes()).hexdigest()=='3710097ef7e63ca778a5396db641de79de9e954c'
    with zipfile.ZipFile(base) as z:files={p:z.read(p) for p in z.namelist()}
    sheet=Image.new('RGB',(1260,604),'#131824')
    pen=ImageDraw.Draw(sheet)
    font=lambda size:ImageFont.truetype('C:/Windows/Fonts/constanb.ttf',size)
    pen.text((30,16),'ASHEN REALMS     /     LÒ RÈN     •     NGUYÊN LIỆU VÀ ĐÁ NÂNG CẤP',font=font(24),fill='#ffe5ad')
    pen.line((30,61,1230,61),fill='#cb8e42',width=2)
    def add(path,value):
        assert path not in files
        files[path]=value if isinstance(value,bytes) else json.dumps(value,separators=(',',':')).encode()
    images=set()
    for n,v in enumerate(cfg['materials']+cfg['stones']):
        item=v['asset']['model-key']
        key=item.split(':')[1]
        assert item==('ashen:mat/floor_%02d'%(n+1) if n<14 else 'ashen:stone/t%d'%(n-13))
        image=draw(n)
        assert image.getbbox() and image.tobytes() not in images
        images.add(image.tobytes())
        out=io.BytesIO()
        image.save(out,format='PNG')
        ref='ashen:item/'+key
        add('assets/ashen/items/'+key+'.json',dict(model=dict(type='minecraft:model',model=ref)))
        add('assets/ashen/models/item/'+key+'.json',dict(parent='minecraft:item/generated',textures=dict(layer0=ref)))
        add('assets/ashen/textures/item/'+key+'.png',out.getvalue())
        x=111+(n//2 if n<14 else n-14)*173
        y=146+(n%2 if n<14 else 2)*173
        pen.rounded_rectangle((x-83,y-69,x+83,y+92),9,fill='#282c3a',outline='#594941')
        sprite=image.resize((128,128),Image.Resampling.NEAREST)
        sheet.paste(sprite,(x-64,y-64),sprite)
        label=v['display-name'] if n<14 else 'Đá '+v['tier']
        pen.text((x,y+73),label,font=font(14),anchor='mm',fill='#ffe3b8')
    assert len(images)==21
    sheet.save(ui/'smith_supplies.png')
    output=ui/'AshenRoyalFoundry.zip'
    files['pack.mcmeta']=json.dumps(dict(pack=dict(pack_format=46,description='Ashen Realms / Royal Foundry / 1.21.4'))).encode()
    with zipfile.ZipFile(output,'w') as z:
        for p in sorted(files):z.writestr(zipfile.ZipInfo(p),files[p],compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(output) as z, zipfile.ZipFile(base) as parent:
        assert z.testzip() is None and len(z.namelist())==len(parent.namelist())+63
        assert all(z.read(f)==parent.read(f) for f in parent.namelist() if f!='pack.mcmeta')
    print(hashlib.sha1(output.read_bytes()).hexdigest())
if __name__=='__main__':build()
