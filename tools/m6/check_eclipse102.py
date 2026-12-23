"""Run only on a fresh private copy of the offline M4 Paper cache."""
import json
import os
import math
import re
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/m5'))
import smoke_summit80 as smoke

folder = smoke.QA / 'm4_eclipse102c'
pin = json.loads((ROOT / 'review/m4/eclipse101-offline.json').read_bytes())['jar']
jar = smoke.QA / 'm4_townwalk101/target/AshenRPG.jar'
source = ROOT / 'tools/m6/Eclipse102Probe.java'
marker = 'E102 finished 12 casts 3 drift outlines'
check = smoke.check


def prepare():
    check(smoke.digest(jar.read_bytes()) == pin, 'Core 101')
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
    with ZipFile(server / 'plugins/Eclipse102Probe.jar', 'x') as plugin:
        plugin.writestr('plugin.yml', "name: Eclipse102Probe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.Eclipse102Probe\ndepend: [AshenRPG]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())
    subprocess.run(['javac', '-d', str(folder), str(source.with_name('Eclipse102Watch.java'))], check=True)
    return server


def remapped(env=None):
    path = folder / 'server/plugins/.paper-remapped/AshenRPG.jar'
    listing = subprocess.check_output(['javap', '-classpath', str(path), '-c', '-p',
                                       'com.ashenrealms.rpg.listeners.GuardianFight'], text=True, env=env)
    body = listing.split('private void particle(org.bukkit.Location, boolean);')[1].split('\n\n')[0]
    check(re.search(r'77: invokeinterface .*org/bukkit/World.spawnParticle:.*\n\s+82: return', body),
          'unexpected remap location')
    with ZipFile(path) as z:
        return smoke.digest(z.read('com/ashenrealms/rpg/listeners/GuardianFight.class'))


def observe(name, env):
    log = folder / 'eclipse.log'
    for _ in range(400):
        time.sleep(.25)
        if log.exists():
            text = log.read_text(errors='replace')
            if 'E102 awaiting observer' in text:
                break
            smoke.check_log_errors(text)
    else:
        raise RuntimeError('observer not ready')
    remapped(env)
    with (folder / 'points.txt').open('xb') as stream:
        subprocess.run(['java', '--add-modules', 'jdk.jdi', 'Eclipse102Watch', name],
                       cwd=folder, env=env, stdout=stream, check=True)


def run():
    server = prepare()
    name = 'E102_' + uuid.uuid4().hex
    env = os.environ.copy()
    check('JAVA_TOOL_OPTIONS' not in env, 'unexpected JVM options')
    with ThreadPoolExecutor(1) as pool:
        watch = pool.submit(observe, name, env)
        try:
            os.environ['JAVA_TOOL_OPTIONS'] = '-agentlib:jdwp=transport=dt_shmem,server=y,suspend=n,address=' + name
            smoke.run(server, 'eclipse', core_hash=pin, wait_for=marker)
        finally:
            del os.environ['JAVA_TOOL_OPTIONS']
        watch.result()


def report():
    result = json.loads((folder / 'eclipse.json').read_bytes())
    log = (folder / 'eclipse.log').read_bytes()
    check(result['log_sha256'] == smoke.digest(log), 'log')
    text = log.decode(errors='replace')
    smoke.check_log(text)
    check(text.count(marker) == 1 and result['exit'] == 0, 'probe or exit')
    check(smoke.digest((folder / 'server/plugins/AshenRPG.jar').read_bytes()) == pin, 'tested Core')
    ox, oy, oz = map(float, re.findall(r'E102 origin ([\d.-]+) ([\d.-]+) ([\d.-]+)', text)[0])
    raw = (folder / 'points.txt').read_bytes()
    points = [tuple(map(float, line.split())) for line in raw.splitlines()]
    check(len(points) == 1716, 'total samples')
    stream = iter(points)
    for a, b in [(1, 0), (0, -1), (-.6, .8)]:
        for d in (0, 2, 5, 6.5, 6.66):
            ring = []
            for i in range(32):
                x, y, z = next(stream)
                check(abs(y-oy-(.26 if d > 6.5 else .18)) < 1e-8, 'height')
                r = math.hypot(x-ox, z-oz)
                q = math.hypot(x-ox-d*a, z-oz-d*b)
                check(r <= 6.5+1e-8 and q <= 2.25+1e-8 and min(abs(r-6.5), abs(q-2.25)) < 1e-8, 'boundary')
                ring.append(complex(x,z))
            check(max(abs(p-q) for p,q in zip(ring,ring[1:]+ring[:1])) < .65, 'outline gaps')
            if d > 6.5:
                continue
            for i in range(13):
                for j in range(18):
                    f, s = -3+.75*i, -6.5+.75*j
                    if math.hypot(f,s)>5.5 or abs(math.atan2(s,f))>math.radians(110):
                        continue
                    x, y, z = next(stream)
                    check(math.dist((x,y,z), (ox+a*f-b*s,oy+.22,oz+b*f+a*s))<1e-8, 'sweep')
    check(next(stream,None) is None, 'extra samples')
    result.pop('map_ids')
    result.update(core=pin, paper=smoke.PIN, positions_sha256=smoke.digest(raw), samples=len(points),
                  guardian_fight_remapped=remapped(), observer_offset=82,
                  origin=[ox,oy,oz], directions=3, windups=12, landing_drift_outlines=3,
                  observation='JDI after World.spawnParticle returns, synthetic trial and vectors on real arena host',
                  client='NOT_RUN', natural_fight='NOT_RUN', damage='NOT_RUN', release='HOLD')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    if sys.argv[1:] == ['--run']:
        run()
    elif sys.argv[1:] != ['--report-only']:
        raise SystemExit('Specify --run or --report-only')
    report()
