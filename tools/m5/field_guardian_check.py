from summit_routes import *
from xml.etree import ElementTree as ET
import sys,subprocess
base=Path('.runtime_sandbox/m4_townwalk12').resolve()
target=base/'target'
dst=Path('review/m5/summit05')
paper=json.loads((dst/'paper.json').read_bytes())
root=base.parent/paper['server']
jar=target/'AshenRPG.jar'
assert __debug__ and sha(jar)==json.loads((dst/'guardian-offline.json').read_bytes())['jar']
assert sys.argv[1].isalnum()
out=base/('field-'+sys.argv[1])
out.mkdir()
cp=ET.parse(next((target/'surefire-reports').glob('TEST-*.xml'))).find('.//property[@name="java.class.path"]').get('value')
args=out/'probe.args'
cp=';'.join(p for p in cp.split(';') if p.endswith('.jar'))
args.write_text('-cp\n"'+out.as_posix()+';'+jar.as_posix()+';'+cp.replace(chr(92),'/')+'"\n')
probe=Path('tools/m5/FieldGuardianProbe.java')
subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(args),'-d',str(out),str(probe)],check=True)
log=out/'markers.txt'
with log.open('x') as f:subprocess.run(['java','-Xmx256m','@'+str(args),'com.ashenrealms.rpg.gui.FieldGuardianProbe',str(out)],stdout=f,check=True)
rows={}
for n in (6,7):
    d=source(n)
    raw=reader(root/'server'/d['world'])
    fname='server/'+d['world']+'.tsv'
    assert sha(root/fname)==paper['files'][fname]
    lanes={}
    for line in (root/fname).read_text().splitlines():
        x,y,z,m,h=line.split()
        if int(h)>=2:lanes[int(x),int(y),int(z)]='minecraft:'+m.lower()
    bx,by,bz=d['back']
    def at(x,y,z):
        if abs(x-bx)<=1 and abs(z-bz)<=1:return 'portal'
        v=raw(x,y,z)
        return 'minecraft:stone' if v==lanes.get((x,y,z)) else v
    for line in log.read_text().splitlines():
        if not line.startswith(f'route {n} '):continue
        _,_,origin,mode,values=line.split(' ',4)
        pts=json.loads(values)
        key=str(n)+'/'+origin+'/'+mode
        assert d['city'][::2] in pts
        r=d['guardian']['rally']
        assert pts[-1][1]==r[2] and abs(pts[-1][0]-r[0])==(0 if mode=='ENDLESS' else 2)
        res=walk(at,[pts[0][0],d['city'][1],pts[0][1]],pts,r[1])
        assert res['status']=='WITNESS',(key,res)
        path=res.pop('path')
        rows[key]=dict(turns=pts,pathHash=hashlib.sha256(json.dumps(path).encode()).hexdigest(),**res)
    print(n,len(rows),flush=True)
assert len(rows)==40
with (dst/'guardian-paths.json').open('x') as f:json.dump(dict(jar=sha(jar),probe=sha(probe),log=sha(log),samples=rows),f,indent=2)
