"""Validate final archive, including UV fallback and the decoded tile table."""
from trim_atlas import *
def run():
    stats=dict(entries=0)
    with zipfile.ZipFile(source/name) as old,zipfile.ZipFile(dest/name) as z:
        assert z.namelist()==old.namelist() and not z.testzip()
        atlas={target(r,c,t,i):i for i in range(2) for r in range(7) for c in range(4) for t in range(1,8)}
        for k in z.namelist():
            ref=old.read(k)
            data=z.read(k)
            if k.startswith('assets/ashen/shaders/core/armature.'):
                assert shader(ref.decode()).encode()==data
            elif k not in atlas:
                assert data==ref
            else:
                i=atlas.pop(k)
                original,vol=unpack(ref)
                a=np.array(Image.open(io.BytesIO(data)))
                h=352 if i else 672
                assert a.shape==(h,h*2,4) and np.array_equal(a[0,-1],original[0,-1])
                def native(im):
                    idx=((np.arange(512)+.5)*len(im)/256).astype(int)
                    view=im[idx[:256,None],idx]
                    view[:128,256:]=0
                    view[128:,448:]=0
                    return view
                assert np.array_equal(native(a),native(original))
                stream=np.concatenate([a[1:h//2-2,h+2:].reshape(-1,4),a[h//2:,7*h//4+2:].reshape(-1,4)])
                n=16384 if i else 65536
                addresses=stream[:n].view('<u2').reshape(-1)&32767
                tiles=np.zeros((len(addresses),16,4),np.uint8)
                mask=addresses!=0
                tiles[mask]=stream[n+(addresses[mask,None].astype(int)-1)*16+np.arange(16)]
                check=tiles.reshape(-1,32,32,32,2,4,2,4).transpose(0,1,4,2,5,3,6,7).reshape(vol.shape)
                assert np.array_equal(check,vol),k
                stats['entries']+=1
        assert not atlas
    stats.update(sha256=sha((dest/name).read_bytes()),bytes=(dest/name).stat().st_size)
    print(stats)
if __name__=='__main__':run()
