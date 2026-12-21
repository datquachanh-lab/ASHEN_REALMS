"""Portable height and clearance plans. Design data only. No world writes."""
import math, itertools, json, sys
from pathlib import Path
from PIL import Image,ImageDraw
import yaml, zipfile, hashlib
import numpy as np
from walk_roads import book,require
from spawn_sites import roster, ring

root=Path(__file__).resolve().parents[2]
docs=root/'review/m4'
marker='c97152a6a5b73c9a2366d3063d88982b970cf176b262ddf4feb1e182d6a20dc0'
def translated(a):return [(x+1000,z+1000) for x,z in a]
def blank():return Image.new('L',(2001,2001))
def disk(draw,p,r):
    x,z=translated([p])[0]
    draw.ellipse((x-r,z-r,x+r,z+r),fill=1)

def sample(p):
    for (x,z),(u,v) in itertools.pairwise(p):
        n=max(1,math.ceil(2*math.hypot(x-u,z-v)))
        for j in range(n+1):
            yield round(x+(u-x)*j/n),round(z+(v-z)*j/n)

def generate(d):
    i=d['floor']
    city=d['city']
    y0=city[1]
    land=blank()
    brush=ImageDraw.Draw(land)
    for polygon in d['border_xz']:brush.polygon(translated(polygon),fill=1)
    if i in (1,4):
        cut=blank()
        pen=ImageDraw.Draw(cut)
        w=53 if i==1 else 99
        pen.line(translated(d['feature_xz']),fill=1,width=w,joint='curve')
        for point in d['feature_xz']:disk(pen,point,w//2)
        land.paste(0,mask=cut.point(lambda v:255 if v else 0))
    solid=np.asarray(land)!=0
    reserved=np.zeros_like(solid)
    feet=np.full(solid.shape,y0,dtype=np.int16)
    air=np.full(solid.shape,3,dtype=np.int16)
    areas={}
    def add(key,image):
        m=np.asarray(image)!=0
        require(not m[[0,-1]].any() and not m[:,[0,-1]].any(),key)
        extra=int((m&~solid).sum())
        if extra:areas[key]=extra
        reserved[m]=True
    m=blank()
    draw=ImageDraw.Draw(m)
    disk(draw,city[::2],24)
    disk(draw,d['back'][::2],9)
    cfg=['valthera.yml','sylvaris_quests.yml','khazrund_quests.yml']+[f'world_0{j}_hunts.json' for j in range(4,8)]
    jar=root/'.runtime_sandbox/m4_guardadvice/target/AshenRPG.jar'
    require(hashlib.sha256(jar.read_bytes()).hexdigest()=='bbf8edcc563031e16262ed1721a1f7496e460be74efbffea12f3b85fc0c685e6','npc revision')
    with zipfile.ZipFile(jar) as arc:
        raw=arc.read('config/'+cfg[i-1])
        require(raw==(root/'src/main/resources/config'/cfg[i-1]).read_bytes(),'NPC source')
        d['npc']=yaml.safe_load(raw)['npcs']
    for npc in d['npc']:
        pos=npc['pos']
        gates=npc['role']=='BOSS_GATEKEEPER'
        bends=([[103,196],[103,220]] if i==1 else [[8,60],[8,92]]) if gates else []
        route=[city[::2],*bends,pos[::2]]
        npc['via']=route
        draw.line(translated(route),width=7,fill=1,joint='curve')
        for x,z in sample(route):
            require(max(abs(x-d['back'][0]),abs(z-d['back'][2]))>4,'NPC path overlaps portal')
            draw.rectangle((997+x,997+z,1003+x,1003+z),fill=1)
    city_mask=np.asarray(m)!=0
    add('city',m)
    for j,p in enumerate(d['roads_xz'],1):
        m=blank()
        draw=ImageDraw.Draw(m)
        draw.line(translated(p),width=9,joint='curve',fill=1)
        for x,z in sample(p):draw.rectangle((x+996,z+996,x+1004,z+1004),fill=1)
        add('R'+str(j),m)
    # A host may stand at the last legal zone cell. Its neighbours only need
    # support and headroom, never membership in this zone.
    farm_margin=np.zeros_like(reserved)
    for zone in d['zones']:
        m=blank()
        ImageDraw.Draw(m).polygon(translated(zone['polygon']),fill=1)
        add('Z'+str(zone['zone']),m)
        species=roster(zone)
        zone['spawn_width']=max(s['width'] for s in species)
        zone['spawn_air']=max(3,max(s['air'] for s in species))
        zone['elite_width']=species[-1]['width']
        zone['elite_air']=species[-1]['air']
        radius=zone['spawn_width']//2
        footprint=blank()
        brush=ImageDraw.Draw(footprint)
        for x,z in ring(zone):
            a,b=x+1000,z+1000
            brush.rectangle((a-radius,b-radius,a+radius,b+radius),fill=1)
        farm_margin |= np.asarray(footprint)!=0
        add('farm'+str(zone['zone']),footprint)
        m.paste(1,mask=footprint.point(lambda value:255 if value else 0))
        mask=np.asarray(m)!=0
        air[mask]=np.maximum(air[mask],zone['spawn_air'])
    grades=[]
    for j,b in enumerate(d['minis']+[d['guardian']],1):
        key='G' if j==5 else 'B'+str(j)
        x,y,z=b.get('boss',b.get('center'))
        a,h,c=b.get('stand',b.get('rally'))
        if key=='G':b['base_y']=h-1
        require(h==y and y>=y0 and b['base_y']==y-1,key)
        pad=max(math.ceil(math.hypot(a-x,c-z))+5,math.ceil(b['pad_width']/math.sqrt(2)))
        half=b['pad_width']//2
        pad=max(pad,math.ceil(math.hypot(abs(x-a)+half,abs(z-c)+half)))
        if key=='G':pad=max(pad,b['radius'])
        rise=y-y0
        extent=max(b['radius']+5,pad+rise*4)
        grades.append(dict(key=key,x=x,z=z,pad=pad,feet=y,extent=extent,air=b['air']))
        m=blank()
        disk(ImageDraw.Draw(m),(x,z),extent)
        add(key,m)
        mask=np.asarray(m)!=0
        zz,xx=np.nonzero(mask)
        r=np.hypot(xx-x-1000,zz-z-1000)
        target=np.maximum(y0,y-np.maximum(0,np.ceil((r-pad)/4))).astype(np.int16)
        require(np.all(feet[mask]==y0),'arena overlap')
        feet[mask]=target
        air[mask]=np.maximum(air[mask],b['air'])
    d['grades']=grades
    d['support_by_area']=areas
    needed=reserved&~solid
    spans=[]
    for z in np.flatnonzero(needed.any(axis=1)):
        for a,b in np.flatnonzero(np.diff(np.r_[False,needed[z],False])).reshape(-1,2):
            spans.append([int(z)-1000,int(a)-1000,int(b)-1001])
    previous={(x,z) for z,a,b in d['support_z_x1_x2'] for x in range(a,b+1)}
    current={(x,z) for z,a,b in spans for x in range(a,b+1)}
    if i>1:
        require(previous<=current,'lost support '+str(i))
        for x,z in current-previous:
            require(any(math.hypot(x-g['x'],z-g['z'])<=g['extent']+1 for g in grades) or city_mask[z+1000,x+1000]
                    or farm_margin[z+1000,x+1000],'unexpected change')
    print('delta',len(current-previous),len(previous-current))
    d['support_z_x1_x2']=spans
    for axis in (0,1):
        require(np.max(np.abs(np.diff(feet,axis=axis)))<=1,'cliff')
    for x,y,z in [city,d['back'],d['guardian']['rally'],*[b['stand'] for b in d['minis']]]:
        require(reserved[z+1000,x+1000] and feet[z+1000,x+1000]==y,'anchor')
    # Follow exact in-game marker order on a four-connected grid. Avoid touching the return arch.
    bx,by,bz=d['back']
    steps=0
    for key,path in d.pop('paths').items():
        last=None
        for x,z in sample(path):
            if last==(x,z):continue
            if last:
                u,v=last
                require(max(abs(x-u),abs(z-v))<=1,'gap')
                require(reserved[v+1000,x+1000] and max(abs(x-bx),abs(v-bz))>1,'corner')
                steps+=abs(x-u)+abs(z-v)
            require(reserved[z+1000,x+1000] and max(abs(x-bx),abs(z-bz))>1,'arch or unsupported '+key)
            last=x,z
    # Split contiguous X runs whenever clearance, elevation or supporting structure changes.
    gold=np.zeros_like(solid)
    gold[bz+999:bz+1002,bx+999:bx+1002]=True
    gold[city[2]+1000,city[0]+1000]=True
    gx,gy,gz=d['guardian']['rally']
    flags=np.where(reserved,feet.astype(np.int32)*1000+air*10+2*gold+needed,0)
    flags[gz+1000,gx+1000]+=4
    rows=[]
    for j in np.flatnonzero(flags.any(axis=1)):
        q=flags[j]
        cuts=np.flatnonzero(np.diff(np.r_[0,q,0]))
        for a,b in itertools.pairwise(cuts):
            code=int(q[a])
            if code:rows.append([int(j)-1000,int(a)-1000,int(b)-1001,code//1000,code//10%100,code%10])
    count=sum(b-a+1 for _,a,b,*_ in rows)
    require(count==int(reserved.sum()) and sum(b-a+1 for _,a,b,_,_,m in rows if m&2)==10,'coverage')
    require(sum(b-a+1 for _,a,b,_,_,m in rows if m&1)==int(needed.sum()),'support')
    d['cross_sections']=rows
    print(i,steps,count,len(rows),int(needed.sum()))
    return d

def main():
    require(marker in (docs/'DAWNWATCH_ROUTES.html').read_text(encoding='utf8'),'route revision')
    data=dict(jar_sha256=marker,npc_jar_sha256='bbf8edcc563031e16262ed1721a1f7496e460be74efbffea12f3b85fc0c685e6',floors=[generate(d) for d in book()])
    text=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    require('</' not in text,'invalid inline data')
    page=(root/'tools/m4/grade_book.html').read_text(encoding='utf8').replace('__PLANS__',text)
    for name,s in [('grade-book.json',text),('GRADE_BOOK.html',page)]:
        f=docs/name
        if sys.argv[1:]==['--write']:f.write_bytes(s.encode())
        require(f.read_bytes()==s.encode(),'stale '+name)
if __name__=='__main__':main()
