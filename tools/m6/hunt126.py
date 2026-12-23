"""Seven hunt pages. Slot centers use the same chest grid as Origins."""
from origins117 import board,qa,review
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import io,sys,hashlib,json,random
from PIL import Image
from atlas123 import extras,sprite

names=['VALTHERA','SYLVARIS','KHAZRUND','DRAK’GOR','NOCTHARIS','DRACONIS','AETHERION']
themes=[('#19423e','#3c7261','#e4aa58'),('#123741','#258d78','#9dd997'),
 ('#412639','#894839','#f49c48'),('#592630','#b25335','#ffb34a'),
 ('#241b46','#614693','#bf94e2'),('#451f30','#a13c38','#f77d41'),('#19325c','#457caa','#8de3e6')]

def page(f):
    dark,mid,sun=themes[f]
    def draw(img,box,gem,text):
        gold='#ffe3a2'
        ink='#562625'
        text(112,15,'BÃI SĂN   •   '+names[f],34,gold,119,'timesbd')
        box(12,27,200,30,ink)
        box(13,28,198,28,sun)
        for x in range(14,210):
            for y in range(29,56):
                box(x,y,1,1,sun if (x-112)**2+(y-40)**2<110 else mid)
            h=2+abs((x+f*4)%31-15)//2+abs(x-112)//14
            box(x,56-h,1,h,dark)
        rng=random.Random(126+f)
        for x in list(range(18,84,6))+list(range(143,207,6)):
            h=rng.randrange(7,19)
            if f in (0,1,5):
                for j in range(h):
                    w=int((j%5+j//3)*.55)
                    box(x-w,55-h+j,1+2*w,1,'#151d2b')
            else:
                box(x-2,55-h,5,h,'#1d1728')
                box(x,52-h,1,3,'#1d1728')
                for y in range(57-h,51,4):box(x,y,1,2,gold)
        box(58,34,108,15,'#e7a851')
        box(59,35,106,13,'#241827')
        text(112,41,'TẦNG '+str(f+1)+'    /    Chọn bãi theo cấp',27,gold,96)
        for x in (58,166):gem(x,41,4,sun)
        def bezel(x,y,color):
            for size,c in [(18,ink),(17,color),(15,'#23192a')]:box(x-size/2,y-size/2,size,size,c)
        text(28,68,'Bãi gần',23,ink,32)
        text(196,68,'Bãi sâu',23,ink,32)
        for j,x in enumerate([58,76,94,130,148,166]):
            tone=['#8decc0','#ffd268','#ff9575'][j//2]
            bezel(x,68,tone)
            box(x-6,62,12,12,dark)
            text(x,68,str(j+1),38,tone,13)
        gem(112,68,5,sun)
        text(62,86,'Gợi ý bãi săn  ›',25,ink,66)
        text(170,86,'‹  Đá nâng cấp',24,ink,53)
        for x in (112,130):bezel(x,86,gold)
        for i,x in enumerate([58,76,148,166]):
            bezel(x,104,'#f19558')
            for y,line in enumerate(['#.....#','#.###.#','#######','.#####.','.#.#.#.','.#####.','..#.#..']):
                for j,c in enumerate(line):
                    if c=='#':box(x-7+2*j,97+2*y,2,2,'#ffe1a2' if y<4 else '#f89b58')
        bezel(112,104,'#ffce4b')
        for x in (30,194):text(x,104,'Mini boss',22,ink,30)
        for x in (94,130):gem(x,104,4,'#f47553')
        text(37,122,'Dịch vụ',23,ink,40)
        for x in [76,94,112,130]+([148,166] if f==0 else []):bezel(x,122,gold)
        text(193 if f==0 else 176,122,'Thành',23,ink,35)
        extras()
        for x,name in zip([76,94,130,148,166],['quest','blacksmith','gatekeeper','merchant','vault'][:5 if f==0 else 3]):
            art=Image.open(io.BytesIO(sprite(name))).resize((54,54),Image.Resampling.NEAREST)
            img.paste(art,(4*x-27,461),art)
        # City lantern, Guardian star, compass and upgrade stone
        for x,y,pattern in [(112,122,['..GGGGG..','...S.S...','..GGGGG..','.GSSSSSG.','..YWWWY..','..YWWWY..','..YYYYY..','.GSSSSSG.','...GGG...']),
                (112,104,['....W....','....W....','..G.Y.G..','...GYG...','WWYYYYYWW','...GYG...','..G.Y.G..','....W....','....W....']),
                (112,86,['...WWW...','.WWSSSWW.','.WSSSRRW.','WSSSRRSSW','WSSRRRSSW','WSSWWSSSW','.WWWSSSW.','.WWSSSWW.','...WWW...']),
                (130,86,['.....PP..','....PWWP.','...PWWLP.','..PWLPLP.','.PWLPLP..','.PLPLP...','.PPLP....','..PP.....','.........'])]:
            for yy,line in enumerate(pattern):
                for xx,ch in enumerate(line):
                    if ch!='.':box(x-6.75+xx*1.5,y-6.75+yy*1.5,1.5,1.5,dict(W='#fffada',G='#bb692e',Y='#ffcb41',S='#627792',R='#ff4538',P='#8443cf',L='#d098ff')[ch])
        for x,name in zip([49,85,139,175],['Tổ đội','Ví đồ','Thưởng','Bản đồ']):
            box(x-17,132,34,16,'#8b4b26')
            box(x-16,133,32,14,dark)
            text(x,140,name,25,'#fff1c6',28)
        gem(112,140,5,sun)
    return board(None,draw)

def build():
    source=qa/'Regalia123.zip'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='1dc4d4dee9134965a0bc95f80224fddd9704fb025f65a92190e70a76648c7888'
    with ZipFile(source) as z:
        font='assets/ashen/font/royal.json'
        spec=json.loads(z.read(font))
        used={c for r in spec['providers'] for row in r.get('chars',[]) for c in row}
        add={}
        for f in range(7):
            img=page(f)
            if f==0:img.save(review/'hunt126.png')
            for i in range(12):
                x,y=i%4*224,i//4*216
                data=io.BytesIO()
                img.crop((x,y,x+224,y+216)).save(data,format='PNG')
                path=f'font/hunt126_{f}_{i}.png'
                add['assets/ashen/textures/'+path]=data.getvalue()
                glyph=chr(0xee00+f*12+i)
                assert glyph not in used
                spec['providers'].append(dict(type='bitmap',file='ashen:'+path,chars=[glyph],height=54,ascent=37-y//4))
        if '--pack' not in sys.argv:return
        assert not set(add).intersection(z.namelist())
        add[font]=json.dumps(spec,separators=(',',':')).encode()
        pack=qa/'Regalia126.zip'
        with ZipFile(pack,'x') as out:
            for k in sorted(set(z.namelist())|set(add)):
                out.writestr(ZipInfo(k),add[k] if k in add else z.read(k),compress_type=ZIP_DEFLATED,compresslevel=6)
    data=pack.read_bytes()
    print(len(data),hashlib.sha256(data).hexdigest(),hashlib.sha1(data).hexdigest())
if __name__=='__main__':build()
