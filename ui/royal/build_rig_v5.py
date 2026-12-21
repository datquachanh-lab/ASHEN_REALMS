"""Compile an offline rig inspection page from the approved BBMODEL files."""
from pathlib import Path
import json,base64,hashlib,struct
here=Path(__file__).resolve().parent
root=here.parents[1]
source=root/'asset_workspace/characters_14_v5'
out=root/'review/scale-04b/regalia/rig'
out.mkdir(exist_ok=True)
def b64(data):return base64.b64encode(data).decode()
def verified(p,expected):
    data=p.read_bytes()
    assert hashlib.sha256(data).hexdigest()==expected,p
    return data
assets={}
for row in json.loads((source/'Manifest.json').read_bytes()):
    name=row['model']
    file=source/'Models'/name.rsplit('_',1)[0]/name
    m=json.loads(verified(file.with_suffix('.bbmodel'),row['model_sha256']))
    atlas=verified(file.with_suffix('.png'),row['atlas_sha256'])
    assert row['art_status']=='OWNER_APPROVED'
    groups={g['uuid']:g for g in m['groups']}
    pivots={g['name']:g['origin'] for g in groups.values()}
    byid={e['uuid']:e for e in m['elements']}
    seen=set()
    parts=[]
    bounds=[]
    for tree in m['outliner']:
        g=groups[tree['uuid']]
        assert not any(g['rotation'])
        bone=g['name']
        if bone in ('Hair','Hood','Crown','Beard','Horns','Ears','Halo'):bone='Head'
        vbo=bytearray()
        labels=[]
        cloth=bytearray()
        emblems=[]
        for uid in tree['children']:
            e=byid[uid]
            assert uid not in seen and not any(e['rotation'])
            seen.add(uid)
            flap=bone=='Torso' and e['name'] in ('Surcoat','Braid','Woven sigil','Thread','Cross staff','Cross arms')
            (emblems if flap else labels).append(e['name'])
            for f in e['faces'].values():
                assert len(f['vertices'])==3 and f['texture']==0
                for k in f['vertices']:
                    point=[a+b for a,b in zip(e['vertices'][k],e['origin'])]
                    bounds.append(point)
                    uv=f['uv'][k]
                    stream=cloth if flap else vbo
                    stream+=struct.pack('<5f',*point,uv[0]/m['resolution']['width'],uv[1]/m['resolution']['height'])
        parts.append([bone,pivots[bone],b64(vbo),labels])
        if cloth:
            parts.append(['Tabard',[0,pivots['Torso'][1]+.8,-3],b64(cloth),emblems])
    assert seen==byid.keys() and len(seen)==row['meshes']
    for side in ('L','R'):
        arm=next(p[3] for p in parts if p[0]=='Arm '+side)
        assert 'Fist' in arm and 'Sleeve' in arm and 'Gauntlet' in arm,(name,arm)
    low=min(v[1] for v in bounds)
    high=max(v[1] for v in bounds)
    assert abs((high-low)-row['extent_xyz'][1])<.002
    assert len(bounds)==3*row['triangles']
    assets[name]=dict(width=2*max((x*x+z*z)**.5 for x,y,z in bounds),parts=parts,atlas=b64(atlas),height=high-low,center=(low+high)/2,count=len(seen),tris=len(bounds)//3)
assert len(assets)==14
page=(here/'rig_v5.html.in').read_text('utf8').replace('V5_DATA',json.dumps(assets,separators=(',',':')))
(out/'V5-motion.html').write_text(page,'utf8')
print(len(assets),sum(v['tris'] for v in assets.values()))
