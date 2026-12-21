"""Pair every sampled Core clearance result to its raw input, then recompute terrain estimates."""
from cold_fit import *
assert verify('fit','false')==verify('restart','false')
log=(dst/'fit.log').read_text(errors='replace')
assert 'survey-ended' in log and 'survey-error' not in log
raw=[s.split('[FitProbe] ',1)[1] for s in log.splitlines() if '[FitProbe] footprint ' in s or '[FitProbe] solid ' in s]
requests=list(plan())
assert len(requests)==len(raw)
supports=set()
fits=[]
for row,line in zip(requests,raw):
    if row[0]=='support':
        assert line=='solid '+row[1]+' true',line
        supports.add(row[1])
    else:
        assert line=='footprint '+'\t'.join(map(str,row))+' true',line
        fits.append(row)
assert len(fits)==259 and sp.SAFE<=supports
sp.SAFE=supports
report=[]
for d in read(ROOT.parent/'m4/grade-book.json')['floors']:
    at=reader(server/d['world'])
    zones=[sp.evaluate(z,at,d['city'][1]) for z in d['zones']]
    assert all(q['status']=='WITNESS' for q in zones),[(q['zone'],q['status']) for q in zones]
    assert all(sp.fits(at,*b['boss'],b['pad_width']//2,b['air']) is True for b in d['minis'])
    assert all(m['valid']>0 and m['unknown']==0 for q in zones for m in q['mobs'])
    report.append(dict(world=d['world'],spawn=zones))
    print(d['name'],min(m['valid'] for z in zones for m in z['mobs']),flush=True)
csv=sp.export(report)
with (release/'spawn-fits.csv').open('xb') as f:f.write(csv)
proof=dict(bundle=manifest['sha256'],sha256={k:pf.sha(dst/k) for k in ['fit.log','server/fit.tsv','server/plugins/FitProbe.jar','server/plugins/AshenRPG.jar','server/paper-1.21.4.jar']},supports=sorted(supports),core=raw,terrain=report)
with (release/'fits.json').open('x') as f:json.dump(proof,f,indent=2)
