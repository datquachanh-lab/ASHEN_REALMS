"""Isolated newcomer edition. Only the tutorial pad differs from the 9-world release."""
import cold_maps as c
from heritage_zip import *
import shutil
root=ROOT/'arrival01'
region='floor_01_valthera/region/r.0.0.mca'
archive=root/'Ashen-9-worlds-Arrival.zip'
def build():
    _,_,delta,_,v,pal=scheme(1)
    assert not any(x//16==6 and z//16==10 for x,y,z in delta)
    copy=np.memmap(v.filename,dtype='>u2',offset=24,mode='c',shape=v.shape)
    encode(1,v,pal)
    raw=av.chunk(6,10)
    idx=(65-42,175+1250,98+1250)
    assert pal[copy[idx]]=='gold_block'
    assert 'lodestone' not in pal
    copy[idx]=len(pal)
    encode(1,copy,pal+['lodestone'])
    hashes={}
    with ZipFile(c.archive) as z:
        new=rewrite(z.read(region),{326:(raw,av.chunk(6,10))})
        root.mkdir(exist_ok=True)
        with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=2) as out:
            for k in z.namelist():
                data=z.read(k)
                assert digest(data)==c.manifest['files'][k]
                if k==region:data=new
                hashes[k]=digest(data)
                out.writestr(k,data)
    assert len(hashes)==260
    (root/'manifest.json').write_text(json.dumps(dict(parent=c.manifest['sha256'],sha256=c.pf.sha(archive),files=hashes),indent=2))
def select():
    m=read(root/'manifest.json')
    assert m['parent']==c.manifest['sha256'] and c.pf.sha(archive)==m['sha256']
    assert [k for k,v in m['files'].items() if v!=c.manifest['files'][k]]==[region]
    c.archive=archive
    c.manifest=m
    c.dst=c.pf.dst=c.pf.sandbox/'m4_arrival01'
    c.server=c.dst/'server'
def activate():
    c.activate()
    folder=c.server/'plugins/AshenRPG'
    config=folder/'config.yml'
    s=config.read_text(encoding='utf8')
    for k in ('valthera-training','nexus-training-gate'):
        assert s.count('  '+k+': false')==1
        s=s.replace('  '+k+': false','  '+k+': true')
    config.write_text(s,encoding='utf8')
    with (folder/'combat.yml').open('x') as f:
        print('valthera-training-spawn: {world: floor_01_valthera, x: 98.5, y: 66, z: 175.5}',file=f)
if __name__=='__main__':
    if sys.argv[1:]==['--build']:build()
    elif sys.argv[1:]==['--first']:
        select()
        c.prepare()
        c.boot(True)
    elif sys.argv[1:]==['--restart']:
        select()
        ids=c.verify('first','true')
        activate()
        assert c.boot(False)==ids
        assert 'training-arrival verified' in (c.dst/'restart.log').read_text(errors='replace')
    else:raise ValueError('use --build, --first or --restart')
