"""Audit two stopped boots directly against the M5 published terrain manifests."""
from cold_maps import *
from walk_roads import reader
from nexus_paper import extra
a=verify('first','true')
b=verify('restart','false')
assert a==b and set(a)==set(spawns)
pins=inspect(server,7,True)
assert pins in (server/'plugins/AshenRPG/config.yml').read_text(encoding='utf8')
for w in a:
    assert str(uuid.UUID(bytes=(pf.src/'server'/w/'uid.dat').read_bytes()))!=a[w]
observed={}
for q in read(ROOT/'heritage01/manifest.json'):
    data=roads(q['floor'],server)
    assert data['walks']==q['walks'] and json.loads(json.dumps(data['quest']))==q['quest']
    observed[q['world']]=dict(paths=len(data['walks']),sites=len(q['sites']))
for w,(_,altars) in extra.items():
    route=paths(server,w)
    assert route==read(release/'paper.json')['worlds'][w]['paths']
    observed[w]=dict(paths=len(route),sites=len(altars))
assert sum(v['paths'] for v in observed.values())==563
assert sum(v['sites'] for v in observed.values())==36
assert (server/'plugins/AshenRPG/ashen_realms.db').stat().st_size>0
files=['first.log','restart.log','server/plugins/AshenRPG.jar','server/paper-1.21.4.jar','server/plugins/ColdMapProbe.jar','server/cold.tsv','server/plugins/AshenRPG/config.yml']
details={}
for k in ('first','restart'):
    lines=(dst/(k+'.log')).read_text(errors='replace').splitlines()
    details[k]=[s for s in lines if any(tag in s for tag in ('[ColdMapProbe] world-ready','Tower map ready ','cold-ok','All dimensions are saved',' ERROR]','Loading Paper ','Running Java '))]
evidence=dict(zip=manifest['sha256'],files={k:pf.sha(dst/k) for k in files},log=details,portals=audit(server,7,True),spawns=spawns,after_restart=observed)
with (release/'cold.json').open('x',encoding='utf8') as f:json.dump(evidence,f,indent=2,ensure_ascii=False)
print(observed)
