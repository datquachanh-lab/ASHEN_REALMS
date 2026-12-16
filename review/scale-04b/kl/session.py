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

def run(root,proc,steps):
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
        ready = None
        active = "join"
        plan = []
        deadline=time.monotonic()+65
        def schedule(*steps):
            nonlocal plan,ready
            assert not plan
            ready=time.monotonic()
            plan=list(enumerate(steps,1))
        target_id = None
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
                if active.startswith('slot'):
                    send(51,struct.pack('>h',int(active[-1])-1))
                elif active=='attack': send(58,var(0))
                elif active=='hit':
                    assert target_id is not None
                    send(24,var(target_id)+var(1)+var(0))
                    send(58,var(0))
                elif active=='inspect':
                    proc.stdin.write(b'data get entity Scale04A SelectedItemSlot\ndata get entity Scale04A Inventory\n')
                    proc.stdin.flush()
                elif active=='fill':
                    assert root.name=='m3_kl_full'
                    proc.stdin.write(b'give Scale04A minecraft:cobblestone 1600\n')
                    proc.stdin.flush()
                elif active=='target':
                    proc.stdin.write(b'execute at Scale04A run summon minecraft:iron_golem ^ ^ ^2 {UUID:[I;123456,54321,19283,7645],NoAI:1b,Silent:1b,Tags:["kl_target"]}\n')
                    proc.stdin.flush()
                elif active=='health':
                    proc.stdin.write(b'execute at Scale04A run data get entity @e[type=iron_golem,tag=kl_target,limit=1] Health\n')
                    proc.stdin.flush()
                elif active=='delay': pass
                else:send(5,string(active))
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
            elif code==1:
                p=io.BytesIO(body)
                entity=number(p)
                if p.read(16)==struct.pack('>iiii',123456,54321,19283,7645):
                    target_id=entity
                    save('target',body)
            elif code==0x42:
                send(0,var(number(io.BytesIO(body))))
                if ready is None:
                    send(0x2a)
                    schedule(*steps)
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


        (out/"trace.json").write_text(json.dumps(trace,indent=2))
        assert active=='quit'
