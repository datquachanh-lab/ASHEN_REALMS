"""Lossless Sentinel 2x4x2 tile store. Preserve native biped UVs including a guard band."""
from filigree import dest as source
from houses import *
import shutil,struct,zlib
dest=lab/'slate'
def png(a):
    # PNG predictor 0 preserves repeated sparse pages far better than adaptive filters.
    h,w,c=a.shape
    assert c==4 and a.dtype==np.uint8
    scan=np.zeros((h,w*4+1),np.uint8)
    scan[:,1:]=a.reshape(h,-1)
    def chunk(kind,data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
    return (bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))
            +chunk(b'IDAT',zlib.compress(scan.tobytes(),6))+chunk(b'IEND',b''))
def shader(s):
    if 'ivec2(1664,832)' in s:
        return s.replace('1664,832','1344,672').replace('896,448','704,352')
    start=s.index('        int w=ashenMarked==3?832:448;')
    end=s.index('        if(sampleColor.a>.5)',start)
    return s[:start]+"""        int w=ashenMarked==3?672:352;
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
"""+s[end:]
def convert(data,inner):
    old,volume=unpack(data)
    h=352 if inner else 672
    center=((np.arange(512)+.5)*len(old)/256).astype(int)
    uv=old[center[:256,None],center]
    uv[:128,256:]=0
    assert not uv[128:,448:].any()
    coords=((np.arange(h*2)+.5)*256/h).astype(int)
    a=uv[coords[:h,None],coords]
    blocks=volume.reshape(-1,32,2,32,4,32,2,4).transpose(0,1,3,5,2,4,6,7).reshape(-1,64)
    used=blocks.any(1)
    table,ix=np.unique(blocks[used].view('V64'),return_inverse=True)
    assert 0<len(table)<32768
    ids=np.zeros(len(blocks),'<u2')
    ids[used]=ix.ravel()+1
    header=ids.view('u1').reshape(-1,4)
    header[:,3]|=128
    flat=np.concatenate([header,table.view('u1').reshape(-1,4)])
    a[0,-1]=old[0,-1]
    top=a[1:h//2-2,h+2:]
    side=a[h//2:,h*7//4+2:]
    room=top.size//4+side.size//4
    assert len(flat)<=room,(len(flat),room)
    blob=np.zeros((room,4),'u1')
    blob[:len(flat)]=flat
    top[:]=blob[:top.size//4].reshape(top.shape)
    side[:]=blob[top.size//4:].reshape(side.shape)
    out=io.BytesIO(png(a))
    image=np.array(Image.open(io.BytesIO(out.getvalue())))
    lookup=((np.arange(512)+.5)*h/256).astype(int)
    fallback=image[lookup[:256,None],lookup]
    fallback[:128,256:]=0
    fallback[128:,448:]=0
    assert np.array_equal(fallback,uv)
    assert not image[h//2-2:h//2,h:].any() and not image[h//2:,h*7//4:h*7//4+2].any()
    # Decode the serialized image independently using the shader addressing rules.
    idx=np.arange(len(blocks))//2
    pairs=image[1+idx//(h-2),h+2+idx%(h-2)].copy().view('<u2')
    pages=(pairs[np.arange(len(idx)),np.arange(len(idx))%2]&32767).astype(int)
    addr=len(header)+16*(pages[pages!=0,None]-1)+np.arange(16)
    lower=addr-(h-2)*(h//2-3)
    pitch=np.where(lower<0,h-2,h//4-2)
    off=np.where(lower<0,addr,lower)
    rgba=image[np.where(lower<0,1,h//2)+off//pitch,2*h-pitch+off%pitch]
    restored=np.zeros_like(blocks)
    restored[pages!=0]=rgba.reshape(-1,64)
    assert np.array_equal(restored,blocks)
    return out.getvalue(),room-len(flat)
def build():
    assert sha((source/name).read_bytes())=='6aa1de2e7266c60472c5498cf783f795b63a5a29b77a82e7d2c1630f25a2b2d5'
    dest.mkdir(exist_ok=True)
    changes={target(r,c,t,i):i for i in (0,1) for r in range(7) for c in range(4) for t in range(1,8)}
    for f in ('skin.zip','reel.tsv'):shutil.copyfile(source/f,dest/f)
    free=[]
    with zipfile.ZipFile(source/name) as z,zipfile.ZipFile(dest/name,'x') as out:
        for k in z.namelist():
            raw=z.read(k)
            if k in changes:
                raw,remaining=convert(raw,changes.pop(k))
                free.append(remaining)
                if len(free)%49==0:print(len(free),min(free),flush=True)
            elif k.startswith('assets/ashen/shaders/core/armature.'):
                test='test.'+k.split('.')[-1]
                (dest/test).write_text(shader((source/test).read_text()))
                raw=shader(raw.decode()).encode()
            out.writestr(zipfile.ZipInfo(k),raw,zipfile.ZIP_DEFLATED,6)
    assert not changes
    print(sha((dest/name).read_bytes()))
if __name__=='__main__':build()


