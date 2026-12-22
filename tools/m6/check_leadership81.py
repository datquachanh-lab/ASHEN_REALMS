"""Offline cache only. Start a separate Paper copy once without any clients."""
from pathlib import Path
import json
import os
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/m5'))
import smoke_summit80 as smoke

folder = smoke.QA / 'm4_party81'
jar = smoke.QA / 'm4_townwalk81/target/AshenRPG.jar'
pin = json.loads((ROOT / 'review/m4/party-leadership81.json').read_bytes())['jar']
check = smoke.check
sha = lambda p: smoke.digest(p.read_bytes())
source = ROOT / 'tools/m6/PartyLeadershipProbe.java'
marker = 'party81 complete denied=70 released=2 unadmitted=2 suggestions=2'


def prepare():
    check(sha(jar) == pin, 'Core 81')
    server = smoke.prepare(folder)
    staged = server / 'plugins/AshenRPG.jar'
    check(sha(staged) == smoke.CORE, 'base')
    staged.write_bytes(jar.read_bytes())
    out = folder / 'probe'
    out.mkdir()
    cp = os.pathsep.join(p.as_posix() for p in [jar, *sorted((server / 'libraries').rglob('*.jar'))])
    argfile = folder / 'compile.args'
    argfile.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{out.as_posix()}" "{source.as_posix()}"')
    subprocess.run(['javac', '@'+str(argfile)], check=True)
    with ZipFile(server / 'plugins/PartyLeadershipProbe.jar', 'x') as plugin:
        plugin.writestr('plugin.yml', "name: PartyLeadershipProbe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.PartyLeadershipProbe\ndepend: [AshenRPG]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())
    return server


def report():
    row = json.loads((folder/'party.json').read_bytes())
    log = folder/'party.log'
    check(row['log_sha256'] == sha(log), 'log')
    text = log.read_text(errors='replace')
    smoke.check_log(text)
    check(text.count(marker) == 1 and row['exit'] == 0, 'incomplete')
    worlds = sorted(w for w in row.pop('map_ids') if w.startswith('floor_'))
    check(len(worlds) == 7 and all(text.count('party81 clear '+w+' blocked=10') == 1 for w in worlds),
          'floor mismatch')
    check(sha(folder/'server/plugins/AshenRPG.jar') == pin, 'tested Core')
    row.update(core=pin, paper=smoke.PIN, floors=worlds, synthetic_seats=5, blocked=70,
               allowed_after_clear=2, unadmitted_commands=2, console_suggestions=2,
               test='Paper, synthetic queues and detached party, signedForGuardian predicate',
               client='NOT_RUN', admitted_player_commands='NOT_RUN', combat='NOT_RUN')
    print(json.dumps(row, indent=2, sort_keys=True))


if __name__ == '__main__':
    if sys.argv[1:] == ['--run']:
        smoke.run(prepare(), 'party', core_hash=pin, wait_for=marker)
    elif sys.argv[1:] != ['--report-only']:
        raise SystemExit('Specify --run or --report-only')
    report()
