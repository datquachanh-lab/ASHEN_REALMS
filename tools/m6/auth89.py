"""Local Paper startup comparison. No player login or credential data, no downloading."""
from pathlib import Path
import json
import shutil
import sys
import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'m5'))
import smoke_summit80 as smoke
from stage_visuals80 import ROOT, QA, REGALIA, check, digest

BASE = QA/'Summit82-private.zip'
BASE_SHA = '0f8ad7224c6064fcb193a87af279ff09b1a0492d8821e88120264bbe0ec0b75c'
PREV = QA/'m4_plugins88/authtrial/server'
DEST = QA/'m4_auth89'
PINS = json.loads((ROOT/'review/m4/compass88.json').read_bytes())
JAR = QA/'m4_townwalk89/target/AshenRPG.jar'


def pinned(src,dest,pin):
    content=src.read_bytes()
    check(digest(content)==pin,src.name)
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.open('xb').write(content)


def run(pin, *, configure_directory=None):
    smoke.local(PREV)
    check(digest(JAR.read_bytes())==pin,'candidate')
    server=smoke.prepare(DEST,archives=[(BASE,BASE_SHA)])
    p=server/'plugins'
    (p/'AshenRPG.jar').rename(DEST/'base.jar')
    pinned(JAR,p/'AshenRPG.jar',pin)
    smoke.run(server,'optional',core_hash=pin)
    text=(DEST/'optional.log').read_text(errors='replace')
    check('AuthMe admission active' not in text and 'AshenRPG v1.0.0-SNAPSHOT enabled successfully' in text,'optional')
    # Only copy cached libraries, approved plugin jars, Regalia and the minimap settings.
    # No previous DB, character, account or AuthMe configuration is carried over.
    for path in (PREV/'libraries').rglob('*'):
        if path.is_file() and path.suffix in ('.pom','.jar','.xml','.sha1','.md5'):
            target=server/path.relative_to(PREV)
            if not target.exists():
                target.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(path,target)
    for name in ['AnvilORM.jar','AuthMe.jar','NMinimap.jar','packetevents-spigot-2.15.1.jar']:
        pinned(PREV/'plugins'/name,p/name,PINS['plugins'][name])
    (p/REGALIA).rename(DEST/'base-regalia.zip')
    pinned(PREV/'plugins'/REGALIA,p/REGALIA,PINS['pack'])
    smoke.PROOF['pins'][REGALIA]=PINS['pack']
    cfg=p/'AshenRPG/config.yml'
    check('authme-required' not in yaml.safe_load(cfg.read_bytes()),'unexpected config')
    with cfg.open('a',encoding='utf8') as f:f.write('\nauthme-required: true\n')
    settings=PREV/'plugins/NMinimap/config.yml'
    check(yaml.safe_load(settings.read_bytes())['default-settings']['style']=='round','round map')
    (p/'NMinimap').mkdir()
    shutil.copyfile(settings,p/'NMinimap/config.yml')
    if configure_directory is not None:
        configure_directory(p)
    smoke.run(server,'guarded',core_hash=pin)
    text=(DEST/'guarded.log').read_text(errors='replace')
    markers=['AuthMe 6.1.0 build n.2795 successfully enabled','AuthMe admission active: login signal and API verification required.',
             'AshenRPG v1.0.0-SNAPSHOT enabled successfully']
    check(all(text.count(m)==1 for m in markers) and text.index(markers[0])<text.index(markers[1])<text.index(markers[2]),'authentication hooks')
    print('AuthMe v3 API and event registration verified. Player login NOT_RUN.')


if __name__=='__main__':
    run(json.loads((ROOT/'review/m4/auth89-offline.json').read_bytes())['jar'])
