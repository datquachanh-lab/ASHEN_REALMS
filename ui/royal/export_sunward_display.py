"""Export display-only geometry from Sunward. No inventory, world or plugin writes."""
from pathlib import Path
from itertools import combinations
import base64, hashlib, json, re, zipfile

root=Path(__file__).resolve().parents[2]
out=root/'review/scale-04b/regalia/study/display'
src=out/'Sunward.bbmodel'
read=lambda p:json.loads(p.read_bytes())
model=read(src)
elements={e['uuid']:e for e in model['elements']}
groups=model['outliner']
assert len(elements)==138 and len(groups)==8
def same_plane(items):
    hits=[]
    for a,b in combinations(items,2):
        for k in range(3):
            overlap=all(min(a['to'][j],b['to'][j])-max(a['from'][j],b['from'][j])>1e-6
                        for j in range(3) if j!=k)
            if overlap and any(abs(a[t][k]-b[t][k])<1e-6 for t in ('from','to')):
                hits.append([a['name'],b['name'],k])
    return hits
old=read(out.parent/src.name)
assert [e['name'] for e in old['elements']]==[e['name'] for e in model['elements']]
before=same_plane(old['elements'])
after=same_plane(model['elements'])
assert not after,after
def encode(o):return json.dumps(o,separators=(',',':'),sort_keys=True).encode()
files={'pack.mcmeta':encode({'pack':{'pack_format':46,'description':'Ashen Realms | Sunward studio'}})}
prefix='assets/ashen_study/'
materials={}
for i,t in enumerate(model['textures']):
    name=Path(t['name']).stem
    assert re.fullmatch('[a-z_]+',name)
    texture=base64.b64decode(t['source'].split(',')[1],validate=True)
    assert texture.startswith(b'\x89PNG')
    files[prefix+'textures/item/sunward/'+name+'.png']=texture
    materials[str(i)]='ashen_study:item/sunward/'+name
materials['particle']=materials['0']
manifest={}
def export(name,ids,pivot):
    cubes=[]
    for ident in ids:
        el=elements[ident]
        assert el['type']=='cube' and not any(el.get('rotation',[]))
        cube={key:[round(v-p+8,5) for v,p in zip(el[key],pivot)] for key in ['from','to']}
        assert all(-16<=x<y<=32 for x,y in zip(cube['from'],cube['to']))
        cube['faces']={}
        for side,f in el['faces'].items():
            assert not f.get('rotation') and str(f['texture']) in materials
            cube['faces'][side]={'texture':'#'+str(f['texture']),'uv':[v/2 for v in f['uv']]}
        cubes.append(cube)
    ref='sunward/'+name
    files[prefix+'items/'+ref+'.json']=encode({'model':{'type':'minecraft:model','model':'ashen_study:item/'+ref}})
    files[prefix+'models/item/'+ref+'.json']=encode({'textures':materials,'elements':cubes})
    manifest[name]=dict(origin=pivot,count=len(ids),offset_blocks=[x/16 for x in pivot])
export('full',list(elements),[0,16,0])
for g in groups:
    export(g['name'].lower(),g['children'],g['origin'])
pack=out/'Sunward-Display-1.21.4.zip'
with zipfile.ZipFile(pack,'w') as z:
    for name,data in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None and len(z.namelist())==len(files)==29
    def geometry(name):
        ref=json.loads(z.read(prefix+'items/sunward/'+name+'.json'))['model']
        assert ref['type']=='minecraft:model' and ref['model'].startswith('ashen_study:')
        spec=json.loads(z.read(prefix+'models/'+ref['model'].split(':')[1]+'.json'))
        for c in spec['elements']:
            for key in ['from','to']:
                c[key]=[round(x+p-8,5) for x,p in zip(c[key],manifest[name]['origin'])]
            assert set(c['faces'])==set('north south east west up down'.split())
            for f in c['faces'].values():
                path=spec['textures'][f['texture'][1:]].split(':')[1]
                assert z.read(prefix+'textures/'+path+'.png').startswith(b'\x89PNG')
                assert f['uv']==[0,0,16,16]
            yield encode(c)
    full=sorted(geometry('full'))
    pieces=sorted(c for name in manifest if name!='full' for c in geometry(name))
    assert full==pieces and len(full)==138
    for raw,el in zip(geometry('full'),model['elements']):
        c=json.loads(raw)
        for key in ['from','to']:
            assert all(abs(x-y)<1e-5 for x,y in zip(c[key],el[key]))
        for key,face in c['faces'].items():
            assert face['texture']=='#'+str(el['faces'][key]['texture'])
            assert [v*2 for v in face['uv']]==el['faces'][key]['uv']
receipt=dict(pack_sha256=hashlib.sha256(pack.read_bytes()).hexdigest(),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
             same_direction_overlaps_before=before,same_direction_overlaps_after=after,
             groups=manifest,round_trip_faces=len(full)*6,minecraft_load='NOT_RUN',player_attachment='NOT_IMPLEMENTED')
(out/'display.json').write_text(json.dumps(receipt,indent=2),'utf8')
print(len(before),len(after),len(full),receipt['pack_sha256'])

