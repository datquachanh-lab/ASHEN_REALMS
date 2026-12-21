#version 150

#moj_import <minecraft:light.glsl>
#moj_import <minecraft:fog.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler1;
uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat4 TextureMat;
uniform int FogShape;

uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;

out float vertexDistance;
out vec4 vertexColor;
out vec4 lightMapColor;
out vec4 overlayColor;
out vec2 texCoord0;

uniform sampler2D Sampler0;
flat out int ashenMarked;
out vec3 ashenNormal;
noperspective out vec3 originalEye;
out vec3 rayEye;
noperspective out vec2 corner;
noperspective out vec2 armorUV;
void ashenArm(){
    armorUV=UV0;
    ashenMarked=0;
    ashenNormal=mat3(ModelViewMat)*Normal;
    originalEye=(ModelViewMat*vec4(Position,1)).xyz;
    rayEye=originalEye;
    int k=gl_VertexID%4;
    corner=vec2((k==1||k==2)?1:-1,k>=2?1:-1);
    ivec2 dim=textureSize(Sampler0,0);
    if(dim==ivec2(1344,672))ashenMarked=3;
    else if(dim==ivec2(704,352))ashenMarked=4;
    else return;
    if(!all(lessThan(abs(texelFetch(Sampler0,ivec2(dim.x-1,0),0)*255.-vec4(147,53,222+ashenMarked,255)),vec4(.1)))){
        ashenMarked=0;return;
    }
    // Reject only corners that cannot belong to a front face. Draw batches may start on any quad.
    vec2 uv=UV0*vec2(64.,32.);
    bool first=k==0||k==3;
    bool torso=uv.x==(first?28.:20.) && (uv.y==20.||uv.y==32.);
    bool head=uv.x==(first?16.:8.) && (uv.y==8.||uv.y==16.);
    bool limb=(uv.x==(first?48.:44.)||uv.x==(first?8.:4.)) && (uv.y==20.||uv.y==32.);
    if(!(torso||head||limb)){gl_Position=vec4(2,2,2,1);return;}
    // InventoryScreen uses a 30-unit player, with Y pointing down.
    float expansion=ashenMarked==3?1.48:1.05;
    if(ProjMat[3][3]!=0.)expansion*=abs(ProjMat[1][1])<.1?30.:1.;
    rayEye.xy+=corner*expansion*vec2(1.,sign(ProjMat[1][1]));
    // The proxy is only a rasterization surface. The volume stays on the actual bone.
    if(ProjMat[3][3]==0.)rayEye.z=min(-min(1.,.67*min(abs(ProjMat[0][0]),abs(ProjMat[1][1]))),rayEye.z);
    gl_Position=ProjMat*vec4(rayEye,1);
}


void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);

    vertexDistance = fog_distance(Position, FogShape);
#ifdef NO_CARDINAL_LIGHTING
    vertexColor = Color;
#else
    vertexColor = minecraft_mix_light(Light0_Direction, Light1_Direction, Normal, Color);
#endif
    lightMapColor = texelFetch(Sampler2, UV2 / 16, 0);
    overlayColor = texelFetch(Sampler1, UV1, 0);

    texCoord0 = UV0;
#ifdef APPLY_TEXTURE_MATRIX
    texCoord0 = (TextureMat * vec4(UV0, 0.0, 1.0)).xy;
#endif

    ashenArm();
}