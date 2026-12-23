"""Build the original Eternal Nexus raid effigy. No source models are imported."""
from pathlib import Path
from PIL import Image
import math, uuid, random, base64, io, json

root=Path(__file__).resolve().parents[2]
folder=root/'asset_workspace/eternal_nexus'
name='eternal_aetherion'
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ashen/eternal/'+s))

ramps={
    'void':'08081a 12112b 211c41 30264c 443663',
    'plate':'101429 202540 354067 596693 9aafce',
    'bone':'6f5572 a696ad dad1c7 f8efdc fffff6',
    'gold':'673237 a85b34 de933d ffc85e fff2b8',
    'bronze':'382039 653449 9a5251 c87d4d ffc271',
    'silk':'1c103d 392061 5b3196 8052ce b084ed',
    'ember':'8a3327 ed722e ffb537 ffe784 fffff0',
    'ice':'174779 258ac0 4ce6e6 a6ffff ffffff',
    'rune':'351c64 672cbe ac62ff e9aaff fff3ff',
    'star':'ffe9ab fff6cd fffff2 ffffff ffffff'
}
def atlas():
    img=Image.new('RGB',(256,256))
    rand=random.Random(504)
    for i,(mat,ramp) in enumerate(ramps.items()):
        colors=[bytes.fromhex(x) for x in ramp.split()]
        for variant in range(8):
            ox,oy=(i%4)*64+(variant%2)*32,(i//4)*64+(variant//2)*16
            for v in range(16):
                for u in range(32):
                    a=(u+v//2+variant*5)%32
                    level=2+int(a<6)-int(19<=a<28)-int(v>12)
                    if mat=='silk':level=1+(u//4%3)-int(v>11)
                    if mat in ('rune','ember','ice','star'):level=2+int(v<6)+int(a<5)
                    if rand.random()<.047:level+=rand.choice((-1,1))
                    if u==0 or v==0:level=4 if variant%2==0 else 3
                    elif u==31 or v==15:level=0
                    elif v==14:level=1
                    img.putpixel((ox+u,oy+v),tuple(colors[max(0,min(4,level))]))
    return img

def build():
    elements=[]
    groups={}
    def group(label,origin,parent='root'):
        g=dict(name=label,origin=origin,uuid=uid(label),children=[],export=True,visibility=True,color=0)
        if groups:groups[parent]['children'].append(g)
        groups[label]=g
    group('root',[0,0,0])
    group('mantle',[0,40,0])
    group('mask',[0,52,0],'mantle')
    group('orbit',[0,49,10])
    group('heart',[0,43,-10],'mantle')
    def box(g,m,x,y,z,w,h,d,angle=0):
        i=len(elements)
        k=list(ramps).index(m)
        u=(k%4)*64+(i%2)*32
        v=(k//4)*64+(i//2%4)*16
        faces={side:dict(uv=[u,v,u+32,v+16],texture=0) for side in ['north','south','west','east','up','down']}
        pos=[x,y,z]
        a=[n-t/2 for n,t in zip(pos,(w,h,d))]
        b=[n+t/2 for n,t in zip(pos,(w,h,d))]
        cube=dict(name=f'{g}_{m}_{i}',uuid=uid('part'+str(i)),type='cube',box_uv=False,autouv=0,
                  origin=pos,faces=faces,rotation=[0,0,angle])
        cube.update({'from':a,'to':b})
        elements.append(cube)
        groups[g]['children'].append(cube['uuid'])
    def gem(g,x,y,z,n,c):
        box(g,'bronze',x,y,z,n+1,n+1,2,45)
        box(g,'gold',x,y,z-1,n,n,1,45)
        box(g,c,x,y,z-2,n*.625,n*.625,1.5,45)
        box(g,'star',x,y+.5,z-3,1,n*.5,1)
    # Fractured clockwork aureole. Six floating seal stones remember the six captors.
    for i in range(24):
        t=math.radians(15*i)
        if i%4==2:
            x,y=round(31*math.sin(t)*2)/2,round((49+31*math.cos(t))*2)/2
            gem('orbit',x,y,10,6,'ice' if i%8==2 else 'rune')
            continue
        for radius,w,h,z,m in [(31,8,3,12,'bronze'),(31,7.5,1.5,10,'gold'),(28,7,1,11,'ember')]:
            x=round(radius*math.sin(t)*2)/2
            y=round((49+radius*math.cos(t))*2)/2
            box('orbit',m,x,y,z,w,h,1.5,-15*i)
    # Long split vestments and an articulated cuirass.
    box('mantle','void',0,33,0,14,29,10)
    box('mantle','silk',0,19,2,19,24,12)
    box('mantle','plate',0,43,0,22,16,13)
    box('mantle','gold',0,30,0,19,3,14)
    box('mantle','bronze',0,28,0,18,2,13)
    box('mantle','void',0,18,-6,10,19,3)
    box('mantle','gold',0,17,-8,1,19,1)
    box('mantle','gold',0,7,-6,7,7,2,45)
    box('mantle','plate',0,8,-7.5,6,6,2,45)
    gem('mantle',0,29,-8,5,'ice')
    box('mantle','void',0,54,0,9,10,9)
    box('mask','void',0,60,0,14,14,12)
    box('mask','gold',0,66,-1,16,3,13)
    box('mask','gold',0,65,6.5,14,1,1)
    box('mask','bronze',0,60,6.5,2,10,1)
    box('mask','ice',0,60,7.5,1,4,1,45)
    # Reverse of the seal: an inlaid compass running down the backplate.
    box('mantle','void',0,42,7.5,11,11,1,45)
    box('mantle','gold',0,42,8.5,8,8,1,45)
    box('mantle','plate',0,42,9.5,6,6,1,45)
    box('mantle','ice',0,42,10.5,3,3,1,45)
    box('mantle','gold',0,34,8,1,6,1)
    box('mantle','bronze',0,21,8.5,5,17,1)
    box('mantle','gold',0,20,9.5,1,16,1)
    box('mantle','ice',0,20,10.5,3,3,1,45)
    box('mask','bone',0,60,-7,3,10,2)
    box('mask','gold',0,54,-7,2,6,2)
    gem('mask',0,67,-8,5,'ice')
    for s in (-1,1):
        arm='dawn' if s<0 else 'dusk'
        group(arm,[s*14,47,0],'mantle')
        group('shard_'+arm,[s*23,38,6])
        box('mantle','gold',s*8,47,7,8,1,1,s*24)
        box('mantle','bronze',s*8,38,7,7,2,1,-s*24)
        box('mask','plate',s*5,59,6.5,3,9,1,s*12)
        box('mask','gold',s*6,57,7.5,1,6,1,s*12)
        for j in range(3):
            box('shard_'+arm,'bronze',s*(26+j*6),34+j*4,8.5,2,16-j*3,1,-s*22.5)
        for j in range(3):
            x=s*(9+4*j)
            box('mantle','void',x,17+j*2,5+j,6,28-2*j,4,s*(9+j*5))
            box('mantle','silk',x,16+j*2,2+j,5,25-2*j,3,s*(9+j*5))
            box('mantle','gold',x+s*1.5,9+2*j,-.5+j,1,10,1,s*(9+j*5))
            box('mantle','plate',s*(5+j),34+4*j,-6-j*.5,10,5,3,s*22.5)
            box('mantle','gold',s*(5+j),32.5+4*j,-8-j*.5,10,1,1,s*22.5)
        box('mantle','bone',s*6,48,-7,12,4,4,s*22.5)
        box('mantle','gold',s*6,46,-9.5,12,1,1,s*22.5)
        box('mantle','plate',s*9,21,-5,6,16,4,s*12)
        box('mantle','gold',s*8,20,-7.5,1.5,15,1,s*12)
        box('mantle','gold',s*7,30,-8,2,5,2)
        # Split crown horns, porcelain cheeks and luminous slit.
        box('mask','bone',s*5,63,-6.5,7,4,3,s*17)
        box('mask','ice',s*4,60,-6.5,4,1,1,s*12)
        box('mask','bone',s*5,56,-6,4,6,3,-s*20)
        box('mask','gold',s*7,59,-4,2,10,4,-s*13)
        box('mask','bronze',s*8,67,0,4,10,6,-s*25)
        box('mask','gold',s*10,71,-1,3,10,4,-s*16)
        box('mask','ember',s*11.5,76,-1,1.5,5,2)
        box('mask','void',s*5,69,0,3,8,4,-s*8)
        box('mask','gold',s*5.5,73,0,2,4,3)
        # Layered pauldrons and gauntlets.
        box(arm,'void',s*16,40,0,7,19,8,s*10)
        for j in range(3):
            x=s*(14+j*2)
            box(arm,'plate',x,50-j*3,0,11,5,13,-s*17)
            box(arm,'gold',x,48-j*3,-.5,12,1.5,14,-s*17)
        box(arm,'bone',s*15,52,0,11,3,12,-s*17)
        box(arm,'gold',s*14,54,0,2,9,8,-s*24)
        gem(arm,s*16,48,-8,5,'rune')
        box(arm,'bronze',s*19,34,-2,8,4,10)
        box(arm,'gold',s*19,36,-2,9,2,11)
        box(arm,'plate',s*20,30,-4,7,9,9)
        box(arm,'gold',s*20,26,-4,8,2,10)
        box(arm,'void',s*20,23,-6,6,5,7)
        for j in range(3):
            box(arm,'bone',s*(18+2*j),22,-10,1.5,5,2)
        # Outer blades of the shattered seal.
        for j in range(3):
            x=s*(26+j*6)
            y=34+j*4
            g='shard_'+arm
            box(g,'void',x,y,6,5,21-j*3,4,-s*22.5)
            box(g,'gold',x,y,3,4,17-j*3,2,-s*22.5)
            box(g,'ice' if s<0 else 'rune',x,y,1.5,2,13-j*3,1,-s*22.5)
    box('mask','gold',0,71,-3,3,12,4)
    box('mask','ember',0,78,-3,2,6,2)
    gem('heart',0,43,-11,10,'rune')
    # Asymmetric staff, luminous crescent and suspended ember.
    group('sceptre',[-20,23,-12],'dawn')
    box('sceptre','bronze',-20,27,-12,2,49,2)
    box('sceptre','gold',-20,26,-13,1,48,1)
    for y in [6,16,30,46,49]:
        box('sceptre','gold',-20,y,-12,4,2,4)
    for s in (-1,1):
        box('sceptre','gold',-20+s*3,53,-12,3,10,3,-s*35)
        box('sceptre','bone',-20+s*6,60,-12,2,9,3,s*10)
    gem('sceptre',-20,60,-12,5,'ember')
    anim=[]
    def clip(label,length,tracks):
        a=dict(name=label,uuid=uid(label),loop='loop' if label=='idle' else 'once',length=length,
               override=False,snapping=20,animators={})
        for g,ch,keys in tracks:
            frames=[]
            for j,vec in enumerate(keys):
                frames.append(dict(uuid=uid(f'{label}/{g}/{j}'),channel=ch,time=length*j/(len(keys)-1),
                    interpolation='linear',data_points=[dict(zip('xyz',map(str,vec)))]))
            a['animators'][uid(g)]=dict(name=g,type='bone',keyframes=frames)
        anim.append(a)
    zero=[0,0,0]
    clip('idle',4,[('mantle','position',[zero,[0,1.5,0],zero]),('orbit','rotation',[[0,0,-4],[0,0,4],[0,0,-4]]),
                   ('shard_dawn','position',[zero,[0,2,0],zero]),('shard_dusk','position',[[0,2,0],zero,[0,2,0]])])
    for label,angle in [('mark',12),('cross',24),('pulse',32),('eclipse',42)]:
        clip(label,1.2,[('dusk','rotation',[zero,[-angle,0,angle/2],[-angle*1.5,0,0],zero]),
                        ('dawn','rotation',[zero,[-8,0,-10],[-12,0,0],zero]),
                        ('heart','rotation',[zero,[0,0,45],[0,0,90]])])
    png=io.BytesIO()
    atlas().save(png,format='PNG')
    tex=dict(name=name+'.png',id='0',uuid=uid('skin'),width=256,height=256,uv_width=256,uv_height=256,
             internal=True,visible=True,use_as_default=True,source='data:image/png;base64,'+base64.b64encode(png.getvalue()).decode())
    return dict(meta=dict(format_version='4.10',model_format='bedrock',box_uv=False),name=name,model_identifier=name,
                resolution=dict(width=256,height=256),textures=[tex],elements=elements,outliner=[groups['root']],animations=anim)

if __name__=='__main__':
    folder.mkdir(parents=True,exist_ok=True)
    m=build()
    with (folder/(name+'.bbmodel')).open('x',encoding='utf8') as f:json.dump(m,f,separators=(',',':'))
    print(len(m['elements']))
