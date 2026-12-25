"""Reproduce the private playtest NDC pack from the pinned Expedition132 archive."""
from pathlib import Path
from zipfile import ZipFile
from copy import copy
from tempfile import TemporaryDirectory
import argparse,json,shutil
from expedition132 import PIN,check,digest

KEY='assets/nminimap/shaders/include/config.glsl'
NAME='AshenExpedition132_mapfix.zip'
FIXED='81dc3655c5311b2a51daff54d9fe14b90f06f1882cfb1cc9d8c395ddcdbded23'
CLIENT='89e39b50fb91e93fd8afc38ca8d3dc456c5db297'
CONFIG=b"""// #define MAP_ABSOLUTE_SIZES
#define MAP_SIZE vec2(0.18, 0.18)
#define MAP_OFFSET vec2(0.02, 0.02)
#define MAP_CONTENT_SIZE 127
#define MAP_CROP_RADIUS (MAP_CONTENT_SIZE/2.0)
"""

LOCAL='744351111447f6d748535d4f8ec378d093bf6be7e89d726574ec61ec890ebad8'
LOCAL_CLIENT='6e5203fa5dbd74c0660c2be9895025f18d5243a1'

def verify_local(original,pack):
    from expedition132 import REGALIA
    check(digest(original)==REGALIA and digest(pack)==LOCAL and digest(pack,'sha1')==LOCAL_CLIENT,'local digest')
    with ZipFile(original) as src,ZipFile(pack) as out:
        check(src.namelist()==out.namelist() and len(set(src.namelist()))==6601,'layout')
        check(out.read(KEY)==CONFIG and src.read(KEY)!=CONFIG,'local config')
        for k in src.namelist():
            if k!=KEY:
                check(src.read(k)==out.read(k),k)
    return dict(source=REGALIA,sha256=LOCAL,sha1=LOCAL_CLIENT,bytes=pack.stat().st_size,unchanged=6600,changed=KEY)

def verify(original,pack):
    check(digest(original)==PIN,'unrecognized Expedition132')
    check(digest(pack)==FIXED and digest(pack,'sha1')==CLIENT,'mapfix digest mismatch')
    with ZipFile(original) as src,ZipFile(pack) as out:
        check(src.namelist()==out.namelist() and len(set(src.namelist()))==13507,'layout')
        check(src.read(KEY)!=CONFIG and out.read(KEY)==CONFIG,'NDC config')
        for k in src.namelist():
            if k!=KEY:
                check(src.read(k)==out.read(k),k)
    return dict(source=PIN,sha256=FIXED,sha1=CLIENT,bytes=pack.stat().st_size,unchanged=13506,changed=KEY)

def build(original,output,local=False):
    from expedition132 import REGALIA
    name="Regalia136.zip" if local else NAME
    check(output.name==name and not output.exists(),'require fresh '+name)
    check(digest(original)==(REGALIA if local else PIN),'unexpected source')
    with TemporaryDirectory() as folder:
        tmp=Path(folder)/name
        with ZipFile(original) as src, ZipFile(tmp,'x') as out:
            for entry in src.infolist():
                data=CONFIG if entry.filename==KEY else src.read(entry)
                out.writestr(copy(entry),data,compresslevel=6)
        report=(verify_local if local else verify)(original,tmp)
        with tmp.open('rb') as reader,output.open('xb') as writer:
            shutil.copyfileobj(reader,writer)
        check(digest(output)==report['sha256'],'copy failed')
        return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--verify-only',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify_fn=verify_local if args.local else verify
    result=verify_fn(args.original,args.output) if args.verify_only else build(args.original,args.output,args.local)
    print(json.dumps(result,indent=2))
