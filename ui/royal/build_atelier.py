"""Build Atelier + Compact against a local 1.21.4 client. No Mojang textures or models bundled."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
import yaml

root=Path(__file__).resolve().parents[2]
art=root/'art/atelier_evolution/Ashen_T1_T7.zip'
ui=root/'ui/royal'
config=yaml.safe_load((root/'src/main/resources/config/items.yml').read_bytes())
materials={t['id']:t['asset']['placeholder-key'].lower() for t in config['items'] if t['id'].startswith('wpn_')}
assert len(materials)==12
output=ui/'AshenRoyalAtelier.zip'
files={}
def encode(v):
    return json.dumps(v,separators=(',',':'),sort_keys=True).encode()
def selector(path,entries,fallback):
    assert len(entries)==len(set(e['visual'] for e in entries))
    cases=[{'when':e['visual'],'model':{'type':'minecraft:model','model':e['visual'].replace(':',':item/')}} for e in entries]
    files[path]=encode({**fallback,'model':{'type':'minecraft:select','property':'minecraft:custom_model_data',
                                          'index':0,'cases':cases,'fallback':fallback['model']}})
with zipfile.ZipFile(ui/'AshenRoyalCompact.zip') as compact, zipfile.ZipFile(art) as pack, zipfile.ZipFile(sys.argv[1]) as client:
    assert json.loads(client.read('version.json'))['id']=='1.21.4'
    for f in compact.namelist():
        if not f.endswith('/'):files[f]=compact.read(f)
    assert json.loads(files['pack.mcmeta'])['pack']['pack_format']==46
    entries=json.loads(pack.read('manifest.json'))
    assert len(entries)==588
    for f in pack.namelist():
        if f.startswith('assets/'):
            assert f not in files
            files[f]=pack.read(f)
    for mat in sorted(set(materials.values())):
        path='assets/minecraft/items/'+mat+'.json'
        fallback=json.loads(compact.read(path) if path in files else client.read(path))
        selector(path,[e for e in entries if materials[e['template']]==mat],fallback)
    for item in materials:
        path='assets/ashen/items/smith/'+item+'.json'
        selector(path,[e for e in entries if e['template']==item],json.loads(files[path]))
    for e in entries:
        key=e['visual']
        target=key.split(':')[1]
        assert json.loads(files['assets/ashen/items/'+target+'.json'])['model']['model']=='ashen:item/'+target
        for path in ['assets/minecraft/items/'+materials[e['template']]+'.json','assets/ashen/items/smith/'+e['template']+'.json']:
            spec=json.loads(files[path])['model']
            assert [c['model']['model'] for c in spec['cases'] if c['when']==key]==['ashen:item/'+target]
            original=compact if path in compact.namelist() else client
            assert spec['fallback']==json.loads(original.read(path))['model']
files['pack.mcmeta']=encode({'pack':{'pack_format':46,'description':'Ashen Realms / Royal Atelier / 1.21.4'}})
with zipfile.ZipFile(output,'w') as z:
    for name in sorted(files):
        z.writestr(zipfile.ZipInfo(name),files[name],compress_type=zipfile.ZIP_DEFLATED)
print(len(files),hashlib.sha1(output.read_bytes()).hexdigest())
