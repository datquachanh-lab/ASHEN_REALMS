"""Compare images of consecutive changes, keeping the other three worn slots fixed."""
from filigree import *
import csv,collections
slots=['head','chest','legs','boots']
def verify(folder):
    with (folder/'mixed/mixed.csv').open() as f:
        lines=list(csv.DictReader(f))
    rows={(x['id'],x['sex'],x['shape'],int(x['frame']),int(x['step'])):x for x in lines}
    assert len(lines)==len(rows)==2688
    summary={}
    for r in races:
        for role in roles:
            for sex,shape in [('MALE','classic'),('FEMALE','slim')]:
                for frame in (0,1):
                    levels=[1]*4
                    for step in range(1,25):
                        x=rows[r+'_'+role,sex,shape,frame,step]
                        i=(step-1)%4
                        levels[i]+=1
                        assert slots[i]==x['slot'] and [int(x[k]) for k in slots]==levels
                        summary.setdefault(('front','back')[frame]+'_'+slots[i],[]).append(int(x['changedPixels']))
    return {k:dict(samples=len(v),identical=v.count(0),minimum=min(v),maximum=max(v)) for k,v in summary.items()}
if __name__=='__main__':
    result={'before':verify(out),'after':verify(dest)}
    print(json.dumps(result))
    assert not any(x['identical'] for x in result['after'].values())
    (dest/'mixed/verification.json').write_text(json.dumps(result,indent=2))

