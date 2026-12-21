"""V5. Sparse, reversible, block-checked edits to the V4 summit routes."""
from heritage_zip import *
import trail_drake,trail_seraph,summit_trail
from clearance import load
from sylvaris import source
from collections import Counter
import tempfile
def layer(n,preview=False):
    sky=n==7
    prefix='sky' if sky else 'draco'
    folder=Path('.runtime_sandbox')/(prefix+'world04')
    (x,y,z),v,p=load(folder)
    d=source(n)
    air=d['city'][1]
    keep={(i,j):(h,k,m) for j,l,r,h,k,m in d['cross_sections'] for i in range(l,r+1)}
    delta={}
    def setat(i,h,j,m):
        assert 42<=h<160
        if (i,j) in keep:
            a,b,c=keep[i,j]
            assert h>=a+b or h<a-1 or h==a-1 and c in (0,1),(i,h,j,m,keep[i,j])
        assert all(max(abs(i-g['x']),abs(j-g['z']))>g['extent'] for g in d['grades'])
        delta[i,h,j]=m
    sites=[]
    for road,seg,at,kind in [(18,5 if sky else 4,327 if not sky else 530,1),
                              (18,5 if sky else 6,613,2),(18,5 if sky else 6,752,0),
                              (17 if sky else 16,0,-558,1),(26 if sky else 25,0,-408 if sky else -493,2)]:

        (a,b),(u,w)=d['roads_xz'][road][seg:seg+2]
        face=1 if w>b else -1
        assert min(b,w)<at<max(b,w)
        def center(j):return round(a+(u-a)*(j-b)/(w-b))
        sites.append([center(at),air,at,kind])
        def put(r,h,f,m):
            j=at+f*face
            i=center(j)+r*face
            if 0<=h<3 and (i,j) in keep:return
            setat(i,air+h,j,m)
        gold='gold_block' if sky else 'waxed_cut_copper'
        light='sea_lantern' if sky else 'shroomlight'
        fill='smooth_quartz' if sky else 'polished_blackstone_bricks'
        line='lapis_block' if sky else 'red_nether_bricks'
        for f in range(-30,31):
            width=max(6,min(13,19-abs(f)))
            for r in range(-width,width+1):
                t=abs(r)
                if t>=5:
                    for h in range(1,4 if sky else 8):
                        put(r,-h,f,fill if h>1 else gold if t==width else line if t==width-1 else fill)
                elif t==4:put(r,-1,f,light if f%8==0 else gold)
                elif abs(abs(f)-t) in (0,1) or abs(f)==9-t:put(r,-1,f,light if t==0 else gold)
                elif abs(f)<9-t:put(r,-1,f,line)
                elif abs(f)%16==t+6:put(r,-1,f,gold if t else light)
            if abs(f) in (9,19,29):
                for s in (-1,1):
                    for h,m in enumerate([fill,line,gold,light,fill]):put(s*max(8,width),h,f,m)
                    if abs(f)>9:
                        for r in range(6,9):put(s*r,-1,f,fill)
        (trail_seraph if sky else trail_drake).build(put,kind)
    delta={pos:m for pos,m in delta.items() if p[v[pos[1]-y,pos[2]-z,pos[0]-x]]!=m}
    copy=np.memmap(v.filename,dtype='>u2',offset=24,mode='c',shape=v.shape)
    for (i,h,j),mat in delta.items():copy[h-y,j-z,i-x]=p.index(mat)
    print(n,sites,len(delta),Counter(p[v[h-y,j-z,i-x]] for i,h,j in delta),flush=True)
    if preview:summit_trail.inspect(n,'05',((x,y,z),copy,p))
    return d,v,copy,p,delta,sites
if __name__=='__main__':
    for n in (6,7):layer(n,'--views' in sys.argv)
