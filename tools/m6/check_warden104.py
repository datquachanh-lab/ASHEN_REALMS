"""Run only on a fresh private copy of the offline M4 Paper cache."""
import json
import os
import csv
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

folder = smoke.QA / 'm4_warden104'
pin = json.loads((ROOT / 'review/m4/warden103-offline.json').read_bytes())['jar']
jar = smoke.QA / 'm4_townwalk103/target/AshenRPG.jar'
source = ROOT / 'tools/m6/Warden104Probe.java'
marker = 'W104 finished 48 moves 6 floors'
check = smoke.check


def prepare():
    check(smoke.digest(jar.read_bytes()) == pin, 'Core 103')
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
    with ZipFile(server / 'plugins/Warden104Probe.jar', 'x') as plugin:
        plugin.writestr('plugin.yml', "name: Warden104Probe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.Warden104Probe\ndepend: [AshenRPG]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())
    subprocess.run(['javac', '-d', str(folder), str(source.with_name('Warden104Watch.java'))], check=True)
    return server


def remapped(env=None):
    path = folder / 'server/plugins/.paper-remapped/AshenRPG.jar'
    listing = subprocess.check_output(['javap', '-classpath', str(path), '-c', '-p',
                                       'com.ashenrealms.rpg.listeners.WardenFight'], text=True, env=env)
    body = listing.split('private void warn();')[1].split('\n\n')[0]
    check(re.search(r'150: invokeinterface .*org/bukkit/World.spawnParticle:.*\n\s+155: goto', body),
          'unexpected remap location')
    with ZipFile(path) as z:
        return smoke.digest(z.read('com/ashenrealms/rpg/listeners/WardenFight.class'))


def observe(name, env):
    log = folder / 'warden.log'
    for _ in range(400):
        time.sleep(.25)
        if log.exists():
            text = log.read_text(errors='replace')
            if 'W104 awaiting observer' in text:
                break
            smoke.check_log_errors(text)
    else:
        raise RuntimeError('observer not ready')
    remapped(env)
    with (folder / 'points.txt').open('xb') as stream:
        subprocess.run(['java', '--add-modules', 'jdk.jdi', 'Warden104Watch', name],
                       cwd=folder, env=env, stdout=stream, check=True)


def run():
    server = prepare()
    name = 'W104_' + uuid.uuid4().hex
    env = os.environ.copy()
    check('JAVA_TOOL_OPTIONS' not in env, 'unexpected JVM options')
    with ThreadPoolExecutor(1) as pool:
        watch = pool.submit(observe, name, env)
        try:
            os.environ['JAVA_TOOL_OPTIONS'] = '-agentlib:jdwp=transport=dt_shmem,server=y,suspend=n,address=' + name
            smoke.run(server, 'warden', core_hash=pin, wait_for=marker)
        finally:
            del os.environ['JAVA_TOOL_OPTIONS']
        watch.result()


def report():
    result = json.loads((folder / 'warden.json').read_bytes())
    log = (folder / 'warden.log').read_bytes()
    check(result['log_sha256'] == smoke.digest(log), 'log')
    text = log.decode(errors='replace')
    smoke.check_log(text)
    check(text.count(marker) == 1 and result['exit'] == 0, 'probe or exit')
    check(smoke.digest((folder / 'server/plugins/AshenRPG.jar').read_bytes()) == pin, 'tested Core')
    rows = list(csv.reader((folder / 'cases.csv').read_text().splitlines()))
    raw = (folder / 'points.txt').read_bytes()
    blocks = raw.decode().split('END')
    check(len(rows)==96 and len(blocks)==97 and not blocks[-1].strip(), 'pulse count')
    with (ROOT / 'review/m4/warden103.csv').open() as f:
        reference = list(csv.DictReader(f))
    check(len(reference)==48, 'catalog')
    floors = {}
    for i, ref in enumerate(reference):
        floor, clip = ref['floor'], ref['clip']
        part = floors.setdefault(floor, dict(center=0, rim=0, clipped=0, moves=0))
        part['moves'] += 1
        local = []
        for j in (2*i,2*i+1):
            row = rows[j]
            check(row[:3]==[floor,clip,ref['shape']] and row[-1]==ref['new_per_heading'], 'move catalog')
            r, width, hits, cx, cy, cz, radius, sx, dx, dz, n = map(float,row[3:])
            check((sx,dx,dz)==((cx,-.6,.8) if j%2==0 else (cx+radius-1.25,1,0)), 'scenario')
            points = [tuple(map(float,line.split())) for line in blocks[j].strip().splitlines()]
            check(bool(points), 'empty pulse')
            for x,y,z in points:
                check(abs(y-cy-.15)<1e-8 and math.hypot(x-cx,z-cz)<=radius+1e-9, 'arena')
                f = (x-sx)*dx+(z-cz)*dz
                side = (z-cz)*dx-(x-sx)*dz
                check(covers(ref['shape'],r,width,int(hits),f,side), 'outside damage area '+clip)
                if j%2==0:
                    local.append((f,side))
            if j%2==0:
                check(len(points)==n,'center count')
                part['center']+=len(points)
            else:
                check(row[:10]==rows[j-1][:10], 'changed arena')
                expected=[(sx+f,cy+.15,cz+s) for f,s in local if math.hypot(sx+f-cx,s)<=radius]
                check(len(expected)==len(points)<n and all(math.dist(a,b)<1e-8 for a,b in zip(expected,points)), 'rim '+clip)
                part['rim']+=len(points)
                part['clipped']+=len(local)-len(points)
    result.pop('map_ids')
    check(len(floors)==6 and all(item['moves']==8 for item in floors.values()), 'floors')
    result.update(core=pin, paper=smoke.PIN, positions_sha256=smoke.digest(raw),
                  cases_sha256=smoke.digest((folder/'cases.csv').read_bytes()), floors=floors,
                  warden_fight_remapped=remapped(), pulses=96, offset=150,
                  observation='JDI at World.spawnParticle instruction and return of warn. Real hosts, synthetic moves/sites.',
                  damage='NOT_RUN', client='NOT_RUN', natural_fight='NOT_RUN', release='HOLD')
    print(json.dumps(result, indent=2, sort_keys=True))


def covers(shape,r,w,hits,f,s):
    if shape=='CIRCLE':
        return math.hypot(f,s)<=r
    if shape=='ARC':
        return math.hypot(f,s)<=r and abs(math.degrees(math.atan2(s,f)))<=w/2+1e-7
    if shape=='FAN':
        v=complex(f,s)
        for i in range(hits):
            a=math.radians((i-1)*12)
            p=v*complex(math.cos(a),-math.sin(a))
            if 0<=p.real<=r and abs(p.imag)<=w/2:
                return True
        return False
    check(shape in ('LINE','STRIP','BOLT'), 'shape')
    return 0<=f<=r and abs(s)<=w/2


if __name__ == '__main__':
    if sys.argv[1:] == ['--run']:
        run()
    elif sys.argv[1:] != ['--report-only']:
        raise SystemExit('Specify --run or --report-only')
    report()
