package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.google.gson.Gson;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Builder X/Z network. Precompute the shortest way to each gate once per directory. */
final class FarmRoad {
    private record Edge(Site a,Site b,double length){}
    private record Step(Site at,double cost){}
    private static final int[][][][] ROADS=read();
    private final List<Edge> edges;
    private final Map<Site,Double> remaining=new HashMap<>();
    private final Map<Site,Site> toward=new HashMap<>();
    final Site gate;
    final int index;
    final ArenaRoad arena;
    private final HuntingAtlas.Floor returnMap;
    private final Map<String,Site> exits;

    private static int[][][][] read(){
        try(var in=FarmRoad.class.getResourceAsStream("/config/farm_roads_v4.json")){
            if(in==null)throw new IOException("Missing farm roads");
            var rows=new Gson().fromJson(new InputStreamReader(in,StandardCharsets.UTF_8),int[][][][].class);
            if(rows.length!=7)throw new IOException("Incomplete farm roads");
            return rows;
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    private static Site flat(Site s){return new Site(s.x(),0,s.z());}
    static List<FarmRoad> routes(int floor,HuntingAtlas.Floor atlas){
        return network(floor,atlas).fields();
    }
    record Network(List<FarmRoad> fields,Map<String,FarmRoad> arenas,FarmRoad home){}
    static Network network(int floor,HuntingAtlas.Floor atlas){
        Network empty=new Network(List.of(),Map.of(),null);
        if(!atlas.terrainV4() || floor<1 || floor>ROADS.length)return empty;
        var junctions=new LinkedHashSet<Site>();
        for(var path:ROADS[floor-1])for(var p:path)junctions.add(new Site(p[0],0,p[1]));
        var links=new HashMap<Site,List<Site>>();
        var edges=new ArrayList<Edge>();
        for(var path:ROADS[floor-1]){
            Site last=null;
            for(var p:path){
                Site s=new Site(p[0],0,p[1]);
                if(last!=null && !s.equals(last)){
                    // A street may pass through the endpoint of a shorter, overlapping street.
                    // Split at every such junction so the two streets agree on the next turn.
                    Site start=last;
                    double span=length(start,s);
                    var stops=junctions.stream().filter(v->!v.equals(start)
                                    && length(start,v)+length(v,s)<=span+1e-8)
                            .sorted(Comparator.comparingDouble(v->length(start,v))).toList();
                    for(Site stop:stops){
                        links.computeIfAbsent(last,k->new ArrayList<>()).add(stop);
                        links.computeIfAbsent(stop,k->new ArrayList<>()).add(last);
                        edges.add(new Edge(last,stop,length(last,stop)));
                        last=stop;
                    }
                }
                last=s;
            }
        }
        if(!links.containsKey(flat(atlas.city())))return empty;
        var result=new ArrayList<FarmRoad>();
        for(int i=0;i<6;i++){
            Site gate=flat(atlas.gate(i));
            if(!links.containsKey(gate)||!links.containsKey(flat(atlas.waypoint(i).orElseThrow())))return empty;
            var road=new FarmRoad(edges,links,gate,i,null);
            if(road.remaining.size()!=links.size())return empty;
            result.add(road);
        }
        var arenas=new HashMap<String,FarmRoad>();
        for(var territory:atlas.territories()){
            var arena=ArenaRoad.match(floor,atlas,territory);
            if(arena==null)continue;
            var path=arena.path().stream().map(p->new Site(p.getFirst(),0,p.getLast())).toList();
            if(!links.containsKey(path.getFirst()))continue;
            // Only the chosen arena is connected. Field routes cannot cut through a boss arena.
            var branch=new ArrayList<>(edges);
            var junction=new HashMap<>(links);
            junction.put(path.getFirst(),new ArrayList<>(links.get(path.getFirst())));
            for(int j=1;j<path.size();j++){
                var a=path.get(j-1);
                var b=path.get(j);
                if(junction.containsKey(b))break;
                junction.get(a).add(b);
                junction.put(b,new ArrayList<>(List.of(a)));
                branch.add(new Edge(a,b,length(a,b)));
            }
            if(branch.size()==edges.size()+path.size()-1)
                arenas.put(territory.mob(),new FarmRoad(branch,junction,path.getLast(),-1,arena));
        }
        Site city=flat(atlas.city());
        // Link each waiting point to its own street only on the return network.
        // Outbound field trails must never use a boss arena as a shortcut.
        var exits=new HashMap<String,Site>();
        var streets=new HashMap<Site,List<Site>>();
        links.forEach((k,v)->streets.put(k,new ArrayList<>(v)));
        var back=new ArrayList<>(edges);
        for(var territory:atlas.territories()){
            var road=arenas.get(territory.mob());
            if(road==null)continue;
            var branch=road.edges.subList(edges.size(),road.edges.size());
            if(branch.stream().anyMatch(e->streets.containsKey(e.b)))continue;
            for(var e:branch){
                streets.get(e.a).add(e.b);
                streets.put(e.b,new ArrayList<>(List.of(e.a)));
                back.add(e);
            }
            exits.put(territory.mob(),road.gate);
        }
        // Use the surveyed Guardian path only for trips home. A crossing with a
        // field road is a junction only when both plans explicitly share a node.
        var guardian=GuardianRoad.match(floor,atlas);
        if(guardian!=null && links.containsKey(city)){
            var last=city;
            for(var node:guardian.returnPath()){
                var next=flat(node);
                if(last.equals(next))continue;
                streets.computeIfAbsent(next,k->new ArrayList<>());
                if(!streets.get(last).contains(next)){
                    streets.get(last).add(next);
                    streets.get(next).add(last);
                    back.add(new Edge(last,next,length(last,next)));
                }
                last=next;
            }
            exits.put(atlas.guardian(),last);
        }
        return new Network(List.copyOf(result),Map.copyOf(arenas),links.containsKey(city)
                ?new FarmRoad(back,streets,city,-1,null,atlas,Map.copyOf(exits)):null);
    }
    private static double length(Site a,Site b){return Math.hypot(a.x()-b.x(),a.z()-b.z());}
    private FarmRoad(List<Edge> edges,Map<Site,List<Site>> links,Site gate,int index,ArenaRoad arena){
        this(edges,links,gate,index,arena,null,Map.of());
    }
    private FarmRoad(List<Edge> edges,Map<Site,List<Site>> links,Site gate,int index,ArenaRoad arena,
                     HuntingAtlas.Floor returnMap,Map<String,Site> exits){
        this.returnMap=returnMap;
        this.exits=exits;
        this.arena=arena;
        this.edges=edges;
        this.gate=gate;
        this.index=index;
        var queue=new PriorityQueue<>(Comparator.comparingDouble(Step::cost));
        remaining.put(gate,0d);
        queue.add(new Step(gate,0));
        while(!queue.isEmpty()){
            var step=queue.remove();
            if(step.cost>remaining.get(step.at))continue;
            for(var other:links.get(step.at)){
                double cost=step.cost+length(step.at,other);
                if(cost<remaining.getOrDefault(other,Double.POSITIVE_INFINITY)){
                    remaining.put(other,cost);
                    toward.put(other,step.at);
                    queue.add(new Step(other,cost));
                }
            }
        }
    }
    private static double distance(Site s,double x,double z){return Math.hypot(x-s.x()-.5,z-s.z()-.5);}
    ArenaRoad.Marker next(double x,double z){
        return next(x,z,null);
    }
    ArenaRoad.Marker next(double x,double z,ArenaRoad.Marker previous){
        if(!Double.isFinite(x)||!Double.isFinite(z))return null;
        double nearest=5;
        Site target=null;
        Site prior=previous==null?null:previous.site();
        boolean stillOnLeg=false;
        for(var e:edges){
            double dx=e.b.x()-e.a.x(),dz=e.b.z()-e.a.z();
            double px=x-e.a.x()-.5,pz=z-e.a.z()-.5;
            double t=Math.clamp((dx*px+dz*pz)/(e.length*e.length),0,1);
            double gap=Math.hypot(px-t*dx,pz-t*dz);
            if(gap<=5 && (e.a.equals(prior)||e.b.equals(prior)))stillOnLeg=true;
            if(gap>nearest)continue;
            nearest=gap;
            target=remaining.get(e.a)+t*e.length<=remaining.get(e.b)+(1-t)*e.length?e.a:e.b;
        }
        if(target==null)return rejoin(x,z);
        if(stillOnLeg)target=prior;
        while(!target.equals(gate)&&distance(target,x,z)<=1.6)target=toward.get(target);
        return new ArenaRoad.Marker(arena!=null?"Điểm chờ":index<0?"Về thành":"Bãi "+(index+1),target,false);
    }
    private ArenaRoad.Marker rejoin(double x,double z){
        if(returnMap==null)return null;
        if(returnMap.inArena(x,z)){
            Site rally=exits.get(returnMap.guardian());
            return rally==null?null:new ArenaRoad.Marker("Lối ra sân Guardian",rally,false);
        }
        var area=returnMap.territory(x,z);
        if(area!=null){
            Site exit=exits.get(area.mob());
            if(exit==null)return null;
            var center=area.center();
            // Never guide a player on the far side across the spawn point.
            double dx=x-center.x()-.5,dz=z-center.z()-.5;
            if(Math.hypot(dx,dz)>1.5 && dx*(exit.x()-center.x())+dz*(exit.z()-center.z())<0)return null;
            return new ArenaRoad.Marker("Lối ra sân",exit,false);
        }
        var zone=returnMap.zone(x,z);
        if(zone==null)return null;
        int i=returnMap.zones().indexOf(zone);
        var center=flat(returnMap.waypoint(i).orElseThrow());
        return new ArenaRoad.Marker("Tâm bãi "+(i+1),center,false);
    }
}
