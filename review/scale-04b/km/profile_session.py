"""One isolated Paper 232 test session. No rendering, account services, item transfers or downloads."""
import io, json, socket, struct, time, uuid, zlib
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
        plan=[]
        deadline=time.monotonic()+57
        window=0
        targets={5:'e46bd1f0-9a24-3c3d-8370-9cf0c68d56f5',6:'728f3236-cd6a-36a9-9eaf-1959d30bff5d',7:'fab95320-98dd-3546-8439-92e733088588',8:'6d4dabc0-9514-3daa-91cb-a15d2e26e1a6',34:'f71b2430-6247-3446-a88c-8f0b4f09a175',35:'c7be8d8e-702f-3f80-a843-8c75f2eb7481'}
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
                assert window==0 and state is not None and cursor=={}
                if active.startswith("profile"):
                    send(5,string("ashen profile"))
                elif active.startswith("wear"):
                    target=int(active[4:])
                    [slot]=[n for n,(raw,card) in contents.items() if targets[target].encode() in raw]
                    assert not contents[target][1] and 9<=slot<=44 and contents[slot][1]["count"]==1
                    save("move",json.dumps([slot,target]).encode())
                    if target<=8:
                        send(0x10,var(0)+var(state)+struct.pack(">hB",slot,0)+var(1)+var(0)+var(0))
                    else:
                        send(0x10,var(0)+var(state)+struct.pack(">hB",slot,0)+var(0)+var(0)+contents[slot][0])
                        send(0x10,var(0)+var(state)+struct.pack(">hB",target,0)+var(0)+var(0)+var(0))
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
                send(0x2a)
                if ready is None:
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
                if b'JT_ABORT' in body: raise RuntimeError("QA abort")
                if b'JT_RETURN' in body:
                    ready=time.monotonic()
                    plan=[(.4,'profile0')]+[(1.5+i,'wear'+str(k)) for i,k in enumerate(targets)]
                if b'JT_DONE' in body:
                    ready=time.monotonic()
                    plan=[(1.4,'profile6'),(4,'quit')]

            elif code==0x35:
                window=number(io.BytesIO(body))
                save("open",body)
            elif code==0x13 and window is not None and number(io.BytesIO(body))==window:
                save("items",body)
                reader=io.BytesIO(body)
                assert number(reader)==window
                state=number(reader)
                assert number(reader)==46
                for index in range(46):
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
                    if index<36:save("update"+str(index),body[pos:])
            elif code==0x5a and window is not None and body==b'\x00':
                cursor={}
        (out/"trace.json").write_text(json.dumps(trace,indent=2))
        assert active=="quit"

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
