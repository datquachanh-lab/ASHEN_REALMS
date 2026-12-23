"""Local Paper smoke on a new copy of the accepted M4 harness. No players or QA plugins."""
from pathlib import Path
import argparse
import http.client
import json
import re
import shutil
import socket
import sqlite3
import subprocess
import time
from uuid import UUID
from zipfile import ZipFile

import psutil
from stage_visuals80 import ROOT, QA, PLUGINS, DATA, OUT, CORE, TOWER, REGALIA, digest, check

SRC = PLUGINS.parent
HOST = '127.0.0.1'
PAPER = 'paper-1.21.4.jar'
PIN = '5ee4f542f628a14c644410b08c94ea42e772ef4d29fe92973636b6813d4eaffc'
PROOF = json.loads((ROOT / 'review/m5/summit80-visuals.json').read_bytes())


def local(server, port=25755, *, reserve=None):
    check(port in (25755,25757) and reserve in (None,25755,25757),'QA port')
    props = (server / 'server.properties').read_text().splitlines()
    for line in ('server-ip=127.0.0.1', f'server-port={port}', 'enable-rcon=false',
                 'enable-query=false', 'resource-pack=', 'level-name=world_nexus', 'online-mode=false'):
        check([p for p in props if p.startswith(line.split('=')[0]+'=')] == [line], line)
    check((server / 'eula.txt').read_text().strip() == 'eula=true', 'existing M4 approval')
    check(digest((server / PAPER).read_bytes()) == PIN, PAPER)
    with socket.socket() as sock:
        sock.bind((HOST, reserve or port))


def prepare(folder, *, archives=None, port=25755, shared_cache=False):
    local(SRC,reserve=port)
    check('version "21.' in subprocess.check_output(['java', '-version'], stderr=subprocess.STDOUT,
                                                    text=True), 'Java 21')
    check(shutil.disk_usage(QA).free > 4 * 1024**3, 'disk space')
    folder.mkdir()
    server = folder / 'server'
    server.mkdir()
    hosts = SRC.parent / 'hosts'
    check(hosts.read_text().strip() == '127.0.0.1 localhost', 'offline hosts')
    shutil.copyfile(hosts, folder / 'hosts')
    for name in ('server.properties', 'bukkit.yml', 'spigot.yml', PAPER, 'eula.txt'):
        shutil.copyfile(SRC / name, server / name)
    if port!=25755:
        props=server/'server.properties'
        props.write_bytes(props.read_bytes().replace(b'server-port=25755',f'server-port={port}'.encode()))
        local(server,port)
    for name in ('config', 'libraries', 'versions', 'cache'):
        shutil.copytree(SRC / name, server / name)
    if archives is None:
        archives = [(DATA, PROOF['data']), (OUT, PROOF['visual_zip'])]
    for archive, pin in archives:
        check(digest(archive.read_bytes()) == pin, archive.name)
        with ZipFile(archive) as z:
            for item in z.namelist():
                target = (server / item).resolve()
                if shared_cache and target.is_relative_to(server/'libraries') and target.is_file():
                    check(target.read_bytes()==z.read(item),item)
                    continue
                check(target.is_relative_to(server) and not target.exists(), item)
                z.extract(item, server)
    check(not list(server.rglob('*.db*')) and not list(server.rglob('playerdata')), 'unexpected state')
    return server


def delivered(pid, game_port=25755):
    ports = {c.laddr.port for c in psutil.Process(pid).net_connections(kind='tcp')
             if c.status == 'LISTEN' and c.laddr.ip == HOST and c.laddr.port != game_port}
    check(len(ports) == 2, 'expected two local HTTP servers')
    result = {}
    for port in ports:
        for name, path in [(REGALIA, '/regalia.zip'), (TOWER, '/tower-'+PROOF['pins'][TOWER]+'.zip')]:
            conn = http.client.HTTPConnection(HOST, port, timeout=5)
            try:
                conn.request('GET', path)
                response = conn.getresponse()
                if response.status == 404:
                    continue
                check(response.status == 200 and name not in result, path)
                payload = response.read()
                check(digest(payload) == PROOF['pins'][name], name)
                result[name] = len(payload)
                break
            finally:
                conn.close()
    check(len(result) == 2, 'pack missing')
    return result


