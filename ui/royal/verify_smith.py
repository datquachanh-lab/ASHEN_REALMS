from pathlib import Path as P
import yaml,json,base64,hashlib,zipfile
import sys
d=P(__file__).resolve().parent
jar=P(sys.argv[1])
assert hashlib.sha256(jar.read_bytes()).hexdigest().upper()=='F5759ADCAFDEA1805548514CAE05BCEFE300D923E5EE9B147CB6B59227C78CFE'
archive=zipfile.ZipFile(jar)
def cfg(name):
 p='config/'+name+'.yml'
 b=archive.read(p)
 assert b==(d.parents[1]/'src/main/resources'/p).read_bytes()
 return yaml.safe_load(b)
inv=cfg('items')
mats={a['id']:a['display-name'] for a in inv['materials']}
items={a['id']:a for a in inv['items']}
rules=cfg('enhancement')
runes=cfg('runes')['runes']
gear=[]
for r in cfg('recipes')['recipes']:
 a=items[r['template-id']]
 assert r['tier']=='T1' and r['material-a']['id']!=r['material-b']['id']
 def cost(v):return str(v['amount'])+' × '+mats[v['id']]
 gear.append(dict(title=a['display-name'],roles=a.get('allowed-classes',[]),price=r['gold-cost'],materials=[cost(r['material-a']),cost(r['material-b'])],power=a.get('base-weapon-power',0),max=a['base-max-durability'],stats=a['base-stats'],sockets=a['max-sockets']))
assert len(gear)==18 and len(runes)==6
img=(d/'smith.png').read_bytes()
print([int.from_bytes(img[i:i+4],"big") for i in (16,20)])
assert int.from_bytes(img[16:20],'big')==int.from_bytes(img[20:24],'big')==1254
forge=dict(gear=gear,runes=runes,up=rules['tier-upgrades'],repair=rules['repair'],fusion=rules['stone-fusion'],infuse=rules['rune-infusion'])
print([g['title'] for g in gear],forge['up'][0])
xs=[[0,264,521,778,1017,1254],[0,256,499,772,1014,1254],[0,253,510,748,1023,1254],[0,253,506,754,1004,1254],[0,247,502,753,994,1254]]
ys=[[0,0,0,0,0],[262,253,257,257,254],[497,500,500,500,498],[754,753,752,752,751],[1001,989,1000,999,999],[1254]*5]
forge['slices']=[[xs[y][x],ys[y][x],xs[y][x+1]-xs[y][x],ys[y+1][x]-ys[y][x]] for y in range(5) for x in range(5)]

html=(d/'Preview.html').read_text(encoding='utf8')
snapshot=json.JSONDecoder().raw_decode(html.split('const forge=',1)[1])[0]
assert snapshot==forge
assert base64.b64encode(img).decode() in html
diff={a['id']:(a['craft-material-a'],a['craft-material-b']) for a in items.values() if
      (a['craft-material-a'],a['craft-material-b'])!=next((r['material-a']['id'],r['material-b']['id']) for r in cfg('recipes')['recipes'] if r['template-id']==a['id'])}
print('Non-authoritative template differences:',diff)
assert len(diff)==6
if len(sys.argv)>2:
 client=P(sys.argv[2])
 assert hashlib.sha1(client.read_bytes()).hexdigest()=='a7e5a6024bfd3cd614625aa05629adf760020304'
 with zipfile.ZipFile(client) as v,zipfile.ZipFile(d/'AshenRoyal.zip') as p:
  overlays=[f for f in p.namelist() if f.startswith('assets/minecraft/items/')]
  assert len(overlays)==27
  for f in overlays:
   assert json.loads(v.read(f))=={'model':json.loads(p.read(f))['model']['fallback']},f
  print('27 unchanged fallback definitions')
