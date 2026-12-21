"""Local armor projection experiment on the same packed geometry."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256,sha1
import sys
root=Path('.runtime_sandbox/m35_armature')
base=root/'inventory'
out=root/'projection'
out.mkdir(exist_ok=True)
def change(s,token,replacement):
    assert s.count(token)==1,token
    return s.replace(token,replacement)
def shader(s,ext):
    qualifier='out' if ext=='vsh' else 'in'
    s=change(s,qualifier+' vec3 originalEye;',f'noperspective {qualifier} vec3 originalEye;')
    s=change(s,qualifier+' vec2 corner;',f'noperspective {qualifier} vec2 corner;\nnoperspective {qualifier} vec2 armorUV;')
    if ext=='vsh':
        s=change(s,'void ashenArm(){','void ashenArm(){\n    armorUV=UV0;')
        s=change(s,'    gl_Position=ProjMat*vec4(rayEye,1);','''    // The proxy is only a rasterization surface. The volume stays on the actual bone.
    if(ProjMat[3][3]==0.)rayEye.z=min(-min(1.,.67*min(abs(ProjMat[0][0]),abs(ProjMat[1][1]))),rayEye.z);
    gl_Position=ProjMat*vec4(rayEye,1);''')
    else:
        s=change(s,'vec2 uv=texCoord0*','vec2 uv=armorUV*')
    return s
if '--pack' not in sys.argv:
    for ext in ['vsh','fsh']:
        (out/('test.'+ext)).write_text(shader((base/('test.'+ext)).read_text(),ext))
else:
    name='AshenRoyalRegalia.zip'
    assert sha256((base/name).read_bytes()).hexdigest()=='e1f71ce4743c3e80971a0fbd808c1530274837a0d983b532a2586ceb7b19c70e'
    with ZipFile(base/name) as old,ZipFile(out/name,'x') as new:
        for k in old.namelist():
            payload=old.read(k)
            if k.startswith('assets/ashen/shaders/core/armature.'):
                payload=shader(payload.decode(),k[-3:]).encode()
            new.writestr(ZipInfo(k),payload,ZIP_DEFLATED,9)
    print(sha1((out/name).read_bytes()).hexdigest(),sha256((out/name).read_bytes()).hexdigest())
