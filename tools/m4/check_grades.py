"""Validate the portable builder plan independently, and inspect an optional stopped paper copy."""
import argparse, hashlib, json, io, zipfile
from pathlib import Path
from portal_check import require, sites, audit, FLOORS
from walk_roads import book, survey, walk, reader
from arena_check import evaluate
import spawn_sites
from collections import Counter

docs=Path(__file__).resolve().parents[2]/'review/m4'
def check():
    model=json.loads((docs/'grade-book.json').read_bytes())
    require(model['jar_sha256'] in (docs/'DAWNWATCH_ROUTES.html').read_text(encoding='utf8'),'mismatch')
    require(len(model['floors'])==7,'world count')
    pins=list(sites(7,True,(95,66,175)))
    portals={}
    for world,target,(x,y,z),r in pins:
        for u in range(x-r,x+r+1):
            for v in range(z-r,z+r+1):
                require((world,u,v) not in portals,'overlap')
                portals[world,u,v]=(target,y)
    require(len(portals)==153 and len(pins)==25,'portal column count')
    report=[]
    for f,b in zip(model['floors'],book(),strict=True):
        world=f['world']
        require(world==b['world'] and f['roads_xz']==b['roads_xz'],'route revision')
        cells={}
        for z,a,e,y,air,mode in f['cross_sections']:
            require(-1000<=a<=e<=1000 and abs(z)<=1000 and 0<=mode<=5 and air>=3,'bounds')
            for x in range(a,e+1):
                require((x,z) not in cells,'duplicate')
                cells[x,z]=(y,air,mode)
        gold={(x,z):y for (x,z),(y,air,mode) in cells.items() if mode&2}
        require(gold=={(x,z):p[1] for (w,x,z),p in portals.items() if w==world},'portal gold')
        support={(x,z) for z,a,e in f['support_z_x1_x2'] for x in range(a,e+1)}
        require(support=={p for p,r in cells.items() if r[2]&1},'support')
        for boss in [*b['minis'],b['guardian']]:
            for x,y,z in [boss.get('boss',boss.get('center')),boss.get('stand',boss.get('rally'))]:
                w=boss['pad_width']//2
                for u in range(x-w,x+w+1):
                    for v in range(z-w,z+w+1):
                        h,a,m=cells[u,v]
                        require(y==h and a>=boss['air'],str((world,boss['id'],x,z,u,v,h,y)))
        require([(x,h,z) for (x,z),(h,_,mode) in cells.items() if mode&4]==[tuple(b['guardian']['rally'])],'Guardian marker')
        def virtual(x,y,z):
            if (x,z) not in cells:return 'void'
            h,a,m=cells[x,z]
            if y==h-1 and m&4:return 'minecraft:crying_obsidian'
            if y==h-1 and m&2:return 'minecraft:gold_block'
            return get(x,y,z)
        bx,by,bz=b['back']
        def get(x,y,z):
            if (x,z) not in cells:return 'void'
            h,a,m=cells[x,z]
            if h<=y<h+a:return 'minecraft:air'
            return 'minecraft:stone' if y==h-1 else 'void'
        arena=evaluate(b['floor'],world,b['guardian']['id'],b['guardian']['center'],virtual,True)
        require(arena['status']=='OK' and len(arena['flanks'])==2 and all(arena['flanks']),str(arena))
        def avoid(u,h,v):
            if max(abs(bx-u),abs(bz-v))<=1 and h==by:return 'portal'
            return get(u,h,v)
        require(len(f['npc'])==(6 if f['floor']==1 else 3),'NPC roster')
        for npc in f['npc']:
            goal=npc['pos']
            path=npc['via']
            require(path[-1]==goal[::2] and walk(avoid,b['city'],path,goal[1])['status']=='WITNESS',npc['id'])
        for k,path in b['paths'].items():
            src,dst=map(int,k.split('-'))
            x,z=path[0]
            start=[x,cells[x,z][0],z]
            goal=b['guardian']['rally'] if dst==11 else b['minis'][dst-7]['stand'] if dst>=7 else None
            result=walk(avoid,start,path,goal[1] if goal else None)
            require(result['status']=='WITNESS',str((world,k,result)))
        require(walk(get,b['city'],[b['city'][::2],b['back'][::2]],by)['status']=='WITNESS',world)
        report.append(dict(world=world,columns=len(cells),support=len(support),gold=len(gold),routes=len(b['paths']),arena=arena,npcs=f['npc']))
        report[-1]['spawn']=spawn_sites.planned(f,cells)
    return report,portals

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--stopped-copy',type=Path)
    p.add_argument('--export',action='store_true')
    args=p.parse_args()
    results,portals=check()
    report=dict(design=results,portal_columns=len(portals))
    if args.stopped_copy:
        root=args.stopped_copy.resolve(strict=True)
        report['paper_portals']=audit(root,7,True)
        report['paper_routes']={}
        report['npc_pins']={}
        for f in json.loads((docs/'grade-book.json').read_bytes())['floors']:
            terrain=reader(root/f['world'])
            bx,by,bz=f['back']
            def avoid_gate(x,y,z):
                if max(abs(x-bx),abs(z-bz))<=1 and y==by:return 'portal'
                return terrain(x,y,z)
            for npc in f['npc']:
                a,h,c=npc['pos']
                row=walk(avoid_gate,f['city'],npc['via'],h)
                row.pop('path',None)
                row['target_column']=[terrain(a,y,c) for y in range(h-1,h+2)]
                report['npc_pins'][npc['id']]=row
        for d in book():
            rows=survey(root,d)
            report['paper_routes'][d['world']]=rows
            print(d['world'],Counter(r['status'] for r in rows.values()))
    print(results)
    if args.export:
        target=docs/'M4-Seven-Floors-Grades.zip'
        parts={n:(docs/n).read_bytes() for n in ['GRADE_BOOK.html','DAWNWATCH_ROUTES.html','DAWNWATCH.md','GRADE_GUIDE.md']}
        parts['spawn-sites.csv']=spawn_sites.export(results)
        parts['portal-columns.csv']=('world,target,x,z,feet_y,top_block_y,air_from,air_to\r\n'+''.join(
            f'{w},{t},{x},{z},{h},{h-1},{h},{h+1}\r\n' for (w,x,z),(t,h) in portals.items())).encode()
        data=json.loads((docs/'grade-book.json').read_bytes())
        parts['npc-routes.csv']=('world,npc_id,step,x,z,destination_feet_y\r\n'+''.join(
            f"{f['world']},{npc['id']},{i},{x},{z},{npc['pos'][1]}\r\n" for f in data['floors']
            for npc in f['npc'] for i,(x,z) in enumerate(npc['via'],1))).encode()
        for d in data['floors']:
            world=d['world']
            parts[world+'-grades.csv']=('world,z,x_start,x_end,feet_y,top_block_y,air_from,air_to,support,gold_block,crying_obsidian\r\n'+'\r\n'.join(
                f'{world},{z},{a},{b},{y},{y-1},{y},{y+h-1},{m&1},{(m>>1)&1},{m>>2}' for z,a,b,y,h,m in d['cross_sections'])).encode()
        temp=io.BytesIO()
        with zipfile.ZipFile(temp,'w') as z:
            for name,content in parts.items():z.writestr(zipfile.ZipInfo(name),content,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(temp) as z:
            require(z.testzip() is None and all(z.read(n)==v for n,v in parts.items()),'archive')
        target.write_bytes(temp.getvalue())
        report['zip_sha256']=hashlib.sha256(temp.getvalue()).hexdigest()
        (docs/'grade-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
