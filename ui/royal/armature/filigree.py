"""Add tier-dependent inlay to visible rear surfaces. Preserve occupancy, normals and fallback."""
from houses import *
import shutil
dest=lab/'inlay2'
def inlay(block,p,center,h,t,front=False):
    # Winged chevron, bordered gold, then a small faceted central stone.
    a=block[::-1] if front else block
    for x in range(-16,17):
        d=abs(x)
        for dy in range(-6,10):
            y=h+dy
            m=None
            if d<=2*t+1 and 0<=dy-d//3<=2:
                m,b=(1,1+dy-d//3)
            if t>=4 and d<=(t-3)*3 and -4<=dy-d//3<=-3:
                m,b=1,dy-d//3+6
            if t>=5 and d+abs(dy-1)<=t-3:
                m,b=(1,3) if d+abs(dy-1)==t-3 else (3,2+(x<=0)+(dy==2))
            if m is None:continue
            col=a[:,y,center+x]
            nz=np.flatnonzero(col[:,3]>127)
            if len(nz) and nz[0]<24:col[nz[0],:3]=p[m,b]
def bake():
    assert sha((out/name).read_bytes())=='b1ab7824423ccb9e4a217c769dd8a26b323815b7a4821c70d6ae1a465bdc029c'
    dest.mkdir(exist_ok=True)
    for f in ('skin.zip','test.fsh','test.vsh','reel.tsv'):shutil.copyfile(out/f,dest/f)
    entries={target(r,c,t,i):(r,c,t,i) for r in range(7) for c in range(4) for t in range(2,8) for i in range(2)}
    with zipfile.ZipFile(out/name) as z,zipfile.ZipFile(dest/name,'x') as nz:
        for k in z.namelist():
            data=z.read(k)
            if k in entries:
                r,c,t,i=entries[k]
                p=pigment(r)
                a,v=unpack(data)
                normals=v[...,3].copy()
                if i:inlay(v[0],p,28,81,t)
                else:
                    if t<=3:inlay(v[0],p,25,100,t)  # The raised pauldron replaces the flat early insignia at T4.
                    inlay(v[3],p,30,34,t)
                    inlay(v[2],p,31,74,t)
                    if c==1:inlay(v[2],p,31,76,t,True)
                assert np.array_equal(normals,v[...,3])
                idx=((np.arange(512)+.5)*len(a)/256).astype(int)
                flat=a[idx[:256,None],idx]
                flat[:128,256:]=0
                base=io.BytesIO()
                Image.fromarray(flat).save(base,format='PNG')
                data=repack(a,v,base.getvalue())
            nz.writestr(zipfile.ZipInfo(k),data,zipfile.ZIP_DEFLATED,6)
    print(sha((dest/name).read_bytes()))
if __name__=='__main__':bake()
