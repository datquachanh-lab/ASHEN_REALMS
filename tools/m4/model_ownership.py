"""Generate the mob ownership manifest from the locked art blobs, not the runtime spawner."""
from pathlib import Path
from motion_assets import derive
from subprocess import check_output, Popen, PIPE
import argparse, hashlib, re, yaml
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true', help='Compare the existing manifest without rewriting it')
parser.add_argument('--export',type=Path,help='Write models into a new folder after verifying the manifest')
args = parser.parse_args()
if args.export and not args.check:parser.error('--export requires --check')
exports={}
base=Path(__file__).resolve().parents[2]
tree='8e9c0727119b4cce42716903985d58aa2031283b:asset_workspace/m4_mobs'
atlas=yaml.safe_load((base/'src/main/resources/config/hunting_atlas.yml').read_text(encoding='utf8'))
models={}
for row in check_output(['git','ls-tree','-r',tree],cwd=base,text=True).splitlines():
    if not row.endswith('.bbmodel'): continue
    meta,path=row.split('\t')
    i,prefix,model=re.fullmatch(r'world_0([1-7])_([a-z]+)/bbmodel/([a-z0-9_]+)\.bbmodel',path).groups()
    if not model.startswith(prefix+'_') or model in models: raise ValueError(path)
    models[model]=(int(i),meta.split()[-1])
rows=[]
with Popen(['git','cat-file','--batch'],cwd=base,stdin=PIPE,stdout=PIPE) as git:
    for i in range(1,8):
        f=atlas['world_0'+str(i)]
        pool={f['guardian'],*f['lairs']}
        for z in f['zones']: pool.update(z['normal']+[z['elite']])
        if len(pool)!=23 or pool!={m for m in models if models[m][0]==i}: raise ValueError(i)
        for m in sorted(pool):
            oid=models[m][1]
            git.stdin.write((oid+'\n').encode())
            git.stdin.flush()
            obj,kind,size=git.stdout.readline().split()
            blob=git.stdout.read(int(size))
            if obj.decode()!=oid or kind!=b'blob' or len(blob)!=int(size) or git.stdout.read(1)!=b'\n':raise ValueError(m)
            blob=derive(m,blob)
            if args.export:exports[m]=blob
            rows.append(f'{i} {m} {hashlib.sha256(blob).hexdigest()}')
    git.stdin.close()
    if git.wait()!=0:raise RuntimeError('git cat-file')
if len(set(s.split()[-1] for s in rows))!=161:raise ValueError('duplicate model content')
manifest=base/'src/main/resources/config/mob_models.sha256'
if args.check:
    if manifest.read_text(encoding='ascii').splitlines()!=rows:
        raise ValueError('Model ownership differs from the locked assets')
else:
    manifest.write_bytes(('\n'.join(rows)+'\n').encode())
if args.export:
    args.export.mkdir()
    for name,data in exports.items():(args.export/(name+'.bbmodel')).write_bytes(data)
print('7 worlds x 23 unique model blobs, matched all spawn rosters')
