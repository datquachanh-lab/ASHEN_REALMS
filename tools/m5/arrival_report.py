"""Reconcile the two stopped local boots and the foot route on persisted chunks."""
from arrival import *
from quest_edition import routes
select()
assert c.verify('first','true')==c.verify('restart','false')
out={'archive':c.pf.sha(archive),'changed_region':region,'logs':{}}
for name in ['first','restart']:
    log=c.dst/(name+'.log')
    lines=log.read_text(encoding='utf8',errors='replace').splitlines()
    out['logs'][name]={'sha256':c.pf.sha(log),'observations':[l for l in lines if any(k in l for k in
        ('world-ready','Tower map ready','training-arrival','cold-ok','All dimensions are saved',' ERROR]'))]}
assert sum('training-arrival verified' in l and 'wrong-chunk rejected' in l for l in lines)==1
for name in ['AshenRPG.jar','AshenRPG/config.yml','AshenRPG/combat.yml','ColdMapProbe.jar']:
    out[name]=c.pf.sha(c.server/'plugins'/name)
floor=c.server/'floor_01_valthera'
at=reader(floor)
assert at(98,65,175)=='minecraft:lodestone' and at(95,65,175)=='minecraft:gold_block'
out['routes_valthera']=routes(1,c.server)
points=book()[0]['paths']['0-1'][1:]+[[20,-50]]
row=walk(at,[98,66,175],points,66)
assert row['status']=='WITNESS',row
out['walk']=row
out['waypoints']=points
out['client']='NOT_RUN'
(root/'arrival.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),encoding='utf8')
print(row['steps'],row['rises'],len(out['routes_valthera']))
