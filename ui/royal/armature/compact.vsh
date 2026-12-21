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
    if(dim==ivec2(1664,832))ashenMarked=3;
    else if(dim==ivec2(768,384))ashenMarked=4;
    else return;
    if(ProjMat[3][3]!=0.0 || !all(lessThan(abs(texelFetch(Sampler0,ivec2(dim.x-1,0),0)*255.-vec4(147,53,222+ashenMarked,255)),vec4(.1)))){
        ashenMarked=0;return;
    }
    // Reject only corners that cannot belong to a front face. Draw batches may start on any quad.
    vec2 uv=UV0*vec2(64.,32.);
    bool first=k==0||k==3;
    bool torso=uv.x==(first?28.:20.) && (uv.y==20.||uv.y==32.);
    bool head=uv.x==(first?16.:8.) && (uv.y==8.||uv.y==16.);
    bool limb=(uv.x==(first?48.:44.)||uv.x==(first?8.:4.)) && (uv.y==20.||uv.y==32.);
    if(!(torso||head||limb)){gl_Position=vec4(2,2,2,1);return;}
    rayEye.xy+=corner*(ashenMarked==3?1.48:1.05);
    gl_Position=ProjMat*vec4(rayEye,1);
}

