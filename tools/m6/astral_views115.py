"""Orthographic z-buffer inspection from the saved BBMODEL and embedded atlas."""
from astral115 import folder,name,root
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import math,json,base64,io,hashlib,sys
source=(folder/(name+'.bbmodel')).read_bytes()
m=json.loads(source)
tex=np.asarray(Image.open(io.BytesIO(base64.b64decode(m['textures'][0]['source'].split(',')[1]))))
cubes=m['elements']
panels=root/'review/m4'
def geometry():
    for e in cubes:
        a,b=np.array(e['from']),np.array(e['to'])
        assert (b>a).all()
        t=math.radians(e['rotation'][2])
        mat=np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
        yield e,(a+b)/2,mat*(b-a)
def render(w,h,angle,pitch=0):
    x,y=np.meshgrid(np.arange(w),np.arange(h))
    radii=((x-w*.5)/w)**2+((y-h*.42)/h)**2
    img=np.clip(np.array([22,23,35])+np.exp(-radii[:,:,None]*6)*np.array([54,60,74]),0,255)
    img*=1-.45*np.exp(-((x-w/2)/(w*.23))**2-((y-h*.94)/(h*.019))**2)[:,:,None]
    depth=np.full((h,w),-np.inf)
    t,p=map(math.radians,(angle,pitch))
    ex=np.array([math.cos(t),0,math.sin(t)])
    ez=np.array([math.sin(t)*math.cos(p),math.sin(p),-math.cos(t)*math.cos(p)])
    cam=np.array([ex,np.cross(ez,ex),ez])
    scale=h/101
    for e,mid,axes in geometry():
        q=cam@(mid-[0,41,0])
        for face,i,j,k,sign in [('north',0,1,2,-1),('south',0,1,2,1),('west',2,1,0,-1),
                                ('east',2,1,0,1),('up',0,2,1,1),('down',0,2,1,-1)]:
            n=axes[:,k]*sign
            if n@ez<.0001:continue
            c=q+cam@n*.5
            u,v=cam@axes[:,i],cam@axes[:,j]
            extent=(abs(u)+abs(v))*.5
            x0,y0=np.maximum(0,((c-extent)[:2]*scale+[w/2,h/2]).astype(int))
            x1,y1=np.minimum([w,h],((c+extent)[:2]*scale+[w/2+2,h/2+2]).astype(int))
            if x1<=x0 or y1<=y0:continue
            r=np.s_[y0:y1,x0:x1]
            xx=(x[r]+.5-w/2)/scale-c[0]
            yy=(y[r]+.5-h/2)/scale-c[1]
            det=u[0]*v[1]-v[0]*u[1]
            s=(v[1]*xx-v[0]*yy)/det
            b=(u[0]*yy-u[1]*xx)/det
            z=c[2]+s*u[2]+b*v[2]
            mask=(np.abs(s)<=.5)&(np.abs(b)<=.5)&(z>depth[r])
            depth[r][mask]=z[mask]
            l,a,rr,bb=e['faces'][face]['uv']
            col=tex[a+np.clip(((.5-b[mask])*(bb-a)).astype(int),0,bb-a-1),
                    l+np.clip(((s[mask]+.5)*(rr-l)).astype(int),0,rr-l-1)]
            n=n/np.linalg.norm(n)
            bright=any('_'+t+'_' in e['name'] for t in ['star','ember','ice','rune'])
            gain=1.1 if bright else np.array([.49,.52,.59])+max(0,n@[-.52,.68,-.52])*np.array([.9,.82,.69])+max(0,n@[.65,.22,.72])*np.array([.35,.49,.62])
            img[r][mask]=col*gain
    return Image.fromarray(np.clip(img,0,255).astype('uint8'))
def report():
    from itertools import product
    corners=np.array(list(product([-.5,.5],repeat=3)))
    pts=np.concatenate([mid+corners@axes.T for e,mid,axes in geometry()])
    bones=[]
    refs=[]
    def visit(g):
        bones.append(g['uuid'])
        for c in g['children']:
            if isinstance(c,str):refs.append(c)
            else:visit(c)
    visit(m['outliner'][0])
    assert len(set(refs))==len(cubes)==len(refs) and set(refs)=={e['uuid'] for e in cubes}
    for a in m['animations']:assert set(a['animators'])<=set(bones)
    return dict(sha256=hashlib.sha256(source).hexdigest(),bones=len(bones),cubes=len(cubes),triangles=12*len(cubes),
                rest_dimensions_blocks=(np.ptp(pts,axis=0)/16).round(4).tolist(),clips=[a['name'] for a in m['animations']])
if __name__=='__main__':
    print(json.dumps(report()))
    sheet=Image.new('RGB',(1912,620),'#141322')
    d=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',15)
    d.text((24,16),'A E T H E R I O N',fill='#ffe2a4',font=font)
    d.text((1886,23),'ASHEN REALMS     /     ETERNAL NEXUS     +     01',fill='#b8c4db',font=small,anchor='ra')
    for i,(angle,pitch,label) in enumerate([(0,0,'FRONT'),(35,7,'THREE QUARTER'),(90,0,'SIDE'),(180,0,'BACK')]):
        sheet.paste(render(474,516,angle,pitch),(i*478,60))
        d.text((i*478+238,592),label,fill='#e4c78c',font=small,anchor='ma')
    sheet.save(panels/'aetherion115.png')
    sheet.resize((1195,388),Image.Resampling.LANCZOS).save(root/'.runtime_sandbox/preview115.png')
