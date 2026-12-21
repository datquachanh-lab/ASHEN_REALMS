"""Offline city guide from actual Paper positions and saved region blocks."""
from residents import *
from collections import deque
from math import floor
from walk_roads import CLEAR
import yaml
labels={'blacksmith':'Lò Rèn','quest':'Nhiệm vụ','gatekeeper':'Giữ cổng','merchant':'Ví vật liệu','vault':'Bang hội','guide':'Hướng dẫn','auctioneer':'Đấu giá','guild_registrar':'Bang hội','faction_envoy':'Hội đồng','relic_keeper':'Danh vọng','portal_master':'Cổng tầng'}
def guide():
    c.verify('residents','false')
    evidence=read(root/'residents.json')
    assert evidence['log_sha256']==c.pf.sha(c.dst/'residents.log')
    ok=BASE|{'minecraft:'+m for m in 'waxed_cut_copper lapis_block polished_diorite sea_lantern ochre_froglight blue_terracotta emerald_block waxed_oxidized_cut_copper smooth_quartz red_wool amethyst_block'.split()}
    docs=[]
    for d in [dict(name='Nexus',world=c.HUB,city=[0,100,0])]+read(ROOT.parent/'m4/grade-book.json')['floors']:
        w=d['world']
        g=reader(c.server/w)
        x,y,z=d['city']
        blocked=set()
        for world,dest,(a,h,b),r in c.sites(7,True,(95,66,175)):
            if world==w and r:blocked.update((i,j) for i in range(a-r,a+r+1) for j in range(b-r,b+r+1))
        folks=[]
        for k,v in evidence['npc'].items():
            if v['world']!=w:continue
            role=k.split('_',2)[-1] if w==c.HUB else k[13:]
            folks.append(dict(name=v['label'].split(' · ')[0],role=labels[role],x=floor(v['x']),z=floor(v['z'])))
            assert v['y']==y
        assert len(folks) in (7,5,3)
        lo=min([z]+[f['z'] for f in folks])-8
        hi=max([z]+[f['z'] for f in folks])+8
        r=max((hi-lo)//2,max(abs(x-f['x']) for f in folks)+8)
        a,b=x-r,(hi+lo)//2-r
        def tile(i,j):
            if (i,j) in blocked:return 2
            return int(g(i,y-1,j) in ok and g(i,y,j) in CLEAR and g(i,y+1,j) in CLEAR)
        tiles=[[tile(i,j) for i in range(a,a+2*r+1)] for j in range(b,b+2*r+1)]
        assert tiles[z-b][x-a]==1
        q=deque([(x,z)])
        prev={(x,z):None}
        while q:
            i,j=q.popleft()
            for u,v in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                if a<=u<=a+2*r and b<=v<=b+2*r and tiles[v-b][u-a]==1 and (u,v) not in prev:
                    prev[u,v]=(i,j)
                    q.append((u,v))
        for f in folks:
            point=f['x'],f['z']
            trail=[]
            while point is not None:
                trail.append(point)
                point=prev[point]
            f['path']=trail[::-1]
        docs.append(dict(city=d['name'],start=[x,y,z],a=a,b=b,tiles=[''.join(map(str,row)) for row in tiles],npc=folks))
    return docs
def recipes():
    cfg=Path('src/main/resources/config')
    with ZipFile(c.server/'plugins/AshenRPG.jar') as jar:
        def load(name):
            data=(cfg/name).read_bytes()
            inside=jar.read('config/'+name)
            return yaml.safe_load(inside),yaml.safe_load(data)
        i,work=load('items.yml')
        r,recipes=load('recipes.yml')
    def collect(i,r):
        items={a['id']:a for a in i['items']}
        rows=[]
        for rec in r['recipes']:
            item=items[rec['template-id']]
            if item['slot']!='WEAPON' or rec['tier']!='T1':continue
            unit={rec[k]['id']:rec[k]['amount'] for k in ['material-a','material-b']}
            if set(unit)=={'mat_floor_01','mat_floor_02'}:
                rows.append([item['allowed-classes'][0].title(),item['display-name'],unit['mat_floor_01'],unit['mat_floor_02'],rec['gold-cost']])
        return rows
    rows=collect(i,r)
    assert len(rows)==4 and rows==collect(work,recipes)
    return rows
if __name__=='__main__':
    maps=guide()
    items=recipes()
    print(items)
    page=Path('tools/m5/guide_template.html').read_text(encoding='utf8')
    (root/'index.html').write_text(page.replace('/*DATA*/',json.dumps([maps,items],ensure_ascii=False,separators=(',',':'))),encoding='utf8')
