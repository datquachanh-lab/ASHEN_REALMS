uniform sampler2D Sampler0;
flat out int ashenMarked;
out vec3 ashenNormal;
out vec3 originalEye;
out vec3 rayEye;
out vec2 corner;
void ashenArm(){
    ashenMarked=0;
    ashenNormal=mat3(ModelViewMat)*Normal;
    originalEye=(ModelViewMat*vec4(Position,1)).xyz;
    rayEye=originalEye;
    int k=gl_VertexID%4;
    corner=vec2((k==1||k==2)?1:-1,k>=2?1:-1);
    ivec2 dim=textureSize(Sampler0,0);
    if(dim==ivec2(2304,1152))ashenMarked=1;
    else if(dim==ivec2(4096,2048))ashenMarked=3;
    else if(dim==ivec2(2048,1024))ashenMarked=4;
    else return;
    if(ProjMat[3][3]!=0.0 || !all(lessThan(abs(texelFetch(Sampler0,ivec2(dim.x-1,0),0)*255.-vec4(147,53,218+ashenMarked,255)),vec4(.1)))){
        ashenMarked=0;return;
    }
    rayEye.xy+=corner*(ashenMarked==3?1.48:1.05);
    gl_Position=ProjMat*vec4(rayEye,1);
}
