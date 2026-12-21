from pathlib import Path
import sys,hashlib
assert __debug__ and sys.argv[1].isalnum()
dest=Path('review/m4')
data=(Path('.runtime_sandbox/m4_townwalk21')/('reforge-mix-'+sys.argv[1])/'result.tsv').read_text().splitlines()
original=(dest/'reforge.tsv').read_text().splitlines()
assert len(data)==9600 and len(original)==2401
rows=[list(map(int,l.split())) for l in data]
def p(v,index):return sorted(v)[index]
table=[]
for mode in range(4):
    run=rows[mode*2400:(mode+1)*2400]
    for j,r in enumerate(run):
        trial,tier,count,total,craft,a,cost,left,gold,tag,boss,bon,elite,extra,fused=r
        base=list(map(int,original[j+1].split()))
        assert tag==mode and r[:2]==base[:2] and r[5:7]==base[5:7]
        if mode==0:assert r[:9]==base
        assert min(r)>=0 and count>0 and total==count+(run[j-1][3] if j%6 else 0)
        assert elite+boss<=count and bon+extra+fused<=left+cost
        if mode<2:assert boss==bon==0
        else:assert 0<=count-41*boss<=40
        if mode%2==0 or tier==1:assert fused==0
        else:assert fused*5<=run[j-1][7]
    kills=[r[3] for r in run[5::6]]
    table.append([mode,p(kills,199),p(kills,359),p([r[2] for r in run[4::6]],199),
                  sum(r[10] for r in run),sum(r[11] for r in run),sum(r[13] for r in run),sum(r[14] for r in run),
                  sum(n<rows[6*i+5][3] for i,n in enumerate(kills))])
tsv=original[0]+'\tmode\tbosses\tboss_units\telites\telite_units\tfused\n'+'\n'.join(data)+'\n'
f=dest/'reforge-mix.tsv'
if f.exists():assert f.read_bytes()==tsv.encode()
else:f.write_bytes(tsv.encode())
print(*table,sep='\n')
print(hashlib.sha256(tsv.encode()).hexdigest())
