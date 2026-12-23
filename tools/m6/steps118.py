"""Build gender and class panels with the existing portrait atlas and class glyphs."""
from origins117 import board, names, colors, pairs, qa, review
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image
import io, json, hashlib, sys

source=qa/'Regalia117b.zip'
pack=qa/'Regalia118.zip'
roles=[('Vanguard','Tiền tuyến','STR · VIT · DEF','shield_bash','heavy_strike','iron_wall'),
       ('Arcanist','Pháp thuật','INT · WIS','arcane_bolt','flame_burst','frost_nova'),
       ('Ranger','Tầm xa','DEX · AGI · CRIT','precise_shot','rapid_volley','hunter_trap'),
       ('Warden','Hỗ trợ','WIS · VIT · RES','healing_light','sacred_shield','purifying_wave')]


def render(z,page):
    def tile(path):
        return Image.open(io.BytesIO(z.read('assets/ashen/textures/'+path+'.png'))).convert('RGBA')
    def draw(img,box,gem,text):
        def frame(x,w,color):
            for i,tone in enumerate(['#481e29','#a36438',color,'#231929']):
                box(x-w/2+i*.5,42+i*.5,w-i,70-i,tone)
        def icon(path,x,y,size):
            art=tile('item/'+path)
            art=art.resize((4*size,4*size),Image.Resampling.NEAREST)
            img.paste(art,(int(x*4-2*size),int(y*4-2*size)),art)
        if page<7:
            text(112,15,'CHỌN GIỚI TÍNH',39,'#ffe0a0',119,'timesbd')
            text(112,32,'02   •   '+names[page]+'    /    Tầng '+str(page+1),27,'#592633',164)
            for i,x in enumerate((76,148)):
                frame(x,52,colors[page])
                p='font/p'+str(pairs[page]+i)+'_'
                img.paste(tile(p+'0').crop((1,1,175,128)),(4*x-87,179))
                img.paste(tile(p+'1').crop((1,0,175,105)),(4*x-87,306))
                text(x,106,('Nam','Nữ')[i],24,colors[page],38)
            hint='Giới tính chỉ thay đổi ngoại hình'
        else:
            text(112,15,'CHỌN LỚP',40,'#ffe0a0',119,'timesbd')
            text(112,32,'03   •   Phong cách chiến đấu',26,'#592633',165)
            for i,x in enumerate((49,85,139,175)):
                label,role,stats,*skills=roles[i]
                accent=['#ffcc6a','#c9a2ff','#a5f09f','#8feaff'][i]
                frame(x,34,accent)
                icon('basic_'+label.lower(),x,58,24)
                text(x,75,label,22,accent,30)
                text(x,83,role,19,'#fff5da',30)
                text(x,90,stats,15,'#ebceb5',30,'tahoma')
                box(x-13,94,26,.5,accent)
                for j,k in enumerate(skills):icon(k,x+9*(j-1),102,8)
            hint='Rê chuột để so sánh vai trò và kỹ năng'
        for x in (19,112,205):
            box(x-.25,49,.5,56,'#b77637')
            for y in (49,105):gem(x,y,2,'#ffbb51')
            gem(x,77,5,'#ffdf73')
        box(16,116,192,.5,'#b57438')
        text(112,122,hint,22,'#552a24',182)
        box(29,130,166,21,'#6e3924')
        box(30,131,164,19,'#352130')
        box(103,131,18,18,'#bb7838')
        box(104,132,16,16,'#151324')
        text(65,140,'Chọn thẻ',25,'#ffdca2',57)
        text(159,140,'Xác nhận',25,'#ffda78',57)
    return board(z,draw)


def build(create):
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='6fc47b47226823e856203473f5cdb9c3a049907be0e49f83fde678ef34146809'
    with ZipFile(source) as z:
        font='assets/ashen/font/royal.json'
        spec=json.loads(z.read(font))
        assert board(z).tobytes()==Image.open(review/'origins117.png').tobytes()
        used={c for r in spec['providers'] for row in r.get('chars',[]) for c in row}
        add={}
        sheet=Image.new('RGB',(1792,2592))
        for page in range(8):
            img=render(z,page)
            sheet.paste(img,(896*(page%2),648*(page//2)))
            for i in range(12):
                x,y=i%4*224,i//4*216
                data=io.BytesIO()
                img.crop((x,y,x+224,y+216)).save(data,format='PNG')
                path=f'font/step118_{page}_{i}.png'
                add['assets/ashen/textures/'+path]=data.getvalue()
                glyph=chr(0xed10+page*12+i)
                assert glyph not in used
                spec['providers'].append(dict(type='bitmap',file='ashen:'+path,chars=[glyph],height=54,ascent=37-y//4))
        sheet.save(review/'steps118.png')
        sheet.resize((896,1296),Image.Resampling.LANCZOS).save(qa/'tiles118.png')
        if not create:return
        assert not set(add).intersection(z.namelist())
        add[font]=json.dumps(spec,separators=(',',':')).encode()
        with ZipFile(pack,'x') as out:
            for k in sorted(set(z.namelist())|set(add)):
                out.writestr(ZipInfo(k),add[k] if k in add else z.read(k),compress_type=ZIP_DEFLATED,compresslevel=6)
    data=pack.read_bytes()
    print(len(data),hashlib.sha256(data).hexdigest(),hashlib.sha1(data).hexdigest())


if __name__=='__main__':build(sys.argv[1:]==['--pack'])
