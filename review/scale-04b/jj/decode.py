"""Decode the archived local Paper 232 profile trace. Only supports observed component types."""
import json,io,struct,uuid
from pathlib import Path
def number(f):
    n = 0
    for i in range(5):
        b = f.read(1)
        if not b:
            raise EOFError
        n |= (b[0] & 127) << (7*i)
        if b[0] < 128:
            return n
    raise ValueError("invalid varint")

import io,struct
def unpack(f,fmt):
 return struct.unpack('>'+fmt,f.read(struct.calcsize('>'+fmt)))[0]
def tag(f,t=None):
 if t is None:t=unpack(f,'B')
 if t in range(1,7):return unpack(f,'bhiqfd'[t-1])
 if t==8:return f.read(unpack(f,'H')).decode('utf8','replace')
 if t==9:
  kind=unpack(f,'B')
  return [tag(f,kind) for _ in range(unpack(f,'i'))]
 if t==10:
  obj={}
  while (kind:=unpack(f,'B')):
   key=tag(f,8)
   obj[key]=tag(f,kind)
  return obj
 if t in (7,11,12):return f.read(unpack(f,'i')*{7:1,11:4,12:8}[t])
 raise ValueError(t)
def item(f):
 count=number(f)
 if not count:return {}
 it={'type':number(f),'count':count}
 add,rem=number(f),number(f)
 for _ in range(add):
  i=number(f)
  if i in (5,6,0):v=tag(f)
  elif i==24:v=(unpack(f,'f'),f.read(number(f)).decode() if unpack(f,'B') else None)
  elif i==14:
   v=([unpack(f,'f') for _ in range(number(f))],[unpack(f,'B') for _ in range(number(f))],
      [f.read(number(f)).decode() for _ in range(number(f))],[unpack(f,'i') for _ in range(number(f))])
  elif i==7:v=f.read(number(f)).decode()
  elif i==8:v=[tag(f) for _ in range(number(f))]
  elif i in (15,16):v=True
  elif i in (4,19):v=unpack(f,'B')
  elif i in (1,2,3,9,17):v=number(f)
  else:raise ValueError((i,add,rem,f.tell(),f.read(27)))
  it[i]=v
 it['removed']=[number(f) for _ in range(rem)]
 return it
def top(path):
 f=io.BytesIO(path.read_bytes())
 window,state,n=number(f),number(f),number(f)
 assert n==90
 slots=[item(f) for _ in range(91)]
 assert not f.read() and not slots[-1]
 return slots[:-1]

def plain(x):
 if isinstance(x,str):return x
 return x.get('text',x.get('',''))+''.join(plain(i) for i in x.get('extra',[]))

def inspect_wire(wire):
 trace=json.loads((wire/'trace.json').read_text())
 def packets(command,kind):
  return [wire/name for cmd,label,name,n in trace if cmd==command and label==kind]
 assert packets('join','declined')[0].read_bytes()==uuid.UUID("1c9f377d-1868-46be-8a4f-24a6ae3e6326").bytes
 messages=[tag(io.BytesIO(path.read_bytes())) for path in packets('ashen profile','chat')]
 chat,=[x for x in messages if 'Ashen Greatsword' in plain(x)]
 assert chat['hoverEvent']['action']=='show_text'
 hover=plain(chat['hoverEvent']['contents']).splitlines()
 profile,=map(top,packets('ashen profile gui','items'))
 smith,=map(top,packets('ashen blacksmith','items'))
 card=profile[40]
 assert 0 not in card and card[7]=='minecraft:spyglass'
 assert hover==[plain(card[5]),*map(plain,card[8])]
 assert 'Đang trang bị' in hover[-1] and 'Sức mạnh vũ khí: 23,76' in hover
 assert 'Độ bền RPG: 110/140' in hover and 'Ashen Greatsword [T3]'==hover[0]
 assert not any(0 in item for item in profile[:54])
 def pdc(item):return item.get(0,{}).get('PublicBukkitValues',{})
 assert pdc(smith[10])['ashenrpg:blacksmith_action']=='recipe:recipe_wpn_vanguard_greatsword'
 assert smith[10][19]==1 and 'Gợi ý Tầng 1' in plain(smith[10][8][0])
 assert not any(item.get(7,'').startswith('ashen:') for item in profile+smith)
 swords=[]
 for slot in range(54,90):
  it=profile[slot]
  if 'ashenrpg:item_instance_id' not in pdc(it):continue
  assert it==smith[slot] and it['count']==1
  info=pdc(it)
  assert info['ashenrpg:item_owner']=='597b8668-c570-3381-8404-90fc22d4c220' and info['ashenrpg:character_generation']==1
  assert info['ashenrpg:item_template_id']=='wpn_vanguard_greatsword'
  swords.append(dict(slot=slot,id=info['ashenrpg:item_instance_id'],revision=info['ashenrpg:item_revision'],name=plain(it[5]),lore=list(map(plain,it[8]))))
 assert [(x['slot'],x['revision']) for x in swords]==[(54,5),(57,1)]
 assert swords[0]['lore'][:-1]==hover[1:-1]
 assert 'Sức mạnh vũ khí: 20,7' in swords[1]['lore'] and 'Độ bền RPG: 140/140' in swords[1]['lore']
 return dict(chat=hover,profile_slot=40,profile_model=card[7],profile_has_pdc=False,forge_slot=10,forge_lore=list(map(plain,smith[10][8])),swords=swords)

if __name__=="__main__":
 import sys
 print(json.dumps(inspect_wire(Path(sys.argv[1])),indent=2))
