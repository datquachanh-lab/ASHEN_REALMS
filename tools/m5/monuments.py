"""Valthera's four outer monuments, local u/h/depth coordinates face the fighter."""
from math import hypot, sin, cos, pi, atan2


dark='polished_blackstone_bricks'
slate='deepslate_tiles'
grey='polished_andesite'
pale='polished_diorite'
white='quartz_block'
stone='stone_bricks'
bronze='waxed_cut_copper'
jade='waxed_oxidized_cut_copper'
gold='gold_block'
lit='ochre_froglight'
cold='sea_lantern'
wood='spruce_log'
bark='dark_oak_log'
plank='spruce_planks'
blue='blue_wool'
red='red_wool'

class Facade:
    def __init__(self,put,ground,protected,cx,cz,ux,uz,base):
        self.put,self.ground,self.protected=put,ground,protected
        self.cx,self.cz,self.ux,self.uz,self.base=cx,cz,ux,uz,base
        self.cells={}
    def pos(self,u,d):
        return self.cx+u*self.ux-d*self.uz,self.cz+u*self.uz+d*self.ux
    def dot(self,u,h,d,m):
        self.cells[u,h,d]=m
    def box(self,a,b,c,x,y,z,m):
        for u in range(a,x+1):
            for d in range(c,z+1):
                for h in range(b,y+1):self.dot(u,h,d,m)
    def foot(self,a,b,c,e,top,m):
        for u in range(a,b+1):
            for d in range(c,e+1):
                y=self.ground(*self.pos(u,d))-self.base+1
                for k in range(y,top+1):
                    self.dot(u,k,d,'mossy_stone_bricks' if k<0 and (u*5+k+d)%7==0 else m)
    def commit(self):
        for (u,h,d),m in self.cells.items():
            i,j=self.pos(u,d)
            if (i,j) in self.protected:raise ValueError(('monument clearance',i,j,h,m))
            self.put(i,self.base+h,j,m)
        print('monument',self.cx,self.cz,len(self.cells))

def arch(f,c,d,w,h,body,rim,accent):
    for sign in (-1,1):
        u=c+w*sign
        f.foot(u-2,u+2,d-2,d+2,1,body)
        f.box(u-1,2,d-1,u+1,h,d+1,body)
        for k in (2,5,h-6,h-3,h):f.box(u-2,k,d-2,u+2,k,d+2,rim)
        f.box(u,6,d-2,u,h-7,d-2,accent)
        f.dot(u,h+1,d,lit)
    for u in range(-w,w+1):
        y=h-2-int((w-2)*(abs(u)/w)**2.3)
        f.box(c+u,y,d-1,c+u,h,d+1,body)
        f.box(c+u,y,d-2,c+u,y,d+2,rim)
        f.dot(c+u,h,d-2,accent if abs(u)%4==0 else rim)

