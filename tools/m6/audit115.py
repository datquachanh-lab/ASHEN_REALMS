"""Verify the generated resource pack against Summit114 and the editable source."""
import base64, io, json
from zipfile import ZipFile
from PIL import Image
from pack115 import s, check, pack, kit, model, pin, base, name

expected='225d9aec3601945ad9b74331a06abff38781fc6db3ae9adfe959e0dee6872c80'
dispatch='bettermodel_modern/assets/bettermodel/items/bm_models.json'


def audit():
    check(s.digest(kit.read_bytes())==base['kit'] and s.digest(pack.read_bytes())==expected,'kit or pack')
    check(s.digest(model.read_bytes())==pin,'source')
    doc=json.loads(model.read_bytes())
    with ZipFile(kit) as src, ZipFile(io.BytesIO(src.read('plugins/BetterModel/build.zip'))) as a, ZipFile(pack) as b:
        old,new=set(a.namelist()),set(b.namelist())
        check(len(new)==len(b.namelist())==6907 and old<new and len(old)==6847,'pack delta')
        check([k for k in old if a.read(k)!=b.read(k)]==[dispatch],'unexpected change')
        def entries(z):
            out=json.loads(z.read(dispatch))['model']['entries']
            check([e['threshold'] for e in out]==list(range(1,len(out)+1)),'dispatch order')
            return out
        before=entries(a)
        allrows=entries(b)
        added=[r for r in allrows if name in str(r)]
        kept=[r for r in allrows if r not in added]
        check(len(added)==9 and [r['model'] for r in kept]==[r['model'] for r in before],'model remap')
        refs=[]
        for r in added:
            obj=r['model']
            for part in obj.get('models',[obj]):
                refs.append('bettermodel_modern/assets/bettermodel/models/'+part['model'].split(':')[1]+'.json')
        tex='item/'+name+'_'+name
        png='assets/bettermodel/textures/'+tex+'.png'
        check(set(refs)|{png}==new-old and len(refs)==59,'pack paths')
        count=0
        for key in refs:
            j=json.loads(b.read(key))
            check(set(j['textures'].values())=={'bettermodel:'+tex},'textures')
            for cube in j['elements']:
                check(len(cube['faces'])==6 and all(f['texture']=='#0' and all(0<=u<=16 for u in f['uv']) for f in cube['faces'].values()),key)
                count+=1
        check(count==len(doc['elements'])==264,'cube count')
        def rgba(data):
            img=Image.open(io.BytesIO(data))
            check(img.size==(256,256),'dimensions')
            return img.convert('RGBA').tobytes()
        check(rgba(b.read(png))==rgba(base64.b64decode(doc['textures'][0]['source'].split(',')[1])),'pixels')
        return dict(model=pin,tower=expected,parts=len(refs),cubes=count,old_entries=len(kept),
                    shifted=sum(u['threshold']!=v['threshold'] for u,v in zip(kept,before)),
                    new_thresholds=[r['threshold'] for r in added],clips=[a['name'] for a in doc['animations']])


if __name__=='__main__':print(json.dumps(audit()))
