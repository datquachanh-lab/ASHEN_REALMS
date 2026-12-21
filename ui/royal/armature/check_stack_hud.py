"""Measure the actual packaged HUD across hit, cooldown expiry and stack expiry."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from hud_clearance import BASE, check, digest

CASES = {
    'idle':'',
    'cooldown':' | CD 0.9s',
    'hit':' | CD 0.9s | RES x1',
    'recovered':' | RES x1',
    'grace':' | GRC x2',
    'combat':' | COMBAT 5.0s | CD 0.9s',
    'shield':' | STUN 1.0s | RES x2 | GRC x1'
}


def probe(folder, client):
    target = folder/'plugin/target'
    plugin = target/'AshenRPG.jar'
    report = next((target/'surefire-reports').glob('TEST-*.CooldownHudTest.xml'))
    root = ElementTree.parse(report).getroot()
    assert all(root.get(k)=='0' for k in ('errors','failures','skipped'))
    cp = root.find("./properties/property[@name='java.class.path']").get('value').split(os.pathsep)
    samples = [(BASE.replace('447/705','447/705 (+35)') if k=='shield' else BASE)+v
               for k,v in CASES.items()]
    with TemporaryDirectory(dir=folder) as dest:
        path = os.pathsep.join([str(plugin.resolve()),dest,*cp[2:]])
        subprocess.run(['javac','-proc:none','-cp',path,'-d',dest,
                        Path(__file__).with_name('HudLineCheck.java')],check=True)
        lines = subprocess.check_output(['java','-cp',path,
            'com.ashenrealms.rpg.listeners.HudLineCheck',plugin,*samples],text=True).splitlines()
    for original,display in zip(samples,lines,strict=True):
        assert original.replace(' | ','').replace(' ','') == display.replace(' | ','').replace(' ','')
    data = check(client,folder/'AshenRoyalRegalia.zip',dict(zip(CASES,lines,strict=True)))
    data['plugin_sha256'] = digest(plugin)
    return data


def compare(old, new, client):
    before, after = [probe(folder,client) for folder in (old,new)]
    assert before['pack_sha256']==after['pack_sha256']
    for row,prior in zip(after['rows'],before['rows'],strict=True):
        assert row['screen']==prior['screen'] and row['gui']==prior['gui']
        assert all(row['gap'][k]>=prior['gap'][k] for k in CASES)
        if row['screen']==[1080,680] and row['gui']==2:
            assert prior['gap']['recovered']<0<row['gap']['recovered']
            assert prior['gap']['hit']==row['gap']['hit']
    return {'before':before, 'after':after}


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))
