"""Run only on a fresh private copy of the offline M4 Paper cache."""
import json
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/m5'))
import smoke_summit80 as smoke

folder = smoke.QA / 'm4_windows97'
pin = json.loads((ROOT / 'review/m4/windows97-offline.json').read_bytes())['jar']
jar = smoke.QA / 'm4_townwalk97/target/AshenRPG.jar'
source = ROOT / 'tools/m6/Windows97Probe.java'
marker = 'windows97 complete close=3 quit=2'
check = smoke.check


def prepare():
    check(smoke.digest(jar.read_bytes()) == pin, 'Core 97')
    server = smoke.prepare(folder)
    staged = server / 'plugins/AshenRPG.jar'
    check(smoke.digest(staged.read_bytes()) == smoke.CORE, 'base Core')
    staged.write_bytes(jar.read_bytes())
    out = folder / 'probe'
    out.mkdir()
    cp = os.pathsep.join(p.as_posix() for p in [jar, *sorted((server / 'libraries').rglob('*.jar'))])
    argfile = folder / 'compile.args'
    argfile.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{out.as_posix()}" "{source.as_posix()}"')
    subprocess.run(['javac', '@'+str(argfile)], check=True)
    with ZipFile(server / 'plugins/Windows97Probe.jar', 'x') as plugin:
        plugin.writestr('plugin.yml', "name: Windows97Probe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.Windows97Probe\ndepend: [AshenRPG]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())
    return server


def report():
    result = json.loads((folder / 'windows.json').read_bytes())
    log = (folder / 'windows.log').read_bytes()
    check(result['log_sha256'] == smoke.digest(log), 'log')
    text = log.decode(errors='replace')
    smoke.check_log(text)
    check(text.count(marker) == 1 and result['exit'] == 0, 'probe or exit')
    check(smoke.digest((folder / 'server/plugins/AshenRPG.jar').read_bytes()) == pin, 'tested Core')
    result.pop('map_ids')
    result.update(core=pin, paper=smoke.PIN, close_events=3, quit_events=2,
                  input='synthetic menu bindings, Player and InventoryView proxies, real Paper inventories and events sent only to registered BlacksmithMenuListener',
                  client='NOT_RUN', login='NOT_RUN', clicks='NOT_RUN', network='NOT_RUN')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    if sys.argv[1:] == ['--run']:
        smoke.run(prepare(), 'windows', core_hash=pin, wait_for=marker)
    elif sys.argv[1:] != ['--report-only']:
        raise SystemExit('Specify --run or --report-only')
    report()
