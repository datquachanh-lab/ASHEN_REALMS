"""Assemble a new read-only download for all nine empty-world targets."""
from nexus_paper import root,dst,extra,pf,Path,json,qp
from quest_edition import ROOT,ZipFile,ZIP_DEFLATED,digest
import shutil
from zipfile import ZipInfo
from PIL import Image
def publish():
    checked=qp.read(dst/'checked.json')
    assert all(pf.sha(dst/k)==s for k,s in checked['sha256'].items())
    assert len(checked['checks'])==25 and all(a['status']=='OK' for a in checked['checks'])
    out=ROOT/'nexus04'
    out.mkdir()
    cams=qp.read(root/'cameras.json')
    source=ROOT/'heritage01'
    manifest=qp.read(source/'manifest.json')
    assert len(manifest)==7
    files={}
    for m in manifest:
        assert pf.sha(source/m['zip'])==m['sha256']
        assert m['files']==qp.rows[m['floor']-1]['files']
        files.update(m['files'])
    for w in extra:
        for k in sorted((root/w/'region').glob('*.mca')):
            files[k.relative_to(root).as_posix()]=pf.sha(k)
        for key in cams[w]:
            for ext in ('.png','-night.png'):
                p=root/w/(key+ext)
                with Image.open(p) as im:im.verify()
                shutil.copyfile(p,out/p.name)
    assert len(files)==260
    assert len({w.split('/')[0] for w in files})==9
    target=out/'Ashen-9-worlds-Regions.zip'
    with ZipFile(target,'x') as bundle:
        for k,h in sorted(files.items()):
            data=((root if k.split('/')[0] in extra else qp.base)/k).read_bytes()
            assert digest(data)==h
            bundle.writestr(ZipInfo(k),data,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(target) as bundle:
        assert len(bundle.namelist())==260 and all(digest(bundle.read(k))==h for k,h in files.items())
    (out/'manifest.json').write_text(json.dumps(dict(sha256=pf.sha(target),files=files,cameras=cams),indent=2))
    checked['log']=[s for s in (dst/'paper.log').read_text(errors='replace').splitlines() if ' ERROR]' in s or 'frame-end sites' in s or 'All dimensions are saved' in s]
    (out/'paper.json').write_text(json.dumps(checked,indent=2))
    print(target,target.stat().st_size,pf.sha(target))
if __name__=='__main__':publish()
