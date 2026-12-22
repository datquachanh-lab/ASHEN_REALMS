"""Check the locked Summit80 visual inputs offline. Never package player or server state."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / '.runtime_sandbox'
PLUGINS = QA / 'm4_forgewallet/packstack/server/plugins'
DATA = QA / 'Summit80-private-data.zip'
OUT = QA / 'Summit80-private-visuals.zip'
TREE = 'b7f966f1395e34d062d27075ad73781ce9882189e7ac0efa7f64fcb9a26df124'
BASE = '4075f6e331c5da274ea3fd0457ff9297522a6c776fc5606675f9d1e7db8193a2'
CORE = '20aa652845a440d82f65f09c0f79e6df354ce9fff41d5e361648f9b2eff6af89'
REGALIA = 'AshenRPG/AshenRoyalRegalia.zip'
TOWER = 'BetterModel/build.zip'
BRIDGE = 'ValtheraVisuals.jar'
ENGINE = 'BetterModel-2.2.0-paper.jar'


def check(ok, what):
    if not ok:
        raise ValueError(what)


def digest(blob):
    return sha256(blob).hexdigest()


def assets(pack, modern):
    meta = json.loads(pack.read('pack.mcmeta'))
    check(meta['pack']['pack_format'] == 46 and 'filter' not in meta, 'pack format/filter')
    overlays = meta.get('overlays', {}).get('entries', [])
    prefix = 'bettermodel_modern/'
    if modern:
        check(len(overlays) == 1 and overlays[0]['directory'] + '/' == prefix
              and overlays[0]['formats'] == [46, 99], 'modern overlay')
    else:
        check(not overlays, 'unexpected regalia overlay')
    check(pack.testzip() is None and len(set(pack.namelist())) == len(pack.namelist()), 'bad ZIP')
    return {key.removeprefix(prefix) for key in pack.namelist()
            if key.startswith(('assets/', prefix + 'assets/')) and not key.endswith('/')}


def bindings(core, pack, tree):
    mobs = json.loads(core.read('config/tower_mobs.json'))
    floors = Counter()
    textures = {}
    for row in core.read('config/mob_models.sha256').decode().splitlines():
        level, name, pin = row.split()
        model = f'models/{name}.bbmodel'
        check(mobs[name]['floor'] == int(level) and tree[model] == pin, name)
        meta = json.loads((PLUGINS / 'BetterModel' / model).read_bytes())['meta']
        check(meta['model_format'] == 'bedrock' and meta['format_version'] == '4.10', name)
        floors[level] += 1
        textures[f'bettermodel:item/{name}_{name}_128'] = name
    check(floors == {str(i): 23 for i in range(1, 8)} and set(textures.values()) == set(mobs)
          and len(set(tree[f'models/{i}.bbmodel'] for i in mobs)) == 161, 'floor coverage')
    for key in textures:
        path = 'assets/bettermodel/textures/' + key.split(':')[1] + '.png'
        check(pack.read(path)[:8] == bytes.fromhex('89504e470d0a1a0a'), path)
    base = 'bettermodel_modern/assets/bettermodel/'
    dispatch = json.loads(pack.read(base + 'items/bm_models.json'))['model']
    check(dispatch['type'] == 'range_dispatch' and dispatch['property'] == 'custom_model_data',
          'dispatch')
    entries = dispatch['entries']
    check([e['threshold'] for e in entries] == list(range(1, 1276)), 'thresholds')
    seen, used = set(), set()
    for entry in entries:
        node = entry['model']
        parts = node['models'] if node['type'] == 'minecraft:composite' else [node]
        species = set()
        for part in parts:
            ref = part['model']
            check(part['type'] == 'minecraft:model' and ref.startswith('bettermodel:modern_item/'), ref)
            path = base + 'models/' + ref.split(':')[1] + '.json'
            obj = json.loads(pack.read(path))
            for texture in obj['textures'].values():
                name = textures[texture]
                check(ref.startswith('bettermodel:modern_item/' + name + '_'), ref)
                species.add(name)
            for cube in obj['elements']:
                for face in cube['faces'].values():
                    check(face['texture'].removeprefix('#') in obj['textures'], path)
            seen.add(path)
        check(len(species) == 1, entry['threshold'])
        used.update(species)
    check(used == set(mobs) and len(seen) == 6683 and seen == {
        k for k in pack.namelist() if k.startswith(base + 'models/') and k.endswith('.json')
    }, 'orphan or missing model')
    return dict(floors=floors, species=len(used), dispatch=len(entries), parts=len(seen))


def main(write):
    check(digest(DATA.read_bytes()) == BASE, 'Summit80 data')
    with ZipFile(DATA) as data:
        jar = data.read('plugins/AshenRPG.jar')
        original = set(data.namelist())
    check(digest(jar) == CORE, 'Core')
    bm = PLUGINS / 'BetterModel'
    tree = {f.relative_to(bm).as_posix(): digest(f.read_bytes())
            for f in bm.rglob('*') if f.is_file()}
    check(len(tree) == 185 and digest(json.dumps(tree, sort_keys=True).encode()) == TREE,
          'BetterModel tree')
    allowed = {'.cache/26.3.jar', '.cache/zip-hash.txt', 'config.yml', 'build.zip'}
    check(all(k in allowed or (k.startswith('.libs/') and k.endswith('.jar'))
              or (k.startswith('models/') and k.endswith('.bbmodel')) for k in tree), 'allowlist')
    files = {'BetterModel/' + k: v for k, v in tree.items()}
    proof = json.loads((ROOT / 'review/m4/packstack-paper.json').read_bytes())['hashes']
    pins = {}
    for name in (TOWER, REGALIA, ENGINE, BRIDGE):
        f = PLUGINS / name
        pins[name] = proof[f.relative_to(ROOT).as_posix()].lower()
        check(digest(f.read_bytes()) == pins[name], name)
        files[name] = pins[name]
    check(not original.intersection('plugins/' + k for k in files), 'data collision')
    with ZipFile(BytesIO(jar)) as core, ZipFile(PLUGINS / BRIDGE) as bridge, \
            ZipFile(PLUGINS / TOWER) as tower, ZipFile(PLUGINS / REGALIA) as regalia:
        check(pins[REGALIA].encode() in core.read('com/ashenrealms/rpg/appearance/R4Appearance.class').lower(),
              'Core regalia pin')
        check(pins[TOWER].encode() in bridge.read('com/ashenrealms/valtheravisuals/TowerPack.class').lower()
              and b"version: '0.3'" in bridge.read('plugin.yml'), 'TowerPack pin')
        a, b = assets(tower, True), assets(regalia, False)
        check(not a.intersection(b), 'pack collision')
        results = bindings(core, tower, tree)
    with TemporaryDirectory(dir=QA) as temp:
        path = Path(temp) / OUT.name
        with ZipFile(path, 'x') as target:
            for name in sorted(files):
                target.writestr(ZipInfo('plugins/' + name), (PLUGINS / name).read_bytes(),
                                compress_type=ZIP_DEFLATED, compresslevel=1)
        with ZipFile(path) as target:
            check(len(target.namelist()) == len(files) and all(
                digest(target.read('plugins/' + k)) == v for k, v in files.items()), 'round trip')
        result = digest(path.read_bytes())
        if OUT.exists():
            check(digest(OUT.read_bytes()) == result, 'existing private output differs')
        elif write:
            path.rename(OUT)
    print(json.dumps(dict(data=BASE, core=CORE, visual_zip=result, files=len(files),
                          bettermodel_tree=TREE, pins=pins, tower_assets=len(a), regalia_assets=len(b),
                          shared_paths=0, **results, paper='NOT_RUN', client='NOT_RUN'),
                     indent=2, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    main(parser.parse_args().write)
