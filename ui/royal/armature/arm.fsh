uniform mat4 ProjMat;
flat in int ashenMarked;
in vec3 ashenNormal;
in vec3 originalEye;
in vec3 rayEye;
in vec2 corner;
void ashenArm(){
    vec2 uv=texCoord0*vec2(64.,32.);
    mat2 dc=mat2(dFdx(corner),dFdy(corner));
    mat2 du=mat2(dFdx(uv),dFdy(uv));
    mat2x3 dp=mat2x3(dFdx(originalEye),dFdy(originalEye));
    vec2 center=uv-du*inverse(dc)*corner;
    int tile=0;
    float density=8.,ratio=4./6.,front=3.;
    if(ashenMarked==4){
        if(distance(center,vec2(6.,26.))>.04)discard;
        ratio=4./4.8;front=2.4;
    }else if(ashenMarked==3 && distance(center,vec2(24.,26.))<.04){
        tile=1; density=4.5;ratio=.8;
    }else if(ashenMarked==3 && distance(center,vec2(12.,12.))<.04){
        tile=2; density=5.;ratio=.8;front=5.;
    }else if(ashenMarked==3 && distance(center,vec2(6.,26.))<.04){
        tile=3;ratio=4./5.8;front=2.9;
    }else if(distance(center,vec2(46.,26.))>.04)discard;
    mat2x3 tangent=dp*inverse(du);
    float scale=length(tangent[0])*ratio*8./density;
    vec3 right=normalize(tangent[0]), up=-normalize(tangent[1]);
    vec3 normal=normalize(cross(right,up));
    vec3 c=originalEye-dp*inverse(dc)*corner;
    // Mirrored left limb has the same UV but opposite tangent handedness.
    if(dot(normal,ashenNormal)<0.)normal=-normal;
    mat3 basis=mat3(right,up,normal);
    vec3 origin=vec3(4,8,4.+front*density/8.)-transpose(basis)*c/scale;
    vec3 dir=transpose(basis)*normalize(rayEye);
    vec3 invD=1./mix(dir,vec3(.000001),lessThan(abs(dir),vec3(.000001)));
    // Give the mantle and tabard clearance below the belt. Do not stretch the cuirass.
    bool cloth=tile==1;
    vec3 margin=cloth?vec3(0,0,5):vec3(0);
    vec3 t0=(-margin-origin)*invD,t1=(vec3(8,16,8)+margin-origin)*invD;
    vec3 lo=min(t0,t1),hi=max(t0,t1);
    float time=max(max(lo.x,lo.y),max(lo.z,0.));
    float end=min(hi.x,min(hi.y,hi.z));
    if(end<=time)discard;
    ivec3 cell=ivec3(floor((origin+dir*(time+.0001))*8.));
    vec3 delta=abs(invD)*.125;
    vec3 side=((vec3(cell)+step(vec3(0),dir))*.125-origin)*invD;
    for(int i=0;i<340;i++){
        if(time>end||any(lessThan(cell,ivec3(-margin*8.)))||any(greaterThanEqual(cell,ivec3(64,128,64)+ivec3(margin*8.))))discard;
        int lookupZ=cell.z;
        if(cloth){
            int shift=int(max(0.,(43.-float(cell.y))*.89));
            lookupZ+=cell.z>=32?-shift:shift;
            if((cell.z>=32)!=(lookupZ>=32))lookupZ=-1;
        }
        int index=cell.x+64*(cell.y+128*clamp(lookupZ,0,63));
        int w=ashenMarked==3?2048:1024;
        int addr=index+tile*524288;
        ivec2 offset=ashenMarked==1?ivec2(1216,32):ivec2(w,0);
        vec4 sampleColor=texelFetch(Sampler0,offset+ivec2(addr%w,addr/w),0);
        bool marker=ashenMarked!=1 && addr==w-1;
        if(!marker && lookupZ>=0 && lookupZ<64 && sampleColor.a>.5){
            vec4 clip=ProjMat*vec4(normalize(rayEye)*(scale*time),1.);
            float depth=.5+.5*clip.z/clip.w;
            if(depth<0.||depth>1.)discard;
            gl_FragDepth=depth;
            fragColor=linear_fog(sampleColor*lightMapColor*ColorModulator,vertexDistance,FogStart,FogEnd,FogColor);
            return;
        }
        int axis=side.x<side.y?(side.x<side.z?0:2):(side.y<side.z?1:2);
        time=side[axis];side[axis]+=delta[axis];cell[axis]+=dir[axis]<0.?-1:1;
    }
    discard;
}


