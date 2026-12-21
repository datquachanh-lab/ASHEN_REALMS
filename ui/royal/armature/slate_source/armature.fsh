#version 150

#moj_import <minecraft:fog.glsl>

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in float vertexDistance;
in vec4 vertexColor;
in vec4 lightMapColor;
in vec4 overlayColor;
in vec2 texCoord0;

out vec4 fragColor;

uniform mat4 ProjMat;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
flat in int ashenMarked;
in vec3 ashenNormal;
noperspective in vec3 originalEye;
in vec3 rayEye;
noperspective in vec2 corner;
noperspective in vec2 armorUV;
void ashenArm(){
    vec2 uv=armorUV*vec2(64.,32.);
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
    bool gui=ProjMat[3][3]!=0.;
    vec3 rayStart=gui?vec3(rayEye.xy,c.z+scale*24.):vec3(0);
    vec3 rayDirection=gui?vec3(0.,0.,-1.):normalize(rayEye);
    vec3 origin=vec3(4,8,4.+front*density/8.)-transpose(basis)*(c-rayStart)/scale;
    vec3 dir=transpose(basis)*rayDirection;
    vec3 invD=1./mix(dir,vec3(.000001),lessThan(abs(dir),vec3(.000001)));
    // Give the mantle and tabard clearance below the belt. Do not stretch the cuirass.
    bool cloth=tile==1;
    vec3 margin=cloth?vec3(0,0,5):vec3(0);
    vec3 t0=(-margin-origin)*invD,t1=(vec3(8,16,8)+margin-origin)*invD;
    vec3 lo=min(t0,t1),hi=max(t0,t1);
    float time=max(max(lo.x,lo.y),max(lo.z,0.));
    float end=min(hi.x,min(hi.y,hi.z));
    // Conservative bounds only skip empty rays. Do not move the DDA origin.
    vec3 low=vec3(0,25,6),high=vec3(54,128,64);
    if(ashenMarked==4){low=vec3(0,46,0);high=vec3(48,128,64);}
    else if(tile==1){low=vec3(2,4,0);high=vec3(62,94,76);}
    else if(tile==2){low=vec3(0,43,8);high=vec3(64,104,64);}
    else if(tile==3){low=vec3(13,14,11);high=vec3(48,62,63);}
    vec3 entry=(low*.125-origin)*invD,exitAt=(high*.125-origin)*invD;
    vec3 nearBox=min(entry,exitAt),farBox=max(entry,exitAt);
    float start=max(nearBox.x,max(nearBox.y,nearBox.z));
    end=min(end,min(farBox.x,min(farBox.y,farBox.z)));
    if(end<=max(time,start))discard;
    ivec3 cell=ivec3(floor((origin+dir*(time+.0001))*8.));
    vec3 delta=abs(invD)*.125;
    vec3 side=((vec3(cell)+step(vec3(0),dir))*.125-origin)*invD;
    ivec3 stride=ivec3(sign(dir));
    for(int i=0;i<340;i++){
        if(time>end||any(lessThan(cell,ivec3(-margin*8.)))||any(greaterThanEqual(cell,ivec3(64,128,64)+ivec3(margin*8.))))discard;
        if(time<start){
            for(int j=0;j<12;j++){
                int k=side.x<side.y?(side.x<side.z?0:2):(side.y<side.z?1:2);
                if(side[k]>start)break;
                time=side[k];side[k]+=delta[k];cell[k]+=stride[k];
            }
        }
        int lookupZ=cell.z;
        if(cloth){
            int shift=0;
            lookupZ+=cell.z>=32?-shift:shift;
            if((cell.z>=32)!=(lookupZ>=32))lookupZ=-1;
        }
        int w=ashenMarked==3?672:352;
        int wide=w-2;
        int pages=ashenMarked==3?65536:16384;
        int z=clamp(lookupZ,0,63);
        int block=(cell.x>>1)+32*(cell.y>>2)+1024*(z>>1)+tile*32768;
        int idx=block>>1;
        ivec4 codes=ivec4(texelFetch(Sampler0,ivec2(w+2+idx%wide,1+idx/wide),0)*255.+.5);
        int page=((block&1)==0)?(codes.x+(codes.y<<8)):(codes.z+((codes.w&127)<<8));
        vec4 sampleColor=vec4(0.);
        if(page!=0 && lookupZ>=0 && lookupZ<64){
            int addr=pages+16*(page-1)+(cell.x&1)+2*(cell.y&3)+8*(z&1);
            int lower=addr-wide*(w/2-3);
            int pitch=lower<0?wide:w/4-2;
            int offset=lower<0?addr:lower;
            ivec2 uvPage=ivec2(2*w-pitch+offset%pitch,(lower<0?1:w/2)+offset/pitch);
            sampleColor=texelFetch(Sampler0,uvPage,0);
        }
        if(sampleColor.a>.5){
            vec4 clip=ProjMat*vec4(rayStart+rayDirection*(scale*time),1.);
            float depth=.5+.5*clip.z/clip.w;
            if(depth<0.||depth>1.)discard;
            gl_FragDepth=depth;
            int facet=clamp(int(sampleColor.a*255.+.5)-128,0,120);
            vec2 st=vec2(facet%11,facet/11)*.2-1.;
            vec2 plane=vec2(st.x+st.y,st.x-st.y)*.5;
            vec3 face=normalize(basis*vec3(plane,1.-abs(plane.x)-abs(plane.y)));
            vec3 eye=-rayDirection;
            if(dot(face,eye)<0.)face=-face;
            vec3 key=Light0_Direction/max(length(Light0_Direction),.001);
            vec3 fill=Light1_Direction/max(length(Light1_Direction),.001);
            vec3 halfDir=key+eye;
            halfDir/=max(length(halfDir),.001);
            float diffuse=max(dot(face,key),0.)+.58*max(dot(face,fill),0.);
            float metal=smoothstep(.32,.8,sampleColor.r);
            float glint=pow(max(dot(face,halfDir),0.),22.)*max(dot(face,key),0.);
            sampleColor.rgb*=mix(.86,.66,metal)+mix(.21,.44,metal)*min(diffuse,1.);
            sampleColor.rgb+=metal*glint*vec3(.2,.18,.15);
            float gilded=smoothstep(.09,.27,sampleColor.r-sampleColor.b)*smoothstep(.36,.63,sampleColor.g);
            sampleColor.rgb=mix(sampleColor.rgb,sampleColor.rgb*vec3(1.15,.99,.71),gilded);
            sampleColor.a=1.;

            fragColor=linear_fog(sampleColor*lightMapColor*ColorModulator,vertexDistance,FogStart,FogEnd,FogColor);
            return;
        }
        int axis=side.x<side.y?(side.x<side.z?0:2):(side.y<side.z?1:2);
        time=side[axis];side[axis]+=delta[axis];cell[axis]+=dir[axis]<0.?-1:1;
    }
    discard;
}



void main() {
    gl_FragDepth=gl_FragCoord.z;
    if (ashenMarked!=0) {ashenArm();return;}

    vec4 color = texture(Sampler0, texCoord0);
#ifdef ALPHA_CUTOUT
    if (color.a < ALPHA_CUTOUT) {
        discard;
    }
#endif
    color *= vertexColor * ColorModulator;
#ifndef NO_OVERLAY
    color.rgb = mix(overlayColor.rgb, color.rgb, overlayColor.a);
#endif
#ifndef EMISSIVE
    color *= lightMapColor;
#endif
    fragColor = linear_fog(color, vertexDistance, FogStart, FogEnd, FogColor);
}
