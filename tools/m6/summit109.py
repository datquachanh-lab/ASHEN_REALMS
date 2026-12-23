"""Repackage the validated directory bundle with the new Core only. Local QA, no accounts."""
from copy import copy
from zipfile import ZipFile
import json
import sys
import yaml
import summit107 as directory

s, check, smoke = directory.s, directory.check, directory.smoke
kit = s.QA / 'Summit109-private.zip'
folder = s.QA / 'm4_summit109'
base = json.loads((s.ROOT / 'review/m4/summit107-paper.json').read_bytes())
build = json.loads((s.ROOT / 'review/m4/journey109-offline.json').read_bytes())
jar = s.QA / 'm4_townwalk109/target/AshenRPG.jar'


def verify_bundle(previous, output, old_pin, core, new_pin, create):
    check(s.digest(previous.read_bytes()) == old_pin and s.digest(core.read_bytes()) == new_pin, 'inputs')
    with ZipFile(previous) as old:
        if create:
            with ZipFile(output, 'x') as out:
                for entry in old.infolist():
                    data = core.read_bytes() if entry.filename == s.JAR else old.read(entry)
                    out.writestr(copy(entry), data, compresslevel=6)
        with ZipFile(output) as new:
            check(new.namelist() == old.namelist() and len(set(new.namelist())) == 748, 'inventory')
            for name in new.namelist():
                check(new.read(name) == (core.read_bytes() if name == s.JAR else old.read(name)), name)
            cfg = yaml.safe_load(new.read(s.CONFIG))
            check(cfg['authme-required'] is True, 'login')
            for key in ('valthera-training','nexus-training-gate','nexus-dawnwatch-gate','player-directory'):
                check(cfg['progression'][key] is True, key)
    return output, s.digest(output.read_bytes())


def verify_server(dest, bundle, pin, run):
    smoke.PROOF['pins'][s.a.REGALIA] = s.a.PINS['pack']
    if run:
        snapshot = directory.preflight()
        server = smoke.prepare(dest, archives=[bundle])
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        for phase in ('fresh','restart'):
            smoke.run(server, phase, core_hash=pin, papi_checks=True)
    result = smoke.report(dest, core_hash=pin, bundle=bundle)
    plugins = dest/'server/plugins'
    with ZipFile(bundle[0]) as archive:
        jars = list(plugins.glob('*.jar'))
        check(len(jars) == 10, 'plugin count')
        for plugin in jars:
            check(archive.read('plugins/'+plugin.name) == plugin.read_bytes(), plugin.name)
        check(archive.read(s.CONFIG) == (dest/'server'/s.CONFIG).read_bytes(), 'Core config')
    check(yaml.safe_load((plugins/'PlaceholderAPI/config.yml').read_bytes())['detect_malicious_expansions'] is True,
          'safety checks')
    for phase in ('fresh','restart'):
        log = (dest/(phase+'.log')).read_text(errors='replace')
        for marker in ('Initialized 10 plugins','AuthMe admission active:', 'Enabling NMinimap v',
                       'Verified seven empty Ashen fields without a viewer.', 'paper_1_21_4.NMSImplementationProvider',
                       'Enabling TAB v6.3.0', 'Disabling TAB v6.3.0'):
            check(log.count(marker) == 1, marker)
        result[phase]['early_marker_warnings'] = log.count('for static marker')
    result.update(kit=bundle[1], unchanged=747, plugins=10, release='HOLD', login='NOT_RUN',
                  safety_preflight=json.loads((dest/'preflight.json').read_bytes()))
    return result


if __name__ == '__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']), 'mode')
    run = sys.argv[1]=='--run'
    check(not run or not folder.exists(), 'existing sandbox')
    bundle = verify_bundle(directory.kit, kit, base['kit'], jar, build['jar'], run)
    result = verify_server(folder, bundle, build['jar'], run)
    result.update(base=base['kit'], live_onboarding='NOT_RUN')
    print(json.dumps(result, indent=2))