def sentinel(f):
    # Halo suspended between two split triumphal arches.
    for side in (-1,1):
        for i in range(2):
            c=side*(24+16*i)
            arch(f,c,1+4*i,8,27-6*i,stone,slate,bronze)
            for u in range(-2,3):
                f.box(c+u,16-6*i+abs(u),-2+4*i,c+u,25-6*i,-2+4*i,blue)
                f.dot(c+u,22-6*i-abs(u),-3+4*i,gold)
                f.dot(c+u,18-6*i+abs(u),-3+4*i,gold)
        for k in range(9):
            a=side*32
            r=3-k//3
            f.box(a-r,28+k,1-r,a+r,28+k,1+r,bronze if k in (1,7) else jade)
        f.dot(side*32,37,1,lit)
    for u in range(-30,31):
        for v in range(-31,32):
            r=hypot(u,v)
            if u<0 and v>4 and -u>v+6:continue
            if 21<=r<24 or 25<r<=26:
                # Leave a missing arc on the weathered side.
                f.box(u,39+v,7,u,39+v,8,bronze if r<22 or r>25 else gold)
            if 24<=r<30 and abs(sin(atan2(v,u)*8))<.22*(30-r)/6:
                f.box(u,39+v,7,u,39+v,8,lit if r>=28 else gold)
    for s in (-1,1):
        f.box(19*s,21,0,19*s,25,8,slate)
        f.box(19*s,25,2,19*s,26,7,bronze)
    # Cut-stone dais, long mantle, armoured figure with point-down blade.
    f.foot(-16,16,-9,9,0,dark)
    for k,r in enumerate((16,15,15,14,14,13)):
        f.box(-r,k,-r+7,r,k,r-7,[grey,slate,stone,stone,bronze,grey][k])
    for k in range(6,40):
        r=15-(k-6)//6
        f.box(-r,k,4,r,k,6,blue)
        for s in (-1,1):
            f.dot(r*s,k,3,gold)
            f.dot((r-2)*s,k,3,slate)
    for s in (-1,1):
        for k in range(6,26):
            r=3 if k<10 or 15<=k<=18 or k>22 else 2
            f.box(s*5-r,k,-6 if k<10 else -4,s*5+r,k,3,grey if k%6 else slate)
            f.box(s*5-1,k,-5,s*5+1,k,-4,pale if 11<k<22 else dark)
        f.box(s*5-2,15,-6,s*5+2,18,-5,pale)
        f.dot(s*5,17,-7,bronze)
    for k in range(24,42):
        r=7+min(4,(k-24)//3)
        f.box(-r,k,-4,r,k,4,slate if k<29 else grey)
        for u in range(-r,r+1):
            line=k-abs(u)//2
            f.dot(u,k,-5,bronze if line in (29,34) else pale if line>34 else stone)
    for s in (-1,1):
        for k in range(32,43):
            r=4-max(0,k-39)
            center=s*(12-(k-33)//4)
            f.box(center-r,k,-6,center+r,k,4,bronze if k in (32,36) else grey if k<37 else pale)
        for k in range(9):
            u=s*(13-k)
            f.box(u-2,31-k//3,-8,u+2,35-k//3,-4,dark if k%4==0 else grey)
            f.dot(u,32-k//3,-9,pale)
        f.box(s*3-2,28,-10,s*3+2,31,-7,bronze)
    # Helm, visor and stepped crown. Contrast the dark eye slit against warm light.
    for k in range(41,55):
        r=5 if k<53 else 57-k
        for u in range(-r,r+1):
            d=4 if abs(u)>3 else 5
            f.box(u,k,-d,u,k,d,slate if k<44 else stone)
            f.dot(u,k,-d-1,bronze if k==51 or u==0 else dark if k in (48,49) else pale)
            if k==48 and 1<=abs(u)<=3:f.dot(u,k,-d-1,lit)
    for u in (-5,-3,0,3,5):
        f.box(u,51,-5,u,55+(3 if not u else 0),-5,gold)
    f.box(0,50,-7,0,54,-7,cold)
    for k in range(6,26):
        r=min(2,(k-5)//2)
        f.box(-r,k,-10,r,k,-9,white)
        f.dot(0,k,-11,cold if k%5==0 else grey)
    for u in range(-8,9):
        y=26-max(0,abs(u)-4)//2
        f.box(u,y,-11,u,y+1,-9,gold)
    f.box(-1,27,-10,1,34,-9,dark)
    f.box(-1,34,-11,1,36,-9,gold)
    f.dot(0,35,-12,cold)

def lodge(f):
    # Warbear timber stockade with a projecting bear mask, two fangs and a high ridge.
    for u in range(-36,37):
        h=7+(u*13%5)
        f.foot(u,u,3,5,h,bark if u%4==0 else wood)
        f.dot(u,h+1,4,plank)
    f.foot(-18,18,-5,7,2,stone)
    f.box(-17,3,-4,17,19,6,plank)
    for u in (-16,-9,9,16):
        f.box(u-1,3,-6,u+1,21,-4,bark)
        for k in (4,14,20):f.box(u-1,k,-7,u+1,k,-4,bronze)
        f.box(u,7,-7,u,12,-7,lit)
    for u in range(-21,22):
        h=37-round(abs(u)*.87)
        if abs(u)<=17:f.box(u,20,-4,u,h,6,wood)
        f.box(u,h,-9,u,h+1,10,slate)
        f.box(u,h,-10,u,h+1,-10,bronze if abs(u)%6==0 else bark)
        if abs(u)<3:f.box(u,h+2,-10,u,h+2,10,'snow_block')
    for y in range(10,29):
        r=min(9,5+(y-10)//2,7+(28-y))
        f.box(-r,y,-9,r,y,-5,bark if y<14 else wood)
    for s in (-1,1):
        f.box(7*s-2,26,-8,7*s+2,30,-5,bark)
        for k in range(5):
            f.dot(s*(k+2),22+k//2,-10,dark)
            f.dot(s*(k+2),21+k//2,-10,lit if k in (1,2) else dark)
        for k in range(6):
            f.box(4*s,10+k,-12,4*s+(1 if k>2 else 0),10+k,-11,white)
    f.box(-3,3,-5,3,9,-3,dark)
    for j in (-5,5):
        f.box(j,3,-7,j,9,-5,bark)
        f.dot(j,8,-8,lit)
    f.box(-4,15,-12,4,20,-10,plank)
    f.box(-2,18,-13,2,20,-12,dark)
    for u in (-27,27):arch(f,u,0,6,17,wood,slate,bronze)

def scaffold(f):
    # Executioner's suspended crescent axe beneath the crimson belfry.
    for u in (-31,-16,16,31):
        top=42 if abs(u)==16 else 29
        f.foot(u-3,u+3,-3,3,3,dark)
        f.box(u-2,4,-2,u+2,top,2,stone)
        for k in (5,17,top-5,top):
            f.box(u-3,k,-3,u+3,k,3,dark)
            f.dot(u,k,-4,lit)
        for k in range(9):
            r=4-k//2
            f.box(u-r,top+k+1,-r,u+r,top+k+1,r,slate if k!=1 else bronze)
        for i in range(-2,3):
            f.box(u+i,10+abs(i),-4,u+i,top-6,-4,red)
            f.dot(u+i,top-10-abs(i),-5,white)
    f.box(-16,35,-1,16,38,1,dark)
    f.box(-31,24,0,31,25,1,bark)
    for s in (-1,1):
        for k in range(15):
            f.dot(s*(15-k),34-round(8*sin(k*pi/28)),-2,'iron_block')
        for k in range(15):
            inner=3+round(4*sin(k*pi/14))
            outer=11+round(3*sin(k*pi/14))
            for j in range(inner,outer+1):
                f.box(j*s,10+k,-3,j*s,10+k,-1,pale if j==outer else grey if j>=outer-2 else slate)
            f.box(s*2,10+k,-3,s*2,10+k,-1,bronze)
        f.box(min(8*s,2*s),15,-3,max(8*s,2*s),19,-1,dark)
    f.box(-1,4,-3,1,35,-1,bark)
    for k in (4,17,28,32):f.box(-1,k,-4,1,k+1,-1,gold)
    f.dot(0,18,-5,lit)

def aqueduct(f):
    # Colossus: ruined water gallery and a deep-set prism in a stone astrolabe.
    for i in range(-2,3):
        arch(f,16*i,0,8,17 if abs(i)<2 else 14,'tuff_bricks',grey,jade)
    for u in range(-24,25):
        for k in range(-23,24):
            r=hypot(u,k)
            if 16<=r<20:
                f.box(u,k+32,-3,u,k+32,2,bronze if r<17 else jade if r<19 else dark)
            if r<16 and min(abs(u),abs(k))<=1:
                f.box(u,k+32,-1,u,k+32,1,stone)
            if abs(u)+abs(k)<10:
                f.box(u,k+32,-5,u,k+32,1,cold if u==0 or abs(u)+abs(k)==9 else 'packed_ice')
            if 14<r<=22 and abs(sin(atan2(u,k)*6))<.12:
                f.box(u,k+32,-4,u,k+32,-3,gold)
    for u in (-24,24):
        for k in range(20):
            w=3-k//6
            f.box(u-w,18+k,-w,u+w,18+k,w,'tuff_bricks' if k%5 else jade)
        f.dot(u,38,0,cold)

def build(put,ground,protected):
    for cx,cz,ux,uz,base,fn in [(480,573,1,0,72,sentinel),(-280,-401,-1,0,72,lodge),
                                 (415,-280,0,-1,76,scaffold),(334,320,0,-1,74,aqueduct)]:
        # For the eastern fronts positive depth must point east.
        f=Facade(put,ground,protected,cx,cz,ux,uz,base)
        fn(f)
        f.commit()
