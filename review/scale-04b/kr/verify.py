"""Verify the packaged supply contract offline with the runtime YAML and the real zip files."""
import hashlib, io, json, sys, zipfile
from pathlib import Path
from PIL import Image
import yaml

if not __debug__:
    raise RuntimeError("enable assertions")
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
candidate=Path(sys.argv[1])
archive=Path('ui/royal/AshenRoyalFoundry.zip')
parent=archive.with_name('AshenRoyalSentinel.zip')
sha=hashlib.sha1(archive.read_bytes()).hexdigest()
with zipfile.ZipFile(candidate) as jar:
    cfg=yaml.safe_load(jar.read('config/items.yml'))
    recipes=yaml.safe_load(jar.read('config/recipes.yml'))['recipes']
    assert sha.encode() in jar.read('com/ashenrealms/rpg/gui/RoyalUi.class')
    for key in ('items','recipes'):
        assert jar.read(f'config/{key}.yml')==Path(f'src/main/resources/config/{key}.yml').read_bytes()
with zipfile.ZipFile(archive) as z, zipfile.ZipFile(parent) as old:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    assert all(z.read(f)==old.read(f) for f in old.namelist() if f!='pack.mcmeta')
    assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==46
    keys=set()
    pixels=set()
    for i,v in enumerate(cfg['materials']+cfg['stones']):
        path='mat/floor_%02d'%(i+1) if i<14 else 'stone/t%d'%(i-13)
        assert v['asset']['model-key']=='ashen:'+path and v['id']==path.replace('/','_')
        key='ashen:item/'+path
        assert json.loads(z.read(f'assets/ashen/items/{path}.json'))['model']==dict(type='minecraft:model',model=key)
        assert json.loads(z.read(f'assets/ashen/models/item/{path}.json'))==dict(parent='minecraft:item/generated',textures={'layer0':key})
        with Image.open(io.BytesIO(z.read(f'assets/ashen/textures/item/{path}.png'))) as image:
            assert image.size==(32,32) and image.mode=='RGBA'
            assert image.getchannel('A').getextrema()==(0,255)
            pixels.add(hashlib.sha256(image.tobytes()).hexdigest())
        keys.add(v['id'])
    assert len(keys)==len(pixels)==21
    assert len(set(z.namelist())-set(old.namelist()))==63
used={r[field]['id'] for r in recipes for field in ('material-a','material-b')}
assert len(recipes)==18 and used <= keys
print(json.dumps(dict(jar=digest(candidate),pack=digest(archive),sha1=sha,parent=digest(parent),
                      art=len(keys),recipes=len(recipes),used=sorted(used),
                      unused=sorted(k for k in keys-used if k.startswith('mat_'))),indent=2))