def run(server, phase, *, core_hash=CORE, wait_for='', expected_characters=0, papi_checks=False, expected_models=161, trace_visuals=False, port=25755, expedition=False):
    local(server,port)
    check(digest((server / 'plugins/AshenRPG.jar').read_bytes()) == core_hash, 'Core')
    for name, pin in PROOF['pins'].items():
        check(digest((server / 'plugins' / name).read_bytes()) == pin, name)
    log = server.parent / (phase + '.log')
    hosts = server.parent / 'hosts'
    check(hosts.read_text().strip() == '127.0.0.1 localhost', 'offline hosts')
    local_names = 'localhost|127.*'
    if papi_checks:
        # One process only. Keep the system resolver and historical hosts file untouched.
        from ipaddress import IPv4Address
        name = 'check.placeholderapi.com'
        addresses = sorted({IPv4Address(a[4][0]) for a in socket.getaddrinfo(
            name, 443, socket.AF_INET, socket.SOCK_STREAM)})
        check(addresses and all(ip.is_global and not ip.is_multicast for ip in addresses), 'PAPI address')
        hosts = server.parent / (phase + '.papi-hosts')
        with hosts.open('x', encoding='ascii') as out:
            print('127.0.0.1 localhost', file=out)
            for ip in addresses:
                print(ip, name, file=out)
        local_names += '|' + name
    cmd = ['java', '-Xms384m', '-Xmx1700m', '-XX:ActiveProcessorCount=4', '-Dfile.encoding=UTF-8',
           '-Djdk.net.hosts.file='+str(hosts), '-Djava.net.preferIPv4Stack=true',
           '-Djava.net.useSystemProxies=false', '-Dhttp.proxyHost=127.0.0.1', '-Dhttp.proxyPort=1',
           '-Dhttps.proxyHost=127.0.0.1', '-Dhttps.proxyPort=1', '-Dhttp.nonProxyHosts='+local_names,
           '-Dvalthera.pack.local=true', '-jar', PAPER, '--nogui']
    if trace_visuals:
        cmd.insert(1, '-Dvalthera.visual.trace=true')
    with log.open('xb') as out:
        proc = subprocess.Popen(cmd, cwd=server, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT)
        print(phase, proc.pid, flush=True)
        try:
            deadline = time.monotonic() + 200
            while proc.poll() is None and time.monotonic() < deadline:
                time.sleep(1)
                text = log.read_text(errors='replace')
                check('joined the game' not in text and 'Failed to start' not in text, 'abort')
                if wait_for:
                    check_log_errors(text)
                ready='Using Core Expedition 132 pack status' if expedition else 'Local tower pack verified'
                if ready in text and 'Done (' in text and wait_for in text:
                    break
            else:
                raise RuntimeError('Paper or pack not ready')
            proc.stdin.write(b'list\n')
            proc.stdin.flush()
            if expedition:
                listeners={(c.laddr.ip,c.laddr.port) for c in psutil.Process(proc.pid).net_connections(kind='tcp')
                           if c.status=='LISTEN'}
                check(listeners=={(HOST,port)},'unexpected listener in Expedition mode')
                sizes={}
            else:
                sizes = delivered(proc.pid,port)
            time.sleep(2)
        finally:
            if proc.poll() is None:
                proc.stdin.write(b'stop\n')
                proc.stdin.flush()
            proc.wait(timeout=120)
    text = log.read_text(errors='replace')
    check(proc.returncode == 0, 'Paper exit')
    appearance='Expedition 132 enabled, optional combined pack' if expedition else 'R4 local enabled, 28 skins'
    for marker in ('Paper version 1.21.4-232', f'Verified tower models: {expected_models}', appearance,
                   'There are 0 of a max of 2 players online', 'disabled cleanly', 'ServerLevel[world_nexus]'):
        check(marker in text, marker)
    check('joined the game' not in text, 'unexpected login')
    check_log(text)
    maps = dict(re.findall(r'Tower map ready (\w+) ([a-f0-9-]{36})', text))
    expected = {p.parent.name for p in server.glob('floor_*/level.dat')} | {'world_eternal_nexus'}
    check(set(maps) == expected and len(set(maps.values())) == 8, 'worlds')
    check(all('ServerLevel['+name+']' in text for name in maps), 'world save')
    db = server / 'plugins/AshenRPG/ashen_realms.db'
    with sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1', uri=True) as con:
        check(con.execute('pragma integrity_check').fetchall() == [('ok',)], 'SQLite')
        characters = con.execute('SELECT count(*) FROM players').fetchone()[0]
        check(characters == expected_characters, 'player rows')
    result = dict(log_sha256=digest(log.read_bytes()), map_ids=maps, bytes_served=sizes,
                  exit=proc.returncode, players=0, db_integrity='ok', character_rows=characters,
                  offline_key_failure='Failed to request yggdrasil public key' in text)
    (server.parent / (phase+'.json')).write_text(json.dumps(result, indent=2))
    return result


