"""Offline, read-only screening for native M4 Guardian arenas on stopped 1.21.4 copies."""
import argparse
import json
import sys
from pathlib import Path
from functools import lru_cache
import yaml
from portal_check import FLOORS, inspect, layout, block, read_chunk, require

# Radius and height observed via Paper's ValtheraHost clearance API with the locked roster.
SHAPES = ((2,6),(4,9),(4,11),(11,11),(7,13),(27,20),(28,26))
ADDS = ((1,3),(1,2),(1,2),(2,2),(1,3),(1,2),(1,3))
EMPTY = {"minecraft:"+s for s in ("air","cave_air","void_air")}
SUPPORT = {"minecraft:"+s for s in (
    "stone","stone_bricks","cracked_stone_bricks","cobblestone","polished_andesite","andesite",
    "deepslate_tiles","cracked_deepslate_tiles","deepslate_bricks","polished_deepslate","deepslate",
    "chiseled_deepslate","cobbled_deepslate","blackstone","gilded_blackstone","polished_blackstone_bricks",
    "crying_obsidian","obsidian","dirt","grass_block","coarse_dirt","gold_block","iron_block","quartz_block",
    "polished_blackstone","mossy_cobblestone","mossy_stone_bricks","oak_planks","spruce_planks","bedrock")}


def defaults(root):
    atlas = yaml.safe_load((Path(__file__).resolve().parents[2]/"src/main/resources/config/hunting_atlas.yml").read_text(encoding="utf8"))
    data = layout(root)
    for n,world in enumerate(FLOORS,1):
        floor = atlas[f"world_0{n}"]
        site = data.get("guardian",floor["arena"]) if n==1 else floor["arena"]
        require(isinstance(site,list) and len(site)==3 and all(type(i) is int and -1000<=i<=999 for i in site)
                and -63<=site[1]<=310,"Tọa độ Guardian không hợp lệ")
        yield n,world,floor["guardian"],site


def evaluate(n,world,boss,site,at,flanks=False):
    x,y,z=site
    rad,height=SHAPES[n-1]
    rz=z-(rad+7 if n>=4 else 8)
    issues=[]
    unknown=False

    def problem(xyz,msg,unverified=False):
        nonlocal unknown
        unknown |= unverified
        issues.append(dict(xyz=xyz,reason=msg))

    if x-3 < -1000 or x+3 > 999 or not -1000<=rz<=999:
        problem([x,y-1,rz],"Khu chờ vượt giới hạn bản đồ")
    for bx in range(x-3,x+4):
        floor=at(bx,y-1,rz)
        if bx==x and floor!="minecraft:crying_obsidian":
            problem([bx,y-1,rz],f"{floor} → minecraft:crying_obsidian")
        elif floor not in SUPPORT:
            problem([bx,y-1,rz],f"Kiểm tra nền khu chờ · {floor}",floor not in EMPTY and floor!="minecraft:magma_block")
        for by in (y,y+1):
            value=at(bx,by,rz)
            if value not in EMPTY:
                problem([bx,by,rz],f"Dọn vật cản ở khu chờ · {value}")
    if all(at(bx,y-1,rz)=="minecraft:crying_obsidian" for bx in (x-1,x+1)):
        problem([x+1,y-1,rz],"Chừa một khối thường bên cạnh để đăng ký lượt thường")

    @lru_cache(None)
    def column(bx,by,bz,height):
        support=at(bx,by-1,bz)
        if support not in SUPPORT:
            return False,support not in EMPTY and support!="minecraft:magma_block"
        return all(at(bx,by+dy,bz) in EMPTY for dy in range(height)),False

    occupied=[]
    def search(anchor,rad,height):
        uncertain=False
        for distance in range(9):
            for dy in (0,1,-1,2,-2,3,-3):
                for dx in range(-distance,distance+1):
                    for dz in range(-distance,distance+1):
                        if max(abs(dx),abs(dz))!=distance:continue
                        a,b,c=anchor+dx,y+dy,z+dz
                        if b+height>320 or b<=-64 or min(a,c)-rad < -1000 or max(a,c)+rad > 999:continue
                        if abs(c-rz)<=rad+1 and abs(a-x)<=rad+4:continue
                        if any(max(abs(a-px),abs(c-pz))<=pr+rad for px,pz,pr in occupied):continue
                        valid=True
                        for i in range(a-rad,a+rad+1):
                            for j in range(c-rad,c+rad+1):
                                ok,maybe=column(i,b,j,height)
                                uncertain |= maybe
                                if not ok:
                                    valid=False
                                    break
                            if not valid:break
                        if valid:return [a,b,c]
        problem([anchor,y,z],"Thiếu khoảng trống đã xác minh · kiểm tra nền, trần và hai bên",uncertain)
        return None
    spawn=search(x,rad,height)
    adds=[]
    if flanks and spawn:
        sx,_,sz=spawn
        occupied.append((sx,sz,rad))
        r,h=ADDS[n-1]
        for sign in (-1,1):
            anchor=x+sign*5
            if max(abs(anchor-sx),abs(z-sz))<=rad+r:
                anchor=sx+sign*(rad+r+1)
            add=search(anchor,r,h)
            adds.append(add)
            if add:occupied.append((add[0],add[2],r))
    return dict(world=world,guardian=boss,marker=[x,y-1,rz],spawn=spawn,diameter=2*rad+1,height=height,
                issues=issues,status="UNKNOWN" if unknown else "FIX" if issues else "OK",**({"flanks":adds} if flanks else {}))


def audit(root,count,flanks=False):
    root=root.resolve(strict=True)
    inspect(root,count)
    rows=[]
    for n,world,boss,site in defaults(root):
        if n>count:break
        @lru_cache(64)
        def chunk(cx,cz):
            return read_chunk(root/world,cx,cz)
        def at(x,y,z):
            return block(chunk(x//16,z//16),x,y,z)
        try:
            rows.append(evaluate(n,world,boss,site,at,flanks))
        except (OSError,ValueError,KeyError,IndexError,TypeError,AttributeError,OverflowError) as exc:
            rows.append(dict(world=world,guardian=boss,status="UNKNOWN",issues=[dict(xyz=site,reason=str(exc))]))
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server",type=Path)
    parser.add_argument("--floors",required=True,type=int,choices=range(1,8))
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--flanks",action="store_true",help="Check space for two reinforcements with the Guardian at its initial spawn")
    args=parser.parse_args()
    try:
        rows=audit(args.server,args.floors,args.flanks)
    except Exception as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(rows))
    else:
        sys.stdout.reconfigure(encoding="utf8")
        for row in rows:
            print(row["status"],row["world"],"· đăng ký",row.get("marker"),"· vị trí dự kiến",row.get("spawn"))
            if args.flanks:print("  Viện binh",row.get("flanks"))
            for issue in row["issues"]:print("  ",issue["xyz"],issue["reason"])
    sys.exit(2 if any(r["status"]=="UNKNOWN" for r in rows) else int(any(r["issues"] for r in rows)))
