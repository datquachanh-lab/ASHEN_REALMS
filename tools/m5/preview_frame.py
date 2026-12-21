"""Crop previews straight from the map binary, retaining the world coordinate system."""
from clearance import load
import sys,struct,json,subprocess
from pathlib import Path
folder=Path(sys.argv[1])
(x,y,z),v,palette=load(folder)
book=json.loads(Path('review/m4/grade-book.json').read_bytes())['floors'][0]
for i,item in enumerate(book['zones']+[{'center':[95,175]}]):
    cx,cz=item['center']
    key='zone'+str(i+1) if i<6 else 'guild'
    dst=folder/'study'/key
    dst.mkdir(parents=True,exist_ok=False)
    w=288
    a,b=cx-w//2,cz-w//2
    (dst/'palette.json').write_bytes((folder/'palette.json').read_bytes())
    with (dst/'south.bin').open('wb') as f:
        f.write(struct.pack('>6i',a,y,b,w,v.shape[0],w))
        v[:,b-z:b-z+w,a-x:a-x+w].tofile(f)
    subprocess.run(['java','-Xmx384m','-XX:ActiveProcessorCount=4','tools/m5/Vista.java',str(dst),'800',key],check=True)