def check_log_errors(text):
    errors = [x for x in text.splitlines() if re.search(r'[ /](ERROR|FATAL)\]', x)
              and not x.endswith(']: Failed to request yggdrasil public key')]
    check(not errors, errors)


def check_log(text):
    check_log_errors(text)
    check('(schema v4)' in text and 'joined the game' not in text, 'schema or login')


def report(folder, *, core_hash=CORE, bundle=None, port=25755):
    server = folder / 'server'
    local(server,port)
    archives = [bundle] if bundle else [(DATA, PROOF['data']), (OUT, PROOF['visual_zip'])]
    for archive, pin in archives:
        check(digest(archive.read_bytes()) == pin, 'changed bundle')
    with ZipFile(archives[0][0]) as data:
        identities = {k.split('/')[0]: str(UUID(bytes=data.read(k))) for k in data.namelist()
                      if k.endswith('/uid.dat')}
        check(len(set(identities.values())) == len(identities) == 9, 'world count')
        for world in identities:
            path = world + '/uid.dat'
            check((server / path).read_bytes() == data.read(path), world)
    db = server / 'plugins/AshenRPG/ashen_realms.db'
    check(not list(db.parent.glob('*.db-*')), 'database still active')
    with sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1', uri=True) as con:
        versions = [row[0] for row in con.execute('SELECT version FROM schema_migrations ORDER BY version')]
        check(versions == [1, 2, 3, 4], versions)
    check(digest((server / 'plugins/AshenRPG.jar').read_bytes()) == core_hash, 'Core after shutdown')
    result = dict(paper_sha256=PIN, core=core_hash, uid_files_matching=9, migrations=versions,
                  client='NOT_RUN', gameplay='NOT_RUN', online_auth='NOT_RUN')
    for phase in ('fresh', 'restart'):
        log = (folder / (phase+'.log')).read_bytes()
        row = json.loads((folder / (phase+'.json')).read_bytes())
        check(row['log_sha256'] == digest(log) and row['exit'] == 0, phase)
        text = log.decode(errors='replace')
        check_log(text)
        ids = row.pop('map_ids')
        check(ids == {w: uid for w, uid in identities.items() if w != 'world_nexus'}, phase)
        check(all('Tower map ready '+w+' '+uid in text for w, uid in ids.items()), phase)
        check('ServerLevel[world_nexus]' in text and 'disabled cleanly' in text, phase)
        row['maps_ready_except_hub'] = len(ids)
        row['startup_seconds'] = float(re.search(r'Done \(([0-9.]+)s\)', text)[1])
        row['hostname_fallback_count'] = text.count('Failed to get hostname')
        result[phase] = row
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True, type=int, choices=range(1, 10))
    parser.add_argument('--report-only', action='store_true')
    args = parser.parse_args()
    folder = QA / ('m4_summit80_smoke' + str(args.run))
    if args.report_only:
        print(json.dumps(report(folder), indent=2, sort_keys=True))
        raise SystemExit
    server = prepare(folder)
    first = run(server, 'fresh')
    second = run(server, 'restart')
    check(first['map_ids'] == second['map_ids'], 'map identities changed')
    print(json.dumps(report(folder), indent=2, sort_keys=True))
