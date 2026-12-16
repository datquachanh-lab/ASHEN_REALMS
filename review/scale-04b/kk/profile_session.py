"""One isolated Paper 232 test session. No rendering, account services, item transfers or downloads."""
import re, io, json, socket, struct, time, uuid, zlib
from pathlib import Path

def var(n):
    assert 0 <= n < (1 << 31)
    return bytes([n]) if n < 128 else bytes([128 | (n & 127)]) + var(n >> 7)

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

def string(s):
    b = s.encode()
    return var(len(b)) + b

def run(root):
    host, port = "127.0.0.1", 25719
    actor = uuid.UUID("597b8668-c570-3381-8404-90fc22d4c220")
    log = root / "console.log"
    text = log.read_text(encoding="utf8",errors="replace")
    assert "Done (" in text and "127.0.0.1:25719" in text and "joined the game" not in text
    assert not (root/"wire").exists()
    out = root/"wire"
    out.mkdir()
    trace = []
    with socket.create_connection((host,port),timeout=5) as sock, sock.makefile("rb") as f:
        threshold = None
        def send(code,payload=b""):
            data = var(code)+payload
            if threshold is not None:
                data = var(len(data))+zlib.compress(data) if len(data)>=threshold else b"\0"+data
            sock.sendall(var(len(data))+data)
        send(0,var(769)+string(host)+struct.pack(">H",port)+var(2))
        send(0,string("Scale04A")+actor.bytes)
        stage = "login"
        deadline = time.monotonic()+100
        ready = None
        window = None
        active = "join"
        plan = []
        tier=1
        rev=-1
        fails=0
        deadline=time.monotonic()+370
        def schedule(*steps):
            nonlocal plan,ready
            assert not plan
            ready=time.monotonic()
            plan=list(enumerate(steps,1))
        contents = {}
        cursor = None
        state = None
        def save(label,body):
            path = out/f"{len(trace):03d}-{label}.bin"
            path.write_bytes(body)
            trace.append([active,label,path.name,len(body)])
            print(trace[-1],flush=True)
        while time.monotonic()<deadline:
            if ready is not None and plan and time.monotonic()-ready>=plan[0][0]:
                _,active = plan.pop(0)
                print(active,flush=True)
                if active=="quit":
                    break
                if active in ("pickRecipe","make","up","preview","choose","upgrade","max"):
                    assert window and state is not None and cursor=={}
                    slot={"make":40,"up":1,"preview":5,"choose":10,"upgrade":40,"max":40}.get(active)
                    expected="Ashen Warhammer [T"+str(tier)+"]"
                    if active=="pickRecipe":
                        [slot]=[i for i in range(10,35) if expected in plain(contents[i][1].get(5,""))]
                    raw,card=contents[slot]
                    if active in ("pickRecipe","choose"):
                        key="ashen:atelier/human_vanguard_warhammer_t"+str(tier)
                        assert card[14][2]==[key],card
                        save("visual",key.encode())
                    title=plain(card[5])
                    desc=[plain(x) for x in card.get(8,[])]
                    if active=="pickRecipe" or active=="choose":assert title==expected,(title,expected)
                    if active=="make":assert expected in desc[0] and any("180" in t and "Vàng" in t for t in desc)
                    if active=="up":assert 'Nâng bậc' in title
                    if active=="preview":assert 'Xem chỉ số' in title
                    if active in ('upgrade','max'):
                        assert expected in desc[0] and title=="Nâng bậc trang bị",(desc,title)
                        if active=="max":assert tier==7 and "Đã đạt bậc tối đa" in desc
                        else:
                            assert tier<7 and fails<=[0,3,4,5,6,8,10][tier] and rev<42
                            cost=[0,200,400,800,1500,3000,6000][tier]
                            stones=[0,2,3,4,5,6,8][tier]
                            assert f"Đá T{tier} ×{stones} • {cost} vàng" in desc,desc
                    save("card",json.dumps([tier,rev,title,desc],ensure_ascii=False).encode())
                    send(0x10,var(window)+var(state)+struct.pack(">hB",slot,0)+var(0)+var(1)+struct.pack(">h",slot)+var(0)+raw)
                    save("clicked"+str(slot),raw)
                    cursor=None
                elif active=="close":
                    if window is None: raise RuntimeError("menu was not opened")
                    send(0x11,var(window))
                    window = None
                else:
                    send(5,string("ashen profile" if active.startswith("p") else active))
            length=number(f)
            assert length<=2097152
            buf=f.read(length)
            assert len(buf)==length
            p=io.BytesIO(buf)
            if threshold is not None:
                n=number(p)
                if n:
                    assert n<=8388608
                    buf=zlib.decompress(p.read())
                    assert len(buf)==n
                    p=io.BytesIO(buf)
            code=number(p)
            body=p.read()
            if stage=="login":
                if code==3: threshold=number(io.BytesIO(body))
                elif code==2:
                    assert body[:16]==actor.bytes
                    send(3)
                    stage="config"
                else: raise RuntimeError(("login",code))
            elif stage=="config":
                if code==3:
                    send(3)
                    stage="game"
                elif code==14: send(7,var(0))
                elif code in (4,5): send(code,body)
                elif code==9: send(6,body[:16]+var(1))
                elif code==2: raise RuntimeError("config disconnect")
            elif code==0x42:
                send(0,var(number(io.BytesIO(body))))
                if ready is None:
                    send(0x2a)
                    ready=time.monotonic()
            elif code==0x27: send(0x1a,body)
            elif code==0x37: send(0x2b,body)
            elif code==0xc: send(9,struct.pack(">f",4.0))
            elif code==0x4b:
                send(0x2f,body[:16]+var(1))
                save("declined",body[:16])
            elif code==0x1d:
                save("disconnect",body)
                raise RuntimeError("disconnect")
            elif code==0x73 and ready is not None:
                save("chat",body)
                msg=plain(tag(io.BytesIO(body)))
                if 'JV_ABORT' in msg:raise RuntimeError("QA abort")
                if 'JV_READY' in msg:schedule("ashen blacksmith","pickRecipe","make")
                if 'JV_HAND' in msg:
                    assert active=="make"
                    schedule("close","ashen unequip weapon","pBare1","ashen equip")
                if 'JV_REV_' in msg:
                    r,t=map(int,re.search(r'JV_REV_(\d+)_T(\d+)',msg).groups())
                    assert r==rev+1 and t in (tier,tier+1) and (active=="upgrade" or r==0 and active=="ashen equip")
                    fresh=t!=tier or r==0
                    fails=0 if fresh else fails+1
                    tier,rev=t,r
                    print('VERIFIED',tier,rev,fails,flush=True)
                    if fresh and tier in (1,4,7):
                        steps=[] if r==0 else ["close"]
                        steps+=["pTier"+str(tier),"ashen blacksmith","preview","choose","close"]

                        steps+=["ashen blacksmith","up","choose"]
                        steps+=["upgrade"] if tier<7 else ["max","close","pEnd","quit"]
                        schedule(*steps)
                    else:schedule("choose","upgrade")
            elif code==0x35:
                window=number(io.BytesIO(body))
                save("open",body)
            elif code==0x13 and window is not None and number(io.BytesIO(body))==window:
                save("items",body)
                reader=io.BytesIO(body)
                assert number(reader)==window
                state=number(reader)
                assert number(reader)==90
                for index in range(90):
                    start=reader.tell()
                    parsed=item(reader)
                    contents[index]=(body[start:reader.tell()],parsed)
                cursor=item(reader)
                assert not reader.read()
            elif code==0x15 and window is not None:
                reader=io.BytesIO(body)
                w=number(reader)
                if w==window:
                    state=number(reader)
                    index=unpack(reader,'h')
                    pos=reader.tell()
                    parsed=item(reader)
                    contents[index]=(body[pos:],parsed)
                    if index in (40,16):save("update"+str(index),body[pos:])
            elif code==0x5a and window is not None and body==b'\x00':
                cursor={}
        (out/"trace.json").write_text(json.dumps(trace,indent=2))
        assert active=='quit' and tier==7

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
