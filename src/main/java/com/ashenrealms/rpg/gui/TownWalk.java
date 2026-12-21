package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import com.google.gson.Gson;
import org.bukkit.Material;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Read-only V4 walking hints from the exported town footprint. No chunk loads or NPC authority. */
final class TownWalk {
    private record Grid(int x,int z,int[] city,String[] tiles){
        int width(){return tiles.length;}
        int key(int bx,int bz){
            int i=bx-x,j=bz-z;
            return i>=0 && j>=0 && i<width() && j<width() && tiles[j].charAt(i)=='.'?j*width()+i:-1;
        }
    }
    private static final Grid[] GRIDS=load();
    private static Grid[] load(){
        var in=TownWalk.class.getResourceAsStream("/config/town_walk_v4.json");
        if(in==null)return new Grid[0];
        try(var r=new InputStreamReader(in,StandardCharsets.UTF_8)){
            return new Gson().fromJson(r,Grid[].class);
        }catch(java.io.IOException e){throw new java.io.UncheckedIOException(e);}
    }
    enum Desk {
        QUEST(38,"quest","Nhiệm vụ",Material.WRITABLE_BOOK,"Nhấp phải để hỏi nhiệm vụ."),
        SMITH(39,"blacksmith","Lò Rèn",Material.ANVIL,"Shift + nhấp phải mở Lò Rèn."),
        GATE(41,"gatekeeper","Giữ cổng",Material.SHIELD,"Nhấp phải để hỏi nhiệm vụ."),
        WALLET(42,"merchant","Ví vật liệu",Material.EMERALD,"Nhấp phải để xem số dư."),
        GUILD(43,"vault","Bang hội",Material.CHEST,"Nhấp phải để hỏi về bang hội.");
        final int slot;
        final String id,title,hint;
        final Material icon;
        Desk(int slot,String id,String title,Material icon,String hint){
            this.slot=slot;this.id=id;this.title=title;this.icon=icon;this.hint=hint;
        }
    }
    final Desk desk;
    final Site end;
    final String name;
    private final Grid grid;
    private final int[] next;
    private final int goal;
    static Map<Integer,TownWalk> forCity(int floor,Site city,List<Giver> npcs){
        if(floor<1 || floor>GRIDS.length || floor>TowerPortal.FLOORS.size())return Map.of();
        Grid grid=GRIDS[floor-1];
        if(!Arrays.equals(grid.city,new int[]{city.x(),city.y(),city.z()}))return Map.of();
        int start=grid.key(city.x(),city.z());
        if(start<0)return Map.of();
        var out=new HashMap<Integer,TownWalk>();
        for(var npc:npcs)for(var kind:Desk.values()){
            if(npc.id().equals("npc_world_0"+floor+"_"+kind.id) && npc.y()==city.y()
                    && grid.key(npc.x(),npc.z())>=0){
                var trail=new TownWalk(grid,npc,kind);
                if(trail.next[start]>=0)out.put(kind.slot,trail);
            }
        }
        return Map.copyOf(out);
    }
    private TownWalk(Grid grid,Giver npc,Desk desk){
        this(grid,new Site(npc.x(),npc.y(),npc.z()),npc.name(),desk);
    }
    static TownWalk toNexus(int floor,Site city){
        if(floor<1 || floor>GRIDS.length || floor>TowerPortal.FLOORS.size())return null;
        Grid grid=GRIDS[floor-1];
        if(!Arrays.equals(grid.city,new int[]{city.x(),city.y(),city.z()}))return null;
        var route=TowerPortal.returnFor(TowerPortal.FLOORS.get(floor-1));
        if(route==null || route.origin.y()!=city.y())return null;
        var arch=route.origin;
        var end=new Site(arch.x(),arch.y(),arch.z()-3);
        if(grid.key(end.x(),end.z())<0)return null;
        var path=new TownWalk(grid,end,"cổng về Nexus",null);
        return path.next(city.x()+.5,city.z()+.5)==null?null:path;
    }
    private TownWalk(Grid grid,Site end,String name,Desk desk){
        this.grid=grid;this.desk=desk;
        this.name=name;
        this.end=end;
        int w=grid.width();
        next=new int[w*w];
        Arrays.fill(next,-1);
        goal=grid.key(end.x(),end.z());
        next[goal]=goal;
        int[] queue=new int[next.length];
        queue[0]=goal;
        int count=1;
        int[] offsets={-1,1,-w,w};
        for(int i=0;i<count;i++){
            int here=queue[i];
            for(int offset:offsets){
                int k=here+offset;
                if(k<0 || k>=next.length || next[k]>=0 || (Math.abs(offset)==1 && k/w!=here/w)
                        || grid.tiles[k/w].charAt(k%w)!='.')continue;
                next[k]=here;
                queue[count++]=k;
            }
        }
    }
    ArenaRoad.Marker next(double x,double z){
        if(!Double.isFinite(x) || !Double.isFinite(z))return null;
        int k=grid.key((int)Math.floor(x),(int)Math.floor(z));
        if(k<0 || next[k]<0)return null;
        int step=next[k]-k;
        for(int i=0;i<5 && k!=goal && next[k]-k==step;i++)k=next[k];
        return new ArenaRoad.Marker(name,new Site(grid.x+k%grid.width(),end.y(),grid.z+k/grid.width()),true);
    }
}
