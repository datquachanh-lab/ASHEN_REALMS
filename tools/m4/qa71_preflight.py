"""Read the closed QA61K seed only. No copy, server startup or client input."""
import gzip,json,math,sqlite3
from contextlib import closing
from audit_qa61_hunt import baseline,closed_session,inputs,ROOT,SESSIONS,TEAM_BUILD
from economy_reconcile import digest,identities,require
from portal_check import Nbt
from walk_roads import BASE,reader

PLAYERS={
    '597b8668-c570-3381-8404-90fc22d4c220':'e1daae080da14eac9413f968107d4b502746ccc80464cc34953a395f76ce2deb',
    '6d9ecccf-2bb2-3bd6-b969-c24f858bee5c':'7f305204da8271390f8802a04eead8c9d54d3df74d13fc7cb031b86f8bea4db7'}
PINS={
    'paper-1.21.4.jar':'5ee4f542f628a14c644410b08c94ea42e772ef4d29fe92973636b6813d4eaffc',
    'plugins/BetterModel-2.2.0-paper.jar':'625b96e1e710c530656eba4973070b4433b349f4636c1fe92f4249d238ff83af',
    'plugins/ValtheraVisuals.jar':'1171ceb6933b167d99298a0bf86d959114d4fef9e1b3437e4cf4ba678c99e912',
    'plugins/AshenRPG/config.yml':'f4d4dce24fdd11af49b68e3f3a7976bf946b5a678ceacc9eb38960f6230a4873',
    'plugins/AshenRPG/valthera-layout.yml':'3a1ecd4df12a2c3caae74694e3a5feab178ca50fc1e7478fbc9c2c6a7b9af2be'}

def corridor(points):
    # At most 0.05 block per sample; include player half-width and sampling allowance.
    cells=set()
    for (x,z),(a,b) in zip(points,points[1:]):
        n=max(1,math.ceil(math.hypot(x-a,z-b)*20))
        for i in range(n+1):
            for dx in (-.35,.35):
                for dz in (-.35,.35):
                    cells.add((math.floor(x+(a-x)*i/n+dx),math.floor(z+(b-z)*i/n+dz)))
    return cells

def check_layout(server,tag):
    require(tag in ('61K','71'),'unknown map')
    for name,h in PINS.items():
        require(digest(server/name)==h,name)
    require({p.name for p in (server/'plugins').glob('*.jar')}==
            {'AshenRPG.jar','BetterModel-2.2.0-paper.jar','ValtheraVisuals.jar'},'plugin inventory')
    props=(server/'server.properties').read_text().splitlines()
    for val in ('server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false',
                'resource-pack=','max-players=2',f'motd=ASHEN REALMS | Townwalk{tag} | QA{tag}'):
        require([p for p in props if p.startswith(val.split('=')[0]+'=')]==[val],'properties '+val)
    folder=server/'world_nexus/playerdata'
    require({p.stem for p in folder.glob('*.dat')}==set(PLAYERS),'roster')
    block=reader(server.absolute()/'floor_01_valthera')
    routes={}
    for label,(uid,h) in zip('AB',PLAYERS.items()):
        f=folder/(uid+'.dat')
        require(digest(f)==h,'playerdata '+label)
        p=Nbt(gzip.decompress(f.read_bytes())).root()
        x,y,z=p['Pos']
        yaw=p['Rotation'][0]
        require(y==66 and p['Dimension']=='minecraft:floor_01_valthera' and p['Health']==20,'spawn')
        # Strafe right with the saved yaw. A first faces west and walks forward.
        start=35.5 if label=='A' else x
        # Right vector in Minecraft X/Z is (-cos(yaw), -sin(yaw)).
        angle=math.radians(yaw)
        require(math.sin(angle)>.7,'unexpected heading')
        end=start+(z+25.5)*(-math.cos(angle))/math.sin(angle)
        require(abs(end-(35.5 if label=='A' else 40))<.5,'outside rendezvous')
        points=[(x,z)]
        if label=='A':points.append((start,z))
        points.append((end,-25.5))
        cells=corridor(points)
        for a,b in sorted(cells):
            tiles=[block(a,k,b) for k in (65,66,67)]
            require(tiles[0] in BASE and tiles[1:]==['minecraft:air']*2,f'{label} {a},{b} {tiles}')
        routes[label]=dict(yaw=yaw,points=points,cells=len(cells))
    return routes

def main():
    seed=ROOT/SESSIONS['QA61K']
    closed_session('QA61K',(seed/'launch.log').read_text().splitlines(),(seed/'paper.log').read_text(errors='replace'))
    _,before,limits=inputs('QA71',source_only=True)
    require(identities(before,2)==dict.fromkeys(PLAYERS,1),'ownership')
    db,h,_=baseline('QA71')
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        resources={u:dict(hp=round(hp,2),sta=sta) for u,hp,sta in c.execute('SELECT uuid,current_hp,current_sta FROM character_resources')}
    require(set(resources)==set(PLAYERS) and all(v['hp']==345.95 for v in resources.values()),'HP')
    print(json.dumps(dict(scope='Source only. No launch, movement or fight.',build=TEAM_BUILD,seed=h,
        routes=check_layout(seed/'server','61K'),resources=[resources[u] for u in PLAYERS],limits=limits),indent=2))

if __name__=='__main__':main()
