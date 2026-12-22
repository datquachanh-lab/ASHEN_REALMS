"""Read only the sealed Townwalk57 playerdata and Valthera map. No server required."""
import gzip
from pathlib import Path
from math import floor
from portal_check import Nbt, require
from walk_roads import reader, walk
from economy_reconcile import snapshot, digest

def main():
    root=Path(".runtime_sandbox/m4_townwalk57").absolute()
    server=root/"server"
    require((root/"launch.log").read_text().splitlines()[-1]=="0","server still active or abnormal shutdown")
    require("All I/O tasks to complete" in (root/"paper.log").read_text(errors="replace"),"save not confirmed")
    require(digest(server/"plugins/AshenRPG.jar")=="f909d86542db5ef167446337a925c6eb64df3667eb6b5a0cebdddf3aaf6a0bd1","candidate")
    snap=snapshot(server/"plugins/AshenRPG/ashen_realms.db","137e74b8bfd54d7f380467a306377443c84cc9de50eb8d00eade87ab0331fefc")
    require(len(snap["players"])==2,"roster")
    get=reader(server/"floor_01_valthera")
    routes={(46,66,54):([],130),(50,66,56):([[46,48]],136)}
    for row in snap["players"]:
        require(row["level"]==1 and row["player_class"]=="vanguard" and row["tutorial_completed"]==1,"character")
        data=Nbt(gzip.decompress((server/"world_nexus/playerdata"/(row["uuid"]+".dat")).read_bytes())).root()
        require(data["Dimension"]=="minecraft:floor_01_valthera","wrong floor")
        start=tuple(map(floor,data["Pos"]))
        require(start in routes,"unknown or duplicate spawn")
        prefix,steps=routes.pop(start)
        points=[list(start[::2]),*prefix,[46,36],[37,21],[35,-35],[20,-50]]
        result=walk(get,start,points,end_y=66)
        require(result["status"]=="WITNESS",str(result))
        require(result["steps"]==steps and all(y==66 for x,y,z in result["path"]),"path changed")
        print(start,points,"steps",steps,"rises",result["rises"])
    require(not routes,"missing player")
    for z in range(36,55):
        require(all(get(46,h,z)=="minecraft:air" for h in (66,67,68)),"sight obstruction")
    print("Geometry only. No client, visibility or reward claim.")

if __name__=="__main__":
    main()
