"""Run from repo root with Python, PyYAML, Pillow, Java 21 and existing KP offline dependencies."""
import collections, hashlib, io, json, os, subprocess, sys, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
import yaml

if not __debug__:
    raise RuntimeError("Assertions required")
here=Path(__file__).resolve().parent
target=Path('.runtime_sandbox/kp_sentinel/target').resolve()
jar=target/'AshenRPG.jar'
hash256=lambda path:hashlib.sha256(path.read_bytes()).hexdigest().upper()
assert hash256(jar)==json.loads((here.parent/'kp/result.json').read_bytes())['core']
with ZipFile(jar) as z:
    cfg=yaml.safe_load(z.read('config/items.yml'))
materials={v['id']:v['asset']['placeholder-key'].lower() for v in cfg['items']}
assert len(materials)==18
xml=next((target/'surefire-reports').glob('*SentinelArtTest.xml'))
cp=ET.parse(xml).find(".//property[@name='java.class.path']").get('value').split(os.pathsep)
libs=[Path(p) for p in cp if p.endswith('.jar')]
assert libs and all(p.is_file() and p.resolve().is_relative_to((Path.home()/'.m2/repository').resolve()) for p in libs)
with tempfile.TemporaryDirectory(dir=target.parent) as d:
    cp=os.pathsep.join(map(str,[jar,*libs,d]))
    subprocess.run(['javac','-proc:none','-cp',cp,'-d',d,str(here/'VisualKeys.java')],check=True)
    raw=subprocess.check_output(['java','-cp',cp,'com.ashenrealms.rpg.gui.VisualKeys',str(jar),*sorted(materials)],text=True)
hashes,*lines=raw.splitlines()
paths=[Path('ui/royal/AshenRoyal'+s+'.zip') for s in ['Compact','Atelier','Sentinel']]
assert hashes.split()==[hashlib.sha1(p.read_bytes()).hexdigest() for p in paths]
compact,old,pack=[ZipFile(p) for p in paths]
client=ZipFile(sys.argv[1])
assert json.loads(client.read('version.json'))['id']=='1.21.4'
for z in (compact,old,pack):
    assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
    assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==46
assert not any('/equipment/' in f or '/textures/entity/equipment/' in f for f in set(pack.namelist())-set(old.namelist()))

def read(z,path):
    return json.loads((z if path in z.NameToInfo else client).read(path))
def route(model,expected):
    assert model['type']=='minecraft:select' and model['property']=='minecraft:custom_model_data' and model.get('index',0)==0
    cases={e['when']:e['model'] for e in model['cases']}
    assert len(cases)==len(model['cases']) and cases==expected
    return model['fallback']

routes=collections.defaultdict(dict)
variants=collections.defaultdict(set)
inputs=set()
for line in lines:
    template,race,role,tier,icon,key=line.split()
    assert (template,race,role,tier) not in inputs
    inputs.add((template,race,role,tier))
    assert icon=='ashen:smith/'+template
    base=race.lower()+'_'
    if template.startswith('wpn_'):
        name='atelier/'+base+template[4:]
    else:
        name='sentinel/'+base+role.lower()+'_'+template.split('_')[-1]
    name+='_'+tier.lower()
    assert key=='ashen:'+name
    variants[template].add(name)
    expected=dict(type='minecraft:model',model='ashen:item/'+name)
    for path in ['assets/minecraft/items/'+materials[template]+'.json','assets/ashen/items/smith/'+template+'.json']:
        routes[path][key]=expected
assert len(inputs)==18*7*4*7
skills={}
for path,cases in routes.items():
    original=read(compact,path)
    previous=read(old,path)
    latest=read(pack,path)
    assert route(latest['model'],cases)==original['model']
    if all(k.startswith('ashen:atelier/') for k in cases):
        assert previous==latest
    else:
        assert previous==original
    if '/minecraft/' in path:
        vanilla=read(client,path)
        if original!=vanilla:
            skill={'golden_sword':'counter_stance','iron_axe':'heavy_strike','emerald':'elven_focus'}[Path(path).stem]
            expected={'ashen:'+skill:dict(type='minecraft:model',model='ashen:item/'+skill)}
            assert route(original['model'],expected)==vanilla['model']
            assert not (set(cases) & expected.keys())
            assert {**original,'model':vanilla['model']}==vanilla
            skills[Path(path).stem]=skill
    assert {k:v for k,v in original.items() if k!='model'}=={k:v for k,v in latest.items() if k!='model'}
assert len(skills)==3
totals={}
for template,names in variants.items():
    assert len(names)==(49 if template.startswith('wpn_') else 196)
    counts=[]
    for name in names:
        model='ashen:item/'+name
        assert read(pack,'assets/ashen/items/'+name+'.json')['model']==dict(type='minecraft:model',model=model)
        obj=read(pack,'assets/ashen/models/item/'+name+'.json')
        assert obj['textures']['0']==model
        assert obj['textures']['particle'] in ('#0',model)
        with Image.open(io.BytesIO(pack.read('assets/ashen/textures/item/'+name+'.png'))) as tex:
            assert tex.size==(64,64)
            tex.load()
        assert obj['elements'] and 'gui' in obj['display']
        counts.append(len(obj['elements']))
        for el in obj['elements']:
            assert all(-16<=lo<hi<=32 for lo,hi in zip(el['from'],el['to'],strict=True))
            for face in el['faces'].values():
                assert face['texture']=='#0' and all(0<=i<=16 for i in face['uv'])
    totals[template]=dict(visuals=len(names),max_cuboids=max(counts))
report=dict(scope='offline compiled keys + archives, no client rendering',core=hash256(jar),
            sha1=dict(zip([p.name for p in paths],hashes.split())),nested_skill_fallbacks=skills,input_count=len(inputs),
            unique_visuals=sum(t['visuals'] for t in totals.values()),selectors=len(routes),
            selector_cases=sum(map(len,routes.values())),templates=totals)
print(json.dumps(report,indent=2))
