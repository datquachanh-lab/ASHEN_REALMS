// Same block-centre test and search order as HuntingAtlas.Floor.waypoint.
// The builder edits only NPCs and arenas. Never guess positions for an unsupported layout.
function huntSurvey(f){
    const [cx,,cz]=f.center;
    const lairs=Object.entries(f.lairs).map(([id,p],i)=>[p,f.territories[id].radius,'B'+(i+1)+' · '+f.species[id].name]);
    const obstacles=[[f.arena,f.radius,'G · '+f.species[f.guardian].name],...lairs];
    const inside=(d,[lo,hi])=>lo<=d && d<=hi;
    const contains=([p,r],x,z)=>Math.hypot(x-p[0],z-p[2])<=r;
    function zone(x,z){
        const d=Math.hypot(x-cx,z-cz);
        if(d<=f.reset || obstacles.some(o=>contains(o,x,z)))return -1;
        if(f.hunt_boxes)return f.hunt_boxes.findIndex(([a,b,c,e])=>x>=a && x<c+1 && z>=b && z<e+1);
        if(z<cz && inside(d,f.rings[2]))return x<cx?4:5;
        if(f.bounds[0].x){
            const box=f.bounds.findIndex(b=>x>=b.x[0] && x<b.x[1] && z>=b.z[0] && z<b.z[1]);
            return box<0?-1:box*2+(x>=-100?0:1);
        }
        const side=x>=cx?0:1;
        return inside(d,f.rings[side])?2*side+(z<cz?0:1):-1;
    }
    const around=Array.from({length:8},(_,k)=>[36*Math.cos(k*Math.PI/4),36*Math.sin(k*Math.PI/4)]);
    function waypoint(i){
        const b=f.bounds[i>>1],r=f.rings[i>>1][1],custom=f.hunt_boxes?.[i];
        const [x0,x1]=custom?[custom[0],custom[2]+1]:b?.x??[cx-r,cx+r];
        const [z0,z1]=custom?[custom[1],custom[3]+1]:b?.z??[cz-r,cz+r];
        let best=null,score=Infinity;
        for(let u=0;u<40;u++)for(let v=0;v<40;v++){
            const x=Math.floor(x0+(x1-x0)*(u+.5)/40),z=Math.floor(z0+(z1-z0)*(v+.5)/40);
            if(zone(x+.5,z+.5)!==i)continue;
            let cost=Math.hypot(x-cx,z-cz);
            for(const [a,b] of around)if(zone(x+.5+a,z+.5+b)!==i)cost+=10000;
            if(cost<score){score=cost;best=[x,z]}
        }
        return best;
    }
    function describe(x,z){
        x+=.5;z+=.5;
        const arena=obstacles.find(o=>contains(o,x,z));
        if(arena)return arena[2];
        const i=zone(x,z);
        if(i>=0)return (i+1)+' · '+f.zones[i].name;
        return Math.hypot(x-cx,z-cz)<=f.reset?'Thành và vùng ngắt truy đuổi':'Ngoài bãi săn';
    }
    return {points:f.zones.map((_,i)=>waypoint(i)),describe,zone};
}
