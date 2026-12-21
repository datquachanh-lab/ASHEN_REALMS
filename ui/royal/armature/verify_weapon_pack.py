"""Offline QA for an isolated Maven snapshot, packaged plugin and optional pack."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys, zipfile
from xml.etree import ElementTree
import yaml
from PIL import Image

def verify(folder, extra_archives=()):
    root=folder/'plugin/target'
    jar=root/'AshenRPG.jar'
    pack=folder/'AshenRoyalRegalia.zip'
    reports=list((root/'surefire-reports').glob('TEST-*.xml'))
    suites=[ElementTree.parse(p).getroot() for p in reports]
    assert suites and 'BUILD SUCCESS' in (folder/'plugin/build.log').read_text(errors='replace')
    counts={k:sum(int(s.attrib[k]) for s in suites) for k in ['tests','skipped','errors','failures']}
    assert counts['tests'] and not any(counts[k] for k in ['skipped','errors','failures'])
    classes=suites[0].find("./properties/property[@name='java.class.path']").get('value').split(os.pathsep)
    probe=folder/'probe'
    probe.mkdir(exist_ok=True)
    cp=os.pathsep.join([str(jar.resolve()),str(probe.resolve()),*classes[2:]])
    src=Path(__file__).parent
    subprocess.run(['javac','-proc:none','-cp',cp,'-d',probe,src/'ArchiveLoadCheck.java',src/'WeaponKeyCheck.java'],check=True)
    def run(cls,*args):
        return subprocess.check_output(['java','-cp',cp,'com.ashenrealms.rpg.'+cls,jar,*args],text=True).splitlines()
    with zipfile.ZipFile(jar) as plugin:
        recipes=yaml.safe_load(plugin.read('config/recipes.yml'))['recipes']
        items=yaml.safe_load(plugin.read('config/items.yml'))['items']
    weapons={x['id']:x['asset']['placeholder-key'].lower() for x in items if x['slot']=='WEAPON'}
    t1=[r['template-id'] for r in recipes if r['template-id'].startswith('wpn_') and r['tier']=='T1']
    assert len(t1)==len(weapons)==12 and set(t1)==set(weapons)
    rows=run('gui.WeaponKeyCheck',*t1)
    found={}
    with zipfile.ZipFile(pack) as z:
        for mat in set(weapons.values()):
            select=json.loads(z.read('assets/minecraft/items/'+mat+'.json'))['model']
            assert select['type']=='minecraft:select' and select['property']=='minecraft:custom_model_data'
            assert select.get('index',0)==0 and select['fallback']
            for entry in select['cases']:
                key=entry['when']
                if key.startswith('ashen:atelier/'):
                    assert key not in found
                    found[key]=(mat,entry['model'])
        assert len(found)==len(rows)==588
        for row in rows:
            template,race,tier,key=row.split()
            name=race.lower()+'_'+template[4:]+'_t'+tier
            assert key=='ashen:atelier/'+name
            mat,model=found.pop(key)
            assert mat==weapons[template] and model=={'type':'minecraft:model','model':'ashen:item/atelier/'+name}
            assert json.loads(z.read('assets/ashen/items/atelier/'+name+'.json'))['model']==model
            asset=json.loads(z.read('assets/ashen/models/item/atelier/'+name+'.json'))
            assert asset['textures']['0']==model['model']
            with Image.open(io.BytesIO(z.read('assets/ashen/textures/item/atelier/'+name+'.png'))) as im:
                assert im.size==(64,64)
                im.verify()
        assert not found
    archives=[pack,*extra_archives,*(folder.parent/n/pack.name for n in ('grip06','slate'))]
    log=run('appearance.ArchiveLoadCheck',*archives)
    assert len(log)==len(archives) and all(s.startswith('OK ') for s in log)
    return dict(**counts,suites=len(suites),recipes=len(t1),key_chains=len(rows),localhost=log,
                plugin_sha256=hashlib.sha256(jar.read_bytes()).hexdigest(),pack_sha256=hashlib.sha256(pack.read_bytes()).hexdigest(),
                paper='NOT_RUN',client='NOT_RUN')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    print(json.dumps(verify(Path(sys.argv[1]),sys.argv[2:]),indent=2))
