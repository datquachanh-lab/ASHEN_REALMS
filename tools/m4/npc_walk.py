"""Read a trusted stopped Java 1.21.4 map copy against the published V4 NPC plan."""
import argparse
import hashlib
import json
from pathlib import Path

from portal_check import sites, HUB, FLOORS, require
from walk_roads import reader, walk, BASE

BOOK = Path(__file__).resolve().parents[2] / 'review/m4/grade-book.json'


def plans(source):
    floors = json.loads(source)['floors']
    require(tuple(d['world'] for d in floors) == FLOORS, 'unexpected floor order')
    pins = {(w, t): list(point) for w, t, point, _ in sites(7, False, (95, 66, 175))}
    ids = set()
    for i, d in enumerate(floors, 1):
        w = d['world']
        require(d['floor'] == i and d['city'] == pins[w, 'landing'] and d['back'] == pins[w, HUB], w)
        require(len(d['npc']) == (6 if i == 1 else 3), 'missing NPC')
        for npc in d['npc']:
            require(npc['id'] not in ids, 'duplicate NPC')
            ids.add(npc['id'])
            via = npc['via']
            require(len(via) >= 2 and via[0] == d['city'][::2] and via[-1] == npc['pos'][::2], npc['id'])
    return floors


def candidate(get, pos):
    """ValtheraGivers.site search order with conservative supports, assuming loaded chunks."""
    for r in range(4):
        for dy in (0, 1, -1, 2, -2):
            for dx in range(-r, r+1):
                for dz in range(-r, r+1):
                    if max(abs(dx), abs(dz)) != r:
                        continue
                    x, y, z = pos[0]+dx, pos[1]+dy, pos[2]+dz
                    blocks = [get(x, h, z) for h in (y-1, y, y+1)]
                    if any(b.startswith('?') for b in blocks):
                        return 'UNKNOWN', None
                    if blocks[0] in BASE and all(b in ('minecraft:air', 'minecraft:cave_air') for b in blocks[1:]):
                        return ('NEARBY' if r or dy else 'EXACT'), [x,y,z]
    return 'CHECK_SITE', None


def survey(d, terrain, full=False):
    bx, _, bz = d['back']

    def safe(x, y, z):
        # Reserve the whole return column, even for a jump above its trigger.
        if abs(x-bx) <= 1 and abs(z-bz) <= 1:
            return 'portal'
        return terrain(x, y, z)

    rows = []
    for npc in d['npc']:
        row = walk(safe, d['city'], npc['via'], npc['pos'][1])
        x,y,z = npc['pos']
        row['planned_column'] = [terrain(x, h, z) for h in (y-1, y, y+1)]
        if npc['role'] != 'WAYSTONE_PORTAL':
            kind, pos = candidate(safe, npc['pos'])
            row.update(site=kind, candidate=pos)
            if kind == 'NEARBY':
                alt = walk(safe, d['city'], npc['via'][:-1]+[pos[::2]], pos[1])
                if not full:
                    alt.pop('path', None)
                row['alternative'] = alt
        if 'path' in row and not full:
            row['path_sha256'] = hashlib.sha256(json.dumps(row.pop('path'), separators=(',', ':')).encode()).hexdigest()
        rows.append(dict(npc=npc['id'], goal=npc['pos'], **row))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('server', type=Path)
    p.add_argument('--floors', type=int, choices=range(1, 8), default=1)
    p.add_argument('--full', action='store_true')
    args = p.parse_args()
    root = args.server.resolve(strict=True)
    source = BOOK.read_bytes()
    report = {}
    for d in plans(source)[:args.floors]:
        folder = root / d['world']
        require(folder.resolve(strict=True) == folder and (folder/'region').is_dir(), 'invalid world folder')
        report[d['world']] = survey(d, reader(folder), args.full)
    count = sum(r['status'] == 'WITNESS' for rows in report.values() for r in rows)
    total = sum(map(len, report.values()))
    print(json.dumps(dict(scope='V4 design coordinates only. No NPC entity, interaction or runtime check.',
                          book_sha256=hashlib.sha256(source).hexdigest(), witnesses=count, total=total,
                          worlds=report), indent=2))
    exact = all(r.get('site', 'EXACT') == 'EXACT' for rows in report.values() for r in rows)
    return 0 if count == total and exact else 2


if __name__ == '__main__':
    raise SystemExit(main())
