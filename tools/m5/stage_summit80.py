"""Assemble offline game data only. No Paper, clients, download or server settings."""
import argparse, gzip, hashlib, json, re, sys, tempfile, uuid, zipfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/m4'))
from portal_check import Nbt, HUB, END, FLOORS, audit, require, block, read_chunk

QA = ROOT/'.runtime_sandbox'
SUMMIT = ROOT/'review/m5/summit05'
REFERENCE = QA/'m4_summit05'
MAPS = (HUB,*FLOORS,END)
CORE = '20aa652845a440d82f65f09c0f79e6df354ce9fff41d5e361648f9b2eff6af89'
ARCHIVE = '46b7644fbce70e83c6a90c55cda274717399c8cc81850652f11a3daf85cd0cb8'
LAYOUT = 'fe8940df1b14de46ff17d3e7b1e9d9b262076cef381db3fd7fa3d1f6d0e63b54'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def checked(path,expected):
    require(path.resolve(strict=True)==path and path.is_file(),str(path))
    data=path.read_bytes()
    require(digest(data)==expected,'hash '+str(path))
    return data

def package(dest):
    paper=json.loads((SUMMIT/'paper.json').read_bytes())
    manifest=json.loads((SUMMIT/'manifest.json').read_bytes())
    require(set(paper['worlds'])==set(MAPS) and paper['archive']==manifest['sha256']==ARCHIVE,'pins')
    log=checked(REFERENCE/'restart.log',paper['files']['restart.log'])
    require(b'All I/O tasks to complete' in log,'missing shutdown')
    core=checked(QA/'m4_townwalk80/target/AshenRPG.jar',CORE)
    expected={}
    def put(name,data):
        target=dest/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(data)
        expected[name]=digest(data)

    for world in MAPS:
        folder=REFERENCE/'server'/world
        for file in ('uid.dat','level.dat'):
            path=folder/file
            require(path.resolve(strict=True)==path,'redirected metadata')
            data=path.read_bytes()
            if file=='uid.dat':
                require(str(uuid.UUID(bytes=data))==paper['worlds'][world],world)
            else:
                info=Nbt(gzip.decompress(data)).root()['Data']
                require(info['LevelName']==world and info['DataVersion']==4189 and 'Player' not in info,world)
                require(info['Difficulty']==2 and info['GameRules']['doMobSpawning']=='false',world)
            put(world+'/'+file,data)

    region=SUMMIT/'Ashen-9-worlds-Summit.zip'
    checked(region,ARCHIVE)
    with zipfile.ZipFile(region) as z:
        require(len(z.namelist())==len(manifest['files'])==260 and
                set(z.namelist())==set(manifest['files']),'archive members')
        for name,h in manifest['files'].items():
            require(name.split('/')[0] in MAPS and re.fullmatch(
                r'[a-z0-9_]+/region/r\.-?\d+\.-?\d+\.mca',name),name)
            data=z.read(name)
            require(digest(data)==h,name)
            put(name,data)
    prefix='plugins/AshenRPG/'
    layout=ROOT/'review/m5/arrival01/Town-V4-layouts.zip'
    checked(layout,LAYOUT)
    with zipfile.ZipFile(layout) as z:
        require(len(z.namelist())==7,'layout count')
        for i,world in enumerate(FLOORS):
            key=world+'-hunts.yml' if i else 'valthera-layout.yml'
            layout_data=z.read(key)
            require(yaml.safe_load(layout_data)==dict(world=world,terrain='v4'),key)
            put(prefix+key,layout_data)

    put('plugins/AshenRPG.jar',core)
    with zipfile.ZipFile(dest/'plugins/AshenRPG.jar') as jar:
        require(jar.testzip() is None,'jar')
        cfg=yaml.safe_load(jar.read('config.yml'))
    cfg['tower-map-uuids']=[paper['worlds'][w] for w in FLOORS]
    cfg['eternal-nexus-uuid']=paper['worlds'][END]
    opts=cfg['progression']
    for flag in ('valthera-training','valthera-encounters','nexus-training-gate','heritage-quests',
                 'nexus-dawnwatch-gate','nexus-sylvaris-gate','sylvaris-hunts','nexus-ironhearth-gate',
                 'khazrund-hunts','nexus-sunfang-gate','drakgor-hunts','nexus-noctharis-gate',
                 'noctharis-hunts','nexus-draconis-gate','draconis-hunts','nexus-aetherion-gate',
                 'aetherion-hunts','eternal-nexus-gate','player-directory'):
        require(flag in opts,flag)
        opts[flag]=True
    require(not any(opts[k] for k in ('valthera-smith-grant','passive-recovery','active-party-hunt',
            'guardian-minimum-contribution')) and not cfg['r4-local']['enabled'],'unapproved switches')
    cfg['eternal-council'].update(enabled=True,reputation=True,quorum=2,cycle='sandbox-80',**{'ashen-surge':True})
    put(prefix+'config.yml',yaml.safe_dump(cfg,sort_keys=False).encode())
    put(prefix+'combat.yml',b'valthera-training-spawn: {world: floor_01_valthera, x: 98.5, y: 66, z: 175.5}\n')
    checks=audit(dest,7,True)
    require(len(checks)==25 and all(c['status']=='OK' for c in checks),str([c for c in checks if c['issues']]))
    plaza=read_chunk(dest/HUB,0,0)
    for x in [0,2,4,-2,-4]:
        chunk=plaza if x>=0 else read_chunk(dest/HUB,-1,0)
        require([block(chunk,x,y,12) for y in (99,100,101)]==
                ['minecraft:stone_bricks','minecraft:air','minecraft:air'],f'plaza {x}')
    return expected

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='create new private data ZIP under .runtime_sandbox')
    args=parser.parse_args()
    require(QA.resolve(strict=True)==QA,'sandbox')
    out=QA/'Summit80-private-data.zip'
    if args.write:require(not out.exists(),'refusing overwrite')
    with tempfile.TemporaryDirectory(dir=QA) as temp:
        root=Path(temp)
        data=root/'data'
        files=package(data)
        archive=root/'bundle.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for name in sorted(files):
                z.writestr(zipfile.ZipInfo(name), (data/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=1)
        with zipfile.ZipFile(archive) as z:
            require(len(files)==288 and len(z.namelist())==len(files) and
                    {n:digest(z.read(n)) for n in z.namelist()}==files,'bundle round trip')
        report=dict(core=CORE,terrain=ARCHIVE,layout=LAYOUT,files=len(files),regions=260,worlds=9,
                    portalSites=25,plazaColumns=5,zipSha256=digest(archive.read_bytes()),
                    bytes=archive.stat().st_size,scope='Local data only. Paper and client NOT_RUN.')
        if args.write:
            with out.open('xb') as f:f.write(archive.read_bytes())
            checked(out,report['zipSha256'])
        print(json.dumps(report,indent=2))

if __name__=='__main__':main()
