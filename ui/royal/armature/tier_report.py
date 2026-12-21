"""Verify packaged layers, per-slot GPU render deltas, paired coverage and original fallback."""
from ascension import *
import shutil
dest=Path('review/scale-04b/regalia/armature')/out.name
dest.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
records={'pack':sha((out/name).read_bytes()),'tiers':{}}
with zipfile.ZipFile(out/name) as z,zipfile.ZipFile(src) as base:
    assert z.namelist()==base.namelist()
    delta=[k for k in z.namelist() if z.read(k)!=base.read(k)]
    assert set(delta)=={path(t,i) for t in range(2,8) for i in [False,True]}|{'assets/ashen/shaders/core/armature.fsh'}
    prev={}
    for t in range(1,8):
        k=f'sentinel/human_vanguard_t{t}'
        layers=json.loads(z.read('assets/ashen/equipment/'+k+'.json'))['layers']
        frame={}
        for i,family in enumerate(['humanoid','humanoid_leggings']):
            assert layers[family]==[{'texture':'ashen:'+k}]
            data=z.read(path(t,i))
            a,v=unpack(data)
            if t>1:
                old=np.array(Image.open(io.BytesIO(base.read(path(t,i)))))
                w=len(a)
                idx=((np.arange(512)+.5)*w/256).astype(int)
                fallback=a[idx[:256,None],idx]
                fallback[:128,256:]=0
                assert np.array_equal(fallback,old if len(old)==256 else old.repeat(2,0).repeat(2,1))
            frame[family]=sha(data)
        for tag,label in [('true','classic'),('false','slim')]:
            file=out/f't{t}-{tag}.csv'
            rows=np.loadtxt(file,dtype=int,skiprows=1,delimiter=',')
            assert rows.shape==(720,5) and (2*rows[:,0]+rows[:,1]==np.arange(720)).all()
            frame[label]=int(rows[:,2:].sum())
            shutil.copyfile(file,dest/file.name)
        for piece in ['head','chest','legs','boots']:
            a=np.array(Image.open(out/f'{piece}-tier{t}-reel-0.png'))[95:654]
            frame[piece]=int((prev[piece]!=a).any(2).sum()) if piece in prev else None
            prev[piece]=a
        records['tiers'][t]=frame
        print(t,[frame[key] for key in ['classic','slim','head','chest','legs','boots']])
        shutil.copyfile(out/f'tier{t}-reel-0.png',dest/f't{t}.png')
    print(records['pack'])
    (dest/'tiers.json').write_text(json.dumps(records,indent=2))
    shutil.copyfile(out/'tiers.png',dest/'tiers.png')

