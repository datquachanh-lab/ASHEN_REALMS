from pathlib import Path
import hashlib,json,zipfile,subprocess,os
os.chdir(Path(__file__).parent)
subprocess.run(["java","-Djava.awt.headless=true","-Dfile.encoding=UTF-8","ForgeArt.java"],check=True)
mapping={
  "shield_bash": "sentry_armor_trim_smithing_template",
  "heavy_strike": "iron_axe",
  "iron_wall": "iron_ingot",
  "counter_stance": "golden_sword",
  "unbreakable": "totem_of_undying",
  "arcane_bolt": "echo_shard",
  "flame_burst": "blaze_powder",
  "frost_nova": "snowball",
  "arcane_shield": "ender_pearl",
  "meteor_fall": "fire_charge",
  "precise_shot": "spectral_arrow",
  "rapid_volley": "wind_charge",
  "hunter_trap": "tripwire_hook",
  "shadow_step": "rabbit_hide",
  "rain_of_arrows": "firework_rocket",
  "healing_light": "glowstone_dust",
  "sacred_shield": "gold_ingot",
  "purifying_wave": "prismarine_shard",
  "guardian_bond": "chain",
  "divine_sanctuary": "nether_star",
  "human_resolve": "golden_apple",
  "elven_focus": "emerald",
  "mountain_stance": "brick",
  "dragon_roar": "dragon_breath",
  "predator_instinct": "rabbit_foot",
  "veil_of_shadow": "phantom_membrane",
  "celestial_blessing": "feather"
}
order=list(mapping)
for i,role in enumerate(('vanguard','arcanist','ranger','warden')):
    order.insert(i*6,'basic_'+role)
order.extend(['forge','upgrade','repair','runes','fusion'])
files={}
def put(path,obj):
    assert path not in files
    files[path]=json.dumps(obj,ensure_ascii=False).encode() if isinstance(obj,dict) else obj
def png(name):return Path('draw',name+'.png').read_bytes()
put('pack.mcmeta',dict(pack=dict(pack_format=46,description="Ashen Realms • Hoàng Gia | 1.21.4")))
for i,name in enumerate(order):
    model=dict(type='minecraft:model',model='ashen:item/'+name)
    put('assets/ashen/items/'+name+'.json',dict(model=model))
    put('assets/ashen/models/item/'+name+'.json',dict(parent='minecraft:item/generated',textures=dict(layer0=model['model'])))
    put('assets/ashen/textures/item/'+name+'.png',png('icon'+str(i)))
    if name in mapping:
        original=mapping[name]
        rule={'type':'minecraft:select','property':'minecraft:custom_model_data','index':0,
              'cases':[{'when':'ashen:'+name,'model':model}],
              'fallback':dict(type='minecraft:model',model='minecraft:item/'+original)}
        put('assets/minecraft/items/'+original+'.json',dict(model=rule))
for name in ('hotbar','hotbar_selection'):
    put('assets/minecraft/textures/gui/sprites/hud/'+name+'.png',png(name))
providers=[dict(type='space',advances={chr(0xe100+i):i for i in range(-256,257)})]
def glyph(name,cp,height,y,sheet=False):
    path='assets/ashen/textures/font/'+name+'.png'
    files[path]=png(name)
    rows=[''.join(chr(cp+j+i*16) for j in range(16)) for i in range(6)] if sheet==True else (["".join(chr(cp+j) for j in range(16))] if sheet=="strip" else [chr(cp)])
    assert 45-y<=height
    providers.append(dict(type='bitmap',file='ashen:font/'+name+'.png',height=height,ascent=45-y,chars=rows))
for p in range(6):
    h=51 if p<3 else 52
    for i in range(8 if p<3 else 12):glyph(f'bg{p}_{i}',0xe300+12*p+i,h,i//4*h)
for i in range(14):
    for j in range(2):glyph(f'p{i}_{j}',0xe350+2*i+j,32+j,26+32*j)
for i,y in enumerate([22,33,44,21,29,37,45,65,72,79,86,106,114,122,130,138]):
    # Bitmap ascent may not exceed height. Pad below the digit line on early rows.
    if y>=38:glyph('digits',0xe400+i*96,7,y,True)
    else:
        for j in range(6):glyph(f'digits{y}_{j}',0xe400+i*96+j*16,45-y,y,'strip')
for i in range(4):glyph('bar'+str(i),0xe370+i,4,67+7*i)
for i in range(3):glyph('text'+str(i),0xe380+i,9,53 if i<2 else 43)
put('assets/ashen/font/royal.json',dict(providers=providers))
with zipfile.ZipFile('AshenRoyal.zip','w') as z:
    for path,content in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(path),content,compress_type=zipfile.ZIP_DEFLATED)
print(len(files),hashlib.sha1(Path('AshenRoyal.zip').read_bytes()).hexdigest())
