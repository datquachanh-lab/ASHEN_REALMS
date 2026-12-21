"""Export the V4 building coordinates with separate observations from two Paper samples."""
from pathlib import Path
import csv, hashlib, json, sys

if not __debug__:raise RuntimeError('checks required')
base=Path('review/m4')
book=base/'grade-book.json'
archive=base/'giverwalk-paper.json'
normal,pads=[json.loads(f.read_bytes()) for f in (archive,base/'giverpad-paper.json')]
for source in (normal,pads):
    assert source['hashes'][book.as_posix()]==hashlib.sha256(book.read_bytes()).hexdigest()
    first,second=source['runs']
    assert first['rows']==second['rows']
assert pads['hashes'][archive.as_posix()]==hashlib.sha256(archive.read_bytes()).hexdigest()
spots={(w,n):feet for w,n,feet in normal['runs'][0]['rows']}
trial={(w,n):(feet,original) for w,n,feet,original in pads['runs'][0]['rows']}
assert len(spots)==21 and len(trial)==15
assert {k for k,v in spots.items() if v=='ABSENT'}==set(trial)
services=json.loads((base/'dawnservice-paper.json').read_bytes())
assert services['hashes'][book.as_posix()]==normal['hashes'][book.as_posix()]
cold,warm=services['runs']
assert cold['rows']==warm['rows']
dawn={(w,n):xyz for w,n,xyz in cold['rows']}
assert len(dawn)==5 and 'ABSENT' not in dawn.values()
rows=[]
for floor in json.loads(book.read_bytes())['floors']:
    for npc in floor['npc']:
        key=(floor['world'],npc['id'])
        x,y,z=npc['pos']
        live=spots.pop(key,'UNTESTED')
        pad,column=trial.pop(key,('',''))
        if pad: assert pad==f'{x},{y},{z}'
        if live=='UNTESTED': assert npc['role'] in ('WAYSTONE_PORTAL','MERCHANT','GUILD_VAULT')
        current=dawn.pop(key,'')
        assert bool(current)==(floor['floor']==1 and npc['role']!='WAYSTONE_PORTAL')
        rows.append([floor['floor'],key[0],key[1],npc['name'],npc['role'],x,y-1,z,y,y+1,live,column,pad,current])
assert not spots and not trial and not dawn and len(rows)==24
sys.stdout.reconfigure(encoding='utf8',newline='')
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['floor','world','id','name','role','x','support_y','z','feet_y','head_y','sandbox_xyz','before_trial','temporary_pad_xyz','dawnservice_xyz'])
writer.writerows(rows)
