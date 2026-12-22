"""Local NMinimap overlay for the Ashen 1.21.4 pack. Does not install or send anything."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import os
import re

root=Path(__file__).resolve().parents[2]/'.runtime_sandbox/m4_plugins88'
plugins=root/'authtrial/server/plugins'
core='assets/minecraft/shaders/core/rendertype_text.'
inc='assets/nminimap/shaders/include/'
v=core+'vsh'
f=core+'fsh'
def require(ok,reason):
    if not ok:raise ValueError(reason)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build():
    base=plugins/'AshenRPG/AshenRoyalRegalia.zip'
    require(sha(base)=='9bf1f28849485195ee3825d5d695aa92d8bdf8f8aeda2a100f85f93acfc58c10','Regalia')
    require(sha(plugins/'NMinimap.jar')=='3065001f7a398c13d9f923b370664d6621d88978dd1286bbc4164abff0513eb3','NMinimap')
    with ZipFile(plugins/'NMinimap/built-pack.zip') as source,ZipFile(base) as regalia:
        assets={name:source.read(name) for name in source.namelist() if name.startswith('assets/nminimap/') and not name.endswith('/')}
        require(not (set(assets)&set(regalia.namelist())) and f not in regalia.namelist(),'conflict')
        original=regalia.read(v).decode()
    require(original.startswith('#version 150') and original.count('void main() {')==1,'Regalia shader')
    # Convert GUI pixels via the orthographic projection. 1.21.4 has no ScreenSize in this program.
    assets[inc+'config.glsl']=b"""#define MAP_ABSOLUTE_SIZES
#define MAP_OFFSET vec2(8.0)
#define MAP_SIZE vec2(86.0)
#define MAP_CONTENT_SIZE 127
#define MAP_CROP_RADIUS (MAP_CONTENT_SIZE/2.0)
"""
    varyings="""flat {io} int custom;
{io} vec2 uvCoord;
flat {io} vec3 b_meta;
flat {io} vec4 box;
"""
    start=original.replace("void main() {",varyings.replace('{io}','out')+"""
uniform sampler2D Sampler0;
#define MAP_DEPTH -0.9999
#define MARKER_DEPTH -0.9999
#define NO_PARAMS
#define sphericalVertexDistance vertexDistance
#define cylindricalVertexDistance vertexDistance
#moj_import <nminimap:config.glsl>
#moj_import <nminimap:vertex_utils.glsl>
void main() {
    custom=0;
    uvCoord=vec2(0);
    b_meta=vec3(0);
    box=vec4(0);""")
    assets[v]=(start.rstrip()[:-1]+"""
    if (!portrait && !forge) {
        vec2 ScreenSize=vec2(2.0/abs(ProjMat[0][0]),2.0/abs(ProjMat[1][1]));
        #moj_import <nminimap:vertex_body.glsl>
    }
}
""").encode()
    assets[f]=("""#version 150
#moj_import <minecraft:fog.glsl>
#moj_import <nminimap:config.glsl>
uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
out vec4 fragColor;
"""+varyings.replace('{io}','in')+"""
void main() {
    vec4 color=texture(Sampler0,texCoord0)*vertexColor*ColorModulator;
    #moj_import <nminimap:fragment_body.glsl>
    if (color.a < 0.1) discard;
    fragColor=linear_fog(color,vertexDistance,FogStart,FogEnd,FogColor);
}
""").encode()
    assets['pack.mcmeta']=json.dumps(dict(pack=dict(pack_format=46,description='Ashen QA / Compass 88 / 1.21.4'))).encode()
    # Resolve includes into local scratch files for a driver compile only. No client files in the overlay.
    with ZipFile(Path(os.environ['APPDATA'])/'.minecraft/versions/1.21.4/1.21.4.jar') as game:
        def resolve(m):
            key='assets/'+m[1]+'/shaders/include/'+m[2]
            raw=assets[key] if key in assets else game.read(key)
            return '\n'+raw.decode().replace('\r','')+'\n'
        for n in [v,f]:
            expanded=re.sub(r'#moj_import <(\w+):([^>]+)>',resolve,assets[n].decode())
            require('#moj_import' not in expanded,n)
            (root/Path(n).name).write_text(expanded,encoding='utf8')
    dest=root/'Compass88-Regalia.zip'
    with ZipFile(base) as pack:
        for key in pack.namelist():
            if key!=v:assets[key]=pack.read(key)
    with ZipFile(dest,'x') as z:
        for name,data in sorted(assets.items()):
            z.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
    print(len(assets),dest.stat().st_size,sha(dest),hashlib.sha1(dest.read_bytes()).hexdigest())

if __name__=='__main__':build()
