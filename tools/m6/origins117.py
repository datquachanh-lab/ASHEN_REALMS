"""Compose the seven selection cards from the fourteen approved Royal portrait tiles."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image, ImageDraw, ImageFont
import json, io, hashlib, random

root=Path(__file__).resolve().parents[2]
qa=root/'.runtime_sandbox'
base=qa/'m4_rest116/server/plugins/AshenRPG/AshenRoyalRegalia.zip'
pack=qa/'Regalia117b.zip'
review=root/'review/m4'
names=['Human','High Elf','Dwarf','Beastfolk','Umbrakin','Drakari','Seraphim']
pairs=[0,2,4,8,10,6,12]
colors=['#ffcb5a','#80eac2','#f1ac73','#dcc385','#d2a8ff','#ff9264','#bdeaff']
slots=[0,2,5,7,19,21,24]
def board(z, step=None):
    # GUI units. Chest origin at (24,24), first slot centre (40,50).
    img=Image.new('RGB',(896,648),'#291628')
    d=ImageDraw.Draw(img)
    def box(x,y,w,h,c):
        d.rectangle((int(x*4),int(y*4),int((x+w)*4)-1,int((y+h)*4)-1),fill=c)
    def gem(x,y,r,c):
        for radius,ink in [(r,'#321525'),(r-.7,'#e19037'),(r-1.5,c)]:
            d.polygon([(int(a*4),int(b*4)) for a,b in ((x-radius,y),(x,y-radius),(x+radius,y),(x,y+radius))],ink)
        box(x-.5,y-1,1,1,'#fffbcb')
    def text(x,y,t,size,ink,w,face='tahomabd'):
        font=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
        while font.getlength(t)>w*4:font=font.font_variant(size=font.size-1)
        a,b,c,e=d.textbbox((0,0),t,font=font)
        d.text((round(x*4-(a+c)/2),round(y*4-(b+e)/2)),t,font=font,fill=ink)
    for n,c in enumerate(['#170f19','#9e5934','#ffdb81','#6d3925','#382022','#c28b50','#f0c586']):
        box(n,n,224-2*n,162-2*n,c)
    rng=random.Random(117)
    for y in range(6,156):
        for x in range(6,218):
            k=rng.randrange(-3,4)-max(0,17-min(x,224-x,y,162-y))*2
            box(x,y,1,1,(248+k,221+k,178+k))
    for x in [6,218]:
        for y in [6,156]:gem(x,y,6,'#ffbc43')
    for x in [14,210]:
        box(x-5,4,10,17,'#56291c')
        box(x-4,4,8,16,'#52253b')
        gem(x,16,4,'#ffcc52')
        box(x-1,7,2,6,'#ffd06a')
    box(26,19,172,.5,'#ad6336')
    box(41,5,142,20,'#733a22')
    box(42,6,140,18,'#351d29')
    gem(47,15,4,'#ffd369')
    gem(177,15,4,'#ffd369')
    if step is not None:
        step(img,box,gem,text)
        return img
    text(112,15,'CHỌN CHỦNG TỘC',39,'#ffe0a0',119,'timesbd')
    text(112,32,'01  Chủng tộc     ›     02  Giới tính     ›     03  Lớp',25,'#5b2d23',182)
    for j,slot in enumerate(slots):
        x=49+18*(slot%9)+(9 if j==5 else 0)
        y=59+18*(slot//9)
        for n,c in enumerate(['#532c21','#a0612e','#ffcb74','#21192a']):
            box(x-17+n*.5,y-17+n*.5,34-n,34-n,c)
        for i in range(2):
            path='assets/ashen/textures/font/p%d_0.png'%(pairs[j]+i)
            portrait=Image.open(io.BytesIO(z.read(path))).convert('RGB')
            assert portrait.size==(176,128)
            head=portrait.crop((31,4,145,122)).resize((61,68),Image.Resampling.LANCZOS)
            img.paste(head,(x*4-61+i*61,y*4-60))
        box(x-15,y+2,30,.5,colors[j])
        text(x,y+6,names[j],21,colors[j],29)
        text(x,y+12,'Tầng '+str(j+1),17,'#fff0d7',27,'tahoma')
    gem(112,59,6,'#ffcd58')
    for x in (19,205):
        for y in (59,95):
            box(x-.25,y-12,.5,24,'#b97542')
            gem(x,y,4,'#fdbd4b')
    box(16,116,192,.5,'#b57438')
    text(112,122,'Chọn chân dung để xem nội tại và kỹ năng',22,'#552a24',182)
    box(29,130,166,21,'#6e3924')
    box(30,131,164,19,'#352130')
    box(103,131,18,18,'#bb7838')
    box(104,132,16,16,'#151324')
    text(65,140,'Chọn thẻ',25,'#ffdca2',57)
    text(159,140,'Xác nhận',25,'#ffda78',57)
    return img

def produce():
    assert hashlib.sha256(base.read_bytes()).hexdigest()=='c7d2fdd3cf108f05bfde49c49a07e89d19afdeae57e7df608ceae14da36adb29'
    with ZipFile(base) as z:
        image=board(z)
        image.save(review/'origins117.png')
        items={}
        font='assets/ashen/font/royal.json'
        spec=json.loads(z.read(font))
        for i in range(12):
            x,y=i%4*224,i//4*216
            tile=image.crop((x,y,x+224,y+216))
            data=io.BytesIO()
            tile.save(data,format='PNG')
            name='font/origins117_'+str(i)+'.png'
            items['assets/ashen/textures/'+name]=data.getvalue()
            spec['providers'].append(dict(type='bitmap',file='ashen:'+name,chars=[chr(0xed00+i)],height=54,ascent=37-y//4))
        items['assets/ashen/items/origin_slot.json']=b'{"model":{"type":"minecraft:empty"}}'
        assert not set(items).intersection(z.namelist())
        items[font]=json.dumps(spec,separators=(',',':')).encode()
        with ZipFile(pack,'x') as out:
            for n in sorted(set(z.namelist())|set(items)):
                out.writestr(ZipInfo(n),items[n] if n in items else z.read(n),compress_type=ZIP_DEFLATED,compresslevel=6)
    data=pack.read_bytes()
    print(len(data),hashlib.sha256(data).hexdigest(),hashlib.sha1(data).hexdigest())

if __name__=='__main__':produce()
