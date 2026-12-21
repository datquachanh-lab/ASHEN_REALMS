from pathlib import Path
import base64,json,subprocess,tempfile,zipfile
here=Path(__file__).resolve().parent
out=here.parents[1]/'review/scale-04b/regalia/study'
def uri(b):return 'data:image/png;base64,'+base64.b64encode(b).decode()
data={'skin':uri((here.parents[1]/'src/main/resources/r4/human/male/Classic.png').read_bytes())}
for name,path in [('old',here/'AshenRoyalRegalia.zip'),('study',out/'HumanVanguard-UV-study.zip')]:
 with zipfile.ZipFile(path) as z:
  for key,kind,tier in [('Body','humanoid',1),('Hat','humanoid',2),('Leg','humanoid_leggings',1)]:
   data[name+key]=uri(z.read(f'assets/ashen/textures/entity/equipment/{kind}/sentinel/human_vanguard_t{tier}.png'))
out=out/'display'
out.mkdir(exist_ok=True)
page=(here/'vanguard_3d.html.in').read_text('utf-8-sig').replace('ASSET_DATA',json.dumps(data))
html=out/'Vanguard-3D.html'
html.write_text(page,'utf8')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 cmd=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-background-networking','--disable-component-update','--no-first-run','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/chrome','--virtual-time-budget=7000','--window-size=1150,805']
 subprocess.run(cmd+['--screenshot='+str(out/'angles.png'),html.as_uri()],capture_output=True,timeout=25,check=True)
 subprocess.run(cmd+['--screenshot='+str(out/'walk.png'),html.as_uri()+'#side'],capture_output=True,timeout=25,check=True)
 raw=subprocess.run(cmd+['--dump-dom',html.as_uri()+'#model'],capture_output=True,timeout=25,check=True).stdout.decode()
 print(raw.split("<body>")[-1][:85]);model=json.loads(raw.split('<body>')[1].split('</body>')[0])
 assert len({i['uuid'] for i in model['elements']})==sum(len(g['children']) for g in model['outliner'])==len(model['elements'])
 for el in model['elements']:
  assert all(x<y for x,y in zip(el['from'],el['to']))
  assert all(0<=face['texture']<len(model['textures']) for face in el['faces'].values())
 (out/'Sunward.bbmodel').write_text(json.dumps(model,indent=1),'utf8')
 print(len(model['elements']))
 test=Path(tmp)/'test.html'
 test.write_text(page.replace("document.body.dataset.ready='yes';","""
 const hashes=new Set();
 for (let view of ['art','study','old','base']){
 $('look').value=view;
 for(let deg of [0,38,90,135,180,-90,-38]){
 $('turn').value=deg;
 for(let s of [0,.52,-.52]){
 draw(s);
 const buf=screens[1].frame.data;
 let h=1,n=0;
 for(let i=0;i<buf.length;i+=4)if(buf[i+3]){n++;h=Math.imul(31,h)^buf[i]^buf[i+1]<<8^buf[i+2]<<16}
 if(n<12000)throw Error('empty view');
 hashes.add(h)
 }
 }
 }
 document.body.textContent='CHECK '+hashes.size;
 """),'utf8')
 dom=subprocess.run(cmd+['--dump-dom',test.as_uri()],capture_output=True,timeout=30,check=True).stdout
 print(dom[-90:])
 assert b'CHECK 84</body>' in dom

import math
size=[(max(e['to'][i] for e in model['elements'])-min(e['from'][i] for e in model['elements']))/16 for i in range(3)]
ids=[e['uuid'] for e in model['elements']]
assert sorted(ids)==sorted(i for g in model['outliner'] for i in g['children'])
assert len(set(ids))==len(ids)
for texture in model['textures']:
 assert base64.b64decode(texture['source'].split(',')[1]).startswith(b'\x89PNG')
meta=dict(cuboids=len(ids),triangles_before_culling=12*len(ids),blocks_xyz=size,groups=[g['name'] for g in model['outliner']],embedded_textures=len(model['textures']),offline_view_hashes=84,blockbench_reopen='NOT_RUN',minecraft='NOT_RUN')
print(meta)
(out/'Sunward.json').write_text(json.dumps(meta,indent=2),'utf8')
with zipfile.ZipFile(out/'Sunward-Review.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['Sunward.bbmodel','Sunward.json','Vanguard-3D.html','angles.png','walk.png']:z.write(out/f,f)
with zipfile.ZipFile(out/'Sunward-Review.zip') as z:assert z.testzip() is None

