"""Offline perspective check at rest. Uses the exported model, textures and transforms."""
from pathlib import Path
import math,json,zipfile,io,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def draw(archive):
    key='item/atelier/human_vanguard_greatsword_t3'
    with zipfile.ZipFile(archive) as z:
        model=json.loads(z.read('assets/ashen/models/'+key+'.json'))
        atlas=np.array(Image.open(io.BytesIO(z.read('assets/ashen/textures/'+key+'.png'))).convert('RGB'))
    return render(model,atlas).crop((480,0,1080,680))

def render(model,atlas,hand='right',transparent=False,width=1080,height=680):
    sign={'right':1,'left':-1}[hand]
    p=model['display']['firstperson_'+hand+'hand']
    x,y,w=np.radians(p['rotation'])*[1,sign,sign]
    c,s=np.cos,np.sin
    mat=np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[c(w),-s(w),0],[s(w),c(w),0],[0,0,1]])
    anchor=(np.array([.56,-.52,-.72])*16+p['translation'])*[sign,1,1]
    depth=np.full((height,width),1e6)
    canvas=np.zeros((height,width,3),np.uint8)
    canvas[:]=np.linspace([38,55,80],[84,108,126],height)[:,None]
    horizon=round(height*360/680)
    canvas[horizon:]=np.linspace([58,78,72],[23,38,40],height-horizon)[:,None]
    f=height/2/math.tan(math.radians(35))
    axes={'south':(1,-2,3),'north':(-1,-2,-3),'west':(3,-2,-1),'east':(-3,-2,1),'up':(1,3,2),'down':(1,-3,-2)}
    for e in model['elements']:
        lo=np.array(e['from']);hi=np.array(e['to'])
        for side,face in e['faces'].items():
            a,b,n=axes[side]
            pt=lo.copy()
            for i in (a,b,-n):
                if i<0:pt[-i-1]=hi[-i-1]
            origin=anchor+mat@((pt-8)*p['scale'])
            def vec(i):
                k=abs(i)-1
                return mat[:,k]*np.sign(i)*(hi[k]-lo[k])*p['scale'][k]
            u,v=vec(a),vec(b)
            normal=vec(n)/np.linalg.norm(vec(n))
            if normal@origin>=0:continue
            q=np.array([origin,origin+u,origin+v,origin+u+v])
            xy=[width/2,height/2]+q[:,:2]/-q[:,2,None]*[f,-f]
            l,t=np.maximum([0,0],np.floor(xy.min(0)).astype(int))
            r,h=np.minimum([width,height],np.ceil(xy.max(0)).astype(int))
            if r<=l or h<=t:continue
            j,i=np.mgrid[t:h,l:r]+.5
            rays=np.stack([(i-width/2)/f,(height/2-j)/f,-np.ones_like(i)],-1)
            z=(normal@origin)/(rays@normal)
            rel=rays*z[...,None]-origin
            U,V=(rel@u)/(u@u),(rel@v)/(v@v)
            D=depth[t:h,l:r]
            ok=(U>=0)&(V>=0)&(U<1)&(V<1)&(z<D)&(z>0)
            D[ok]=z[ok]
            x0,y0,x1,y1=np.array(face['uv'])*4
            color=atlas[(y0+(y1-y0)*V[ok]).astype(int),(x0+(x1-x0)*U[ok]).astype(int)]
            canvas[t:h,l:r][ok]=np.clip(color*(.86+.2*normal[1]+.06*normal[2]),0,255)
    im=Image.fromarray(canvas)
    if transparent:
        im.putalpha(Image.fromarray((depth<1e6).astype(np.uint8)*255))
        return im
    d=ImageDraw.Draw(im)
    cx,cy=width//2,height//2
    d.line((cx-9,cy,cx+9,cy),'white',2)
    d.line((cx,cy-9,cx,cy+9),'white',2)
    return im

if __name__=='__main__':
    panel=Image.new('RGB',(1204,750),'#151e29')
    d=ImageDraw.Draw(panel)
    for idx,path in enumerate(sys.argv[1:3]):
        panel.paste(draw(path),(idx*604,70))
        d.text((idx*604+24,18),['01   /   TrÆ°á»›c','02   /   Theo trá»¥c kiáº¿m Vanilla'][idx],font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',22),fill='#efcf91')
        d.text((idx*604+410,25),'OFFLINE   /   T3',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14),fill='#cddce8')
    panel.save(sys.argv[3])

