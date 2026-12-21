package com.ashenrealms.rpg.world;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;
import org.bukkit.*;
import org.bukkit.event.*;
import org.bukkit.event.server.ServerLoadEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Opt-in for prepared Paper world copies only. Never infer a floor from directory order. */
public final class TowerMaps implements Listener {
    private final JavaPlugin plugin;
    public TowerMaps(JavaPlugin plugin){this.plugin=plugin;}
    record MapId(String name,UUID id){}

    static List<MapId> plan(Path container,String primary,Map<String,UUID> loaded,List<?> pins) throws IOException {
        return plan(container,primary,loaded,pins,"");
    }
    static List<MapId> plan(Path container,String primary,Map<String,UUID> loaded,List<?> pins,String finale) throws IOException {
        var names=new ArrayList<>(TowerPortal.FLOORS);
        if(!finale.isEmpty()){
            if(pins.size()!=names.size())throw new IOException("Eternal Nexus requires seven maps");
            names.add(TowerPortal.FINALE);
            var all=new ArrayList<Object>(pins);
            all.add(finale);
            pins=all;
        }
        if(pins.isEmpty())return List.of();
        if(!TowerPortal.HUB.equals(primary)||pins.size()>names.size())
            throw new IOException("Expected world_nexus and at most seven floors");
        Path root=container.toRealPath();
        var ids=new HashSet<>(loaded.values());
        List<MapId> result=new ArrayList<>();
        for(int i=0;i<pins.size();i++){
            String name=names.get(i);
            Path dir=root.resolve(name);
            if(!dir.toRealPath().equals(dir))throw new IOException("Redirected map "+name);
            Path uid=dir.resolve("uid.dat"),level=dir.resolve("level.dat"),region=dir.resolve("region");
            for(Path p:List.of(uid,level,region))
                if(!p.toRealPath().equals(p))throw new IOException("Redirected "+p);
            if(!Files.isRegularFile(uid)||Files.size(uid)!=16||!Files.isRegularFile(level))
                throw new IOException("Missing Paper metadata "+name);
            try(var in=new DataInputStream(Files.newInputStream(uid))){
                var id=new UUID(in.readLong(),in.readLong());
                if(!id.toString().equals(pins.get(i))||id.equals(new UUID(0,0))||!ids.add(id)||loaded.containsKey(name))
                    throw new IOException("Wrong or duplicate map identity "+name);
                result.add(new MapId(name,id));
            }
            try(var input=new GZIPInputStream(Files.newInputStream(level))){
                if(input.read()!=10||input.transferTo(OutputStream.nullOutputStream())<3)
                    throw new IOException("Invalid level header "+name);
            }
            boolean terrain=false;
            try(var files=Files.newDirectoryStream(region,"r.*.*.mca")){
                for(Path file:files){
                    if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS))throw new IOException("Invalid region "+file);
                    if(Files.size(file)>8192)terrain=true;
                }
            }
            if(!terrain)throw new IOException("No terrain "+name);
        }
        return List.copyOf(result);
    }

    @EventHandler
    public void startup(ServerLoadEvent event){
        if(event.getType()!=ServerLoadEvent.LoadType.STARTUP)return;
        var pins=plugin.getConfig().getList("tower-map-uuids",List.of());
        var finale=plugin.getConfig().getString("eternal-nexus-uuid","");
        if(pins==null||finale==null||pins.isEmpty() && finale.isEmpty())return;
        var loaded=new HashMap<String,UUID>();
        for(World w:Bukkit.getWorlds())loaded.put(w.getName(),w.getUID());
        try{
            var maps=plan(Bukkit.getWorldContainer().toPath(),Bukkit.getWorlds().getFirst().getName(),loaded,pins,finale);
            for(var map:maps){
                World w=Bukkit.createWorld(new WorldCreator(map.name()).environment(World.Environment.NORMAL));
                if(w==null||!map.id().equals(w.getUID())||!map.name().equals(w.getName()))
                    throw new IOException("Map identity after load "+map.name());
                plugin.getLogger().info("Tower map ready "+w.getName()+" "+w.getUID());
            }
        }catch(IOException|RuntimeException failure){
            plugin.getLogger().severe("Tower map loading stopped. Inspect sandbox before admitting players. "+failure);
        }
    }
}
