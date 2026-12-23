"""Draw a printable key from original sprite definitions, not a Minecraft screenshot."""
from landmarks110 import s, folder, palette, sprites, json
from PIL import Image, ImageDraw, ImageFont

labels = {'guide':'Hướng dẫn','auctioneer':'Chợ Nexus','guild_registrar':'Bang hội','faction_envoy':'Hội đồng',
          'relic_keeper':'Biên niên sử','portal_master':'Cổng tháp','blacksmith':'Lò Rèn'}
points=json.loads((folder/'points.json').read_bytes())
pic=Image.new('RGB',(980,574),'#101721')
d=ImageDraw.Draw(pic)
def label(x,y,text,size,color,bold=False):
    font=ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',size)
    d.text((x,y),text,font=font,fill=color,anchor='lm')

def icon(name,x,y):
    for j,row in enumerate(sprites[name]):
        for i,key in enumerate(row):
            if key!='.':
                a=x+i*7
                b=y+j*7
                d.rectangle((a,b,a+6,b+6),fill='#'+palette[key])

label(38,39,'ASHEN REALMS    /    NEXUS                                     ',16,'#DDAC68',True)
label(38,85,'Bảy điểm dịch vụ',36,'#FFF0D2',True)
label(680,90,'Tọa độ  X, Z     •     Y = 100',19,'#B1C6D3')
for i,name in enumerate(labels):
    x=38+(i%2)*460
    y=130+(i//2)*98
    d.rounded_rectangle((x,y,x+438,y+86),10,fill='#203042',outline='#394D63')
    icon(name,x+13,y+12)
    label(x+100,y+43,labels[name],23,'#F3F4EF',True)
    p=points['npc_nexus_'+name]
    label(x+312,y+43,str(p['x'])+' , '+str(p['z']),21,'#F8CF8C')
label(503,451,'Cờ trắng đánh dấu vị trí cổng.',19,'#EBC688',True)
label(503,485,'Dùng /ashen tower để xem quyền qua cổng.',18,'#BBCCDA')
label(38,548,'Biểu tượng phóng lớn từ lưới 9 × 9    •    Bản thiết kế Summit110',16,'#88A3B8')
with (s.ROOT/'review/m5/legend110.png').open('xb') as out:
    pic.save(out,format='PNG')
