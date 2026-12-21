import hashlib,zipfile,json,io
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
z=zipfile.ZipFile(here/"AshenRoyalRegalia.zip")
o=zipfile.ZipFile(here/"AshenRoyalFoundry.zip")
assert all(z.read(n)==o.read(n) for n in o.namelist())
assert len(z.namelist())==len(set(z.namelist()))==len(o.namelist())+588
defs=[x for x in z.namelist() if x.startswith('assets/ashen/equipment/')]
assert len(defs)==196
checks={}
for name in defs:
 key=name.removeprefix('assets/ashen/equipment/').removesuffix('.json')
 layers=json.loads(z.read(name))['layers']
 assert set(layers)=={'humanoid','humanoid_leggings'}
 for kind,data in layers.items():
  assert data==[{'texture':'ashen:'+key}]
  im=Image.open(io.BytesIO(z.read(f'assets/ashen/textures/entity/equipment/{kind}/{key}.png')))
  assert im.mode=='RGBA' and im.size==(256,128)
  parts={'leggings':(0,64,64,128)} if kind=='humanoid_leggings' else {'helmet':(0,0,128,64),'body':(64,64,224,128),'boots':(0,64,64,128)}
  for k,box in parts.items():
   part=im.crop(box)
   assert part.getbbox()
   checks.setdefault(k,{}).setdefault(key[:-1],set()).add(hashlib.sha256(part.tobytes()).hexdigest())
for k,families in checks.items():print(k,len(families),min(map(len,families.values())),sum(map(len,families.values())))

assert all(len(v)==28 and all(len(ids)==7 for ids in v.values()) for v in checks.values())
for part in ['helmet','chestplate','leggings','boots']:
 spec=json.loads(z.read(f'assets/minecraft/items/iron_{part}.json'))['model']
 keys={case['when'].split(':')[1].replace('_'+part+'_t','_t') for case in spec['cases'] if case['when'].startswith('ashen:sentinel/')}
 assert keys=={n[len('assets/ashen/equipment/'):-5] for n in defs}
assert not any(n.startswith('assets/minecraft/equipment/') for n in z.namelist())
assert hashlib.sha1(Path(z.filename).read_bytes()).hexdigest() in (here.parents[1]/'src/main/java/com/ashenrealms/rpg/gui/RoyalUi.java').read_text(encoding='utf8')
