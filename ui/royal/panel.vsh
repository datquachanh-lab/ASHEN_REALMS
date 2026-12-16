#version 150
#moj_import <minecraft:fog.glsl>
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform int FogShape;
out float vertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;

void main() {
    vec4 view = ModelViewMat * vec4(Position, 1.);
    gl_Position = ProjMat * view;
    texCoord0 = UV0;
    vertexDistance = fog_distance(Position, FogShape);
    vertexColor = texelFetch(Sampler2, UV2 / 16, 0) * Color;
    // Only fully opaque, tagged title glyphs in the GUI orthographic projection.
    ivec4 tag = ivec4(round(Color * 255.));
    bool portrait = all(equal(tag, ivec4(253, 241, 199, 255)));
    bool forge = all(equal(tag, ivec4(251, 242, 198, 255)));
    if ((portrait || forge) && ProjMat[3][3] == 1. && ProjMat[1][1] < 0.) {
        vertexColor.rgb = vec3(1.);
        if (portrait) {
            vec2 gui = vec2(2. / ProjMat[0][0], -2. / ProjMat[1][1]);
            vec2 scale = min(vec2(1.54), (gui - 2.) / vec2(224.,156.));
            gl_Position.xy = (gl_Position.xy + vec2(0., 65. * ProjMat[1][1])) * scale;
        }
        gl_Position.z += ProjMat[2][2] * 390.;
    }
}
