"""Validate TAB headers with real PAPI and locked Core on a fresh localhost copy."""
import json
from zipfile import ZipFile
import yaml
import auth89 as a

CACHE = a.QA / 'm4_directory91_cache'
CORE = '4f5e885cf7363f01992a40b11ce0d0273a5dc84dedb81c97565145c0a5685e76'
TAB = 'TAB.v6.3.0.-.Paper.1.20.5.-.1.21.4.jar'
PAPI = 'PlaceholderAPI-2.12.3.jar'
PINS = {
    TAB: 'c08e880c40c516077e9ea88b2a4a1c797fab53480c6f468ebf3d2e29e487ae83',
    PAPI: 'fde03259f5af6938f3c33eeb4d814000a1adabf1d2304ce14970be81f609a437',
}
BRIDGE = 'AshenPlaceholders.jar'
HEADER = a.ROOT / 'tools/m6/placeholder/tab-section.yml'


def settings(name):
    with ZipFile(CACHE / name) as archive:
        if name == PAPI:
            config = yaml.safe_load(archive.read('config.yml'))
            config.update(check_updates=False, cloud_enabled=False)
        else:
            config = yaml.safe_load(archive.read('config/config.yml'))
            for block in config.values():
                if isinstance(block, dict) and 'enabled' in block:
                    block['enabled'] = False
            config.update(yaml.safe_load(HEADER.read_bytes()))
            a.check(config['config-version'] == 8, 'TAB format')
    return config


def configure(plugins):
    for name, plugin in [(TAB, 'TAB'), (PAPI, 'PlaceholderAPI')]:
        a.pinned(CACHE / name, plugins / (plugin + '.jar'), PINS[name])
        folder = plugins / plugin
        folder.mkdir()
        with (folder / 'config.yml').open('x', encoding='utf8') as f:
            yaml.safe_dump(settings(name), f, allow_unicode=True, sort_keys=False, width=256)
    a.pinned(CACHE / BRIDGE, plugins / BRIDGE, PINS[BRIDGE])
    cfg = yaml.safe_load((plugins / 'AshenRPG/config.yml').read_bytes())
    a.check(cfg['progression']['player-directory'] is True, 'directory disabled')


if __name__ == '__main__':
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument('--bridge-sha', required=True)
    cli.add_argument('--run', action='store_true')
    cli.add_argument('--diagnose', action='store_true', help='Read-only evidence after a rejected log. Does not grant PASS.')
    cli.add_argument('--folder', default='m4_directory91')
    opt = cli.parse_args()
    import re
    a.check(re.fullmatch('m4_directory91[a-z]?', opt.folder), 'sandbox folder')
    a.DEST = a.QA / opt.folder
    a.JAR = a.QA / 'm4_townwalk90/target/AshenRPG.jar'
    PINS[BRIDGE] = opt.bridge_sha
    for name, sha in PINS.items():
        a.check(a.digest((CACHE / name).read_bytes()) == sha, name)
    if opt.run:
        a.check(not opt.diagnose, 'diagnose is read-only')
        a.check(not a.DEST.exists(), 'fresh sandbox required')
        a.run(CORE, configure_directory=configure)
    plugins = a.DEST / 'server/plugins'
    log = (a.DEST / 'guarded.log').read_text(errors='replace')
    log = re.sub(r'\x1b\[[0-9;]*m', '', log)
    if not opt.diagnose:
        a.smoke.check_log(log)
    for marker in ('Paper version 1.21.4-232', 'There are 0 of a max of 2 players online',
                   '[TAB] Disabled in', 'disabled cleanly', 'Successfully registered internal expansion: ashen [',
                   'Successfully registered internal expansion: nminimap [', 'paper_1_21_4.NMSImplementationProvider'):
        a.check(marker in log, marker)
    a.check('joined the game' not in log, 'unexpected player')
    a.check('Verified seven empty Ashen fields without a viewer.' in log, 'PAPI parser')
    a.check('[TAB] Enabled in' in log, 'TAB startup')
    a.check('AuthMe admission active' in log, 'AuthMe')
    a.check(a.digest((plugins / 'AshenRPG.jar').read_bytes()) == CORE, 'Core')
    for src, target in [(TAB, 'TAB.jar'), (PAPI, 'PlaceholderAPI.jar'), (BRIDGE, BRIDGE)]:
        a.check(a.digest((plugins / target).read_bytes()) == PINS[src], target)
    config = yaml.safe_load((plugins / 'TAB/config.yml').read_bytes())
    a.check(config['header-footer'] == settings(TAB)['header-footer'], 'header drift')
    enabled = [k for k,v in config.items() if isinstance(v,dict) and v.get('enabled')]
    a.check(enabled == ['header-footer'], enabled)
    if opt.diagnose:
        import sqlite3
        db = plugins / 'AshenRPG/ashen_realms.db'
        a.check(not list(db.parent.glob('*.db-*')), 'database sidecars present')
        with sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1', uri=True) as con:
            versions = [row[0] for row in con.execute('SELECT version FROM schema_migrations ORDER BY version')]
            integrity = con.execute('pragma integrity_check').fetchall()
            rows = con.execute('SELECT count(*) FROM players').fetchone()[0]
        a.check(versions == [1,2,3,4] and integrity == [('ok',)] and rows == 0, 'SQLite')
        faults = [line.split('ERROR]: ',1)[-1] for line in log.splitlines() if re.search(r' (ERROR|FATAL)\]', line)]
        a.check(faults == ['Failed to request yggdrasil public key',
                '[PlaceholderAPI] Failed to download anti malware hash check list from https://check.placeholderapi.com'],
                'unexpected error set')
        cfg = yaml.safe_load((plugins / 'PlaceholderAPI/config.yml').read_bytes())
        a.check(cfg['detect_malicious_expansions'] is True, 'safety check disabled')
        result = dict(status='PARTIAL', strict_log='REJECTED', errors=faults, schema=versions,
                      character_rows=rows, db_integrity='ok', log_sha256=a.digest((a.DEST/'guarded.log').read_bytes()))
    else:
        result = json.loads((a.DEST / 'guarded.json').read_bytes())
        a.check(result['exit'] == 0 and result['db_integrity'] == 'ok' and result['players'] == 0, 'lifecycle')
    a.check(result['log_sha256'] == a.digest((a.DEST / 'guarded.log').read_bytes()), 'log')
    print(json.dumps(dict(core=CORE, plugins=PINS, tab_enabled=enabled, template=a.digest(HEADER.read_bytes()),
                          paper=result, null_viewer_empty_fields=7, client='NOT_RUN', login='NOT_RUN',
                          live_party='NOT_RUN'),indent=2))
