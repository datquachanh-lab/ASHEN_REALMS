from navigation import *
def report():
    assert c.verify('homecheck','false')==read(root/'towns.json')['worlds']
    log=c.dst/'homecheck.log'
    text=log.read_text(encoding='utf8')
    def rows(key):
        return [line.split('[NavigationProbe] '+key+' ')[1].split() for line in text.splitlines() if '[NavigationProbe] '+key+' ' in line]
    assert rows('navigation-ended')==[['42']]
    assert {k:(d,s) for k,d,s in rows('before-settings')}=={w:('NORMAL','false') for w in c.spawns}
    assert [(int(i),int(n)) for i,t,n in rows('field')]==[(i*6,6) for i in range(7)]
    home={k:v for k,*v in rows('home')}
    motion={k:v for k,*v in rows('motion')}
    birth={k:v for k,*v in rows('newborn')}
    assert home.keys()==motion.keys()==birth.keys() and len(home)==42
    result=[]
    for i,k,mob,lvl,tier,x,y,z,r,n,b,near,far,limit,ground,age,request in rows('navigation'):
        peak,final,end=home.pop(k)
        result.append(dict(floor=int(i)//6+1,zone=int(i)%6+1,id=k,mob=mob,xyz=[int(x),int(y),int(z)],
                born_path=birth[k][1]=='true',grounded=ground=='true',age=int(age),local=near=='true',requested=request=='true',
                closer=float(motion[k][1]),peak=float(peak),final=float(final),ticks=int(end)))
    assert not home
    summary=dict(count=len(result),grounded=sum(r['grounded'] for r in result),local=sum(r['local'] for r in result),
        approach=sum(r['closer']>.1 for r in result),left=sum(r['peak']>3 for r in result),
        returned=sum(r['peak']>3 and r['final']<=1.5 for r in result))
    print(summary)
    data=dict(log=c.pf.sha(log),jar=c.pf.sha(jar),probe=c.pf.sha(c.dst/'HomeProbe.jar'),client='NOT_RUN',
              summary=summary,wait_ticks=rows('settled'),sample=result)
    (root/'homecheck.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':report()
