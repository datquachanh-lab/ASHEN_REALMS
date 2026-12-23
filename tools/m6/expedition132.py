"""Create a private 1.21.4 distribution from two approved packs. Never publish it."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse, hashlib, json, tempfile, shutil

REGALIA = '17ebd541986714aedd9e1277e2e513af5362b57a86a6f0a849f607768fa6a158'
MODELS = '225d9aec3601945ad9b74331a06abff38781fc6db3ae9adfe959e0dee6872c80'
OVERLAY = 'bettermodel_modern/'
PIN = '91980a0d1fae9f0a627206a9537a2e954a7807cda6058f6d8d104f08fc1606ce'

def check(test, reason):
    if not test:
        raise ValueError(reason)

def digest(path, algo='sha256'):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, algo).hexdigest()

def build(regalia, models, output):
    check(not output.exists() and output.suffix == '.zip', 'choose a fresh zip')
    check(digest(regalia)==REGALIA and digest(models)==MODELS, 'unexpected input')
    with ZipFile(regalia) as ui, ZipFile(models) as mobs, tempfile.TemporaryDirectory() as folder:
        entries={}
        visible=set()
        metadata=json.loads(mobs.read('pack.mcmeta'))
        check(metadata['overlays']['entries'][0]['directory']+'/'==OVERLAY, 'overlay')
        metadata['pack']={'pack_format':46,'description':'Ashen Realms • Expedition 132 / Minecraft 1.21.4'}
        meta=json.dumps(metadata,ensure_ascii=False,separators=(',',':')).encode()
        for source in (ui,mobs):
            check(json.loads(source.read('pack.mcmeta'))['pack']['pack_format']==46,'version')
            for key in source.namelist():
                if key=='pack.mcmeta':
                    continue
                logical=key.removeprefix(OVERLAY).casefold()
                check(logical not in visible and (logical.startswith('assets/') or logical=='pack.png'),key)
                visible.add(logical)
                entries[key]=source
        tmp=Path(folder)/'out.zip'
        with ZipFile(tmp,'x') as out:
            for key in sorted([*entries,'pack.mcmeta']):
                info=ZipInfo(key)
                info.create_system=3
                info.external_attr=0o100644<<16
                body=meta if key=='pack.mcmeta' else entries[key].read(key)
                out.writestr(info,body,compress_type=ZIP_DEFLATED,compresslevel=6)
        with ZipFile(tmp) as combined:
            check(combined.read('pack.mcmeta')==meta and len(combined.namelist())==len(entries)+1,'output')
            for key,source in entries.items():
                check(combined.read(key)==source.read(key),key)
        result=dict(sha256=digest(tmp),sha1=digest(tmp,'sha1'),entries=len(entries)+1,bytes=tmp.stat().st_size,
                    regalia=REGALIA,models=MODELS,format=46)
        check(result['sha256']==PIN,'archive digest mismatch')
        with tmp.open('rb') as src,output.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        check(digest(output)==result['sha256'],'copy')
        return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('regalia','models','output'):
        parser.add_argument(key,type=Path)
    print(json.dumps(build(**vars(parser.parse_args()))))
