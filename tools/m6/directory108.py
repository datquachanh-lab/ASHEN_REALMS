"""Exercise the installed expansion using synthetic display cards only, on a disposable Summit107."""
from pathlib import Path
from zipfile import ZipFile
import json
import os
import subprocess
import sys
import summit107 as package

s, smoke, check = package.s, package.smoke, package.check
folder = s.QA / 'm4_directory108'
server = folder / 'server'
plugins = server / 'plugins'
source = Path(__file__).resolve().with_name('Directory108Probe.java')
proof = json.loads((s.ROOT / 'review/m4/summit107-paper.json').read_bytes())
probe = plugins / 'Directory108Probe.jar'
marker = 'Directory108 verified cards=945 retired=945 revoked=945 expired=945 remaining=0'


def build():
    out = folder / 'probe'
    out.mkdir()
    cp = [plugins / 'AshenRPG.jar', plugins / 'PlaceholderAPI.jar', *sorted((server / 'libraries').rglob('*.jar'))]
    args = folder / 'compile.args'
    paths = os.pathsep.join(p.as_posix() for p in cp)
    args.write_text(f'-proc:none -encoding UTF-8 -cp "{paths}" -d "{out.as_posix()}" "{source.as_posix()}"')
    subprocess.run(['javac', '@'+str(args)], check=True)
    with ZipFile(probe, 'x') as plugin:
        plugin.writestr('plugin.yml', "name: Directory108Probe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.Directory108Probe\ndepend: [AshenRPG, PlaceholderAPI, AshenPlaceholders, TAB]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())


def main(run):
    check(s.digest(package.kit.read_bytes()) == proof['kit'], 'kit')
    if run:
        preflight = package.preflight()
        smoke.prepare(folder, archives=[(package.kit, proof['kit'])])
        (folder / 'preflight.json').write_text(json.dumps(preflight))
        build()
        smoke.PROOF['pins'][s.a.REGALIA] = s.a.PINS['pack']
        smoke.run(server, 'probe', core_hash=proof['core'], papi_checks=True, wait_for=marker)
    smoke.local(server)
    row = json.loads((folder / 'probe.json').read_bytes())
    log = (folder / 'probe.log').read_bytes()
    text = log.decode(errors='replace')
    smoke.check_log(text)
    check(row['log_sha256'] == s.digest(log) and row['exit'] == row['players'] == row['character_rows'] == 0
          and row['db_integrity']=='ok', 'lifecycle')
    for token in ('Initialized 11 plugins', 'AuthMe admission active:', marker,
                  'Successfully registered internal expansion: ashen [', 'Verified seven empty Ashen fields without a viewer.'):
        check(text.count(token)==1, token)
    with ZipFile(package.kit) as archive:
        for name in [s.JAR,*proof['added']]:
            check(archive.read(name) == (server / name).read_bytes(), name)
    row.pop('map_ids')
    row.update(kit=proof['kit'], core=proof['core'], source=s.digest(source.read_bytes()), probe=s.digest(probe.read_bytes()),
               safety_preflight=json.loads((folder/'preflight.json').read_bytes()), fixture='synthetic cards, two Player proxies, same UUID',
               template='installed TAB header and footer via registered PlaceholderAPI expansion',
               cards=945, expired=945, revoked=945, old_retire=945, cache_remaining=0,
               real_admission='NOT_RUN', live_tab='NOT_RUN', client='NOT_RUN', release='HOLD')
    print(json.dumps(row,indent=2))


if __name__ == '__main__':
    check(sys.argv[1:] in (['--run'], ['--report-only']), 'mode')
    main(sys.argv[1]=='--run')
