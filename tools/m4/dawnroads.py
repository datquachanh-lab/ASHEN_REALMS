"""Export routes from the packaged Core, measure encounter overlap, compare with stopped Dawnwatch."""
from walk_roads import *
import tempfile,subprocess,shutil,csv,sys,zipfile

root=Path(__file__).resolve().parents[2]
base=root/'.runtime_sandbox/m4_dawnroads2'
review=root/'review/m4'
server=base.parent/'m4_location2/play/server'
jar=base/'target/AshenRPG.jar'
sha=hashlib.sha256(jar.read_bytes()).hexdigest()
require(len(sys.argv)==2 and sys.argv[1].lower()==sha,'jar')
require('All dimensions are saved' in (server.parent/'restart.log').read_text(errors='replace'),'not stopped')
for p in [root/'pom.xml',*(root/'src').rglob('*')]:
    if p.is_file():require(p.read_bytes()==(base/p.relative_to(root)).read_bytes(),'input '+str(p))
plans=book('ROUTE_BOOK.html')
d=plans[0]
before=survey(server,d)
with zipfile.ZipFile(jar) as z:
    fields=json.loads(z.read('config/farm_roads_v4.json'))[0]
    guardian=json.loads(z.read('config/guardian_roads_v4.json'))[0]['path']
    require(fields[15:]==d['roads_xz'][16:22],'field centers')
    d['roads_xz'][:16]=fields[:15]+[guardian]
deps=[s for s in (base.parent/'m4_supply/fixture.args').read_text().split('"')[1].split(';')[3:] if s]
require(all('.m2/' in s.replace(chr(92),'/') for s in deps),'classpath')
with tempfile.TemporaryDirectory(dir=base) as work:
    tmp=Path(work)
    cp=tmp/'cp.args'
    cp.write_text('-cp\n"'+tmp.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    shutil.copytree(review/'terrain-v4',tmp/'layouts')
    cmd=['java','-Xmx256m','@'+str(cp)]
    def run(name,*extra):
        return subprocess.check_output(cmd+['com.ashenrealms.rpg.gui.'+name,tmp/'layouts',*extra],cwd=base,encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(cp),'-d',tmp,root/'tools/m4/RouteBook.java',root/'tools/m4/RoadExposure.java'],cwd=base,check=True)
    legs=json.loads(run('RouteBook'))
    paths={(p['floor'],p['src'],p['dst']):p['route'] for p in legs}
    require(len(paths)==len(legs)==455,'route count')
    changed=[]
    for f in plans:
        for key,old in f['paths'].items():
            route=paths[f['floor'],*map(int,key.split('-'))]
            require(old[0]==route[0] and old[-1]==route[-1],'endpoint')
            if route!=old:
                require(f['floor']==1,'other world changed')
                changed.append(key)
                f['paths'][key]=route
    inputs=tmp/'legs'
    inputs.write_text('\n'.join(' '.join(map(str,(*k,*[v for pt in path for v in pt]))) for k,path in paths.items()))
    tsv=run('RoadExposure',inputs)
    rows=list(csv.DictReader(tsv.splitlines(),delimiter='\t'))
    require(len(rows)==455 and {tuple(int(r[k]) for k in ('floor','src','dst')) for r in rows}==set(paths),'survey')
    for r in rows:require(not any(int(r[k]) for k in ['otherField','higherThanDest','otherArena']),str(r))
after=survey(server,d,True)
for k,r in after.items():
    if r['status']=='WITNESS':
        require(not any(abs(x-95)<=1 and abs(z-212)<=1 for x,y,z in r['path']),'Nexus trigger')
    print(k,r['status'],r.get('last'),r.get('steps'))
require(all(after[k]['status']=='WITNESS' for k in ['1','2','G']),'key routes')
raw=json.dumps(plans,ensure_ascii=False,separators=(',',':'))
require('</' not in raw,'unsafe html')
page=(root/'tools/m4/route_book.html').read_text(encoding='utf8').replace('__MAPS__',raw).replace('__HASH__',sha)
page=page.replace('ĐƯỜNG SĂN　 /　 BẢY TẦNG','DAWNWATCH　 /　 BẢY TẦNG')
report=dict(jar=sha,terrain=str(server.relative_to(root).as_posix()),changed=changed,
            samples=sum(int(r['samples']) for r in rows),before=before,after=after)
for name,text in [('DAWNWATCH_ROUTES.html',page),('dawnwatch-walk.json',json.dumps(report,ensure_ascii=False,indent=1)),('dawnwatch-exposure.tsv',tsv)]:
    (review/name).write_text(text,encoding='utf8',newline='\n')
print(len(changed),report['samples'])
