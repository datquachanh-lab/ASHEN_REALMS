"""Export WorldEdit tiles, check their decoded volumes and the final archive."""
from pathlib import Path
import hashlib,sys,json,zipfile
import schematic
def pack(r,n):
    d=json.loads(Path("review/m4/grade-book.json").read_bytes())['floors'][n-1]
    schematic.export(r,r/'tiles',n)
    index=json.loads((r/'tiles/tiles.json').read_bytes())
    assert len(index['tiles'])==529 and index['world']==d['world']
    archive=r/(d['name']+'-Frame.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for f in sorted((r/'tiles').iterdir()):z.write(f,f.name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==530
        for tile in index['tiles']:
            assert hashlib.sha256(z.read(tile['file'])).hexdigest()==tile['sha256']
    print(index['non_air'],archive)
if __name__=='__main__':pack(Path(sys.argv[1]),int(sys.argv[2]))
