package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.google.gson.Gson;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** X/Z markers only. Never infer walkable terrain from proximity to a polyline. */
final class GuardianRoad {
    private record Route(int floor,String id,Site city,Site arena,List<Site> nodes){}
    private record Row(int floor,String id,List<Integer> city,List<Integer> arena,List<List<Integer>> path){}
    private static final Map<Integer,Route> ROUTES=read();
    private final Route route;
    private GuardianRoad(Route route){this.route=route;}

    private static Site xyz(List<Integer> p){return new Site(p.get(0),p.get(1),p.get(2));}
    private static Map<Integer,Route> read(){
        try(var in=GuardianRoad.class.getResourceAsStream("/config/guardian_roads_v4.json")){
            if(in==null)throw new IOException("Missing Guardian routes");
            var rows=new Gson().fromJson(new InputStreamReader(in,StandardCharsets.UTF_8),Row[].class);
            Map<Integer,Route> routes=new HashMap<>();
            for(var row:rows){
                var nodes=new ArrayList<Site>();
                var arena=xyz(row.arena);
                for(var point:row.path){
                    var next=new Site(point.getFirst(),arena.y(),point.getLast());
                    // Some city tile paths double back over one or two blocks at intersections.
                    if(!nodes.isEmpty() && distance(nodes.getLast(),next.x()+.5,next.z()+.5)<=3)continue;
                    nodes.add(next);
                }
                var city=xyz(row.city);
                if(nodes.size()<2 || distance(city,nodes.getFirst().x()+.5,nodes.getFirst().z()+.5)>0
                        || nodes.getLast().x()!=arena.x() || nodes.getLast().z()>=arena.z()
                        || routes.put(row.floor,new Route(row.floor,row.id,city,arena,List.copyOf(nodes)))!=null)
                    throw new IOException("Invalid Guardian route "+row.id);
            }
            if(routes.size()!=7)throw new IOException("Incomplete Guardian routes");
            return Map.copyOf(routes);
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    static GuardianRoad match(int floor,HuntingAtlas.Floor atlas){
        if(!atlas.terrainV4())return null;
        Route r=ROUTES.get(floor);
        if(r==null || !r.id.equals(atlas.guardian()) || !r.city.equals(atlas.city()) || !r.arena.equals(atlas.arena()))return null;
        Site end=r.nodes.getLast();
        return atlas.inArena(end.x()+.5,end.z()+.5)?new GuardianRoad(r):null;
    }

    private static double distance(Site p,double x,double z){return Math.hypot(x-p.x()-.5,z-p.z()-.5);}
    Site rally(){return route.nodes.getLast();}
    List<Site> returnPath(){return route.nodes;}
    // V4 has a five-block registration strip. The centre is also the map landmark.
    enum Pad { LANDMARK, NORMAL, ENDLESS }
    private boolean onStrip(double x,double z){
        return Math.floor(z)==rally().z() && Math.abs(Math.floor(x)-rally().x())<=2;
    }
    private ArenaRoad.Marker signup(ArenaRoad.Marker mark,Pad pad,double x,double z){
        if(mark==null || !mark.showY() || pad==Pad.LANDMARK)return mark;
        var r=rally();
        if(pad==Pad.ENDLESS)return new ArenaRoad.Marker("Vô Tận · Ô giữa",r,true);
        int side=x<r.x()?-2:2;
        if(onStrip(x,z) && Math.floor(x)!=r.x())side=(int)Math.floor(x)-r.x();
        return new ArenaRoad.Marker("Guardian thường · Nền bên",new Site(r.x()+side,r.y(),r.z()),true);
    }
    enum State { WALK, WAIT, LOST, IDLE, ARRIVED, HEIGHT }
    ArenaRoad.Marker approach(FarmRoad home,double x,double z){
        var direct=next(x,z);
        return direct!=null || home==null?direct:home.next(x,z);
    }
    Follow fromFields(FarmRoad home){return new Follow(null,null,home);}
    record Preview(java.util.List<Site> points,boolean complete){}
    final class Follow {
        private final FarmRoad farm;
        Follow(){this(null);}
        private final TownWalk town;
        private boolean downtown;
        Follow(FarmRoad farm){this(farm,null);}
        private final FarmRoad approach;
        private boolean returning;
        Follow(FarmRoad farm,TownWalk town){this(farm,town,null);}
        private Follow(FarmRoad farm,TownWalk town,FarmRoad approach){
            this.farm=farm;this.town=town;this.approach=approach;
        }
        boolean returning(){return returning;}
        private int lastMove,lastPulse,left;
        private boolean started,outside;
        private double px,pz;
        private ArenaRoad.Marker target;
        ArenaRoad.Marker target(){return target;}
        // Walk a detached cursor along the same junctions without advancing real progress.
        Preview preview(Pad pad){
            var cursor=new Follow(farm,town,approach);
            cursor.returning=returning;
            cursor.downtown=downtown;
            cursor.started=true;
            cursor.target=target;
            var points=new java.util.ArrayList<Site>();
            int y=town!=null?town.end.y():farm!=null && farm.arena!=null?farm.arena.waiting().y():rally().y();
            for(int i=1;i<=64 && cursor.target!=null;i++){
                var at=cursor.target.site();
                if(points.contains(at))break;
                points.add(at);
                var result=cursor.sample(i*10,at.x()+.5,y,at.z()+.5,pad);
                if(result==State.ARRIVED)return new Preview(java.util.List.copyOf(points),true);
                if(result!=State.WALK)break;
            }
            return new Preview(java.util.List.copyOf(points),false);
        }
        State sample(int tick,double x,double y,double z){
            return sample(tick,x,y,z,Pad.LANDMARK);
        }
        State sample(int tick,double x,double y,double z,Pad pad){
            if(started && tick-lastPulse<10)return State.WAIT;
            lastPulse=tick;
            if(!started || Math.hypot(x-px,z-pz)>=.5){
                lastMove=tick;px=x;pz=z;
            }
            if(tick-lastMove>=1200)return State.IDLE;
            var street=town==null?null:town.next(x,z);
            if(street!=null){
                if(!(Math.abs(y-town.end.y())<=2))return State.HEIGHT;
                downtown=true;
            }
            // Pick a return leg only on departure. A nearby parallel road is not a junction.
            if(!started && approach!=null) returning=next(x,z)==null && approach.next(x,z)!=null;
            if(returning && distance(route.city,x,z)<=1.5) returning=false;
            target=returning?approach.next(x,z,target):downtown?street:farm==null?next(x,z):farm.next(x,z,target);
            if(farm==null && town==null)target=signup(target,pad,x,z);
            if(target==null){
                if(!outside){outside=true;left=tick;}
                return !started || tick-left>=100?State.LOST:State.WAIT;
            }
            started=true;outside=false;
            if(returning)return State.WALK;
            if(town!=null)return downtown && distance(town.end,x,z)<=1.5?State.ARRIVED:State.WALK;
            if(farm!=null){
                if(distance(farm.gate,x,z)>1.5)return State.WALK;
                if(farm.arena!=null && !(Math.abs(y-farm.arena.waiting().y())<=2))return State.HEIGHT;
                return State.ARRIVED;
            }
            if(pad!=Pad.LANDMARK){
                if(!onStrip(x,z) || (Math.floor(x)==rally().x())!=(pad==Pad.ENDLESS))return State.WALK;
                return Math.abs(y-rally().y())<.01?State.ARRIVED:State.HEIGHT;
            }
            if(distance(rally(),x,z)<=1.5)
                return Math.abs(y-rally().y())<=2?State.ARRIVED:State.HEIGHT;
            return State.WALK;
        }
    }
    String offRoad(){return "Về đầu đường Guardian tại thành · X "+route.city.x()+" Z "+route.city.z()+". Đi theo đường đã đánh dấu.";}
    ArenaRoad.Marker next(double x,double z){
        if(!Double.isFinite(x)||!Double.isFinite(z))return null;
        var end=new ArenaRoad.Marker("Điểm đăng ký",rally(),true);
        if(distance(rally(),x,z)<=4 || distance(route.arena,x,z)<=distance(route.arena,rally().x()+.5,rally().z()+.5)+2)return end;
        double best=Double.POSITIVE_INFINITY;
        int target=-1;
        var path=route.nodes;
        for(int i=1;i<path.size();i++){
            Site a=path.get(i-1),b=path.get(i);
            double dx=b.x()-a.x(),dz=b.z()-a.z();
            double px=x-a.x()-.5,pz=z-a.z()-.5;
            double ratio=Math.clamp((px*dx+pz*dz)/(dx*dx+dz*dz),0,1);
            double gap=Math.hypot(px-ratio*dx,pz-ratio*dz);
            if(gap<=best){
                best=gap;
                target=distance(b,x,z)<=2?i+1:i;
            }
        }
        if(best>5)return null;
        if(target>=path.size()-1)return end;
        return new ArenaRoad.Marker("Đường Guardian · Mốc "+target,path.get(target),false);
    }
}
