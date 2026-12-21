"""Check the final archive by decoding the actual equipment data and fallback UVs."""
from houses import *
import csv,collections
dest=root/'review/scale-04b/regalia/armature/houses'
derived='--inlay' in sys.argv
if derived:
    from filigree import dest as candidate
    src=out/name
    out=candidate
    dest=dest.parent/candidate.name
dest.mkdir(exist_ok=True)
records=[]
def verify():
    with zipfile.ZipFile(out/name) as z,zipfile.ZipFile(src) as old:
        assert z.namelist()==old.namelist() and z.testzip() is None
        processed=set()
        for r in range(7):
            for c in range(4):
                prev={}
                for t in range(1,8):
                    label=key(r,c,t)
                    entry={'set':label}
                    layers=json.loads(z.read('assets/ashen/equipment/sentinel/'+label+'.json'))['layers']
                    for inner,family in enumerate(['humanoid','humanoid_leggings']):
                        assert layers[family]==[{'texture':'ashen:sentinel/'+label}]
                        k=target(r,c,t,inner)
                        data=z.read(k)
                        processed.add(k)
                        img,fields=unpack(data)
                        w=len(img)
                        assert w==(448 if inner else 832)
                        assert tuple(img[0,-1])==(147,53,226 if inner else 225,255)
                        if derived:
                            previmg,original=unpack(old.read(k))
                            assert np.array_equal(fields[...,3],original[...,3])
                            assert np.array_equal(img[w//2:],previmg[w//2:])
                            assert np.array_equal(img[:,:w],previmg[:,:w])
                            if t==1:assert data==old.read(k)
                        elif (r,c)==(0,0):assert data==old.read(k)
                        else:
                            previmg=np.array(Image.open(io.BytesIO(old.read(k))))
                            if len(previmg)==128:previmg=previmg.repeat(2,0).repeat(2,1)
                            idx=((np.arange(512)+.5)*w/256).astype(int)
                            fallback=img[idx[:256,None],idx]
                            fallback[:128,256:]=0
                            assert np.array_equal(fallback,previmg)
                        entry[family]=sha(data)
                        for block,part in zip(fields,['legs'] if inner else ['arms','torso','helmet','boots']):
                            pos=np.argwhere(block[...,3]>127)
                            lo,hi={'legs':((0,46,0),(64,128,48)),'arms':((6,25,0),(64,128,54)),'torso':((0,4,2),(76,94,62)),'helmet':((8,43,0),(64,104,64)),'boots':((11,14,13),(63,62,48))}[part]
                            assert (pos.min(0)>=lo).all() and (pos.max(0)<hi).all(),(label,part,pos.min(0),pos.max(0))
                            entry[part]=sha(block.tobytes())
                            entry[part+'_change']=int((block!=prev[part]).any(3).sum()) if t>1 else None
                            prev[part]=block.copy()
                    records.append(entry)
            print('decoded',races[r],flush=True)
        assert len(processed)==392 and len(records)==196
        for k in z.namelist():
            if k not in processed and (derived or k!='assets/ashen/shaders/core/armature.fsh'):assert z.read(k)==old.read(k)
    for part in ['helmet','torso','arms','boots','legs']:
        print(part,len(set(x[part] for x in records)),[x['set'] for x in records if x[part+'_change']==0])
    print(sha((out/name).read_bytes()))
    (dest/'inventory.json').write_text(json.dumps(records,indent=2))
def checkviews():
    rows=list(csv.DictReader((out/'results/views.csv').open()))
    actual={(a['key'],a['sex'],a['shape'],int(a['frame'])) for a in rows}
    expected={(key(r,c,t),sex,form,frame) for r in range(7) for c in range(4) for t in range(1,8) for sex in ('MALE','FEMALE') for form in ('slim','classic') for frame in (0,1,152,240,300)}
    assert actual==expected and len(rows)==len(expected)
    errors=[a for a in rows if int(a['sleeve'])]
    print('exposure',len(errors),'/',len(rows),errors[:2])
    print('minimum coverage',min(int(a['pixels']) for a in rows))
if __name__=='__main__':
    if '--views' in sys.argv:checkviews()
    else:verify()