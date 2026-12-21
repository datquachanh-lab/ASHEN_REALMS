from pathlib import Path
import csv, json, hashlib
import numpy as np

lab=Path('.runtime_sandbox/m35_armature')
out=Path('review/scale-04b/regalia/armature/projection')
out.mkdir(exist_ok=True)
summary={}
for mode in ('inventory','projection'):
    rows=[]
    for f in sorted((lab/mode).glob('depth[17]*csv')):
        frames=list(csv.DictReader(f.open()))
        assert len(frames)==88
        rows+=frames
        (out/(mode+'-'+f.name)).write_bytes(f.read_bytes())
    assert len(rows)==352
    summary[mode]={key:sum(int(row[key]) for row in rows) for key in ('visible','missing','extra','depth_error')}
    summary[mode]['zero_frames']=sum(row['visible']==row['missing'] and int(row['extra'])==0 for row in rows)
    for k in ['close-0.31-0.png','t1-world.png']:
        (out/(mode+'-'+k)).write_bytes((lab/mode/k).read_bytes())
summary['guards']={}
for key in ['iron','diamond','gold','netherite','original','t2','t1']:
    for view in ['gui1','gui2','gui3','gui4','world']:
        if key=='original' and view=='world':continue
        name=key+'-'+view
        def read(mode):return np.fromfile(lab/mode/(name+'.data'),dtype='>u4').reshape(6,320,320,2)
        old,new=read('inventory'),read('projection')
        if name!='t1-world':assert np.array_equal(new,old)
        if key!='t1':assert np.array_equal(new,read('control'))
        summary['guards'][name]=dict(diff_color_depth=(new!=old).sum(axis=(0,1,2)).tolist(),
                                      sha256=hashlib.sha256(new.tobytes()).hexdigest())
(out/'measurements.json').write_text(json.dumps(summary,indent=2))
print(summary['inventory'],summary['projection'])
