"""Build a small private update, then test it on a fresh, empty local Summit82 copy."""
import argparse
from io import BytesIO
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import smoke_summit80 as smoke
from stage_visuals80 import QA, ROOT, check, digest

BASE = QA / 'Summit82-private.zip'
PIN = '0f8ad7224c6064fcb193a87af279ff09b1a0492d8821e88120264bbe0ec0b75c'
OLD = '28ae28c0aed5aeab85788ee150a7855df1b07ec77a90c4d0514ca6b473068534'
NEW = '73cf45b0ddf9875199cdfb50fbdb8f846abca63eb820abcd1432e22b243267f9'
CORE = 'plugins/AshenRPG.jar'
UPDATE = QA / 'Summit85-update.zip'
BUILD = QA / 'm4_townwalk85b'
DIR = QA / 'm4_summit85'


def stage():
    info = json.loads((ROOT/'review/m4/gear85.json').read_bytes())
    jar = (BUILD/'target/AshenRPG.jar').read_bytes()
    check(info['jar'] == digest(jar) == NEW, 'Core 85')
    check(digest((BUILD/'regression.log').read_bytes()) == info['regression']['logSha256'], 'regression')
    check(digest(BASE.read_bytes()) == PIN, 'base kit')
    with ZipFile(BASE) as z:
        check(digest(z.read(CORE)) == OLD, 'Core 82')
    manifest = dict(base=BASE.name, base_sha256=PIN, old=OLD, new=NEW, scope='localhost QA only',
                    usage='python -B tools/m5/summit85.py --run', release='HOLD')
    output = BytesIO()
    with ZipFile(output, 'w') as z:
        for name, data in [('manifest.json', json.dumps(manifest, indent=2).encode()), (CORE, jar)]:
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    if UPDATE.exists():
        check(UPDATE.read_bytes() == output.getvalue(), 'existing update differs')
    else:
        with UPDATE.open('xb') as f:
            f.write(output.getvalue())
    print(UPDATE.name, digest(UPDATE.read_bytes()), UPDATE.stat().st_size)


def verify():
    with ZipFile(UPDATE) as z:
        check(z.namelist() == ['manifest.json', CORE], 'unexpected update contents')
        meta = json.loads(z.read('manifest.json'))
        check((meta['base_sha256'], meta['old'], meta['new']) == (PIN, OLD, NEW), 'manifest')
        jar = z.read(CORE)
        check(digest(jar) == NEW, 'update hash')
        return jar


def run():
    jar = verify()
    server = smoke.prepare(DIR, archives=[(BASE, PIN)])
    check(digest((server/CORE).read_bytes()) == OLD, 'base Core')
    (server/CORE).write_bytes(jar)
    with ZipFile(BASE) as z:
        check(len(set(z.namelist())) == len(z.namelist()) == 476, 'base members')
        for name in z.namelist():
            if name != CORE:
                check((server/name).read_bytes() == z.read(name), name)
    proof = dict(base_sha256=PIN, update_sha256=digest(UPDATE.read_bytes()), unchanged_files=475)
    (DIR/'inputs.json').write_text(json.dumps(proof))
    for phase in ('fresh', 'restart'):
        smoke.run(server, phase, core_hash=NEW)


def report():
    verify()
    proof = json.loads((DIR/'inputs.json').read_bytes())
    check(proof['update_sha256'] == digest(UPDATE.read_bytes()) and proof['base_sha256'] == PIN, 'input drift')
    result = smoke.report(DIR, core_hash=NEW, bundle=(BASE, PIN))
    print(json.dumps(dict(**proof, **result), indent=2))


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    group = args.add_mutually_exclusive_group(required=True)
    for key in ('stage', 'run', 'report-only'):
        group.add_argument('--'+key, action='store_true')
    opts = args.parse_args()
    if opts.stage:
        stage()
    else:
        if opts.run:
            run()
        report()
