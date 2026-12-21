"""Plot the actual block palette and footpaths read from a saved Valthera survey."""
from survey_routes import *
from PIL import Image,ImageDraw,ImageFont,ImageColor

root=Path(__file__).resolve().parents[2]
data=measure(root/'.runtime_sandbox/m4_valthera_map2/play2')
ink='#35241e'
gold='#f7c465'
paper='#f9e6bf'
line='#86542e'
dark='#261b19'
aqua='#80fff1'
def color(name):
    for k,v in [('unknown','36342e'),('grass','6c874b'),('mossy','667160'),('moss','557040'),('leaves','32563b'),
        ('gilded','bf8f42'),('gold','ffcd54'),('lantern','fbd075'),('fire','ff9431'),('lava','fe7530'),
        ('blue','335593'),('red','a63932'),('green','417050'),('yellow','ffa932'),('wall','857666'),
        ('deepslate','595567'),('planks','bc854d'),('log','614429'),('spruce','975c39'),('oak','734030'),
        ('blackstone','504452'),('dirt','957044'),('gravel','a48c75'),('andesite','c4b592'),('iron','777988'),
        ('netherrack','87372c'),('stone','9c948c')]:
        if k in name:return ImageColor.getrgb('#'+v)
    return (166,139,98)

def render(tile,size):
    cells=tile.blocks
    heights=47-np.argmax((cells!=1)[::-1],axis=0)
    ids=np.take_along_axis(cells,heights[None,:,:],axis=0)[0]
    light=1+np.clip((heights-np.roll(heights,1,axis=0))*.13+(heights-np.roll(heights,1,axis=1))*.09,-.45,.3)
    for r in range(1,5):light*=np.where(np.roll(heights,(r,r),(0,1))>heights+2*r,.925,1.)
    rgb=np.array([color(k) for k in tile.names])[ids]*light[:,:,None]
    return Image.fromarray(rgb.clip(0,255).astype('uint8')).resize((size,size),Image.Resampling.NEAREST)

canvas=Image.new('RGB',(1640,1230),paper)
d=ImageDraw.Draw(canvas)
def label(x,y,s,size=22,c=ink,bold=False,align='lm',serif=False):
    name=('georgiab' if bold else 'georgia') if serif else ('segoeuib' if bold else 'segoeui')
    d.text((x,y),s,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',size),anchor=align)
d.rectangle((0,0,1640,123),fill=dark)
label(54,32,'ASHEN REALMS     /     WORLD 01     /     BẢN ĐỒ THỬ NGHIỆM',18,gold,True)
label(52,81,'Valthera',48,paper,True,serif=True)
label(1585,45,'TỪ DAWNWATCH ĐẾN ĐẤU TRƯỜNG',19,gold,True,'rm')
label(1585,84,'695 bước theo lưới khối    ·    Bắc ↑',28,paper,True,'rm')
def panel(key,x,y,size):
    tile,paths=data[key]
    d.rectangle((x-4,y-4,x+size+3,y+size+3),fill=line)
    canvas.paste(render(tile,size),(x,y))
    for name,route in paths.items():
        if name=='north':continue
        pts=[(round(x+(a-tile.x+.5)*size/tile.size),round(y+(b-tile.z+.5)*size/tile.size)) for a,_,b in route]
        c=gold if name.startswith('npc_') else aqua
        for col,width in [(dark,8),(c,4)]:d.line(pts,fill=col,width=width)
        a,b=pts[-1]
        d.ellipse((a-7,b-7,a+7,b+7),fill=c,outline=dark,width=2)
        if name.startswith('npc_'):
            left=name.endswith('quest')
            shift=-23 if left else 23
            d.ellipse((a+shift-12,b-12,a+shift+12,b+12),fill=dark)
            label(a+shift,b-1,'A' if left else 'G' if name.endswith('blacksmith') else 'V',17,'#fff7dc',True,'mm')
    return tile
label(52,165,'01   Dawnwatch',30,ink,True,serif=True)
label(552,165,'02   Fallen Guardian',30,ink,True,serif=True)
panel('city',54,208,470)
panel('sanctum',554,208,470)
label(54,708,'235 × 235 khối    /    Quảng trường và cổng nam',18)
label(554,708,'141 × 141 khối    /    Lối vào từ phía bắc',18)
d.rectangle((1060,155,1588,729),fill='#452c22')
label(1092,198,'Chỉ đường',32,paper,True)
for i,(n,info) in enumerate([('Quảng trường','95, 66, 175'),('A    Aldric','78, 66, 172'),('G    Gareth','114, 66, 171'),('V    Vance','95, 66, 220'),('Cổng nam','95, 66, 290'),('Rẽ đông','95, 66, 370'),('Rẽ nam','480, 66, 370'),('Chân dốc','480, 66, 417'),('Guardian','474, 74, 479')]):
    y=259+49*i
    d.line((1092,y-24,1556,y-24),fill='#754d35')
    label(1092,y,n,21,gold if 1<=i<=3 else aqua,True)
    label(1556,y,info,21,paper,False,'rm')
d.line((52,758,1588,758),fill=line,width=2)
label(52,798,'03   Bốn hang mini boss',29,ink,True)
label(1585,798,'Mỗi ô 53 × 53 khối   ·   Đường xanh từ chân dốc tới vị trí đủ chỗ',19,ink,False,'rm')
for i,(key,title) in enumerate([('armored_warbear','Armored Warbear'),('crimson_executioner','Crimson Executioner'),('gilded_warhound','Gilded Warhound'),('wardstone_colossus','Wardstone Colossus')]):
    x=104+i*397
    k='valthera_'+key
    panel(k,x,845,246)
    label(x+123,1121,title,22,ink,True,'mm')
    label(x+123,1150,', '.join(map(str,data[k][1][k][-1])),19,line,False,'mm')
label(820,1200,'Paper 1.21.4   ·   Nền phẳng Y65, thành gốc dịch tọa độ và địa danh V2   ·   Đọc từ bản lưu, chưa đi thử bằng client',18,line,False,'mm')
canvas.save(root/'review/m4/DAWNWATCH.png')
