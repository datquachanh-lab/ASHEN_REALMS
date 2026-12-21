"""Compare compiled icon and worn layer selectors with the actual optional archive."""
import hashlib, io, json, os, subprocess, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree
from PIL import Image
import yaml

def verify(folder,report):
    proof=json.loads((report/'verified.json').read_text())
    jar=folder/'plugin/target/AshenRPG.jar'
    pack=folder/'AshenRoyalRegalia.zip'
    for path,k in [(jar,'plugin_sha256'),(pack,'pack_sha256')]:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==proof[k]
    with zipfile.ZipFile(jar) as plugin:
        gear={x['id']:x for x in yaml.safe_load(plugin.read('config/items.yml'))['items'] if x['slot']!='WEAPON'}
        recipes=yaml.safe_load(plugin.read('config/recipes.yml'))['recipes']
        assert len(gear)==6 and sorted(gear)==sorted(r['template-id'] for r in recipes if r['template-id'] in gear and r['tier']=='T1')
    xml=next((jar.parent/'surefire-reports').glob('TEST-*.xml'))
    deps=ElementTree.parse(xml).find("./properties/property[@name='java.class.path']").get('value').split(os.pathsep)[2:]
    probe=folder/'gear-probe'
    probe.mkdir(exist_ok=True)
    cp=os.pathsep.join([str(jar.resolve()),str(probe.resolve()),*deps])
    src=Path(__file__).parent
    subprocess.run(['javac','-proc:none','-cp',cp,'-d',probe,src/'GearKeyCheck.java',src/'WornKeyCheck.java'],check=True)
    def run(cls,*args):
        return subprocess.check_output(['java','-cp',cp,'com.ashenrealms.rpg.'+cls,jar,*args],text=True).splitlines()
    icons=run('gui.GearKeyCheck',*gear)
    worn=run('listeners.WornKeyCheck',*(token for k,v in gear.items() for token in (k,v['slot'])))
    assert len(set(icons))==len(icons)==1176 and len(set(worn))==len(worn)==1568
    linked=set()
    with zipfile.ZipFile(pack) as z:
        def read(p):
            return json.loads(z.read('assets/'+p+'.json'))
        def png(p):
            with Image.open(io.BytesIO(z.read('assets/ashen/textures/'+p+'.png'))) as image:
                size=image.size
                image.verify()
                return size
        keys={}
        for k,item in gear.items():
            mat=item['asset']['placeholder-key'].lower()
            tree=read('minecraft/items/'+mat)['model']
            assert tree['property']=='minecraft:custom_model_data' and tree.get('index',0)==0
            assert tree['type']=='minecraft:select' and tree['fallback']
            for c in tree['cases']:
                if c['when'].startswith('ashen:sentinel/'):
                    assert c['when'] not in keys
                    keys[c['when']]=(k,c['model'])
        for row in icons:
            template,race,role,tier,key=row.split()
            name='sentinel/'+race+'_'+role+'_'+gear[template]['slot'].lower()+'_t'+tier
            assert key=='ashen:'+name
            model=read('ashen/items/'+name)['model']
            assert keys.pop(key)==(template,model)
            assert model=={'type':'minecraft:model','model':'ashen:item/'+name}
            asset=read('ashen/models/item/'+name)
            assert asset['textures']['0']==model['model'] and asset['elements']
            png('item/'+name)
        assert not keys
        for row in worn:
            template,race,role,gender,tier,key=row.split()
            assert key=='sentinel/'+race+'_'+role+'_t'+tier
            assert gender in ('MALE','FEMALE')
            layer='humanoid_leggings' if gear[template]['slot']=='LEGGINGS' else 'humanoid'
            if (layer,key) not in linked:
                assert read('ashen/equipment/'+key)['layers'][layer]==[{'texture':'ashen:'+key}]
                h=352 if layer=='humanoid_leggings' else 672
                assert png('entity/equipment/'+layer+'/'+key)==(2*h,h)
                linked.add((layer,key))
    assert len(linked)==392
    return dict(plugin_sha256=proof['plugin_sha256'],pack_sha256=proof['pack_sha256'],
                recipes=len(gear),icons=len(icons),worn_keys=len(worn),stale_revisions_rejected=len(worn),
                layer_textures=len(linked),mode='Offline synthetic snapshots, compiled keys and ZIP only',
                paper='NOT_RUN',client='NOT_RUN')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    folder,report=map(Path,sys.argv[1:])
    data=json.dumps(verify(folder,report),indent=2)
    (report/'gear.json').write_text(data,encoding='utf8')
    print(data)
