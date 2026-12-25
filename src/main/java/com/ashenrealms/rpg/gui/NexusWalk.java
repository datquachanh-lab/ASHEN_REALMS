package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import com.ashenrealms.rpg.gui.TowerDirectory.Gate;
import java.io.*;
import java.util.*;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import org.bukkit.entity.Player;

/** Separate plaza grids. Stop short of the portal so crossing stays deliberate. */
public final class NexusWalk {
    static final int R=60,W=121;
    private static final Map<Route,int[]> HUB=load("/config/nexus_walk_v4.txt",
            Arrays.stream(Gate.values()).map(g->g.route).toList());
    private static final Map<Route,int[]> FINALE=load("/config/eternal_walk_v5.txt",List.of(Route.ETERNAL_HOME));
    public final Route route;
    private final String name;
    public final long generation;
    private final int start;
    private int last=-1,changed;
    public NexusWalk(Gate gate,long generation,int tick){
        this(gate.route,gate.name,generation,tick);
    }
    public static NexusWalk fromFinale(long generation,int tick){
        return new NexusWalk(Route.ETERNAL_HOME,"Về Nexus",generation,tick);
    }
    private NexusWalk(Route route,String name,long generation,int tick){
        this.route=route;this.name=name;this.generation=generation;start=changed=tick;
    }
    static int key(int x,int z){
        return x < -R || x>R || z < -R || z>R?-1:(z+R)*W+x+R;
    }
    static int x(int k){return k%W-R;}
    static int z(int k){return k/W-R;}
    private static Map<Route,int[]> load(String resource,List<Route> routes){
        var paths=new EnumMap<Route,int[]>(Route.class);
        var input=NexusWalk.class.getResourceAsStream(resource);
        if(input==null)return Map.of();
        try(var r=new BufferedReader(new InputStreamReader(input,java.nio.charset.StandardCharsets.UTF_8))){
            var lines=r.lines().toList();
            if(lines.size()!=W || lines.stream().anyMatch(s->!s.matches("[.#]{121}")))return Map.of();
            boolean[] free=new boolean[W*W];
            for(int k=0;k<free.length;k++){
                free[k]=lines.get(k/W).charAt(k%W)=='.';
                for(var g:routes){
                    var a=g.origin;
                    if(Math.abs(x(k)-a.x())<=2 && Math.abs(z(k)-a.z())<=2)free[k]=false;
                }
            }
            for(var g:routes){
                var a=g.origin;
                int goal=key(a.x(),a.z()-3*Integer.signum(a.z()));
                if(goal<0 || !free[goal])continue;
                int[] toward=new int[free.length],q=new int[free.length],offsets={1,-1,W,-W};
                Arrays.fill(toward,-1);
                toward[goal]=q[0]=goal;
                int n=1;
                for(int j=0;j<n;j++)for(int d:offsets){
                    int i=q[j]+d;
                    if(i<0 || i>=free.length || !free[i] || toward[i]>=0 || Math.abs(x(i)-x(q[j]))>1)continue;
                    toward[i]=q[j];
                    q[n++]=i;
                }
                paths.put(g,toward);
            }
        }catch(IOException e){return Map.of();}
        return Map.copyOf(paths);
    }
    static int next(Gate g,int bx,int bz){
        return next(g.route,bx,bz);
    }
    static int next(Route route,int bx,int bz){
        var path=(route==Route.ETERNAL_HOME?FINALE:HUB).get(route);
        int k=key(bx,bz);
        if(k<0 || path==null || path[k]<0)return -1;
        int step=path[k]-k;
        for(int i=0;i<6 && path[k]!=k && path[k]-k==step;i++)k=path[k];
        return k;
    }
    record Bend(double x,double z){}
    // A 0.6-wide player can clip the next corner even if the centre ray is clear.
    // Align across the current cell before walking past a blocked neighbour.
    static Bend align(Route route,int here,int to,double px,double pz){
        if(here<0 || to<0 || here==to)return null;
        int dx=Integer.signum(x(to)-x(here)), dz=Integer.signum(z(to)-z(here));
        double cx=x(here)+.5, cz=z(here)+.5;
        double offset=dx==0?px-cx:pz-cz;
        if(Math.abs(offset)<=.19)return null;
        int side=offset<0?-1:1;
        var path=(route==Route.ETERNAL_HOME?FINALE:HUB).get(route);
        int distance=Math.abs(x(to)-x(here))+Math.abs(z(to)-z(here));
        for(int step=1;step<=distance;step++){
            int adjacent=key(x(here)+step*dx+(dx==0?side:0),z(here)+step*dz+(dz==0?side:0));
            if(adjacent<0 || path[adjacent]<0)return dx==0?new Bend(cx,pz):new Bend(px,cz);
        }
        return null;
    }
    // The final two blocks are deliberately excluded from the path grid.
    // A ten-tick sample can skip the approach square entirely.
    static String threshold(Route route,int bx,int by,int bz){
        var a=route.origin;
        int dx=bx-a.x(),dz=bz-a.z();
        if(by!=a.y() || Math.abs(dx)>2 || Math.abs(dz)>2)return null;
        if(a.inside(a.world(),bx,by,bz))return "";
        if(Math.abs(dx)==2)return "Đi về giữa cổng tại X "+a.x()+".";
        return "Bước về phía "+(dz<0?"Nam":"Bắc")+" qua cổng để kiểm tra điều kiện.";
    }
    public boolean advance(Player p,int tick){
        var origin=route.origin;
        if(!origin.world().equals(p.getWorld().getName()))return false;
        var at=p.getLocation();
        String hint=threshold(route,at.getBlockX(),at.getBlockY(),at.getBlockZ());
        if(hint!=null){
            if(!hint.isEmpty())p.sendMessage("§6"+name+" · "+hint);
            return false;
        }
        int here=key(at.getBlockX(),at.getBlockZ());
        int to=next(route,at.getBlockX(),at.getBlockZ());
        if(to<0 || Math.abs(at.getY()-origin.y())>1){
            p.sendMessage("§e"+name+" · X "+origin.x()+" Y "+origin.y()+" Z "+origin.z()+" · Trở lại quảng trường để bật chỉ đường trên bản đồ.");
            return false;
        }
        if(here==to){
            p.sendMessage("§6"+name+" · Bước về phía "+(z(to)>0?"Nam":"Bắc")+" qua cổng để kiểm tra điều kiện.");
            return false;
        }
        if(last!=here){changed=tick;last=here;}
        if(tick-changed>=1200 || tick-start>=6000){
            p.sendMessage("§7Đã dừng dẫn đường. Mở /ashen tower để chọn lại.");
            return false;
        }
        MapNavigation.show(p,mapPath(route,at.getBlockX(),at.getBlockZ()),true,false);
        return true;
    }

    static List<Site> mapPath(Route route,int bx,int bz){
        var path=(route==Route.ETERNAL_HOME?FINALE:HUB).get(route);
        int k=key(bx,bz);
        if(k<0 || path==null || path[k]<0)return List.of();
        List<Site> points=new ArrayList<>();
        var gate=route.origin;
        // The BFS grid is a tree. Keep the corners and the final approach.
        while(path[k]!=k){
            int step=path[k]-k;
            do{k=path[k];}while(path[k]-k==step);
            points.add(new Site(x(k),gate.y(),z(k)));
        }
        points.add(new Site(gate.x(),gate.y(),gate.z()));
        return List.copyOf(points);
    }
}
