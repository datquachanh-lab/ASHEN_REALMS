"""Local M6 directory bundle. Only opt-in JVM name resolution for the PAPI safety list."""
import http.client
import json
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED
import yaml
import directory91 as tab
import visits106 as prev

s, smoke, check = prev.s, prev.smoke, prev.check
folder = s.QA / 'm4_summit107'
kit = s.QA / 'Summit107-private.zip'
base = json.loads((s.ROOT / 'review/m4/visits106-paper.json').read_bytes())
proof = json.loads((s.ROOT / 'review/m4/directory91.json').read_bytes())


def extras():
    check(s.digest(tab.HEADER.read_bytes()) == proof['template'], 'TAB design')
    files = {}
    for src, dst in [(tab.TAB, 'TAB.jar'), (tab.PAPI, 'PlaceholderAPI.jar'), (tab.BRIDGE, tab.BRIDGE)]:
        data = (tab.CACHE / src).read_bytes()
        check(s.digest(data) == proof['plugins'][src], src)
        files['plugins/' + dst] = data
    for name, src in [('TAB', tab.TAB), ('PlaceholderAPI', tab.PAPI)]:
        files['plugins/' + name + '/config.yml'] = yaml.safe_dump(
            tab.settings(src), allow_unicode=True, sort_keys=False, width=256).encode()
    check(tab.settings(tab.PAPI)['detect_malicious_expansions'] is True, 'PAPI detection')
    return files


def preflight():
    conn = http.client.HTTPSConnection('check.placeholderapi.com', timeout=12)
    try:
        conn.request('GET', '/')
        response = conn.getresponse()
        rows = response.read(1048577)
        check(response.status == 200 and 0 < len(rows) <= 1048576 and
              all(re.fullmatch(rb'[0-9a-fA-F]{64}', k) for k in rows.splitlines()), 'PAPI list format')
        return dict(entries=len(rows.splitlines()), sha256=s.digest(rows))
    finally:
        conn.close()


def main(run):
    check(s.digest(prev.kit.read_bytes()) == base['kit'], 'Summit106')
    additions = extras()
    if run:
        check(not folder.exists() and not kit.exists(), 'fresh paths required')
        snapshot = preflight()
    with ZipFile(prev.kit) as old:
        cfg = yaml.safe_load(old.read(s.CONFIG))
        check(cfg['progression']['player-directory'] is True and cfg['authme-required'] is True, 'Core settings')
        if run:
            with ZipFile(kit, 'x', ZIP_DEFLATED, compresslevel=6) as out:
                for name in old.namelist():
                    out.writestr(name, old.read(name))
                for name, data in additions.items():
                    out.writestr(name, data)
        with ZipFile(kit) as archive:
            check(archive.namelist() == old.namelist() + list(additions)
                  and len(set(archive.namelist())) == 748, 'inventory')
            for name in archive.namelist():
                check(archive.read(name) == (additions[name] if name in additions else old.read(name)), name)
    bundle = kit, s.digest(kit.read_bytes())
    smoke.PROOF['pins'][s.a.REGALIA] = s.a.PINS['pack']
    if run:
        server = smoke.prepare(folder, archives=[bundle])
        (folder / 'preflight.json').write_text(json.dumps(snapshot))
        for phase in ('fresh', 'restart'):
            smoke.run(server, phase, core_hash=base['core'], papi_checks=True)
    result = smoke.report(folder, core_hash=base['core'], bundle=bundle)
    for phase in ('fresh', 'restart'):
        log = re.sub(r'\x1b\[[0-9;]*m', '', (folder / (phase+'.log')).read_text(errors='replace'))
        for marker in ('Initialized 10 plugins', 'AuthMe admission active:', 'Enabling NMinimap v',
                       'Successfully registered internal expansion: ashen [',
                       'Successfully registered internal expansion: nminimap [',
                       'Verified seven empty Ashen fields without a viewer.',
                       'paper_1_21_4.NMSImplementationProvider', '[TAB] Enabled in', '[TAB] Disabled in'):
            check(log.count(marker) == 1, marker)
        check(log.index('[TAB] Enabled in') < log.index('Done (') < log.index('[TAB] Disabled in'), phase)
        check(not re.search(r'WARN\]: \[(?:TAB|PlaceholderAPI|AshenPlaceholders)\]', log), 'directory warnings')
        hosts = (folder / (phase+'.papi-hosts')).read_text().splitlines()
        check(len(hosts)>1 and hosts[0]=='127.0.0.1 localhost' and all(
            line.split()[1:]==['check.placeholderapi.com'] for line in hosts[1:]), 'JVM hosts')
        result[phase].update(plugins=10, tab_enabled_ms=int(re.search(
            r'\[TAB\] Enabled in (\d+)ms', log)[1]), directory_warnings=0,
            geoip_disabled='GeoIp protections will be disabled' in log)
        result[phase]['early_marker_warnings'] = log.count('for static marker')
    plugins = folder / 'server/plugins'
    check(len(list(plugins.glob('*.jar'))) == 10, 'installed jars')
    with ZipFile(kit) as archive:
        for jar in plugins.glob('*.jar'):
            check(archive.read('plugins/'+jar.name) == jar.read_bytes(), jar.name)
    for name, data in additions.items():
        if name.endswith('.jar'):
            check((folder / 'server' / name).read_bytes() == data, name)
    check(yaml.safe_load((plugins / 'PlaceholderAPI/config.yml').read_bytes())
          ['detect_malicious_expansions'] is True, 'detection')
    config = yaml.safe_load((plugins / 'TAB/config.yml').read_bytes())
    check(config['header-footer'] == tab.settings(tab.TAB)['header-footer'] and
          [k for k,v in config.items() if isinstance(v,dict) and v.get('enabled')] == ['header-footer'], 'TAB')
    result.update(base=base['kit'], kit=bundle[1], unchanged=743, added={k:s.digest(v) for k,v in additions.items()},
                  safety_check_enabled=True, jvm_extra_host='check.placeholderapi.com', tab_enabled=['header-footer'],
                  preflight=json.loads((folder / 'preflight.json').read_bytes()), release='HOLD',
                  null_viewer_empty_fields=7, live_tab='NOT_RUN', login='NOT_RUN')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    check(sys.argv[1:] in (['--run'], ['--report-only']), 'mode')
    main(sys.argv[1] == '--run')
