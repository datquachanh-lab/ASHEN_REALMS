"""Add optional Sentinel inventory visuals to Royal Atelier. Uses a local Java 1.21.4 archive."""
import hashlib, json, sys, zipfile
from pathlib import Path
import yaml

ui = Path(__file__).resolve().parent
root = ui.parents[1]
gear = root / 'art/atelier_sentinel/Sentinel.zip'
parent = ui / 'AshenRoyalAtelier.zip'
assert hashlib.sha1(parent.read_bytes()).hexdigest() == '8ff4d943d24ea680bf4c6d6cdbe8919df9fcd555'
templates = yaml.safe_load((root / 'src/main/resources/config/items.yml').read_bytes())['items']
materials = {t['id']: t['asset']['placeholder-key'].lower() for t in templates if t.get('set-id') == 'ashen_sentinel_set'}
assert len(materials) == 6
def encode(v):
    return json.dumps(v,separators=(',',':'),sort_keys=True).encode()

with zipfile.ZipFile(parent) as base, zipfile.ZipFile(gear) as pack, zipfile.ZipFile(sys.argv[1]) as client:
    assert json.loads(client.read('version.json'))['id'] == '1.21.4'
    files = {f:base.read(f) for f in base.namelist()}
    assert json.loads(files['pack.mcmeta'])['pack']['pack_format'] == 46
    for f in pack.namelist():
        if f.startswith('assets/'):
            assert f.startswith('assets/ashen/') and f not in files
            files[f] = pack.read(f)
    branches = {}
    names = {m['name'] for m in json.loads(pack.read('manifest.json'))}
    assert len(names) == 1176
    for name in sorted(names):
        slot = name.split('_')[-2]
        template = ('acc_' if slot in ('ring','amulet') else 'armor_')+'ashen_'+slot
        model = json.loads(files['assets/ashen/items/sentinel/'+name+'.json'])['model']
        assert model == {'type':'minecraft:model','model':'ashen:item/sentinel/'+name}
        spec = json.loads(files['assets/ashen/models/item/sentinel/'+name+'.json'])
        assert spec['textures']['0']==model['model'] and files['assets/ashen/textures/item/sentinel/'+name+'.png']
        for path in ['minecraft/items/'+materials[template],'ashen/items/smith/'+template]:
            branches.setdefault('assets/'+path+'.json',[]).append(dict(when='ashen:sentinel/'+name,model=model))
    for path,cases in branches.items():
        original = json.loads(files[path] if path in files else client.read(path))
        files[path] = encode({**original,'model':dict(type='minecraft:select',property='minecraft:custom_model_data',
                                                index=0,cases=cases,fallback=original['model'])})
    files['pack.mcmeta'] = encode({'pack':{'pack_format':46,'description':'Ashen Realms / Royal Sentinel / 1.21.4'}})
    output = ui/'AshenRoyalSentinel.zip'
    with zipfile.ZipFile(output,'w') as z:
        for f in sorted(files):
            z.writestr(zipfile.ZipInfo(f),files[f],compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        for path,cases in branches.items():
            spec = json.loads(z.read(path))['model']
            assert spec['cases']==cases and len({c['when'] for c in cases})==len(cases)
            assert spec['fallback']==json.loads((base if path in base.namelist() else client).read(path))['model']
        assert all(z.read(f)==base.read(f) for f in base.namelist() if f not in branches and f!='pack.mcmeta')
print(len(files),len(branches),hashlib.sha1(output.read_bytes()).hexdigest())
